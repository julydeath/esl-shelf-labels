/* esl_bus_proto.h: the ESL single-wire bus protocol (frames, CRC, parser).
 *
 * Shared, byte for byte, by the tag firmware (firmware/bus_tag_ch32, C, CH32V003) and the gateway
 * (firmware/bus_gateway, Arduino C++, ESP32-C3). The canonical copy is firmware/bus_proto/esl_bus_proto.h;
 * firmware/bus_gateway/esl_bus_proto.h must be identical (tools/bus_selftest.py checks).
 * Full description: docs/BUS-PROTOCOL.md.
 *
 * Wire: one DATA line, open-drain, idle high (pull-up in the gateway), UART 8N1, default 19,200 baud.
 * Frame (both directions):
 *     SOF 0xA5 | LEN | ADDR (4 bytes, little-endian) | CMD | PAYLOAD (0-32) | CRC16 (2 bytes, big-endian)
 *     LEN  = 5 + payload length (ADDR + CMD + PAYLOAD)
 *     CRC  = CRC-16/CCITT-FALSE over LEN..PAYLOAD
 *     ADDR = the tag's 32-bit id (gateway -> tag: destination; tag -> gateway: source); 0xFFFFFFFF = every tag
 *     CMD  = bit 7 clear: request from the gateway; bit 7 set: reply from a tag.
 * Bytes before SOF are ignored (the gateway sends 0x55 0x55 first, to wake sleeping tags later).
 * A gap of more than ESL_GAP_MS inside a frame throws the frame away.
 */
#ifndef ESL_BUS_PROTO_H
#define ESL_BUS_PROTO_H
#include <stdint.h>

#define ESL_SOF          0xA5
#define ESL_PREAMBLE     0x55
#define ESL_BCAST        0xFFFFFFFFu
#define ESL_MAX_PAYLOAD  32
#define ESL_MAX_FRAME    (1 + 1 + 5 + ESL_MAX_PAYLOAD + 2)
#define ESL_GAP_MS       5u
#define ESL_REPLY        0x80

/* requests (gateway -> tag); a tag answers with (cmd | ESL_REPLY), except to broadcasts */
enum {
    ESL_PING       = 0x01,  /* -> uptime_s u32, rx_ok u16, rx_bad u16, flags u8 (bit0 registered, bits1-2 baud code) */
    ESL_INFO       = 0x02,  /* -> uid 12 bytes, firmware version u8, tag type u8 */
    ESL_ECHO       = 0x03,  /* payload n bytes -> the same n bytes (bus reliability test) */
    ESL_SET_TEXT   = 0x10,  /* ASCII text up to 24 bytes (price etc.) -> status u8 (0 = ok) */
    ESL_FLASH      = 0x11,  /* colour u8 (bit0 R, bit1 G, bit2 B), pattern u8 (0 steady, 1 slow, 2 fast),
                               level u8 (0-2), seconds u8 (0 = stop) -> status u8 */
    ESL_GET_TEXT   = 0x12,  /* -> the stored text */
    ESL_DISCOVER   = 0x20,  /* broadcast: slots u8 (1-64), slot_ms u8, round u8. Every tag that is not registered
                               answers once, in a random slot, with an empty reply (its id is in ADDR) */
    ESL_REGISTER   = 0x21,  /* -> status u8; the tag stops answering DISCOVER */
    ESL_FORGET_ALL = 0x22,  /* broadcast: every tag clears its registered flag */
    ESL_SET_BAUD   = 0x30   /* broadcast: code u8 (0 = 9,600, 1 = 19,200, 2 = 38,400); switch after 20 ms */
};

/* tag types reported by ESL_INFO */
enum { ESL_TYPE_DEVBOARD = 0x10, ESL_TYPE_LCD = 0x11, ESL_TYPE_EPD = 0x12 };

static inline uint32_t esl_baud(uint8_t code) { return code == 0 ? 9600u : code == 2 ? 38400u : 19200u; }

/* CRC-16/CCITT-FALSE: poly 0x1021, init 0xFFFF; "123456789" -> 0x29B1 */
static inline uint16_t esl_crc16(const uint8_t *p, uint8_t n)
{
    uint16_t crc = 0xFFFF;
    while (n--) {
        crc ^= (uint16_t)(*p++) << 8;
        for (uint8_t i = 0; i < 8; i++)
            crc = (crc & 0x8000) ? (uint16_t)((crc << 1) ^ 0x1021) : (uint16_t)(crc << 1);
    }
    return crc;
}

/* Build a frame (SOF..CRC, no preamble) into out (at least ESL_MAX_FRAME bytes). Returns its length, 0 if too long. */
static inline uint8_t esl_build(uint8_t *out, uint32_t addr, uint8_t cmd, const uint8_t *payload, uint8_t n)
{
    if (n > ESL_MAX_PAYLOAD) return 0;
    out[0] = ESL_SOF;
    out[1] = (uint8_t)(5 + n);
    out[2] = (uint8_t)addr; out[3] = (uint8_t)(addr >> 8); out[4] = (uint8_t)(addr >> 16); out[5] = (uint8_t)(addr >> 24);
    out[6] = cmd;
    for (uint8_t i = 0; i < n; i++) out[7 + i] = payload[i];
    uint16_t crc = esl_crc16(out + 1, (uint8_t)(6 + n));
    out[7 + n] = (uint8_t)(crc >> 8);
    out[8 + n] = (uint8_t)crc;
    return (uint8_t)(9 + n);
}

typedef struct {
    uint32_t addr;
    uint8_t  cmd;
    uint8_t  n;              /* payload length */
    const uint8_t *payload;  /* points into the parser's buffer: valid until the next byte is fed */
} esl_frame;

typedef struct {
    uint8_t  state;          /* 0 wait SOF, 1 wait LEN, 2 body */
    uint8_t  len, idx;
    uint8_t  buf[1 + 5 + ESL_MAX_PAYLOAD + 2];   /* LEN, ADDR, CMD, PAYLOAD, CRC */
    uint32_t last_ms;
    uint16_t ok, bad;        /* frames accepted / frames with a bad CRC or length */
} esl_parser;

static inline void esl_parser_init(esl_parser *p) { p->state = 0; p->len = p->idx = 0; p->last_ms = 0; p->ok = p->bad = 0; }

/* Feed one received byte. Returns 1 and fills f when a complete, valid frame has arrived;
 * -1 when a frame was thrown away (bad CRC or length); 0 otherwise. now_ms: a millisecond clock. */
static inline int esl_feed(esl_parser *p, uint8_t b, uint32_t now_ms, esl_frame *f)
{
    if (p->state != 0 && (uint32_t)(now_ms - p->last_ms) > ESL_GAP_MS) p->state = 0;   /* stale partial frame */
    p->last_ms = now_ms;
    switch (p->state) {
    case 0:
        if (b == ESL_SOF) p->state = 1;
        return 0;
    case 1:
        if (b < 5 || b > 5 + ESL_MAX_PAYLOAD) { p->state = (b == ESL_SOF) ? 1 : 0; p->bad++; return -1; }
        p->len = b; p->buf[0] = b; p->idx = 1; p->state = 2;
        return 0;
    default:
        p->buf[p->idx++] = b;
        if (p->idx < (uint8_t)(1 + p->len + 2)) return 0;
        p->state = 0;
        {
            uint16_t crc = esl_crc16(p->buf, (uint8_t)(1 + p->len));
            uint16_t got = (uint16_t)((uint16_t)p->buf[1 + p->len] << 8 | p->buf[2 + p->len]);
            if (crc != got) { p->bad++; return -1; }
        }
        f->addr = (uint32_t)p->buf[1] | (uint32_t)p->buf[2] << 8 | (uint32_t)p->buf[3] << 16 | (uint32_t)p->buf[4] << 24;
        f->cmd = p->buf[5];
        f->n = (uint8_t)(p->len - 5);
        f->payload = p->buf + 6;
        p->ok++;
        return 1;
    }
}

/* Time on the wire for n bytes at baud (8N1 = 10 bits per byte), in microseconds. */
static inline uint32_t esl_wire_us(uint32_t n, uint32_t baud) { return (n * 10u * 1000000u) / baud; }

#endif
