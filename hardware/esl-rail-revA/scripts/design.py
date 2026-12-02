"""ESL-RAIL Rev A: shelf-edge contact rail strip (prototype), all data for the KiCad build.

A long thin PCB with 3 exposed gold (ENIG) copper lanes on the front: +12 V (top), GND (middle), DATA (bottom).
It sits in a plastic price channel on the shelf edge. Each label's 3 spring pins (stacked top to bottom,
4.0 mm apart) press on the lanes anywhere along the strip, so labels slide anywhere.
Both ends have 3 plated holes on the lane centres: solder the feed wires from the main box, or a short
3-wire jumper to the next strip. No parts to assemble.

Length: RAIL_LEN mm (default 500). Change it with:  RAIL_LEN=300 hardware/esl-rail-revA/build.sh
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'common'))
from kgen import part, box_symbol, fp_header

NAME = 'esl-rail'
REV = 'A'
TITLE = 'ESL-RAIL shelf contact rail strip'
DATE = '2026-12-02'
SHEET = 'A4'
INR = 88
PRICE_NOTE = 'no parts; the strip is bare PCB (ENIG)'
ROUTE = False
HIDE_REFS = True

L = float(os.environ.get('RAIL_LEN', '500'))
BOARD = dict(w=L, h=12.0, corner=0.5, thickness=1.6, finish='ENIG')
LANES = [('+12V', 2.0), ('GND', 6.0), ('DATA', 10.0)]     # (net, centre y mm), as seen from the front
LANE_W = 2.4                                              # copper lane width; 1.6 mm gaps
END = 3.0                                                 # hole centre from each end

SYMBOLS = {'RailEnd': box_symbol('RailEnd', 'J', 'RailEnd', 'esl:RailEnd_3holes', '',
                                 '3 plated holes on the lane centres: feed wires or a jumper to the next strip',
                                 right=[('P', '1', '+12V'), ('P', '2', 'GND'), ('P', '3', 'DATA')])}

pads = '\n'.join('  (pad "%d" thru_hole circle (at 0 %.2f) (size 2.0 2.0) (drill 1.0) (layers "*.Cu" "*.Mask"))' % (i + 1, y - 6.0)
                 for i, (_, y) in enumerate(LANES))
FOOTPRINTS = {'RailEnd_3holes': fp_header('RailEnd_3holes', '3 plated holes 1.0 mm on 4.0 mm pitch, rail lane centres', 'rail', 'through_hole') +
              '  (fp_rect (start -1.3 -5.3) (end 1.3 5.3) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))\n' + pads + '\n)\n'}

PARTS = [
    part('J1', 'esl:RailEnd', 'esl:RailEnd_3holes', 'Feed end', side='F', x=END, y=6.0, rot=0, bom=False, jlc=False,
         purpose='Left end: feed wires from the main box, or jumper to the previous strip'),
    part('J2', 'esl:RailEnd', 'esl:RailEnd_3holes', 'Far end', side='F', x=L - END, y=6.0, rot=0, bom=False, jlc=False,
         purpose='Right end: jumper to the next strip'),
]
CONN = [(net, 'J1.%d J2.%d' % (i + 1, i + 1)) for i, (net, _) in enumerate(LANES)]

# the lanes: straight copper from hole to hole, solder mask opened along their whole length
TRACKS = [(net, 'F.Cu', LANE_W, [(END, y), (L - END, y)]) for net, y in LANES]
RECTS = [('F.Mask', 0.9, y - LANE_W / 2, L - 0.9, y + LANE_W / 2, False) for _, y in LANES]
TEXTS = [('ESL-RAIL Rev A  %d mm  front: +12V (top) / GND / DATA (bottom)  JLCJLCJLCJLC' % L, L / 2, 6.0, 'B.SilkS', 1.2)]
for i, (net, y) in enumerate(LANES):
    TEXTS += [(net, 9.0, y + 0.5, 'B.SilkS', 1.0), (net, L - 9.0, y + 0.5, 'B.SilkS', 1.0)]
ZONES = []
NOTES = ['ESL-RAIL Rev A: shelf contact rail, %d x 12 mm, 1.6 mm, 2 layers, ENIG. Lanes 2.4 mm on 4.0 mm pitch, mask open.' % L,
         'Front, top to bottom: +12V, GND, DATA. Labels press 3 spring pins on the lanes anywhere along the strip.',
         'Ends: 3 plated holes 1.0 mm on the lane centres for the feed wires or a jumper to the next strip.']
GROUPS = ['']
DEFAULT_TRACK = 0.25; CLEARANCE = 0.2; MIN_TRACK = 0.15; VIA = (0.6, 0.3)
NETCLASSES = [('Lane', LANE_W, [n for n, _ in LANES])]
COST_NOTES = ['The rail has no parts. Its cost is the bare PCB: see hardware/esl-rail-revA/README.md.']
