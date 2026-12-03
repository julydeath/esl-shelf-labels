/* Host test for esl_bus_proto.h: cc -Wall -Wextra -o /tmp/t firmware/bus_proto/test_proto.c && /tmp/t */
#include <stdio.h>
#include <string.h>
#include "esl_bus_proto.h"

static int fails;
#define CHECK(c) do { if (!(c)) { printf("FAIL line %d: %s\n", __LINE__, #c); fails++; } } while (0)

static int feed_all(esl_parser *p, const uint8_t *b, int n, uint32_t t, esl_frame *f, int *frames)
{
    int last = 0; *frames = 0;
    for (int i = 0; i < n; i++) { int r = esl_feed(p, b[i], t, f); if (r == 1) (*frames)++; if (r) last = r; }
    return last;
}

int main(void)
{
    esl_parser p; esl_frame f; uint8_t buf[2 * ESL_MAX_FRAME + 8], pl[ESL_MAX_PAYLOAD]; int frames;
    CHECK(esl_crc16((const uint8_t *)"123456789", 9) == 0x29B1);

    for (int n = 0; n <= ESL_MAX_PAYLOAD; n++) {                 /* round trip, every length */
        for (int i = 0; i < n; i++) pl[i] = (uint8_t)(i * 37 + n);
        uint8_t len = esl_build(buf, 0x1A2B3C4Du, ESL_ECHO, pl, (uint8_t)n);
        CHECK(len == 9 + n);
        esl_parser_init(&p);
        CHECK(feed_all(&p, buf, len, 10, &f, &frames) == 1 && frames == 1);
        CHECK(f.addr == 0x1A2B3C4Du && f.cmd == ESL_ECHO && f.n == n && memcmp(f.payload, pl, n) == 0);
    }
    CHECK(esl_build(buf, 1, 1, pl, ESL_MAX_PAYLOAD + 1) == 0);    /* too long */

    uint8_t len = esl_build(buf + 3, ESL_BCAST, ESL_PING, NULL, 0);   /* garbage + preamble before the frame */
    buf[0] = 0x00; buf[1] = ESL_PREAMBLE; buf[2] = ESL_PREAMBLE;
    esl_parser_init(&p);
    CHECK(feed_all(&p, buf, len + 3, 10, &f, &frames) == 1 && frames == 1 && f.addr == ESL_BCAST);

    uint8_t good[ESL_MAX_FRAME];                                 /* every single-bit error is caught */
    uint8_t glen = esl_build(good, 0xCAFEF00Du, ESL_SET_TEXT, (const uint8_t *)"$3.99", 5);
    int caught = 0, total = 0;
    for (int byte = 1; byte < glen; byte++) for (int bit = 0; bit < 8; bit++) {
        memcpy(buf, good, glen); buf[byte] ^= (uint8_t)(1 << bit);
        esl_parser_init(&p);
        int r = feed_all(&p, buf, glen, 10, &f, &frames);
        total++; if (frames == 0) caught++; (void)r;
    }
    CHECK(caught == total);

    esl_parser_init(&p);                                         /* a gap inside a frame throws it away */
    for (int i = 0; i < 4; i++) esl_feed(&p, good[i], 10, &f);
    int got = 0;
    for (int i = 4; i < glen; i++) if (esl_feed(&p, good[i], 10 + ESL_GAP_MS + 1, &f) == 1) got = 1;
    CHECK(!got);
    CHECK(feed_all(&p, good, glen, 100, &f, &frames) == 1 && frames == 1);   /* and the parser recovers */

    memcpy(buf, good, glen); memcpy(buf + glen, good, glen);    /* two frames back to back */
    esl_parser_init(&p);
    feed_all(&p, buf, 2 * glen, 10, &f, &frames);
    CHECK(frames == 2);

    uint8_t rep[ESL_MAX_FRAME];                                  /* replies carry bit 7 */
    uint8_t rlen = esl_build(rep, 0x11223344u, ESL_PING | ESL_REPLY, NULL, 0);
    esl_parser_init(&p);
    CHECK(feed_all(&p, rep, rlen, 10, &f, &frames) == 1 && (f.cmd & ESL_REPLY));

    CHECK(esl_baud(0) == 9600 && esl_baud(1) == 19200 && esl_baud(2) == 38400);
    CHECK(esl_wire_us(10, 19200) == 5208);

    printf(fails ? "%d FAILED\n" : "protocol test: all passed\n", fails);
    return fails != 0;
}
