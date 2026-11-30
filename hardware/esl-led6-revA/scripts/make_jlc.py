#!/usr/bin/env python3
"""Convert KiCad's BOM and position files to JLCPCB's upload formats, plus a hand-assembly list."""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D
FAB = os.path.join(D.PROJ, 'fab')
HAND = ('DS1', 'DS2')
rows = list(csv.DictReader(open(os.path.join(FAB, 'bom_kicad.csv'))))
with open(os.path.join(FAB, 'esl-led6-revA-BOM-JLCPCB.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Comment', 'Designator', 'Footprint', 'JLCPCB Part #'])
    for r in rows:
        refs = [x for x in r['Designator'].split(',') if x not in HAND]
        if refs and r['LCSC']:
            w.writerow([r['Value'], ','.join(refs), r['Footprint'].split(':')[1], r['LCSC']])
with open(os.path.join(FAB, 'esl-led6-revA-CPL-JLCPCB.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
    for r in csv.DictReader(open(os.path.join(FAB, 'pos_kicad.csv'))):
        if r['Ref'] in HAND or r['Ref'].startswith(('TP', 'P', 'H')): continue
        w.writerow([r['Ref'], '%.3fmm' % float(r['PosX']), '%.3fmm' % float(r['PosY']),
                    'Top' if r['Side'] == 'top' else 'Bottom', '%g' % float(r['Rot'])])
with open(os.path.join(FAB, 'esl-led6-revA-hand-assembly.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Designator', 'Qty per board', 'Part', 'LCSC', 'When', 'How'])
    w.writerow(['J2,J3,J4,J5', 4, '1x6 female header 2.54 mm, 8.5 mm (BOOMELE 2.54-1*6P)', 'C40877', 'Prototype only',
                'Front side, in the two 6-hole rows of each display. Solder from the back, trim tails to 1.5 mm.'])
    w.writerow(['DS1,DS2', 2, 'SP410561N 0.56in 3-digit red LED, common anode (ARKLED)', 'C98924', 'Always',
                'Prototype: plug into the sockets. Production: solder directly. Decimal points at the bottom right (pin 1 = square pad).'])
print('JLCPCB BOM, CPL and hand-assembly list written')
