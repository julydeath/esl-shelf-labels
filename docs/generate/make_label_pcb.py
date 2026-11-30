#!/usr/bin/env python3
"""ESL-LED6 label PCB, revision A: one source of truth for the design package.

Usage (from the repo root):
    python3 docs/generate/make_label_pcb.py

Writes docs/pcb/esl-led6-revA/:
    bom.csv          parts list with LCSC numbers
    netlist.csv      every pin-to-net connection
    placement.csv    where every part goes, which side, rotation
    README.md        notes for the PCB maker and the assembler
    design.html      visual package: 3D view, drawings, schematic, tables (open in any browser)

All pin numbers come from the datasheets (links in SOURCES). Coordinates are millimetres.
Front parts use FRONT-VIEW coordinates; back parts use BACK-VIEW coordinates (looking at the
back of the board). Both have the origin at the top-left corner of that view, X right, Y down.
Back-view X = 86.0 - front-view X.
"""
import csv, json, os

OUT = os.path.join(os.path.dirname(__file__), '..', 'pcb', 'esl-led6-revA')
os.makedirs(OUT, exist_ok=True)

BOARD = dict(name='ESL-LED6', rev='A', w=86.0, h=25.0, t=1.6, corner=1.0)

# ---------------------------------------------------------------- parts
# side: F = front (display side), B = back (contact side)
# rot: 0 = long axis horizontal, pin 1 bottom-left as you look at that side; 90 = turned 90 deg anticlockwise
# fp: footprint size (w, h) in mm before rotation; ht: height above the board in mm
PARTS = [
 # ref, value, package, side, x, y, rot, fp_w, fp_h, ht, lcsc, mfr_pn, maker, qty_note, production
 ('DS1', 'SP410561N 0.56" 3-digit red CA', 'THT 12-pin, 15.24 mm rows', 'F', 24.2, 12.5, 0, 37.6, 19.0, 8.0, 'C98924', 'SP410561N', 'ARKLED', 'Digits 1-3 (left, front view)', 'fit'),
 ('DS2', 'SP410561N 0.56" 3-digit red CA', 'THT 12-pin, 15.24 mm rows', 'F', 61.8, 12.5, 0, 37.6, 19.0, 8.0, 'C98924', 'SP410561N', 'ARKLED', 'Digits 4-6 (right, front view)', 'fit'),
 ('J2', 'Socket 1x6 2.54 mm, 8.5 mm', 'THT female header', 'F', 24.2, 4.88, 0, 15.24, 2.54, 8.5, 'C40877', '2.54-1*6P', 'BOOMELE', 'DS1 top row (pins 12-7)', 'prototype only'),
 ('J3', 'Socket 1x6 2.54 mm, 8.5 mm', 'THT female header', 'F', 24.2, 20.12, 0, 15.24, 2.54, 8.5, 'C40877', '2.54-1*6P', 'BOOMELE', 'DS1 bottom row (pins 1-6)', 'prototype only'),
 ('J4', 'Socket 1x6 2.54 mm, 8.5 mm', 'THT female header', 'F', 61.8, 4.88, 0, 15.24, 2.54, 8.5, 'C40877', '2.54-1*6P', 'BOOMELE', 'DS2 top row (pins 12-7)', 'prototype only'),
 ('J5', 'Socket 1x6 2.54 mm, 8.5 mm', 'THT female header', 'F', 61.8, 20.12, 0, 15.24, 2.54, 8.5, 'C40877', '2.54-1*6P', 'BOOMELE', 'DS2 bottom row (pins 1-6)', 'prototype only'),
 ('U1', 'CH32V003F4P6 (brain)', 'TSSOP-20', 'B', 62.3, 12.5, 0, 6.5, 6.4, 1.2, 'C5187096', 'CH32V003F4P6', 'WCH', '', 'fit'),
 ('U2', 'TM1637 (TA2007) LED driver', 'SOP-20 (300 mil)', 'B', 76.5, 12.5, 90, 12.8, 10.3, 2.6, 'C5337160', 'TM1637(TA2007)', 'Titan Micro', '', 'fit'),
 ('U3', '78M05 5 V regulator', 'TO-252-2 (DPAK)', 'B', 9.6, 12.0, 0, 6.7, 10.0, 2.4, 'C347278', '78M05', 'UMW', 'Tab = GND', 'fit'),
 ('F1', 'PTC 200 mA hold, 30 V', '1206', 'B', 4.0, 5.5, 90, 3.2, 1.6, 1.0, 'C69680', 'nSMD020-30V', 'TECHFUSE', '', 'fit'),
 ('D1', 'B5819W Schottky 40 V 1 A', 'SOD-123', 'B', 4.0, 12.5, 90, 3.7, 1.6, 1.1, 'C8598', 'B5819W SL', 'JSCJ', 'Reverse-polarity block', 'fit'),
 ('D2', 'SMAJ15A TVS 15 V', 'SMA (DO-214AC)', 'B', 15.2, 12.5, 90, 5.2, 2.6, 2.3, 'C113958', 'SMAJ15A', 'MDD', 'Surge clamp on +12 V', 'fit'),
 ('D3', 'BAT54S dual Schottky', 'SOT-23', 'B', 57.0, 12.5, 90, 2.9, 2.5, 1.0, 'C19726', 'BAT54SLT1G', 'onsemi', 'Clamps DATA to 0 V / 5 V', 'fit'),
 ('R1', '10 kΩ 1%', '0603', 'B', 71.5, 3.5, 0, 1.6, 0.8, 0.5, 'C25804', '0603WAF1002T5E', 'UNI-ROYAL', 'CLK pull-up', 'fit'),
 ('R2', '10 kΩ 1%', '0603', 'B', 74.5, 3.5, 0, 1.6, 0.8, 0.5, 'C25804', '0603WAF1002T5E', 'UNI-ROYAL', 'DIO pull-up', 'fit'),
 ('R3', '470 Ω 1% 125 mW', '0805', 'B', 57.2, 8.2, 90, 2.0, 1.25, 0.5, 'C17710', '0805W8F4700T5E', 'UNI-ROYAL', 'DATA series resistor', 'fit'),
 ('C1', '1 µF 50 V X5R', '0603', 'B', 4.0, 18.0, 90, 1.6, 0.8, 0.8, 'C15849', 'CL10A105KB8NNNC', 'Samsung', '12 V input', 'fit'),
 ('C2', '10 µF 25 V X5R', '0805', 'B', 4.0, 21.8, 90, 2.0, 1.25, 1.25, 'C15850', 'CL21A106KAYNNNE', 'Samsung', '12 V input', 'fit'),
 ('C3', '10 µF 25 V X5R', '0805', 'B', 10.0, 20.6, 0, 2.0, 1.25, 1.25, 'C15850', 'CL21A106KAYNNNE', 'Samsung', '5 V output', 'fit'),
 ('C4', '47 µF 10 V X5R', '1206', 'B', 76.5, 21.3, 0, 3.2, 1.6, 1.6, 'C96123', 'CL31A476MPHNNNE', 'Samsung', 'TM1637 bulk (LED pulses)', 'fit'),
 ('C5', '100 nF 50 V X7R', '0603', 'B', 81.5, 21.3, 0, 1.6, 0.8, 0.8, 'C14663', 'CC0603KRX7R9BB104', 'YAGEO', 'TM1637 VDD, next to pin 16', 'fit'),
 ('C6', '100 nF 50 V X7R', '0603', 'B', 62.3, 17.8, 0, 1.6, 0.8, 0.8, 'C14663', 'CC0603KRX7R9BB104', 'YAGEO', 'CH32V003 VDD, next to pin 9', 'fit'),
 ('C7', '100 pF 50 V C0G', '0603', 'B', 78.5, 3.5, 0, 1.6, 0.8, 0.8, 'C14858', 'CL10C101JB8NNNC', 'Samsung', 'CLK filter', 'fit'),
 ('C8', '100 pF 50 V C0G', '0603', 'B', 81.5, 3.5, 0, 1.6, 0.8, 0.8, 'C14858', 'CL10C101JB8NNNC', 'Samsung', 'DIO filter', 'fit'),
]
TESTPADS = [  # ref, net, x, y (back view), diameter
 ('TP1', 'SWIO', 67.2, 9.0, 1.5), ('TP2', '+5V', 12.8, 22.9, 1.5),
 ('TP3', 'GND', 15.6, 22.9, 1.5), ('TP4', 'NRST', 67.2, 16.0, 1.5)]
CONTACTS = [  # ref, net, x, y (back view), w, h  -- bare ENIG gold, no solder mask, NO solder paste
 ('P1', '+12V_IN', 38.0, 12.5, 3.0, 6.0), ('P2', 'GND', 43.0, 12.5, 3.0, 6.0), ('P3', 'DATA', 48.0, 12.5, 3.0, 6.0)]
HOLES = [  # ref, x, y (back view), diameter, plated, purpose
 ('H1', 33.5, 12.5, 3.0, False, 'Key hole A, next to +12V pad (tap peg 2.8 mm)'),
 ('H2', 53.5, 12.5, 2.2, False, 'Key hole B, next to DATA pad (tap peg 2.0 mm)')]
KEEPOUT_BACK = (31.5, 6.0, 55.5, 19.0)  # x1, y1, x2, y2 (back view): no parts, the tap presses here

# ---------------------------------------------------------------- display pins (datasheet SP410561N)
# front view: bottom row pins 1..6 left to right, top row pins 12..7 left to right, 2.54 mm pitch, rows 15.24 mm apart
DISP_PIN = {1: 'E', 2: 'D', 3: 'DP', 4: 'C', 5: 'G', 6: None, 7: 'B', 8: 'DIG3', 9: 'DIG2', 10: 'F', 11: 'A', 12: 'DIG1'}
def disp_pins(cx, cy):
    out = []
    for n in range(1, 7):
        out.append((n, round(cx - 6.35 + (n - 1) * 2.54, 3), round(cy + 7.62, 3)))
    for n in range(7, 13):
        out.append((n, round(cx - 6.35 + (12 - n) * 2.54, 3), round(cy - 7.62, 3)))
    return out

SEG_NET = {'A': 'SEG_A', 'B': 'SEG_B', 'C': 'SEG_C', 'D': 'SEG_D', 'E': 'SEG_E', 'F': 'SEG_F', 'G': 'SEG_G', 'DP': 'SEG_DP'}
DIG_NET = {('DS1', 'DIG1'): 'DIG1', ('DS1', 'DIG2'): 'DIG2', ('DS1', 'DIG3'): 'DIG3',
           ('DS2', 'DIG1'): 'DIG4', ('DS2', 'DIG2'): 'DIG5', ('DS2', 'DIG3'): 'DIG6'}

# ---------------------------------------------------------------- netlist (ref, pin, pin name, net)
NET = []
def c(ref, pin, name, net): NET.append((ref, str(pin), name, net))
# power entry
c('P1', 1, 'contact', '+12V_IN'); c('P2', 1, 'contact', 'GND'); c('P3', 1, 'contact', 'DATA')
c('F1', 1, '', '+12V_IN'); c('F1', 2, '', 'V12_F')
c('D2', 'K', 'cathode (band)', 'V12_F'); c('D2', 'A', 'anode', 'GND')
c('D1', 'A', 'anode', 'V12_F'); c('D1', 'K', 'cathode (band)', 'V12_P')
c('C1', 1, '', 'V12_P'); c('C1', 2, '', 'GND'); c('C2', 1, '', 'V12_P'); c('C2', 2, '', 'GND')
c('U3', 1, 'INPUT', 'V12_P'); c('U3', 'TAB', 'GND', 'GND'); c('U3', 3, 'OUTPUT', '+5V')
c('C3', 1, '', '+5V'); c('C3', 2, '', 'GND'); c('C4', 1, '', '+5V'); c('C4', 2, '', 'GND')
c('C5', 1, '', '+5V'); c('C5', 2, '', 'GND'); c('C6', 1, '', '+5V'); c('C6', 2, '', 'GND')
# data line
c('R3', 1, '', 'DATA'); c('R3', 2, '', 'DATA_MCU')
c('D3', 1, 'anode D1', 'GND'); c('D3', 3, 'cathode D1 / anode D2', 'DATA_MCU'); c('D3', 2, 'cathode D2', '+5V')
# MCU (CH32V003F4P6, TSSOP-20)
MCU = {1: ('PD4', None), 2: ('PD5 USART TX (single-wire)', 'DATA_MCU'), 3: ('PD6', None), 4: ('PD7/NRST', 'NRST'),
       5: ('PA1', None), 6: ('PA2', None), 7: ('VSS', 'GND'), 8: ('PD0', None), 9: ('VDD', '+5V'), 10: ('PC0', None),
       11: ('PC1', 'TM_DIO'), 12: ('PC2', 'TM_CLK'), 13: ('PC3', None), 14: ('PC4', None), 15: ('PC5', None),
       16: ('PC6', None), 17: ('PC7', None), 18: ('PD1/SWIO', 'SWIO'), 19: ('PD2', None), 20: ('PD3', None)}
for p, (n, net) in MCU.items(): c('U1', p, n, net or 'NC')
# TM1637 (SOP-20)
TM = {1: ('GND', 'GND'), 2: ('SEG1', 'SEG_A'), 3: ('SEG2', 'SEG_B'), 4: ('SEG3', 'SEG_C'), 5: ('SEG4', 'SEG_D'),
      6: ('SEG5', 'SEG_E'), 7: ('SEG6', 'SEG_F'), 8: ('SEG7', 'SEG_G'), 9: ('SEG8', 'SEG_DP'), 10: ('GRID6', 'DIG6'),
      11: ('GRID5', 'DIG5'), 12: ('GRID4', 'DIG4'), 13: ('GRID3', 'DIG3'), 14: ('GRID2', 'DIG2'), 15: ('GRID1', 'DIG1'),
      16: ('VDD', '+5V'), 17: ('DIO', 'TM_DIO'), 18: ('CLK', 'TM_CLK'), 19: ('K1', None), 20: ('K2', None)}
for p, (n, net) in TM.items(): c('U2', p, n, net or 'NC')
c('R1', 1, '', '+5V'); c('R1', 2, '', 'TM_CLK'); c('R2', 1, '', '+5V'); c('R2', 2, '', 'TM_DIO')
c('C7', 1, '', 'TM_CLK'); c('C7', 2, '', 'GND'); c('C8', 1, '', 'TM_DIO'); c('C8', 2, '', 'GND')
# displays (and their sockets carry the same nets)
for ds, sock_top, sock_bot in (('DS1', 'J2', 'J3'), ('DS2', 'J4', 'J5')):
    for n in range(1, 13):
        f = DISP_PIN[n]
        net = 'NC' if f is None else (SEG_NET.get(f) or DIG_NET[(ds, f)])
        c(ds, n, f or 'no pin', net)
        if n <= 6: c(sock_bot, n, f'socket pos {n}', net)
        else: c(sock_top, 13 - n, f'socket pos {13 - n}', net)
for tp, net, *_ in TESTPADS: c(tp, 1, 'test pad', net)

# ---------------------------------------------------------------- write CSVs
with open(os.path.join(OUT, 'netlist.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Ref', 'Pin', 'Pin name', 'Net'])
    for r in NET: w.writerow(r)

with open(os.path.join(OUT, 'placement.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Ref', 'Value', 'Package', 'Side', 'X mm (view of that side)', 'Y mm', 'Rotation deg', 'X mm (front-view, for CAD)', 'Production'])
    for p in PARTS:
        ref, val, pkg, side, x, y, rot = p[:7]
        xf = x if side == 'F' else round(BOARD['w'] - x, 2)
        w.writerow([ref, val, pkg, 'Front' if side == 'F' else 'Back', x, y, rot, xf, p[14]])
    for tp, net, x, y, d in TESTPADS:
        w.writerow([tp, f'Test pad {net}, {d} mm round', 'pad, no part', 'Back', x, y, 0, round(BOARD['w'] - x, 2), 'pad only'])
    for ref, net, x, y, pw, ph in CONTACTS:
        w.writerow([ref, f'Contact pad {net}, {pw} x {ph} mm', 'pad, no part, NO paste', 'Back', x, y, 0, round(BOARD['w'] - x, 2), 'pad only'])

# BOM grouped by LCSC part
groups = {}
for p in PARTS:
    groups.setdefault(p[10], []).append(p)
UNIT = {  # LCSC price per piece at ~1,000 boards (read 27 Nov 2026), used only for the cost line
 'C98924': 0.3099, 'C40877': 0.0542, 'C5187096': 0.1733, 'C5337160': 0.1911, 'C347278': 0.0503, 'C69680': 0.0298,
 'C8598': 0.0123, 'C113958': 0.0329, 'C19726': 0.0105, 'C25804': 0.001, 'C17710': 0.0024, 'C15849': 0.0077,
 'C15850': 0.0155, 'C96123': 0.0479, 'C14663': 0.0023, 'C14858': 0.0043}
BOM = []
for lcsc, items in groups.items():
    p = items[0]
    refs = ' '.join(i[0] for i in items)
    BOM.append(dict(refs=refs, qty=len(items), value=p[1], package=p[2], lcsc=lcsc, mfr_pn=p[11], maker=p[12],
                    side='Front' if p[3] == 'F' else 'Back', production=p[14], unit=UNIT.get(lcsc, 0)))
with open(os.path.join(OUT, 'bom.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Designators', 'Qty per board', 'Value / description', 'Package', 'Side', 'LCSC part', 'Manufacturer part', 'Manufacturer', 'Fit in production?', 'Qty for 5 boards (+spares)', 'Unit price USD @1k (LCSC, 27 Nov 2026)'])
    for b in BOM:
        spare = b['qty'] * 5 + (2 if b['qty'] * 5 < 20 else 10)
        w.writerow([b['refs'], b['qty'], b['value'], b['package'], b['side'], b['lcsc'], b['mfr_pn'], b['maker'], b['production'], spare, b['unit']])

cost_prod = sum(b['qty'] * b['unit'] for b in BOM if b['production'] == 'fit')
cost_proto = sum(b['qty'] * b['unit'] for b in BOM)

# ---------------------------------------------------------------- data for the page
DATA = dict(board=BOARD, parts=PARTS, testpads=TESTPADS, contacts=CONTACTS, holes=HOLES, keepout=KEEPOUT_BACK,
            disp_pin=DISP_PIN, ds_pins={'DS1': disp_pins(24.2, 12.5), 'DS2': disp_pins(61.8, 12.5)},
            netlist=NET, bom=BOM, mcu=MCU, tm=TM, cost_prod=round(cost_prod, 3), cost_proto=round(cost_proto, 3))
tpl = open(os.path.join(os.path.dirname(__file__), 'label_pcb_template.html')).read()
html = tpl.replace('/*DATA*/null', json.dumps(DATA))
open(os.path.join(OUT, 'design.html'), 'w').write('<!doctype html>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n' + html)
bom_rows = '\n'.join(f"| {b['refs']} | {b['qty']} | {b['value']} | {b['package']} | {b['side']} | {b['lcsc']} | {b['mfr_pn']} ({b['maker']}) | {'yes' if b['production'] == 'fit' else b['production']} |" for b in BOM)
place_rows = '\n'.join(f"| {p[0]} | {'Front' if p[3] == 'F' else 'Back'} | {p[4]:.2f} | {p[5]:.2f} | {p[6]}° | {p[13] or ''} |" for p in PARTS)
readme = f"""# ESL-LED6 label PCB, revision A: design package

One shelf label: two 0.56" red 3-digit LED displays (6 digits) on the front; the electronics and three gold
contact pads on the back. Power and data come from the shelf cable through a clip-on tap with 3 spring pins:
**+12 V, GND, DATA**.

Open **design.html** in a browser for the 3D view, drawings, schematic and all tables. The CSV files are for
ordering and CAD. Everything is generated by `docs/generate/make_label_pcb.py` from one data set.

| File | What it is |
|---|---|
| design.html | 3D view, front/back/side drawings with dimensions, schematic, contact interface, BOM, placement, netlist, notes |
| bom.csv | Parts list with LCSC numbers, quantities for 5 boards |
| placement.csv | Position, side and rotation of every part and pad |
| netlist.csv | Every pin and the net it connects to |

## Board
- **Size:** {BOARD['w']:.1f} × {BOARD['h']:.1f} mm ({BOARD['w']/10:.2f} × {BOARD['h']/10:.2f} cm), corners R{BOARD['corner']}.
- **Stack-up:** 2 layers, FR-4, {BOARD['t']} mm, 1 oz copper.
- **Finish:** **ENIG (gold), required**, because the contact pads are touched by spring pins.
- **Solder mask and silkscreen:** green solder mask both sides, white silkscreen.
- **Thickness:** about {8.0 + BOARD['t'] + 2.6:.1f} mm total with displays soldered (production), {8.0 + 8.5 + BOARD['t'] + 2.6:.1f} mm with displays in sockets (prototype).
- **Holes:**
  - 24 plated holes, 1.0 mm drill, 1.7 mm pads (pin 1 square), for the displays and sockets.
  - Key holes H1 Ø3.0 mm and H2 Ø2.2 mm, **non-plated**.
- **Contact pads P1–P3:** 3.0 × 6.0 mm. No solder mask, **no solder paste**, no vias in the pads.
- **Rules:**
  - Track and gap: 0.2 / 0.2 mm minimum.
  - Power nets (+12V_IN, V12_F, V12_P, +5V, GND, DIG1–6): 0.5 mm.
  - Vias: 0.3 / 0.6 mm.
  - GND pour on both layers, kept 0.5 mm from the contact pads.
- **Back side height limit:** nothing taller than 2.6 mm. Nothing inside the keep-out box, back view x {KEEPOUT_BACK[0]}–{KEEPOUT_BACK[2]}, y {KEEPOUT_BACK[1]}–{KEEPOUT_BACK[3]} mm; the tap presses there.

## Coordinates
Millimetres, origin at the top-left corner **of the side you are looking at**, X right, Y down.
Front parts are in front-view coordinates; back parts in back-view coordinates (looking at the back).
Back-view X = 86.0 − front-view X. Rotation 0 = long axis horizontal with pin 1 bottom-left; 90 = turned 90° anticlockwise.

## Parts (BOM)
| Ref | Qty | Value | Package | Side | LCSC | Maker part | Fit in production |
|---|---|---|---|---|---|---|---|
{bom_rows}
| P1 P2 P3 | 3 | Contact pads +12V / GND / DATA | PCB copper, ENIG | Back | — | part of the PCB | yes |
| TP1–TP4 | 4 | Test pads SWIO, +5V, GND, NRST, Ø1.5 mm | PCB copper | Back | — | part of the PCB | yes |

Parts per board at 1,000 pcs (LCSC, 27 Nov 2026): **${cost_prod:.2f} production**, ${cost_proto:.2f} prototype with sockets. Add PCB (~$0.09) and assembly.

## Placement
| Ref | Side | X | Y | Rot | Note |
|---|---|---|---|---|---|
{place_rows}

Contact pads (back view): P1 +12V at (38.0, 12.5), P2 GND at (43.0, 12.5), P3 DATA at (48.0, 12.5).
Key holes (back view): H1 Ø3.0 at (33.5, 12.5), H2 Ø2.2 at (53.5, 12.5).
Test pads (back view): TP1 SWIO (67.2, 9.0), TP2 +5V (12.8, 22.9), TP3 GND (15.6, 22.9), TP4 NRST (67.2, 16.0).

## Circuit
- **Power:** P1 +12V → F1 PTC 200 mA → (D2 SMAJ15A to GND) → D1 B5819W → C1 1 µF + C2 10 µF → U3 78M05 → +5V (C3 10 µF, C4 47 µF + C5 100 nF at TM1637 pin 16, C6 100 nF at CH32V003 pin 9).
- **Data:** P3 DATA → R3 470 Ω → DATA_MCU → CH32V003 pin 2 (PD5, USART TX in single-wire half-duplex mode, open-drain). D3 BAT54S: pin 1 GND, pin 3 DATA_MCU, pin 2 +5V.
- **Driver:**
  - CH32V003 pin 12 (PC2) → TM_CLK → TM1637 pin 18 (CLK).
  - CH32V003 pin 11 (PC1) → TM_DIO → TM1637 pin 17 (DIO).
  - Each has a 10 kΩ pull-up to +5V (R1, R2) and 100 pF to GND (C7, C8), as in the TM1637 datasheet.
- **Displays:**
  - Segments: TM1637 SEG1–SEG8 (pins 2–9) → SEG_A, B, C, D, E, F, G, DP → the same pin on DS1 and DS2.
    - Display pins: A = 11, B = 7, C = 4, D = 2, E = 1, F = 10, G = 5, DP = 3.
  - Digits:
    - GRID1/2/3 (pins 15/14/13) → DS1 pins 12/9/8 (digits 1, 2, 3).
    - GRID4/5/6 (pins 12/11/10) → DS2 pins 12/9/8 (digits 4, 5, 6).
  - Display pin 6 has no pin.
- **Programming:** TP1 SWIO (PD1, pin 18), TP3 GND. Use a WCH-LinkE; feed 12 V on P1/P2 while programming.

## Assembly
1. Machine-place and reflow all back-side SMD parts.
2. **Prototype:** hand-solder sockets J2–J5 on the front, then plug in DS1 and DS2 with the decimal points at the bottom right. **Production:** leave out J2–J5, solder DS1/DS2 directly.
3. Trim all pin tails on the back to 1.5 mm or less.
4. Keep flux and solder off P1–P3; clean with isopropyl alcohol.
5. Test:
   - Apply 12 V to P1 and GND to P2.
   - Current: under 15 mA with digits off, under 100 mA with all segments lit at full brightness.
   - TP2 must read 4.9–5.1 V.

## Bus (shelf cable)
- **Wires:** +12 V, GND, DATA.
- **DATA levels:** idle 5 V through a 4.7 kΩ pull-up in the main box. Labels pull it low through R3.
- **Speed:** UART 19,200 baud, 8N1, half duplex.
- **Addressing:** each label is found by its CH32V003 factory serial number.

## Not in this package yet
- ~~Routed copper and Gerber files~~: **done**, see [`hardware/esl-led6-revA/`](../../../hardware/esl-led6-revA/README.md) (KiCad 10 project, Gerbers, JLCPCB BOM/CPL; ERC/DRC zero).
- The clip-on tap and the main box.
- Firmware.

## Check on the first boards
- Display pins (0.51 mm round) in square-hole sockets: firm fit.
- DATA over a real shelf cable with 10+ labels.
- Brightness at step 3 under shop lights.

## Datasheets
- SP410561N: https://www.lcsc.com/datasheet/C98924.pdf
- TM1637: https://www.lcsc.com/datasheet/C5337160.pdf
- CH32V003: https://www.lcsc.com/datasheet/C5187096.pdf
- 78M05 (UMW): https://www.lcsc.com/datasheet/C347278.pdf
"""
open(os.path.join(OUT, 'README.md'), 'w').write(readme)
print('wrote', os.path.normpath(OUT), '| parts parts-cost/board: production $%.2f, prototype $%.2f' % (cost_prod, cost_proto))
