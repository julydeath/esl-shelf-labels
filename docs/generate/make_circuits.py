#!/usr/bin/env python3
"""Generates every circuit diagram in docs/circuits/ from the tables below.

Usage (from the repo root):
    python3 docs/generate/make_circuits.py

To add a new circuit: add an entry to CIRCUITS and run the script again.
Each diagram shows ALL 30 pins of the XH-C3M ESP32-C3 board (unused pins are
left empty), a coloured tag on every used pin, and a box per device listing
each of its pins and where it goes.
"""
import os

OUT = os.path.join(os.path.dirname(__file__), '..', 'circuits')

COL = {'lcd': '#2f7d32', 'epd': '#1f5fbf', 'bus': '#7b1fa2', 'pwr': '#c62828', 'gnd': '#222222'}

# Board: XH-C3M V0.4, label side up, antenna at the top (as on the breadboard)
LEFT  = ['GND', 'TX', 'RX', 'GND', '9', '8', 'GND', '7', '6', '5', '4', 'GND', '18', '19', 'GND']
RIGHT = ['GND', '3.3V', '3.3V', '2', '3', 'GND', 'RST', 'GND', '0', '1', '10', 'GND', '5V out', '5V in', 'GND']
PIN_TEXT = {'TX': 'TX (GPIO 21)', 'RX': 'RX (GPIO 20)'}

# ---- reusable device definitions: (pin on device, ESP32 connection text) ----
def lcd(n, cs, shared=False):
    s = '  (shared)' if shared else ''
    return (f'LCD {n}  (HT1621, PDC-6X1)', 'lcd',
            [('CS', f'GPIO {cs}'), ('WR', f'GPIO 4{s}'), ('DATA', f'GPIO 6{s}'),
             ('GND', 'GND'), ('VCC', '3.3V'), ('LED+', '3.3V')])

def epd(n, cs, busy, shared=False):
    s = '  (shared)' if shared else ''
    return (f'E-paper {n}  (2.9", 12956)', 'epd',
            [('VCC', '3.3V'), ('GND', 'GND'), ('DIN', f'GPIO 3{s}'), ('CLK', f'GPIO 10{s}'),
             ('CS', cs), ('DC', f'GPIO 1{s}'), ('RST', f'GPIO 0{s}'), ('BUSY', busy)])

RED_BOARD = ('Red MAX3485 board (3.3 V)', 'bus',
             [('VCC', '3.3V'), ('GND', 'GND'), ('RO', 'GPIO 3'), ('DI', 'GPIO 0'),
              ('DE', 'GPIO 1'), ('RE', 'GPIO 1 (tie DE+RE)'),
              ('A', 'converter A'), ('B', 'converter B')])
CONVERTER = ('USB-RS485 converter (CH340)', 'bus',
             [('A / D+', 'red board A'), ('B / D-', 'red board B'), ('GND', 'red board GND'),
              ('USB', 'laptop')])

E1_CS, E1_BUSY = 'GPIO 9', 'RX (GPIO 20)'
E2_CS, E2_BUSY = 'TX (GPIO 21)', 'GPIO 8'

# ---- every circuit: file, title, notes, pin tags {pin key: (text, colour)}, devices ----
# Pin keys: plain names ('7', 'TX'); repeated names use name#row, e.g. 'GND#0', '3.3V#1'.
CIRCUITS = [
    dict(file='01-esp32-1-lcd.svg',
         title='Circuit 1: ESP32 + 1 LCD (7-segment)',
         note='Firmware: firmware/lcd_price (SALE / 49.99) or firmware/esl_wifi_demo (phone control).',
         left={'GND#6': ('GND  (LCD 1)', 'gnd'), '7': ('LCD 1  CS', 'lcd'), '6': ('LCD 1  DATA', 'lcd'), '4': ('LCD 1  WR', 'lcd')},
         right={'3.3V#1': ('3.3V  (LCD 1 VCC + LED+)', 'pwr')},
         devices=[lcd(1, 7)]),
    dict(file='02-esp32-2-lcds.svg',
         title='Circuit 2: ESP32 + 2 LCDs (7-segment)',
         note='Firmware: firmware/esl_wifi_demo (phone control, tested), firmware/lcd_test (shows 111111 / 222222).',
         left={'GND#6': ('GND  (LCD 1)', 'gnd'), '7': ('LCD 1  CS', 'lcd'), '6': ('LCD DATA (both)', 'lcd'),
               '5': ('LCD 2  CS', 'lcd'), '4': ('LCD WR (both)', 'lcd'), 'GND#11': ('GND  (LCD 2)', 'gnd')},
         right={'3.3V#1': ('3.3V  (LCD 1)', 'pwr'), '3.3V#2': ('3.3V  (LCD 2)', 'pwr')},
         devices=[lcd(1, 7), lcd(2, 5, True)]),
    dict(file='03-esp32-4-lcds.svg',
         title='Circuit 3: ESP32 + 4 LCDs (7-segment)',
         note='Firmware: firmware/lcd_test4 (shows 111111 / 222222 / 333333 / 444444). Phone control for 4 LCDs is not written yet.',
         left={'GND#6': ('GND  (LCD 1)', 'gnd'), '7': ('LCD 1  CS', 'lcd'), '6': ('LCD DATA (all 4)', 'lcd'),
               '5': ('LCD 2  CS', 'lcd'), '4': ('LCD WR (all 4)', 'lcd'), 'GND#11': ('GND  (LCD 2)', 'gnd')},
         right={'3.3V#1': ('3.3V  (LCD 1 + 2)', 'pwr'), '3.3V#2': ('3.3V  (LCD 3 + 4)', 'pwr'), '3': ('LCD 4  CS', 'lcd'),
                'GND#5': ('GND  (LCD 3 + 4)', 'gnd'), '10': ('LCD 3  CS', 'lcd')},
         devices=[lcd(1, 7), lcd(2, 5, True), lcd(3, 10, True), lcd(4, 3, True)]),
    dict(file='04-esp32-1-epaper.svg',
         title='Circuit 4: ESP32 + 1 e-paper (Waveshare 2.9", SKU 12956)',
         note='Firmware: firmware/esl_4labels (works with any of the 4 displays missing). Unplug the red RS-485 board.',
         left={'GND#0': ('GND  (e-paper 1)', 'gnd'), '9': ('E-paper 1  CS', 'epd'), 'RX': ('E-paper 1  BUSY', 'epd')},
         right={'3.3V#2': ('3.3V  (e-paper 1)', 'pwr'), '3': ('E-paper 1  DIN', 'epd'), '0': ('E-paper 1  RST', 'epd'),
                '1': ('E-paper 1  DC', 'epd'), '10': ('E-paper 1  CLK', 'epd')},
         devices=[epd(1, E1_CS, E1_BUSY)]),
    dict(file='05-esp32-2-epapers.svg',
         title='Circuit 5: ESP32 + 2 e-papers (Waveshare 2.9", SKU 12956)',
         note='Firmware: firmware/esl_4labels. Unplug the red RS-485 board. DIN, CLK, DC, RST are shared.',
         left={'GND#0': ('GND  (both e-papers)', 'gnd'), 'TX': ('E-paper 2  CS', 'epd'), 'RX': ('E-paper 1  BUSY', 'epd'),
               '9': ('E-paper 1  CS', 'epd'), '8': ('E-paper 2  BUSY', 'epd')},
         right={'3.3V#2': ('3.3V  (both e-papers)', 'pwr'), '3': ('E-paper DIN (both)', 'epd'), '0': ('E-paper RST (both)', 'epd'),
                '1': ('E-paper DC (both)', 'epd'), '10': ('E-paper CLK (both)', 'epd')},
         devices=[epd(1, E1_CS, E1_BUSY), epd(2, E2_CS, E2_BUSY, True)]),
    dict(file='06-esp32-2-lcds-2-epapers.svg',
         title='Circuit 6: ESP32 + 2 LCDs + 2 e-papers (the 4-label demo)',
         note='Firmware: firmware/esl_4labels. Unplug the red RS-485 board. LCD wiring is the same as Circuit 2.',
         left={'GND#0': ('GND  (both e-papers)', 'gnd'), 'TX': ('E-paper 2  CS', 'epd'), 'RX': ('E-paper 1  BUSY', 'epd'),
               '9': ('E-paper 1  CS', 'epd'), '8': ('E-paper 2  BUSY', 'epd'), 'GND#6': ('GND  (LCD 1)', 'gnd'), '7': ('LCD 1  CS', 'lcd'),
               '6': ('LCD DATA (both LCDs)', 'lcd'), '5': ('LCD 2  CS', 'lcd'), '4': ('LCD WR (both LCDs)', 'lcd'), 'GND#11': ('GND  (LCD 2)', 'gnd')},
         right={'3.3V#1': ('3.3V  (LCD 1 + LCD 2)', 'pwr'), '3.3V#2': ('3.3V  (E-paper 1 + 2)', 'pwr'),
                '3': ('E-paper DIN (both)', 'epd'), '0': ('E-paper RST (both)', 'epd'),
                '1': ('E-paper DC (both)', 'epd'), '10': ('E-paper CLK (both)', 'epd')},
         devices=[lcd(1, 7), lcd(2, 5, True), epd(1, E1_CS, E1_BUSY), epd(2, E2_CS, E2_BUSY, True)]),
    dict(file='07-esp32-rs485-label.svg',
         title='Circuit 7: RS-485 test, ESP32 + LCD + red MAX3485 board, laptop via USB converter',
         note='Firmware: firmware/rs485_label. Laptop: tools/send_price.py 01 12.49. NOT tested yet. Do not use the blue 5 V board.',
         left={'GND#6': ('GND  (LCD 1)', 'gnd'), '7': ('LCD 1  CS', 'lcd'), '6': ('LCD 1  DATA', 'lcd'), '4': ('LCD 1  WR', 'lcd')},
         right={'3.3V#1': ('3.3V  (LCD 1)', 'pwr'), '3.3V#2': ('3.3V  (red board VCC)', 'pwr'), '3': ('Red board  RO', 'bus'),
                'GND#5': ('GND  (red board)', 'gnd'), '0': ('Red board  DI', 'bus'), '1': ('Red board  DE + RE', 'bus')},
         devices=[lcd(1, 7), RED_BOARD, CONVERTER]),
]


def render(c):
    W = 1200
    s = []
    a = s.append
    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} HEIGHT" width="{W}" height="HEIGHT" font-family="Helvetica,Arial,sans-serif">')
    a(f'<rect width="{W}" height="HEIGHT" fill="#ffffff"/>')
    a(f'<text x="600" y="34" text-anchor="middle" font-size="22" font-weight="700" fill="#111">{c["title"]}</text>')
    a('<text x="600" y="58" text-anchor="middle" font-size="14" fill="#555">Board: XH-C3M (ESP32-C3), label side up, antenna at top. All pins shown; empty pins are not used.</text>')
    a(f'<text x="600" y="78" text-anchor="middle" font-size="13" fill="#7b1fa2">{c["note"]}</text>')

    bx0, bx1, by0 = 450, 750, 100
    step, y0 = 34, 160
    by1 = y0 + step * 14 + 40
    a(f'<rect x="{bx0}" y="{by0}" width="{bx1-bx0}" height="{by1-by0}" rx="14" fill="#1b1b1b"/>')
    a(f'<rect x="{bx0+90}" y="{by0+8}" width="120" height="34" rx="4" fill="#3a3a3a"/><text x="600" y="{by0+30}" text-anchor="middle" font-size="12" fill="#ddd">antenna</text>')
    a(f'<text x="600" y="{y0+step*7+5}" text-anchor="middle" font-size="16" font-weight="700" fill="#fff">ESP32-C3</text>')
    a(f'<text x="600" y="{y0+step*7+25}" text-anchor="middle" font-size="12" fill="#bbb">XH-C3M V0.4</text>')
    a(f'<rect x="576" y="{by1-26}" width="48" height="22" rx="4" fill="#777"/><text x="600" y="{by1-11}" text-anchor="middle" font-size="10" fill="#fff">USB</text>')

    used = set()
    for side, pins, tags in (('L', LEFT, c['left']), ('R', RIGHT, c['right'])):
        seen = {}
        for i, p in enumerate(pins):
            y = y0 + i * step
            key = f'{p}#{i}' if pins.count(p) > 1 else p
            x = bx0 if side == 'L' else bx1
            a(f'<circle cx="{x}" cy="{y}" r="6" fill="#d4af37" stroke="#8a6d00"/>')
            if side == 'L':
                a(f'<text x="{bx0+14}" y="{y+5}" font-size="14" fill="#fff">{PIN_TEXT.get(p, p)}</text>')
            else:
                a(f'<text x="{bx1-14}" y="{y+5}" text-anchor="end" font-size="14" fill="#fff">{p}</text>')
            if key in tags:
                used.add(key)
                t, k = tags[key]
                col = COL[k]
                if side == 'L':
                    a(f'<line x1="{bx0-6}" y1="{y}" x2="{bx0-70}" y2="{y}" stroke="{col}" stroke-width="3"/>')
                    a(f'<rect x="{bx0-310}" y="{y-13}" width="240" height="26" rx="13" fill="{col}"/>')
                    a(f'<text x="{bx0-190}" y="{y+5}" text-anchor="middle" font-size="14" font-weight="600" fill="#fff">{t}</text>')
                else:
                    a(f'<line x1="{bx1+6}" y1="{y}" x2="{bx1+70}" y2="{y}" stroke="{col}" stroke-width="3"/>')
                    a(f'<rect x="{bx1+70}" y="{y-13}" width="240" height="26" rx="13" fill="{col}"/>')
                    a(f'<text x="{bx1+190}" y="{y+5}" text-anchor="middle" font-size="14" font-weight="600" fill="#fff">{t}</text>')
    missing = (set(c['left']) | set(c['right'])) - used
    assert not missing, f'{c["file"]}: unknown pin keys {missing}'

    ly = by1 + 26
    kinds = sorted({k for _, k, _ in c['devices']} | {'pwr', 'gnd'}, key=list(COL).index)
    names = {'lcd': 'LCD signal', 'epd': 'E-paper signal', 'bus': 'RS-485 signal', 'pwr': '3.3V power', 'gnd': 'Ground'}
    x = 600 - len(kinds) * 85
    for k in kinds:
        a(f'<rect x="{x}" y="{ly-11}" width="22" height="14" rx="3" fill="{COL[k]}"/><text x="{x+30}" y="{ly+1}" font-size="13" fill="#333">{names[k]}</text>')
        x += 170
    a(f'<text x="600" y="{ly+26}" text-anchor="middle" font-size="13" fill="#555">"(both)" / "(shared)" = one wire from the ESP32 to a breadboard row, then one wire from that row to each display.</text>')

    dy = ly + 50
    devs = c['devices']
    bw, gap = 270, 20
    x = (W - (len(devs) * bw + (len(devs) - 1) * gap)) / 2
    maxh = 0
    for title, k, pins in devs:
        col = COL[k]
        hh = 44 + len(pins) * 28 + 10
        maxh = max(maxh, hh)
        a(f'<rect x="{x}" y="{dy}" width="{bw}" height="{hh}" rx="10" fill="#fafaf8" stroke="{col}" stroke-width="2"/>')
        a(f'<rect x="{x}" y="{dy}" width="{bw}" height="34" rx="10" fill="{col}"/><rect x="{x}" y="{dy+20}" width="{bw}" height="14" fill="{col}"/>')
        a(f'<text x="{x+bw/2}" y="{dy+23}" text-anchor="middle" font-size="14" font-weight="700" fill="#fff">{title}</text>')
        for j, (pn, to) in enumerate(pins):
            yy = dy + 58 + j * 28
            pc = COL['pwr'] if to.startswith('3.3V') else COL['gnd'] if 'GND' in to else col
            a(f'<rect x="{x+12}" y="{yy-14}" width="64" height="22" rx="4" fill="#fff" stroke="#999"/><text x="{x+44}" y="{yy+2}" text-anchor="middle" font-size="13" font-weight="700" fill="#222">{pn}</text>')
            a(f'<line x1="{x+76}" y1="{yy-3}" x2="{x+110}" y2="{yy-3}" stroke="{pc}" stroke-width="3"/>')
            a(f'<text x="{x+116}" y="{yy+2}" font-size="13" fill="#222">{to}</text>')
        x += bw + gap
    a('</svg>')
    H = dy + maxh + 30
    return '\n'.join(s).replace('HEIGHT', str(H))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for c in CIRCUITS:
        with open(os.path.join(OUT, c['file']), 'w') as f:
            f.write(render(c))
        print('wrote docs/circuits/' + c['file'])
