/* Run-time helpers normally taken from libgcc / libc. The CH32V003 (RV32EC) has no multiply or divide
 * instructions, and we link with -nostdlib so the firmware builds with any RISC-V GCC (even one without an
 * RV32E libgcc, like the one in the Arduino ESP32 core). Compiled with -fno-tree-loop-distribute-patterns
 * so GCC doesn't turn these loops back into calls to themselves. */
#include <stddef.h>
#include <stdint.h>

uint32_t __mulsi3(uint32_t a, uint32_t b) { uint32_t r = 0; while (b) { if (b & 1u) r += a; a <<= 1; b >>= 1; } return r; }

static uint32_t udivmod(uint32_t n, uint32_t d, uint32_t *rem)
{
    uint32_t q = 0, r = 0;
    if (d == 0) { *rem = n; return 0xFFFFFFFFu; }
    for (int i = 31; i >= 0; i--) {
        r = (r << 1) | ((n >> i) & 1u);
        if (r >= d) { r -= d; q |= 1u << i; }
    }
    *rem = r;
    return q;
}
uint32_t __udivsi3(uint32_t n, uint32_t d) { uint32_t r; return udivmod(n, d, &r); }
uint32_t __umodsi3(uint32_t n, uint32_t d) { uint32_t r; udivmod(n, d, &r); return r; }
int32_t __divsi3(int32_t a, int32_t b)
{
    uint32_t r, q = udivmod(a < 0 ? -(uint32_t)a : (uint32_t)a, b < 0 ? -(uint32_t)b : (uint32_t)b, &r);
    return ((a < 0) != (b < 0)) ? -(int32_t)q : (int32_t)q;
}
int32_t __modsi3(int32_t a, int32_t b)
{
    uint32_t r;
    udivmod(a < 0 ? -(uint32_t)a : (uint32_t)a, b < 0 ? -(uint32_t)b : (uint32_t)b, &r);
    return a < 0 ? -(int32_t)r : (int32_t)r;
}

void *memcpy(void *d, const void *s, size_t n) { uint8_t *dp = d; const uint8_t *sp = s; while (n--) *dp++ = *sp++; return d; }
void *memset(void *d, int c, size_t n) { uint8_t *dp = d; while (n--) *dp++ = (uint8_t)c; return d; }
void *memmove(void *d, const void *s, size_t n)
{
    uint8_t *dp = d; const uint8_t *sp = s;
    if (dp < sp) while (n--) *dp++ = *sp++;
    else { dp += n; sp += n; while (n--) *--dp = *--sp; }
    return d;
}
int memcmp(const void *a, const void *b, size_t n)
{
    const uint8_t *x = a, *y = b;
    for (; n; n--, x++, y++) if (*x != *y) return *x - *y;
    return 0;
}
