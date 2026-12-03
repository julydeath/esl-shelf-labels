/* bus_tag_ch32: ESL tag firmware for the single-wire bus test (POC P1), CH32V003F4P6.
 *
 * Runs on any CH32V003 dev board and, later, on the LCD and e-paper tag boards. It answers the gateway on the
 * DATA wire (PD5, USART1 single-wire half-duplex, open-drain), registers itself through random-slot discovery,
 * stores a text (the price), drives a locate light and echoes test messages. Protocol: docs/BUS-PROTOCOL.md.
 *
 * Wiring on the bench (dev board):
 *   PD5  -> DATA wire (the gateway has the 4.7 k pull-up to 3.3 V)
 *   GND  -> gateway GND
 *   PC3 / PC4 / PD2 -> locate light R / G / B, active high (bench: LED + 330 ohm to GND on each)
 *   Power the dev board at 3.3 V (or 5 V: PD5 is open-drain, so the bus still idles at the gateway's 3.3 V).
 *
 * Bare metal on purpose: no SDK, no interrupts, polled UART at 24 MHz. Builds with tools/build.py.
 */
#include <stdint.h>
#include "ch32v003_regs.h"
#include "esl_bus_proto.h"

#ifndef TAG_TYPE
#define TAG_TYPE ESL_TYPE_DEVBOARD
#endif
#define FW_VERSION      1
#define HCLK            24000000u
#define TICKS_PER_MS    (HCLK / 1000u)
#define TICKS_PER_US    (HCLK / 1000000u)
#define REPLY_DELAY_US  1000u       /* quiet time before a tag answers */
#define REG_TIMEOUT_MS  60000u      /* forget registration if the gateway hasn't called us for this long */
#define BAUD_FALLBACK_MS 15000u     /* back to 19,200 if nothing valid arrives at another speed */
#define TEXT_MAX        24

/* ------------------------------------------------------------------ time */
static uint32_t ms_count, ms_frac, last_tick;

static inline uint32_t ticks(void) { return STK->CNT; }

static uint32_t millis(void)
{
    uint32_t t = ticks();
    ms_frac += t - last_tick;
    last_tick = t;
    if (ms_frac >= TICKS_PER_MS) { ms_count += ms_frac / TICKS_PER_MS; ms_frac %= TICKS_PER_MS; }
    return ms_count;
}

static void wait_us(uint32_t us)
{
    uint32_t start = ticks(), n = us * TICKS_PER_US;
    while ((uint32_t)(ticks() - start) < n) { }
}

/* ------------------------------------------------------------------ UART (PD5, single wire) */
static uint16_t uart_errors;

static void uart_init(uint32_t baud)
{
    USART1->CTLR1 = 0;
    USART1->BRR = (HCLK + baud / 2) / baud;
    USART1->CTLR3 = USART_HDSEL;
    USART1->CTLR1 = USART_UE | USART_TE | USART_RE;
}

static int uart_getc(void)
{
    uint32_t s = USART1->STATR;
    if (s & (USART_ORE | USART_FE | USART_NE)) { (void)USART1->DATAR; uart_errors++; return -1; }
    if (s & USART_RXNE) return (int)(USART1->DATAR & 0xFFu);
    return -1;
}

static void uart_send(const uint8_t *p, uint8_t n)
{
    USART1->CTLR1 &= ~USART_RE;                 /* don't hear ourselves */
    while (n--) { while (!(USART1->STATR & USART_TXE)) { } USART1->DATAR = *p++; }
    while (!(USART1->STATR & USART_TC)) { }
    USART1->CTLR1 |= USART_RE;
}

/* ------------------------------------------------------------------ locate light */
static uint8_t led_colour, led_pattern, led_level;
static uint32_t led_until;     /* ms; 0 = off */

static void led_write(uint8_t rgb)
{
    pin_set(GPIOC, 3, rgb & 1u);
    pin_set(GPIOC, 4, rgb & 2u);
    pin_set(GPIOD, 2, rgb & 4u);
}

static void led_update(uint32_t now)
{
    if (!led_until) return;
    if ((int32_t)(now - led_until) >= 0) { led_until = 0; led_write(0); return; }   /* stops by itself */
    uint8_t on = 1;
    if (led_pattern == 1) on = (now % 1000u) < 500u;          /* slow flash, 1 Hz */
    else if (led_pattern == 2) on = (now % 250u) < 125u;      /* fast flash, 4 Hz */
    if (on) {                                                   /* brightness: software PWM at 1 kHz */
        static const uint16_t duty[3] = { 100, 400, 1000 };
        uint32_t phase = (ticks() / TICKS_PER_US) % 1000u;
        on = phase < duty[led_level > 2 ? 2 : led_level];
    }
    led_write(on ? led_colour : 0);
}

/* ------------------------------------------------------------------ tag state */
static uint32_t tag_id;
static uint8_t uid[12];
static uint8_t registered, baud_code = 1, pending_baud = 0xFF;
static uint32_t baud_at, last_called, last_valid;
static char text[TEXT_MAX];
static uint8_t text_len;
static uint8_t disc_pending;
static uint32_t disc_at;
static uint32_t rnd;
static esl_parser parser;
static uint8_t txbuf[ESL_MAX_FRAME];

static uint32_t rand32(void) { rnd ^= rnd << 13; rnd ^= rnd >> 17; rnd ^= rnd << 5; return rnd; }

static void reply(uint8_t cmd, const uint8_t *payload, uint8_t n)
{
    uint8_t len = esl_build(txbuf, tag_id, (uint8_t)(cmd | ESL_REPLY), payload, n);
    wait_us(REPLY_DELAY_US);
    uart_send(txbuf, len);
}

static void put32(uint8_t *p, uint32_t v) { p[0] = (uint8_t)v; p[1] = (uint8_t)(v >> 8); p[2] = (uint8_t)(v >> 16); p[3] = (uint8_t)(v >> 24); }

static void handle(const esl_frame *f, uint32_t now)
{
    if (f->cmd & ESL_REPLY) return;                       /* another tag's reply, or our own */
    uint8_t bcast = f->addr == ESL_BCAST;
    if (!bcast && f->addr != tag_id) return;
    last_valid = now;
    if (!bcast) last_called = now;
    uint8_t out[ESL_MAX_PAYLOAD];

    switch (f->cmd) {
    case ESL_PING:
        if (bcast) break;
        put32(out, now / 1000u);
        out[4] = (uint8_t)parser.ok; out[5] = (uint8_t)(parser.ok >> 8);
        { uint16_t bad = (uint16_t)(parser.bad + uart_errors); out[6] = (uint8_t)bad; out[7] = (uint8_t)(bad >> 8); }
        out[8] = (uint8_t)(registered | (baud_code << 1));
        reply(f->cmd, out, 9);
        break;
    case ESL_INFO:
        if (bcast) break;
        for (uint8_t i = 0; i < 12; i++) out[i] = uid[i];
        out[12] = FW_VERSION; out[13] = TAG_TYPE;
        reply(f->cmd, out, 14);
        break;
    case ESL_ECHO:
        if (!bcast) reply(f->cmd, f->payload, f->n);
        break;
    case ESL_SET_TEXT:
        text_len = f->n > TEXT_MAX ? TEXT_MAX : f->n;
        for (uint8_t i = 0; i < text_len; i++) text[i] = (char)f->payload[i];
        if (!bcast) { out[0] = 0; reply(f->cmd, out, 1); }
        break;
    case ESL_GET_TEXT:
        if (!bcast) reply(f->cmd, (const uint8_t *)text, text_len);
        break;
    case ESL_FLASH:
        if (f->n >= 4) {
            led_colour = f->payload[0] & 7u; led_pattern = f->payload[1]; led_level = f->payload[2];
            led_until = f->payload[3] ? now + 1000u * f->payload[3] : 0;
            if (!led_until) led_write(0);
            if (led_until == 0 && f->payload[3]) led_until = 1;
        }
        if (!bcast) { out[0] = f->n >= 4 ? 0 : 1; reply(f->cmd, out, 1); }
        break;
    case ESL_DISCOVER:
        if (bcast && !registered && f->n >= 2) {
            uint8_t slots = f->payload[0] ? f->payload[0] : 1;
            if (slots > 64) slots = 64;
            uint8_t slot = (uint8_t)(rand32() % slots);
            disc_at = now + 2u + (uint32_t)slot * f->payload[1];
            disc_pending = 1;
        }
        break;
    case ESL_REGISTER:
        if (!bcast) { registered = 1; out[0] = 0; reply(f->cmd, out, 1); }
        break;
    case ESL_FORGET_ALL:
        registered = 0; disc_pending = 0;
        break;
    case ESL_SET_BAUD:
        if (f->n >= 1 && f->payload[0] <= 2) { pending_baud = f->payload[0]; baud_at = now + 20u; }
        break;
    default:
        break;
    }
}

/* ------------------------------------------------------------------ main */
int main(void)
{
    RCC->CFGR0 &= ~RCC_HPRE_MASK;                 /* HCLK = SYSCLK = HSI 24 MHz */
    FLASHR->ACTLR = 0;                            /* 0 wait states up to 24 MHz */
    RCC->APB2PCENR |= RCC_AFIOEN | RCC_IOPAEN | RCC_IOPCEN | RCC_IOPDEN | RCC_USART1EN;
    STK->CTLR = STK_STCLK | STK_STE;              /* free-running tick at HCLK */

    pin_mode(GPIOD, 5, GPIO_AF_OD);               /* DATA: USART1 TX, single wire, open-drain */
    pin_mode(GPIOC, 3, GPIO_OUT_PP);              /* locate light R, G, B */
    pin_mode(GPIOC, 4, GPIO_OUT_PP);
    pin_mode(GPIOD, 2, GPIO_OUT_PP);
    led_write(0);

    uint32_t u1 = ESIG_UNIID1, u2 = ESIG_UNIID2, u3 = ESIG_UNIID3;
    put32(uid, u1); put32(uid + 4, u2); put32(uid + 8, u3);
    tag_id = u1 ^ ((u2 << 11) | (u2 >> 21)) ^ ((u3 << 22) | (u3 >> 10));
    if (tag_id == 0 || tag_id == ESL_BCAST) tag_id ^= 0x5A5A5A5Au;
    rnd = tag_id ^ ticks() ^ 0x9E3779B9u;
    if (!rnd) rnd = 1;

    esl_parser_init(&parser);
    uart_init(esl_baud(baud_code));
    last_tick = ticks();

    for (;;) {
        uint32_t now = millis();
        int c = uart_getc();
        if (c >= 0) {
            esl_frame f;
            if (esl_feed(&parser, (uint8_t)c, now, &f) == 1) handle(&f, now);
        }
        if (disc_pending && (int32_t)(now - disc_at) >= 0) {
            disc_pending = 0;
            if (!registered) reply(ESL_DISCOVER, 0, 0);
        }
        if (pending_baud != 0xFF && (int32_t)(now - baud_at) >= 0) {
            baud_code = pending_baud; pending_baud = 0xFF;
            uart_init(esl_baud(baud_code));
            last_valid = now;
        }
        if (baud_code != 1 && (uint32_t)(now - last_valid) > BAUD_FALLBACK_MS) {
            baud_code = 1; uart_init(esl_baud(1)); last_valid = now;
        }
        if (registered && (uint32_t)(now - last_called) > REG_TIMEOUT_MS) registered = 0;
        led_update(now);
    }
}
