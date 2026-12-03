"""ESL-RAIL Rev B: shelf-edge contact rail strip (prototype) to the POC brief rev 2 (section 6.1), all data for the KiCad build.

Rev B: 16 mm high, lanes 3.2 mm wide on a 5.00 mm pitch (brief: 15-20 mm strip, tracks >= 3 mm, 5.00 mm contact pitch),
300 mm sections (brief: about 30 cm). Order one batch in ENIG (gold) and one in HASL (tin) for the wear test (config C7):
the finish is an order option, the files are the same.

A long thin PCB with 3 exposed gold (ENIG) copper lanes on the front: +12 V (top), GND (middle), DATA (bottom).
It sits in a plastic price channel on the shelf edge. Each label's 3 spring pins (stacked top to bottom,
5.00 mm apart) press on the lanes anywhere along the strip, so labels slide anywhere.
Both ends have 3 plated holes on the lane centres: solder the feed wires from the main box, or a short
3-wire jumper to the next strip. No parts to assemble.

Length: RAIL_LEN mm (default 300). Change it with:  RAIL_LEN=500 hardware/esl-rail-revB/build.sh
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'common'))
from kgen import part, box_symbol, fp_header

NAME = 'esl-rail'
REV = 'B'
TITLE = 'ESL-RAIL shelf contact rail strip'
DATE = '2026-12-03'
SHEET = 'A4'
INR = 88
PRICE_NOTE = 'no parts; the strip is bare PCB (ENIG)'
ROUTE = False
HIDE_REFS = True

L = float(os.environ.get('RAIL_LEN', '300'))
BOARD = dict(w=L, h=16.0, corner=0.5, thickness=1.6, finish='ENIG or HASL (order one of each)')
LANES = [('+12V', 3.0), ('GND', 8.0), ('DATA', 13.0)]     # (net, centre y mm), as seen from the front
LANE_W = 3.2                                              # copper lane width; 1.8 mm gaps
END = 3.0                                                 # hole centre from each end

SYMBOLS = {'RailEnd': box_symbol('RailEnd', 'J', 'RailEnd', 'esl:RailEnd_3holes', '',
                                 '3 plated holes on the lane centres: feed wires or a jumper to the next strip',
                                 right=[('P', '1', '+12V'), ('P', '2', 'GND'), ('P', '3', 'DATA')])}

pads = '\n'.join('  (pad "%d" thru_hole circle (at 0 %.2f) (size 2.4 2.4) (drill 1.2) (layers "*.Cu" "*.Mask"))' % (i + 1, y - 8.0)
                 for i, (_, y) in enumerate(LANES))
FOOTPRINTS = {'RailEnd_3holes': fp_header('RailEnd_3holes', '3 plated holes 1.2 mm on 5.0 mm pitch, rail lane centres', 'rail', 'through_hole') +
              '  (fp_rect (start -1.5 -6.5) (end 1.5 6.5) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))\n' + pads + '\n)\n'}

PARTS = [
    part('J1', 'esl:RailEnd', 'esl:RailEnd_3holes', 'Feed end', side='F', x=END, y=8.0, rot=0, bom=False, jlc=False,
         purpose='Left end: feed wires from the main box, or jumper to the previous strip'),
    part('J2', 'esl:RailEnd', 'esl:RailEnd_3holes', 'Far end', side='F', x=L - END, y=8.0, rot=0, bom=False, jlc=False,
         purpose='Right end: jumper to the next strip'),
]
CONN = [(net, 'J1.%d J2.%d' % (i + 1, i + 1)) for i, (net, _) in enumerate(LANES)]

# the lanes: straight copper from hole to hole, solder mask opened along their whole length
TRACKS = [(net, 'F.Cu', LANE_W, [(END, y), (L - END, y)]) for net, y in LANES]
RECTS = [('F.Mask', 0.9, y - LANE_W / 2, L - 0.9, y + LANE_W / 2, False) for _, y in LANES]
TEXTS = [('ESL-RAIL Rev B  %d mm  front: +12V (top) / GND / DATA (bottom)  JLCJLCJLCJLC' % L, L / 2, 8.0, 'B.SilkS', 1.2)]
for i, (net, y) in enumerate(LANES):
    TEXTS += [(net, 9.0, y + 0.5, 'B.SilkS', 1.0), (net, L - 9.0, y + 0.5, 'B.SilkS', 1.0)]
ZONES = []
NOTES = ['ESL-RAIL Rev B: shelf contact rail, %d x 16 mm, 1.6 mm, 2 layers, ENIG or HASL. Lanes 3.2 mm on 5.0 mm pitch, mask open.' % L,
         'Front, top to bottom: +12V, GND, DATA. Labels press 3 spring pins on the lanes anywhere along the strip.',
         'Ends: 3 plated holes 1.2 mm on the lane centres for the feed wires or a jumper to the next strip.']
GROUPS = ['']
DEFAULT_TRACK = 0.25; CLEARANCE = 0.2; MIN_TRACK = 0.15; VIA = (0.6, 0.3)
NETCLASSES = [('Lane', LANE_W, [n for n, _ in LANES])]
COST_NOTES = ['The rail has no parts. Its cost is the bare PCB: see hardware/esl-rail-revB/README.md.']
