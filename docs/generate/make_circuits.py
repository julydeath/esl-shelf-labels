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

COL = {'lcd': '#2f7d32', 'epd': '#1f5fbf', 'bus': '#7b1fa2', 'led': '#e65100', 'pwr': '#c62828', 'gnd': '#222222'}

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
    return (f'E-paper {n}', 'epd',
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
    dict(file='08-esp32-4-epapers.svg',
         title='Circuit 8: ESP32 + up to 4 e-papers (2.9" and 2.13"), found automatically',
         note='Firmware: firmware/esl_epaper. Unplug the LCDs and the red RS-485 board. Any slot can be empty.',
         left={'GND#0': ('GND  (all e-papers)', 'gnd'), 'TX': ('E-paper 2  CS', 'epd'), 'RX': ('E-paper 1  BUSY', 'epd'),
               '9': ('E-paper 1  CS', 'epd'), '8': ('E-paper 2  BUSY', 'epd'), '7': ('E-paper 3  CS', 'epd'),
               '6': ('E-paper 3  BUSY', 'epd'), '5': ('E-paper 4  CS', 'epd'), '4': ('E-paper 4  BUSY', 'epd')},
         right={'3.3V#1': ('3.3V  (e-paper 1 + 2)', 'pwr'), '3.3V#2': ('3.3V  (e-paper 3 + 4)', 'pwr'),
                '3': ('E-paper DIN (all)', 'epd'), 'GND#5': ('GND  (e-paper 3 + 4)', 'gnd'), '0': ('E-paper RST (all)', 'epd'),
                '1': ('E-paper DC (all)', 'epd'), '10': ('E-paper CLK (all)', 'epd')},
         devices=[epd(1, E1_CS, E1_BUSY), epd(2, E2_CS, E2_BUSY, True), epd(3, 'GPIO 7', 'GPIO 6', True), epd(4, 'GPIO 5', 'GPIO 4', True)]),
]

# ---- 0.56" single-digit 7-segment LED, common anode, driven by one 74HCT595 per digit ----
# Digit pins (front view, decimal point bottom-right): bottom row 1-5 left to right, top row 10-6.
#   1 e, 2 d, 3 COM, 4 c, 5 DP, 6 b, 7 a, 8 COM, 9 f, 10 g.  Common anode: COM -> +5V, segment ON = pin pulled LOW.
# 595 output -> segment:  QA a, QB b, QC c, QD d, QE e, QF f, QG g, QH DP.
def sr(n, data_from, next_to):
    return (f'74HCT595 chip #{n} (DIP-16)', 'led',
            [('1 QB', '330Ω → digit pin 6 (b)'), ('2 QC', '330Ω → digit pin 4 (c)'), ('3 QD', '330Ω → digit pin 2 (d)'),
             ('4 QE', '330Ω → digit pin 1 (e)'), ('5 QF', '330Ω → digit pin 9 (f)'), ('6 QG', '330Ω → digit pin 10 (g)'),
             ('7 QH', '330Ω → digit pin 5 (DP)'), ('8 GND', 'GND'), ("9 QH'", next_to), ('10 CLR', '5V'),
             ('11 CLK', 'GPIO 10 (all chips)'), ('12 LAT', 'GPIO 1 (all chips)'), ('13 OE', 'GPIO 0 (all chips)'),
             ('14 DATA', data_from), ('15 QA', '330Ω → digit pin 7 (a)'), ('16 VCC', '5V  + 0.1µF to GND')])

def digit(n):
    return (f'Digit {n} (0.56", common anode)', 'led',
            [('1 e', f'330Ω ← chip #{n} pin 4'), ('2 d', f'330Ω ← chip #{n} pin 3'), ('3 COM', '5V'),
             ('4 c', f'330Ω ← chip #{n} pin 2'), ('5 DP', f'330Ω ← chip #{n} pin 7'), ('6 b', f'330Ω ← chip #{n} pin 1'),
             ('7 a', f'330Ω ← chip #{n} pin 15'), ('8 COM', '5V  (same as pin 3)'), ('9 f', f'330Ω ← chip #{n} pin 5'),
             ('10 g', f'330Ω ← chip #{n} pin 6')])

EXTRAS = ('Small parts (once, not per digit)', 'led',
          [('10kΩ', 'GPIO 0 (OE) → 3.3V'), ('', '  keeps digits off at boot'), ('10kΩ', "last chip pin 9 → RX"),
           ('20kΩ', 'RX (GPIO 20) → GND'), ('', '  5V → 3.3V for the ESP32'), ('0.1µF', 'each chip pin 16 → GND')])

LED_LEFT = {'GND#0': ('GND  (chips, adapter)', 'gnd'), 'RX': ('Chain return (divider)', 'led')}
LED_RIGHT = {'3.3V#1': ('3.3V  (10kΩ to OE)', 'pwr'), '3': ('DATA → chip #1 pin 14', 'led'),
             '0': ('OE → every chip pin 13', 'led'), '1': ('LATCH → every chip pin 12', 'led'),
             '10': ('CLOCK → every chip pin 11', 'led')}

CIRCUITS += [
    dict(file='10-led-1-digit.svg',
         title='Circuit 10: ESP32 + 1 LED digit + one 74HCT595 (build this first)',
         note='Firmware: firmware/led7_test. 5V comes from the board\'s "5V out" pin (USB). 8 × 330Ω between chip and digit.',
         left=LED_LEFT, right=dict(LED_RIGHT, **{'5V out': ('5V  (chip 16, 10, digit COM)', 'pwr')}),
         devices=[sr(1, 'GPIO 3 (from ESP32)', 'return: 10kΩ → RX'), digit(1), EXTRAS]),
    dict(file='11-led-label-5-digits.svg',
         title='Circuit 11: one price label = 5 digits = 5 chips in a chain',
         note='Firmware: firmware/esl_led7. Each chip + digit is wired exactly like Circuit 10; only pins 14 and 9 chain on.',
         left=LED_LEFT, right=dict(LED_RIGHT, **{'5V out': ('5V  (chips + digit COMs)', 'pwr')}),
         devices=[sr(1, 'GPIO 3 (from ESP32)', 'chip #2 pin 14'),
                  ('Chain: chips #2 to #5', 'led',
                   [('#2 pin 14', '← chip #1 pin 9'), ('#3 pin 14', '← chip #2 pin 9'), ('#4 pin 14', '← chip #3 pin 9'),
                    ('#5 pin 14', '← chip #4 pin 9'), ('#5 pin 9', 'return: 10kΩ → RX'), ('pins 11-13', 'same wires as #1'),
                    ('pins 8,10,16', 'GND / 5V / 5V'), ('outputs', 'own digit, like #1')]),
                  digit(1), EXTRAS]),
    dict(file='12-led-4-labels.svg',
         title='Circuit 12: 4 labels = 20 digits = 20 chips in one chain',
         note='Firmware: firmware/esl_led7 (counts the chips by itself). Use a 5V 2A adapter for the LEDs; keep the ESP32 on USB.',
         left=LED_LEFT, right=LED_RIGHT,
         devices=[('One chain, ESP32 → label 1 → … → label 4', 'led',
                   [('Label 1', 'chips #1-#5, digits 1-5'), ('Label 2', 'chips #6-#10'), ('Label 3', 'chips #11-#15'),
                    ('Label 4', 'chips #16-#20'), ('#1 pin 14', '← GPIO 3'), ('#6 pin 14', '← chip #5 pin 9'),
                    ('#11 pin 14', '← chip #10 pin 9'), ('#16 pin 14', '← chip #15 pin 9'), ('#20 pin 9', 'return: 10kΩ → RX')]),
                  ('5V 2A adapter (LED power)', 'pwr',
                   [('+5V', '5V → every chip 16 + 10'), ('', '  and every digit COM (3, 8)'), ('GND', 'GND → every chip pin 8'),
                    ('GND', 'GND → ESP32 GND (must!)'), ('', '  do not join +5V to ESP32')]),
                  EXTRAS]),
]

# ---- Quick version: LED digits wired straight to the ESP32, no chips, no resistors ----
# Segments (LOW = on): a 4, b 5, c 6, d 7, e 10, f 3, g 1, DP 0.  COM per digit (HIGH = on): 21, 20, 2, 8, 9.
SEG_PIN = {'a': 'GPIO 4', 'b': 'GPIO 5', 'c': 'GPIO 6', 'd': 'GPIO 7', 'e': 'GPIO 10', 'f': 'GPIO 3', 'g': 'GPIO 1', 'DP': 'GPIO 0'}
COM_PIN = ['TX (GPIO 21)', 'RX (GPIO 20)', 'GPIO 2', 'GPIO 8', 'GPIO 9']

def ddigit(n, joined=False):
    j = '' if not joined else ' (+ digit 1 pin {})'
    def t(seg, pin):
        return SEG_PIN[seg] + (f'  = digit 1 pin {pin}' if joined else '')
    return (f'Digit {n} (0.56", common anode)', 'led',
            [('1 e', t('e', 1)), ('2 d', t('d', 2)), ('3 COM', COM_PIN[n - 1]), ('4 c', t('c', 4)), ('5 DP', t('DP', 5)),
             ('6 b', t('b', 6)), ('7 a', t('a', 7)), ('8 COM', 'leave empty (= pin 3)'), ('9 f', t('f', 9)), ('10 g', t('g', 10))])

DSEG_LEFT = {'7': ('Segment d (pin 2)', 'led'), '6': ('Segment c (pin 4)', 'led'),
             '5': ('Segment b (pin 6)', 'led'), '4': ('Segment a (pin 7)', 'led')}
DSEG_RIGHT = {'3': ('Segment f (pin 9)', 'led'), '0': ('Segment DP (pin 5)', 'led'),
              '1': ('Segment g (pin 10)', 'led'), '10': ('Segment e (pin 1)', 'led')}

CIRCUITS += [
    dict(file='13-led-direct-1-digit.svg',
         title='Circuit 13: QUICK, 1 LED digit straight to the ESP32 (only wires)',
         note='Firmware: firmware/led_direct_test. No chips, no resistors: pins run at the weakest drive. Demo only.',
         left=dict(DSEG_LEFT, **{'TX': ('Digit 1 COM (pin 3)', 'pwr')}), right=DSEG_RIGHT,
         devices=[ddigit(1)]),
    dict(file='14-led-direct-5-digits.svg',
         title='Circuit 14: QUICK, one 5-digit price label straight to the ESP32 (only wires)',
         note='Firmware: firmware/esl_led_direct (phone app). Same 8 segment wires shared by all 5 digits; each digit its own COM.',
         left=dict(DSEG_LEFT, **{'TX': ('Digit 1 COM', 'pwr'), 'RX': ('Digit 2 COM', 'pwr'), '9': ('Digit 5 COM', 'pwr'),
                                  '8': ('Digit 4 COM', 'pwr')}),
         right=dict(DSEG_RIGHT, **{'2': ('Digit 3 COM', 'pwr')}),
         devices=[ddigit(1),
                  ('Digits 2, 3, 4, 5', 'led',
                   [('1,2,4,5', 'join to the same pins'), ('6,7,9,10', '  of digit 1 (a to a, b to b…)'),
                    ('D2 pin 3', 'COM → RX (GPIO 20)'), ('D3 pin 3', 'COM → GPIO 2'), ('D4 pin 3', 'COM → GPIO 8'),
                    ('D5 pin 3', 'COM → GPIO 9'), ('pin 8', 'leave empty on all')]),
                  ('Breadboard tip', 'led',
                   [('Rows', 'put the 5 digits side by side'), ('', 'across the middle gap'), ('Bus', 'one jumper per segment'),
                    ('', 'hops digit to digit'), ('Order', 'digit 1 = leftmost'), ('Dark?', 'digit is upside down,'),
                    ('', 'DP must be bottom-right')])]),
]


# ---- Circuit 16: 3 e-papers + 2 LCDs on one board (firmware/esl_mixed) ----
# The LCDs share the e-papers' CLK (= LCD WR) and DIN (= LCD DATA); each display listens only while its CS is LOW.
def mlcd(n, cs):
    return (f'LCD {n}  (HT1621, PDC-6X1)', 'lcd',
            [('CS', cs), ('WR', 'GPIO 10  (shared)'), ('DATA', 'GPIO 3  (shared)'),
             ('GND', 'GND'), ('VCC', '3.3V'), ('LED+', '3.3V')])

CIRCUITS += [
    dict(file='16-esp32-3-epapers-2-lcds.svg',
         title='Circuit 16: ESP32 + 3 e-papers + 2 LCDs, one phone page',
         note='Firmware: firmware/esl_mixed. E-paper slot 3 is off (its pins 7 and 6 are the LCD CS pins). LCD WR/DATA share the e-paper CLK/DIN wires.',
         left={'GND#0': ('GND  (all displays)', 'gnd'), 'TX': ('E-paper 2  CS', 'epd'), 'RX': ('E-paper 1  BUSY', 'epd'),
               '9': ('E-paper 1  CS', 'epd'), '8': ('E-paper 2  BUSY', 'epd'), '7': ('LCD 2  CS', 'lcd'),
               '6': ('LCD 1  CS', 'lcd'), '5': ('E-paper 4  CS', 'epd'), '4': ('E-paper 4  BUSY', 'epd')},
         right={'3.3V#1': ('3.3V  (all displays + LED+)', 'pwr'),
                '3': ('E-paper DIN + LCD DATA (all)', 'epd'), '0': ('E-paper RST (all)', 'epd'),
                '1': ('E-paper DC (all)', 'epd'), '10': ('E-paper CLK + LCD WR (all)', 'epd')},
         devices=[epd(1, E1_CS, E1_BUSY), epd(2, E2_CS, E2_BUSY, True), epd(4, 'GPIO 5', 'GPIO 4', True),
                  mlcd(1, 'GPIO 6'), mlcd(2, 'GPIO 7')]),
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
    names = {'lcd': 'LCD signal', 'epd': 'E-paper signal', 'bus': 'RS-485 signal', 'led': 'LED-digit signal', 'pwr': 'Power', 'gnd': 'Ground'}
    x = 600 - len(kinds) * 85
    for k in kinds:
        a(f'<rect x="{x}" y="{ly-11}" width="22" height="14" rx="3" fill="{COL[k]}"/><text x="{x+30}" y="{ly+1}" font-size="13" fill="#333">{names[k]}</text>')
        x += 170
    a(f'<text x="600" y="{ly+26}" text-anchor="middle" font-size="13" fill="#555">"(both)" / "(shared)" = one wire from the ESP32 to a breadboard row, then one wire from that row to each display.</text>')

    dy = ly + 50
    devs = c['devices']
    bw, gap, per_row = 270, 20, 4          # wrap to a new row after 4 device boxes
    maxh = 0
    for r0 in range(0, len(devs), per_row):
        row = devs[r0:r0 + per_row]
        if r0:
            dy += maxh + 20
            maxh = 0
        x = (W - (len(row) * bw + (len(row) - 1) * gap)) / 2
        for title, k, pins in row:
            col = COL[k]
            hh = 44 + len(pins) * 28 + 10
            maxh = max(maxh, hh)
            a(f'<rect x="{x}" y="{dy}" width="{bw}" height="{hh}" rx="10" fill="#fafaf8" stroke="{col}" stroke-width="2"/>')
            a(f'<rect x="{x}" y="{dy}" width="{bw}" height="34" rx="10" fill="{col}"/><rect x="{x}" y="{dy+20}" width="{bw}" height="14" fill="{col}"/>')
            a(f'<text x="{x+bw/2}" y="{dy+23}" text-anchor="middle" font-size="14" font-weight="700" fill="#fff">{title}</text>')
            for j, (pn, to) in enumerate(pins):
                yy = dy + 58 + j * 28
                pc = COL['pwr'] if to.startswith(('3.3V', '5V')) else COL['gnd'] if to.startswith('GND') else col
                a(f'<rect x="{x+12}" y="{yy-14}" width="64" height="22" rx="4" fill="#fff" stroke="#999"/><text x="{x+44}" y="{yy+2}" text-anchor="middle" font-size="13" font-weight="700" fill="#222">{pn}</text>')
                a(f'<line x1="{x+76}" y1="{yy-3}" x2="{x+110}" y2="{yy-3}" stroke="{pc}" stroke-width="3"/>')
                a(f'<text x="{x+116}" y="{yy+2}" font-size="13" fill="#222">{to}</text>')
            x += bw + gap
    a('</svg>')
    H = dy + maxh + 30
    return '\n'.join(s).replace('HEIGHT', str(H))


def digit_pinout_svg():
    """Front view of the 0.56" single digit with its 10 pins, plus a 1-minute test."""
    W, H = 1200, 760
    a = []
    p = a.append
    p(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica,Arial,sans-serif">')
    p(f'<rect width="{W}" height="{H}" fill="#fff"/>')
    p('<text x="600" y="36" text-anchor="middle" font-size="22" font-weight="700" fill="#111">Circuit 9: 0.56" LED digit, pins seen from the FRONT</text>')
    p('<text x="600" y="62" text-anchor="middle" font-size="14" fill="#555">Star Glow 056 RCA / Sun 056 CA = common anode. COM (+) = pins 3 and 8. Decimal point is bottom-right.</text>')
    x0, y0, w, h = 380, 170, 300, 430
    p(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="10" fill="#1b1b1b"/>')
    seg = {'a': (x0+80, y0+60, 140, 22), 'g': (x0+80, y0+205, 140, 22), 'd': (x0+80, y0+350, 140, 22),
           'f': (x0+55, y0+85, 22, 120), 'b': (x0+223, y0+85, 22, 120), 'e': (x0+55, y0+230, 22, 120), 'c': (x0+223, y0+230, 22, 120)}
    for k, (x, y, ww, hh) in seg.items():
        p(f'<rect x="{x}" y="{y}" width="{ww}" height="{hh}" rx="6" fill="#e65100"/>')
        p(f'<text x="{x+ww/2}" y="{y+hh/2+6}" text-anchor="middle" font-size="18" font-weight="700" fill="#fff">{k}</text>')
    p(f'<circle cx="{x0+265}" cy="{y0+365}" r="12" fill="#e65100"/><text x="{x0+265}" y="{y0+400}" text-anchor="middle" font-size="14" fill="#fff">DP</text>')
    top = [(10, 'g'), (9, 'f'), (8, 'COM +'), (7, 'a'), (6, 'b')]
    bot = [(1, 'e'), (2, 'd'), (3, 'COM +'), (4, 'c'), (5, 'DP')]
    for k, (n, lab) in enumerate(top):
        x = x0 + 30 + k * 60
        col = '#c62828' if 'COM' in lab else '#e65100'
        p(f'<rect x="{x-4}" y="{y0-40}" width="8" height="40" fill="#999"/>')
        p(f'<text x="{x}" y="{y0-50}" text-anchor="middle" font-size="15" font-weight="700" fill="#111">pin {n}</text>')
        p(f'<text x="{x}" y="{y0-70}" text-anchor="middle" font-size="15" font-weight="700" fill="{col}">{lab}</text>')
    for k, (n, lab) in enumerate(bot):
        x = x0 + 30 + k * 60
        col = '#c62828' if 'COM' in lab else '#e65100'
        p(f'<rect x="{x-4}" y="{y0+h}" width="8" height="40" fill="#999"/>')
        p(f'<text x="{x}" y="{y0+h+60}" text-anchor="middle" font-size="15" font-weight="700" fill="#111">pin {n}</text>')
        p(f'<text x="{x}" y="{y0+h+80}" text-anchor="middle" font-size="15" font-weight="700" fill="{col}">{lab}</text>')
    tx = 740
    rows = ['1-minute test (no ESP32 needed):', '1. 3.3V or 5V → pin 3 (or pin 8)', '2. GND → 330Ω → touch any other pin',
            '3. That segment lights up.', '', 'Nothing lights?  Swap: GND → pin 3,', '   330Ω from + → a segment pin.',
            '   If that works, your digit is', '   COMMON CATHODE: tell the agent,', '   the code flips one setting.', '',
            '595 output → segment:', 'QA→a  QB→b  QC→c  QD→d', 'QE→e  QF→f  QG→g  QH→DP']
    for k, r in enumerate(rows):
        p(f'<text x="{tx}" y="{190+k*28}" font-size="16" font-weight="{700 if r.endswith(":") else 400}" fill="#222">{r}</text>')
    p('</svg>')
    with open(os.path.join(OUT, '09-led-digit-pinout.svg'), 'w') as f:
        f.write('\n'.join(a))
    print('wrote docs/circuits/09-led-digit-pinout.svg')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for c in CIRCUITS:
        with open(os.path.join(OUT, c['file']), 'w') as f:
            f.write(render(c))
        print('wrote docs/circuits/' + c['file'])
    digit_pinout_svg()
