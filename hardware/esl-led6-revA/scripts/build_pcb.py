#!/usr/bin/env python3
"""Builds the unrouted ESL-LED6 board in KiCad and exports it for the autorouter.

Run with KiCad's Python (pcbnew module):
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 \
      hardware/esl-led6-revA/scripts/build_pcb.py

Writes lib/esl.pretty (custom footprints), esl-led6.kicad_pcb (placed, nets assigned, no tracks)
and route/esl-led6.dsn. Every back-side part is turned until pin 1 sits where the Rev A drawings
say; the script stops with an error if a part cannot be oriented that way.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D
import pcbnew as P

KFP = '/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints'
FPDIR = os.path.join(D.PROJ, 'lib', 'esl.pretty')
os.makedirs(FPDIR, exist_ok=True)
os.makedirs(os.path.join(D.PROJ, 'route'), exist_ok=True)
W, H = D.BOARD['w'], D.BOARD['h']
mm = P.FromMM
def V(x, y): return P.VECTOR2I(mm(x), mm(y))

# ------------------------------------------------------------------ custom footprints
def write_fp(name, body):
    open(os.path.join(FPDIR, name + '.kicad_mod'), 'w').write(body)

pads = []
for n in range(1, 13):
    x = -6.35 + ((n - 1) if n <= 6 else (12 - n)) * 2.54
    y = 7.62 if n <= 6 else -7.62
    shape = 'rect' if n == 1 else 'circle'
    pads.append('  (pad "%d" thru_hole %s (at %.2f %.2f) (size 1.7 1.7) (drill 1.0) (layers "*.Cu" "*.Mask") (remove_unused_layers no))' % (n, shape, x, y))
write_fp('SP410561N_THT', '''(footprint "SP410561N_THT"
  (version 20241229) (generator "esl_build") (generator_version "1.0") (layer "F.Cu")
  (descr "ARKLED SP410561N 0.56in 3-digit 7-segment LED, common anode. 12 positions 2.54 mm, rows 15.24 mm, body 37.6 x 19.0 x 8.0 mm (datasheet LCSC C98924). Pin 6 has no lead; its hole is kept for the 1x6 socket used on prototypes.")
  (tags "7-segment LED display 0.56in 3 digit")
  (property "Reference" "REF**" (at 0 -10.6 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
  (property "Value" "SP410561N" (at 0 10.6 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
  (attr through_hole)
  (fp_rect (start -18.8 -9.5) (end 18.8 9.5) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))
  (fp_rect (start -18.75 -9.5) (end 18.75 9.5) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))
  (fp_line (start -8.0 9.3) (end -8.0 8.4) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_text user "1" (at -6.35 5.9 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))
  (fp_text user "DP bottom right" (at 0 0 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
%s
)
''' % '\n'.join(pads))
write_fp('ContactPad_3x6mm', '''(footprint "ContactPad_3x6mm"
  (version 20241229) (generator "esl_build") (generator_version "1.0") (layer "F.Cu")
  (descr "Gold (ENIG) contact pad 3.0 x 6.0 mm for a spring pin. No solder paste. 0.25 mm copper clearance.")
  (tags "contact pad pogo")
  (property "Reference" "REF**" (at 0 -4.0 0) (layer "F.SilkS") (hide yes) (effects (font (size 0.8 0.8) (thickness 0.12))))
  (property "Value" "Contact" (at 0 4.0 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))
  (attr smd exclude_from_pos_files exclude_from_bom)
  (fp_rect (start -1.75 -3.25) (end 1.75 3.25) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))
  (pad "1" smd roundrect (at 0 0) (size 3 6) (layers "F.Cu" "F.Mask") (roundrect_rratio 0.13) (clearance 0.25))
)
''')

for d in (3.0, 2.2):
    write_fp('KeyHole_%.1fmm' % d, '''(footprint "KeyHole_%.1fmm"
  (version 20241229) (generator "esl_build") (generator_version "1.0") (layer "F.Cu")
  (descr "Non-plated key hole %.1f mm for the tap alignment peg. Courtyard = hole + 0.25 mm.")
  (property "Reference" "REF**" (at 0 -2.4 0) (layer "F.SilkS") (hide yes) (effects (font (size 0.8 0.8) (thickness 0.12))))
  (property "Value" "Key hole" (at 0 2.4 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))
  (attr exclude_from_pos_files exclude_from_bom)
  (fp_circle (center 0 0) (end %.3f 0) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))
  (pad "" np_thru_hole circle (at 0 0) (size %.1f %.1f) (drill %.1f) (layers "*.Cu" "*.Mask"))
)
''' % (d, d, d / 2 + 0.25, d, d, d))

# ------------------------------------------------------------------ board
pcb_path = os.path.join(D.PROJ, D.NAME + '.kicad_pcb')
board = P.NewBoard(pcb_path)
board.SetCopperLayerCount(2)
ds = board.GetDesignSettings()
try:
    ds.GetStackupDescriptor().SetFinish('ENIG')
except Exception:
    pass

# outline: 86 x 25 mm, corner radius 1 mm
r = D.BOARD['corner']
def seg(x1, y1, x2, y2):
    s = P.PCB_SHAPE(board, P.SHAPE_T_SEGMENT); s.SetLayer(P.Edge_Cuts); s.SetWidth(mm(0.1))
    s.SetStart(V(x1, y1)); s.SetEnd(V(x2, y2)); board.Add(s)
def arc(cx, cy, sx, sy, ex, ey):
    import math
    s = P.PCB_SHAPE(board, P.SHAPE_T_ARC); s.SetLayer(P.Edge_Cuts); s.SetWidth(mm(0.1))
    a1 = math.atan2(sy - cy, sx - cx); a2 = math.atan2(ey - cy, ex - cx)
    am = (a1 + a2) / 2
    if abs(a2 - a1) > math.pi: am += math.pi
    s.SetArcGeometry(V(sx, sy), V(cx + r * math.cos(am), cy + r * math.sin(am)), V(ex, ey)); board.Add(s)
seg(r, 0, W - r, 0); seg(W, r, W, H - r); seg(W - r, H, r, H); seg(0, H - r, 0, r)
arc(W - r, r, W - r, 0, W, r); arc(W - r, H - r, W, H - r, W - r, H); arc(r, H - r, r, H, 0, H - r); arc(r, r, 0, r, r, 0)

# nets
netfile = os.path.join(D.PROJ, 'fab', 'netlist.net')
if not os.path.exists(netfile):
    raise SystemExit('run build_sch.py and export fab/netlist.net first (see build.sh)')
nets = D.kicad_netlist(netfile)
netinfo = {}
for name in sorted(set(nets.values())):
    if name == 'NC': continue
    ni = P.NETINFO_ITEM(board, name); board.Add(ni); netinfo[name] = ni

# ------------------------------------------------------------------ footprints
def load_fp(fpid):
    lib, name = fpid.split(':')
    path = FPDIR if lib == 'esl' else os.path.join(KFP, lib + '.pretty')
    fp = P.FootprintLoad(path, name)
    if fp is None: raise RuntimeError('footprint not found: ' + fpid)
    return fp

def back_view(fp, num):
    """Pad position as seen from the back (x mirrored)."""
    for pd in fp.Pads():
        if pd.GetNumber() == num:
            p = pd.GetPosition(); return (W - P.ToMM(p.x), P.ToMM(p.y))
    raise KeyError(num)

def near(a, b, tol=0.05): return abs(a - b) < tol

def orient_ok(ref, fp, part):
    if part['side'] == 'F' or ref.startswith(('TP', 'P', 'H')):
        return True
    cx, cy = part['x'], part['y']
    q = lambda n: back_view(fp, n)
    if ref == 'U1':   # rot 0: pins 1-10 along the bottom, pin 1 at the left
        (x1, y1), (x2, y2) = q('1'), q('2'); return y1 > cy and near(y1, y2) and x2 > x1
    if ref == 'U2':   # rot 90: pins 1-10 on the right side, pin 1 at the bottom
        (x1, y1), (x2, y2) = q('1'), q('2'); return x1 > cx and near(x1, x2) and y2 < y1
    if ref == 'U3':   # leads down, tab up, IN (1) left, OUT (3) right
        (x1, y1), (x2, y2), (x3, y3) = q('1'), q('2'), q('3'); return y2 < y1 and near(y1, y3) and x1 < x3
    if ref in ('D1', 'D2'):   # vertical, cathode (pad 1) at the top
        (x1, y1), (x2, y2) = q('1'), q('2'); return near(x1, x2) and y1 < y2
    if ref == 'D3':   # pin 3 at the top, pins 1 and 2 at the bottom, pin 1 left
        (x1, y1), (x2, y2), (x3, y3) = q('1'), q('2'), q('3'); return y3 < y1 and near(y1, y2) and x1 < x2
    # two-pad parts: 0 = horizontal (pad 1 left), 90 = vertical (pad 1 top)
    (x1, y1), (x2, y2) = q('1'), q('2')
    return (near(y1, y2) and x1 < x2) if part['rot'] == 0 else (near(x1, x2) and y1 < y2)

REF_POS = {'U3': (12.6, 5.2), 'D1': (4.0, 15.6), 'U1': (62.3, 6.4), 'U2': (76.5, 12.5),
           'C4': (76.5, 23.2), 'C6': (59.6, 17.8), 'D3': (57.0, 15.4)}

parts = D.board_parts()
for ref in sorted(parts):
    part = parts[ref]
    fp = load_fp(part['footprint'])
    fp.SetReference(ref)
    fp.SetValue('SMAJ15A' if ref == 'D2' else ('Key hole' if ref.startswith('H') else part['value']))
    fp.SetFPIDAsString(part['footprint'])
    fp.SetPath(P.KIID_PATH('/' + D.uid('sym', ref)))
    if D.DATASHEETS.get(ref): fp.SetField('Datasheet', D.DATASHEETS[ref])
    fp.SetField('Description', part['note'])
    for k, v in (('LCSC', part['lcsc']), ('MPN', part['mpn']), ('Manufacturer', part['maker'])):
        if v:
            fp.SetField(k, v)
            fld = fp.GetField(k)
            if fld is not None:
                fld.SetVisible(False)
    board.Add(fp)
    x = D.front_x(part); y = part['y']
    fp.SetPosition(V(x, y))
    if part['side'] == 'B':
        fp.Flip(V(x, y), P.FLIP_DIRECTION_LEFT_RIGHT)
    ok = False
    for ang in (0, 90, 180, 270):
        fp.SetOrientationDegrees(ang)
        if orient_ok(ref, fp, part):
            ok = True; break
    if not ok:
        raise SystemExit('cannot orient %s as the drawings require' % ref)
    for pd in fp.Pads():
        net = nets.get((ref, pd.GetNumber()))
        if net and net != 'NC':
            pd.SetNet(netinfo[net])
    # small reference text on the back
    rt = fp.Reference()
    if part['side'] == 'B':
        rt.SetTextSize(V(0.8, 0.8)); rt.SetTextThickness(mm(0.12))
        if ref in REF_POS:   # hand-placed so labels don't overlap pads or each other (back-view mm)
            bx, by = REF_POS[ref]
            rt.SetPosition(V(W - bx, by)); rt.SetTextAngle(P.EDA_ANGLE(0, P.DEGREES_T))

# ------------------------------------------------------------------ silkscreen and drawings
def text(s, x, y, layer, size=1.0, mirror=False):
    t = P.PCB_TEXT(board); t.SetText(s); t.SetPosition(V(x, y)); t.SetLayer(layer)
    t.SetTextSize(V(size, size)); t.SetTextThickness(mm(max(0.12, size * 0.15))); t.SetMirrored(mirror); board.Add(t)
text('ESL-LED6 Rev A', W - 43.0, 23.6, P.B_SilkS, 0.9, True)
text('JLCJLCJLCJLC', W - 43.0, 1.6, P.B_SilkS, 0.8, True)   # tells JLCPCB where to print its order number
for ref, net, xb, yb, w, h in D.CONTACTS:
    text('+12V' if net == '+12V_IN' else net, W - xb, yb + h / 2 + 1.0, P.B_SilkS, 0.8, True)
# keep-out for the tap (drawing only; parts are already placed outside it)
kx1, ky1, kx2, ky2 = D.KEEPOUT_BACK
k = P.PCB_SHAPE(board, P.SHAPE_T_RECT); k.SetLayer(P.Dwgs_User); k.SetWidth(mm(0.15))
k.SetStart(V(W - kx2, ky1)); k.SetEnd(V(W - kx1, ky2)); board.Add(k)
text('TAP KEEP-OUT (back)', W - (kx1 + kx2) / 2, ky1 - 0.8, P.Dwgs_User, 0.8)

P.SaveBoard(pcb_path, board)
dsn = os.path.join(D.PROJ, 'route', D.NAME + '.dsn')
if not P.ExportSpecctraDSN(board, dsn):
    raise SystemExit('DSN export failed')
print('board saved: %d footprints, %d nets; DSN: %s' % (len(board.GetFootprints()), len(netinfo), os.path.relpath(dsn, D.REPO)))
for ref in ('U1', 'U2', 'U3', 'D1', 'D2', 'D3'):
    fp = board.FindFootprintByReference(ref)
    print('  %s on %s, angle %s' % (ref, 'back' if fp.IsFlipped() else 'front', fp.GetOrientationDegrees()))
