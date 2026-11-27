#!/usr/bin/env python3
"""Draws docs/circuits/15-led-direct-wiring.svg: real wire-by-wire diagram for the QUICK LED
version (digits straight to the ESP32, no chips, no resistors).
Part A: 1 digit.  Part B: 5 digits (one price label).

Usage (repo root):  python3 docs/generate/make_led_direct.py
Wires that cross jump over each other (little bridge). A dot = wires joined.
"""
import os

OUT = os.path.join(os.path.dirname(__file__), '..', 'circuits', '15-led-direct-wiring.svg')

LEFT = ['GND', 'TX', 'RX', 'GND', '9', '8', 'GND', '7', '6', '5', '4', 'GND', '18', '19', 'GND']
RIGHT = ['GND', '3.3V', '3.3V', '2', '3', 'GND', 'RST', 'GND', '0', '1', '10', 'GND', '5V out', '5V in', 'GND']
PIN_TEXT = {'TX': 'TX (21)', 'RX': 'RX (20)'}

# segment -> (ESP32 pin, digit pin)
SEGS = [('a', '4', 7), ('b', '5', 6), ('c', '6', 4), ('d', '7', 2), ('e', '10', 1), ('f', '3', 9), ('g', '1', 10), ('DP', '0', 5)]
COMS = ['TX', 'RX', '2', '8', '9']            # COM (digit pin 3) of digit 1..5
SEG_COL = {'a': '#e53935', 'b': '#fb8c00', 'c': '#c0a000', 'd': '#43a047', 'e': '#00897b', 'f': '#1e88e5',
           'g': '#5e35b1', 'DP': '#d81b60'}
COM_COL = ['#212121', '#6d4c41', '#546e7a', '#8d6e63', '#37474f']

TOP_PINS = [10, 9, 8, 7, 6]                    # left to right, front view
BOT_PINS = [1, 2, 3, 4, 5]
PIN_NAME = {1: 'e', 2: 'd', 3: 'COM', 4: 'c', 5: 'DP', 6: 'b', 7: 'a', 8: 'COM', 9: 'f', 10: 'g'}

svg = []
a = svg.append


def esp32(oy):
    bx0, bx1 = 260, 480
    top = oy + 190
    y0 = top + 50
    step = 30
    bot = y0 + step * 14 + 40
    a(f'<rect x="{bx0}" y="{top}" width="{bx1-bx0}" height="{bot-top}" rx="12" fill="#1b1b1b"/>')
    a(f'<rect x="{bx0+60}" y="{top+6}" width="100" height="26" rx="4" fill="#3a3a3a"/><text x="{(bx0+bx1)/2}" y="{top+24}" text-anchor="middle" font-size="11" fill="#ddd">antenna</text>')
    a(f'<text x="{(bx0+bx1)/2}" y="{y0+step*7}" text-anchor="middle" font-size="15" font-weight="700" fill="#fff">ESP32-C3</text>')
    a(f'<text x="{(bx0+bx1)/2}" y="{y0+step*7+18}" text-anchor="middle" font-size="11" fill="#aaa">XH-C3M, label up</text>')
    a(f'<rect x="{(bx0+bx1)/2-22}" y="{bot-22}" width="44" height="18" rx="3" fill="#777"/><text x="{(bx0+bx1)/2}" y="{bot-9}" text-anchor="middle" font-size="10" fill="#fff">USB</text>')
    pos = {}
    for i, p in enumerate(LEFT):
        y = y0 + i * step
        a(f'<circle cx="{bx0}" cy="{y}" r="5" fill="#d4af37"/>')
        a(f'<text x="{bx0+12}" y="{y+5}" font-size="13" fill="#fff">{PIN_TEXT.get(p, p)}</text>')
        pos.setdefault(('L', p), (bx0, y))
    for i, p in enumerate(RIGHT):
        y = y0 + i * step
        a(f'<circle cx="{bx1}" cy="{y}" r="5" fill="#d4af37"/>')
        a(f'<text x="{bx1-12}" y="{y+5}" text-anchor="end" font-size="13" fill="#fff">{p}</text>')
        pos.setdefault(('R', p), (bx1, y))
    return bx0, bx1, top, bot, pos


def digit(dx, dy, n):
    w, h = 130, 180
    a(f'<rect x="{dx}" y="{dy}" width="{w}" height="{h}" rx="8" fill="#262626"/>')
    s = {'a': (dx+33, dy+24, 64, 10), 'g': (dx+33, dy+85, 64, 10), 'd': (dx+33, dy+146, 64, 10),
         'f': (dx+22, dy+34, 10, 50), 'b': (dx+98, dy+34, 10, 50), 'e': (dx+22, dy+95, 10, 50), 'c': (dx+98, dy+95, 10, 50)}
    for k, (x, y, ww, hh) in s.items():
        a(f'<rect x="{x}" y="{y}" width="{ww}" height="{hh}" rx="4" fill="#5a2a1a"/>')
        a(f'<text x="{x+ww/2}" y="{y+hh/2+5}" text-anchor="middle" font-size="13" font-weight="700" fill="#ffb199">{k}</text>')
    a(f'<circle cx="{dx+116}" cy="{dy+152}" r="6" fill="#5a2a1a"/>')
    a(f'<text x="{dx+w/2}" y="{dy+h/2+42}" text-anchor="middle" font-size="12" fill="#bbb">digit {n}</text>')
    pins = {}
    for k, pn in enumerate(TOP_PINS):
        x = dx + 17 + k * 24
        a(f'<line x1="{x}" y1="{dy}" x2="{x}" y2="{dy-14}" stroke="#999" stroke-width="4"/>')
        a(f'<text x="{x}" y="{dy+14}" text-anchor="middle" font-size="10" fill="#ccc">{pn}</text>')
        pins[pn] = (x, dy - 14)
    for k, pn in enumerate(BOT_PINS):
        x = dx + 17 + k * 24
        a(f'<line x1="{x}" y1="{dy+h}" x2="{x}" y2="{dy+h+14}" stroke="#999" stroke-width="4"/>')
        a(f'<text x="{x}" y="{dy+h-5}" text-anchor="middle" font-size="10" fill="#ccc">{pn}</text>')
        pins[pn] = (x, dy + h + 14)
    return pins


def draw_wires(nets):
    """nets: list of dict(col, label, pts:[polyline points], drops:[(x,y_from,y_to)], dots:[(x,y)])"""
    H, V = [], []
    for ni, n in enumerate(nets):
        pts = n['pts']
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            (H if y1 == y2 else V).append((ni, x1, y1, x2, y2))
        for (x, ya, yb) in n.get('drops', []):
            V.append((ni, x, ya, x, yb))
            H.append((ni, n['lane_x0'], ya, x, ya)) if False else None
    # draw verticals first, then horizontals with bridges over other nets' verticals
    for ni, x1, y1, x2, y2 in V:
        a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{nets[ni]["col"]}" stroke-width="3" stroke-linecap="round"/>')
    for ni, x1, y1, x2, y2 in H:
        lo, hi = min(x1, x2), max(x1, x2)
        cross = sorted(vx for nj, vx, vy1, _, vy2 in V
                       if nj != ni and lo + 6 < vx < hi - 6 and min(vy1, vy2) < y1 < max(vy1, vy2))
        d = f'M{lo} {y1}'
        for cx in cross:
            d += f' L{cx-6} {y1} A6 6 0 0 1 {cx+6} {y1}'
        d += f' L{hi} {y1}'
        a(f'<path d="{d}" fill="none" stroke="{nets[ni]["col"]}" stroke-width="3" stroke-linecap="round"/>')
    for n in nets:
        for (x, y) in n.get('dots', []):
            a(f'<circle cx="{x}" cy="{y}" r="5" fill="{n["col"]}"/>')
        if 'tag' in n:
            x, y, t = n['tag']
            a(f'<text x="{x}" y="{y}" font-size="12" font-weight="700" fill="{n["col"]}">{t}</text>')


def part(oy, ndig, title):
    a(f'<text x="40" y="{oy+40}" font-size="22" font-weight="700" fill="#111">{title}</text>')
    bx0, bx1, top, bot, pos = esp32(oy)
    mid = (top + bot) / 2
    dig_w, gap = 130, 40
    dx0 = 980 if ndig == 1 else 820
    dy = mid - 90
    digs = [digit(dx0 + k * (dig_w + gap), dy, k + 1) for k in range(ndig)]

    # build the list of nets: (name, esp side, esp pin, digit pin, digits it goes to, colour)
    nets_def = [(s, pin, dp, list(range(ndig)), SEG_COL[s]) for s, pin, dp in SEGS]
    nets_def += [(f'COM {k+1}', COMS[k], 3, [k], COM_COL[k]) for k in range(ndig)]

    left_pins = {p for p in LEFT}
    # exits: right-side pins go straight right; left-side pins wrap over the top of the board
    left_used = sorted([nd for nd in nets_def if nd[1] in ('TX', 'RX', '9', '8', '7', '6', '5', '4')],
                       key=lambda nd: pos[('L', nd[1])][1])
    exit_pt = {}
    pre = {}
    for r, nd in enumerate(left_used):
        x, y = pos[('L', nd[1])]
        d = 22 + 13 * r
        pre[nd[0]] = [(x, y), (x - d, y), (x - d, top - d)]
        exit_pt[nd[0]] = (x - d, top - d)
    for nd in nets_def:
        if nd[0] not in exit_pt:
            x, y = pos[('R', nd[1])]
            pre[nd[0]] = [(x, y)]
            exit_pt[nd[0]] = (x, y)

    # lanes: nets for top pins above the digits, bottom pins below
    top_nets = [nd for nd in nets_def if nd[2] in TOP_PINS]
    bot_nets = [nd for nd in nets_def if nd[2] in BOT_PINS]
    top_y = top - 30                                   # highest wrap lane is below this? keep lanes near digits instead
    lane = {}
    for i, nd in enumerate(sorted(top_nets, key=lambda nd: -digs[0][nd[2]][0])):
        lane[nd[0]] = dy - 40 - 16 * i
    for i, nd in enumerate(sorted(bot_nets, key=lambda nd: (min(nd[3]), digs[nd[3][0]][nd[2]][0]))):
        lane[nd[0]] = dy + 180 + 40 + 16 * i
    # channel columns between ESP32 and digits
    order = sorted(nets_def, key=lambda nd: exit_pt[nd[0]][1])
    col_x = {nd[0]: 560 + 16 * j for j, nd in enumerate(order)}

    nets = []
    for nd in nets_def:
        name, pin, dpin, which, col = nd
        ex, ey = exit_pt[name]
        cx, ly = col_x[name], lane[name]
        targets = sorted(digs[k][dpin] for k in which)
        pts = pre[name] + [(cx, ey), (cx, ly), (targets[-1][0], ly)]
        drops = [(tx, ly, ty) for tx, ty in targets]
        dots = [(tx, ly) for tx, ty in targets[:-1]]
        label = f'{name} → digit pin {dpin}' if name.startswith('COM') else f'{name}: GPIO {pin} → pin {dpin}'
        if pin in ('TX', 'RX'):
            label = label.replace(f'GPIO {pin}', pin)
        nets.append(dict(col=col, pts=pts, drops=drops, dots=dots,
                         tag=(targets[-1][0] + 10, ly + 4, label)))
    draw_wires(nets)
    return bot


W, H = 1880, 1900
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica,Arial,sans-serif">')
a(f'<rect width="{W}" height="{H}" fill="#fff"/>')
a('<text x="940" y="40" text-anchor="middle" font-size="26" font-weight="800" fill="#111">LED digits straight to the ESP32: only wires (no chips, no resistors)</text>')
a('<text x="940" y="68" text-anchor="middle" font-size="15" fill="#555">0.56" common-anode digits. Digit pins seen from the FRONT, decimal point bottom-right: top row 10 9 8 7 6, bottom row 1 2 3 4 5. Pin 8 = same as 3: leave it empty.</text>')
a('<text x="940" y="92" text-anchor="middle" font-size="15" fill="#555">Each colour is one wire. A dot = wires joined. A little bridge = wires cross but are NOT joined.</text>')
part(110, 1, 'A) First test: 1 digit, 9 wires  (firmware/led_direct_test)')
a('<line x1="40" y1="950" x2="1840" y2="950" stroke="#ddd" stroke-width="2"/>')
part(960, 5, 'B) One price label: 5 digits  (led_direct_test, then the phone app firmware/esl_led_direct)')
a('<text x="940" y="1880" text-anchor="middle" font-size="14" fill="#555">In B, every segment wire (a, b, c, d, e, f, g, DP) goes to the SAME pin on all 5 digits. Only COM (pin 3) is different for each digit.</text>')
a('</svg>')
with open(OUT, 'w') as f:
    f.write('\n'.join(svg))
print('wrote docs/circuits/15-led-direct-wiring.svg')
