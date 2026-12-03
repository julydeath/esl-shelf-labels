/* Minimal CH32V003 register map (WCH CH32V003 Reference Manual V1.x). Only what the bus-test tag uses. */
#ifndef CH32V003_REGS_H
#define CH32V003_REGS_H
#include <stdint.h>

typedef struct { volatile uint32_t CTLR, CFGR0, INTR, APB2PRSTR, APB1PRSTR, AHBPCENR, APB2PCENR, APB1PCENR, RSVD, RSTSCKR; } RCC_t;
typedef struct { volatile uint32_t CFGLR, RSVD, INDR, OUTDR, BSHR, BCR, LCKR; } GPIO_t;
typedef struct { volatile uint32_t STATR, DATAR, BRR, CTLR1, CTLR2, CTLR3, GPR; } USART_t;
typedef struct { volatile uint32_t CTLR, SR, CNT, RSVD, CMP; } STK_t;          /* QingKe V2 SysTick, counts up */
typedef struct { volatile uint32_t ACTLR; } FLASH_t;

#define RCC     ((RCC_t *)0x40021000u)
#define GPIOA   ((GPIO_t *)0x40010800u)
#define GPIOC   ((GPIO_t *)0x40011000u)
#define GPIOD   ((GPIO_t *)0x40011400u)
#define USART1  ((USART_t *)0x40013800u)
#define STK     ((STK_t *)0xE000F000u)
#define FLASHR  ((FLASH_t *)0x40022000u)
#define ESIG_UNIID1 (*(volatile uint32_t *)0x1FFFF7E8u)   /* 96-bit unique id, 3 words */
#define ESIG_UNIID2 (*(volatile uint32_t *)0x1FFFF7ECu)
#define ESIG_UNIID3 (*(volatile uint32_t *)0x1FFFF7F0u)

/* RCC_APB2PCENR */
#define RCC_AFIOEN   (1u << 0)
#define RCC_IOPAEN   (1u << 2)
#define RCC_IOPCEN   (1u << 4)
#define RCC_IOPDEN   (1u << 5)
#define RCC_USART1EN (1u << 14)
/* RCC_CFGR0: HPRE[7:4] AHB prescaler, 0000 = SYSCLK not divided */
#define RCC_HPRE_MASK (0xFu << 4)

/* GPIO CFGLR nibbles (CNF[1:0] MODE[1:0]) */
#define GPIO_IN_PULL   0x8u   /* input with pull-up/down (OUTDR bit selects up) */
#define GPIO_OUT_PP    0x1u   /* push-pull output, 10 MHz */
#define GPIO_AF_OD     0xDu   /* alternate function, open-drain, 10 MHz */

/* USART */
#define USART_FE    (1u << 1)
#define USART_NE    (1u << 2)
#define USART_ORE   (1u << 3)
#define USART_RXNE  (1u << 5)
#define USART_TC    (1u << 6)
#define USART_TXE   (1u << 7)
#define USART_RE    (1u << 2)
#define USART_TE    (1u << 3)
#define USART_UE    (1u << 13)
#define USART_HDSEL (1u << 3)   /* CTLR3: single-wire half-duplex on TX (PD5) */

/* SysTick CTLR */
#define STK_STE   (1u << 0)
#define STK_STCLK (1u << 2)     /* 1 = HCLK, 0 = HCLK/8 */

static inline void pin_mode(GPIO_t *g, uint8_t pin, uint32_t cfg) { g->CFGLR = (g->CFGLR & ~(0xFu << (pin * 4))) | (cfg << (pin * 4)); }
static inline void pin_set(GPIO_t *g, uint8_t pin, int on) { g->BSHR = on ? (1u << pin) : (1u << (pin + 16)); }
#endif
