#!/usr/bin/env python3
"""Generates docs/label-options.svg: block + pin diagrams for the PCB label options in docs/LABEL-OPTIONS.md.

Usage (from the repo root):  python3 docs/generate/make_label_options.py
Every label has the same left half (rack cable in/out, power, RS-485 chip, small MCU);
only the display side changes. Pin names are the planned ones, to be checked against
the datasheets when drawing the real schematic.
"""
import os

OUT = os.path.join(os.path.dirname(__file__), '..', 'label-options.svg')
W = 1200
BLUE, GREEN, RED, ORANGE, PURPLE, GREY, INK = '#1f5fbf', '#2f7d32', '#c62828', '#e65100', '#7b1fa2', '#8a8a84', '#111'
s = []
a = s.append


def box(x, y, w, h, title, lines, col, fill='#fafaf8'):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{col}" stroke-width="2"/>')
    a(f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="9" fill="{col}"/><rect x="{x}" y="{y+14}" width="{w}" height="12" fill="{col}"/>')
    a(f'<text x="{x+w/2}" y="{y+18}" text-anchor="middle" font-size="13" font-weight="700" fill="#fff">{title}</text>')
    for k, t in enumerate(lines):
        a(f'<text x="{x+10}" y="{y+44+k*17}" font-size="12" fill="#222">{t}</text>')


def wire(x1, y1, x2, y2, col, label='', above=True):
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="2.5"/>')
    if label:
        ty = (y1 + y2) / 2 + (-6 if above else 15)
        a(f'<text x="{(x1+x2)/2}" y="{ty}" text-anchor="middle" font-size="11" fill="{col}" font-weight="600">{label}</text>')


def panel(y0, title, sub, mcu, mcu_lines, drv_title, drv_lines, drv_col, disp_title, disp_lines, links, power, cost):
    a(f'<rect x="16" y="{y0}" width="{W-32}" height="300" rx="14" fill="#fff" stroke="#ddd"/>')
    a(f'<text x="36" y="{y0+30}" font-size="18" font-weight="700" fill="{INK}">{title}</text>')
    a(f'<text x="36" y="{y0+50}" font-size="13" fill="#555">{sub}</text>')
    a(f'<text x="{W-36}" y="{y0+30}" text-anchor="end" font-size="15" font-weight="700" fill="{GREEN}">{cost}</text>')
    y = y0 + 70
    # rack cable in / out
    box(36, y, 150, 92, 'Cable IN', ['A, B (data)', '+12V, GND (power)', 'e.g. 4-pin JST / RJ11'], GREY, '#f3f3f0')
    box(36, y + 112, 150, 92, 'Cable OUT', ['same 4 wires,', 'to the next label', '(daisy chain)'], GREY, '#f3f3f0')
    wire(111, y + 92, 111, y + 112, INK, '')
    # power
    box(250, y, 160, 92, 'Power', [f'LDO 12V to {power}', 'e.g. HT7533 / HT7550', '+ 2 caps'], RED)
    wire(186, y + 40, 250, y + 40, RED, '+12V, GND')
    # RS-485
    box(250, y + 112, 160, 92, 'RS-485: SIT3088', ['1/8 load: 256 per cable', '+ TVS diode on A/B', '(120 Ω only at ends)'], PURPLE)
    wire(186, y + 150, 250, y + 150, PURPLE, 'A, B')
    # MCU
    box(460, y + 20, 180, 168, mcu, mcu_lines, BLUE)
    wire(410, y + 130, 460, y + 130, PURPLE, 'RO → RX')
    wire(410, y + 150, 460, y + 150, PURPLE, 'DI ← TX', above=False)
    wire(410, y + 178, 460, y + 178, PURPLE, 'DE+RE', above=False)
    wire(410, y + 46, 460, y + 46, RED, power)
    # driver
    box(745, y + 20, 185, 168, drv_title, drv_lines, drv_col)
    for k, (lab, yy) in enumerate(links):
        wire(640, y + yy, 745, y + yy, drv_col, lab)
    # display
    box(970, y + 20, 200, 168, disp_title, disp_lines, ORANGE)
    wire(930, y + 104, 970, y + 104, ORANGE, '')


H = 64 + 4 * 320 + 20
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica,Arial,sans-serif">')
a(f'<rect width="{W}" height="{H}" fill="#f7f7f5"/>')
a(f'<text x="{W/2}" y="34" text-anchor="middle" font-size="22" font-weight="700" fill="{INK}">Label PCB options: same left half, different display</text>')
a(f'<text x="{W/2}" y="54" text-anchor="middle" font-size="13" fill="#555">Costs: parts + PCB + assembly per label at about 1,000 pcs, ₹88 = $1, rough (see docs/LABEL-OPTIONS.md). Pins are the plan; check datasheets before the real schematic.</text>')

y = 70
panel(y, '1A. Cheapest: 6 LED digits (numbers only)', 'Bright, readable from far; always uses power. What the client picked for the PoC.',
      'CH32V003F4P6', ['32-bit, 48 MHz, ₹12', '16 KB flash, 2 KB RAM', 'runs at 5 V', 'UART: PD5 TX, PD6 RX', 'DE+RE: PD4', 'program: PD1 (SWIO)'],
      'TM1637 LED driver', ['₹10, drives 6 digits', 'built-in brightness', 'no transistors needed', '8 SEG + 6 GRID pins', 'only 2 wires to MCU'], GREEN,
      '6 × 0.56" LED digits', ['common anode, red', 'SEG1-8 → a..g, DP', '  (shared by all 6)', 'GRID1-6 → COM of', '  digit 1..6', 'or 4-digit + 2-digit parts'],
      [('CLK ← PC2', 80), ('DIO ↔ PC1', 120)], '5V', '≈ ₹110–160')
y += 320
panel(y, '1B. Cheapest, low power: 6-digit segment LCD glass (numbers only)', 'Like the HT1621 LCDs on the bench, but bare glass on the PCB. No backlight: needs shop light. Tiny power.',
      'CH32V003F4P6', ['same as 1A', 'UART: PD5 TX, PD6 RX', 'DE+RE: PD4', 'runs at 3.3 V'],
      'HT1621B LCD driver', ['₹15–30', '32 SEG × 4 COM', 'same chip as the', 'bench LCD modules', 'same code as now'], GREEN,
      '6-digit LCD glass', ['TN, reflective', 'zebra strip or pins', 'stock glass, or custom:', ' add ₹, SALE, /kg icons', ' (one-time tooling cost)'],
      [('CS ← PC3', 70), ('WR ← PC2', 104), ('DATA ← PC1', 138)], '3.3V', '≈ ₹100–170')
y += 320
panel(y, '2. Mid-range: 128×64 graphic LCD (name + price + icons)', 'Shows text, big price, SALE, ₹ sign, small barcode. Reflective, no burn-in, very low power.',
      'CH32V003F4P6', ['1 KB screen buffer', '  fits in its 2 KB RAM', 'UART: PD5 TX, PD6 RX', 'DE+RE: PD4', 'SPI: PC5 SCK, PC6 MOSI'],
      'ST7567 (on the glass)', ['COG: driver chip is', 'bonded on the LCD,', 'FPC cable to the PCB', '+ about 5 small caps', 'for its voltage booster'], GREEN,
      '0.96"–1.7" 128×64 LCD', ['black on white (FSTN)', '₹105–175 at 100+', 'optional white', '  backlight LED'],
      [('SCK, MOSI', 60), ('CS ← PC4', 92), ('A0 ← PC3', 124), ('RST ← PC2', 156)], '3.3V', '≈ ₹190–280')
y += 320
panel(y, '3. E-paper: 2.13" 250×122 raw panel (anything: text, photo, QR, barcode)', 'Keeps its picture with no power. Same look as the Waveshare modules, but the bare panel + our own booster circuit.',
      'CH32V203C8T6', ['₹40–48, 20 KB RAM', '  (CH32V003 is too small)', 'UART: PA9 TX, PA10 RX', 'DE+RE: PA8', 'SPI1: PA5 SCK, PA7 MOSI'],
      'E-paper booster', ['what the Waveshare HAT', 'has: 1 MOSFET, 1 coil,', '3 diodes, ~10 caps,', '24-pin FPC socket', '≈ ₹15–25 in parts'], GREEN,
      '2.13" e-paper (SSD1680)', ['e.g. GDEY0213B74', '$3–5 per panel', 'black/white', '(3-colour panels cost', ' more and refresh slower)'],
      [('CS ← PA4', 56), ('DC ← PB0', 86), ('RST ← PB1', 116), ('BUSY → PB10', 146)], '3.3V', '≈ ₹380–560')

a('</svg>')
open(OUT, 'w').write('\n'.join(s))
print('wrote', os.path.normpath(OUT))
