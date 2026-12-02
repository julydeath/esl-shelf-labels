#!/usr/bin/env python3
"""Builds the placed (unrouted) board from design.py and exports it for the autorouter.

Run with KiCad's Python:  <kicad python> hardware/common/pcb.py hardware/<board>
Writes lib/esl.pretty, <name>.kicad_pcb and route/<name>.dsn. Parts with an `orient` spec are turned until
their pads match it (pin 1 where the drawings say); the script stops if one cannot be oriented.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kgen
import pcbnew as P

d = kgen.load_design(sys.argv[1])
kgen.write_footprints(d)
os.makedirs(os.path.join(d.PROJ, 'route'), exist_ok=True)
FPDIR = os.path.join(d.PROJ, 'lib', 'esl.pretty')
W, H = d.BOARD['w'], d.BOARD['h']
mm = P.FromMM
def V(x, y): return P.VECTOR2I(mm(x), mm(y))
def bx(x, side): return x if side == 'F' else W - x          # view x -> board x

pcb_path = os.path.join(d.PROJ, d.NAME + '.kicad_pcb')
board = P.NewBoard(pcb_path)
board.SetCopperLayerCount(2)
ds = board.GetDesignSettings()
ds.SetBoardThickness(mm(d.BOARD.get('thickness', 1.6)))
try:
    ds.GetStackupDescriptor().SetFinish(d.BOARD.get('finish', 'ENIG'))
except Exception:
    pass

# ------------------------------------------------------------------ outline (rounded rectangle)
r = d.BOARD.get('corner', 1.0)
def seg(x1, y1, x2, y2):
    s = P.PCB_SHAPE(board, P.SHAPE_T_SEGMENT); s.SetLayer(P.Edge_Cuts); s.SetWidth(mm(0.1))
    s.SetStart(V(x1, y1)); s.SetEnd(V(x2, y2)); board.Add(s)
def arc(cx, cy, sx, sy, ex, ey):
    s = P.PCB_SHAPE(board, P.SHAPE_T_ARC); s.SetLayer(P.Edge_Cuts); s.SetWidth(mm(0.1))
    a1 = math.atan2(sy - cy, sx - cx); a2 = math.atan2(ey - cy, ex - cx)
    am = (a1 + a2) / 2
    if abs(a2 - a1) > math.pi: am += math.pi
    s.SetArcGeometry(V(sx, sy), V(cx + r * math.cos(am), cy + r * math.sin(am)), V(ex, ey)); board.Add(s)
if r > 0:
    seg(r, 0, W - r, 0); seg(W, r, W, H - r); seg(W - r, H, r, H); seg(0, H - r, 0, r)
    arc(W - r, r, W - r, 0, W, r); arc(W - r, H - r, W, H - r, W - r, H); arc(r, H - r, r, H, 0, H - r); arc(r, r, 0, r, r, 0)
else:
    seg(0, 0, W, 0); seg(W, 0, W, H); seg(W, H, 0, H); seg(0, H, 0, 0)

# ------------------------------------------------------------------ nets (names exactly as KiCad exported them)
netfile = os.path.join(d.PROJ, 'fab', 'netlist.net')
nets = kgen.kicad_netlist(netfile)
netinfo = {}
for name in sorted(set(nets.values())):
    ni = P.NETINFO_ITEM(board, name); board.Add(ni); netinfo[name] = ni

# ------------------------------------------------------------------ footprints
def load_fp(fpid):
    lib, name = fpid.split(':')
    path = FPDIR if lib == 'esl' else os.path.join(kgen.KFP, lib + '.pretty')
    fp = P.FootprintLoad(path, name)
    if fp is None: raise SystemExit('footprint not found: ' + fpid)
    return fp

def view_xy(fp, pad, side):
    for pd in fp.Pads():
        if pd.GetNumber() == pad:
            p = pd.GetPosition(); return (bx(P.ToMM(p.x), side), P.ToMM(p.y))
    raise SystemExit('%s has no pad %s' % (fp.GetReference(), pad))

def orient_ok(fp, part):
    a, b, direction, quad = (tuple(part['orient']) + (None,))[:4]
    (xa, ya), (xb, yb) = view_xy(fp, a, part['side']), view_xy(fp, b, part['side'])
    dx, dy = xb - xa, yb - ya
    ok = {'R': dx > 0.05 and abs(dy) < abs(dx), 'L': dx < -0.05 and abs(dy) < abs(dx),
          'D': dy > 0.05 and abs(dx) < abs(dy), 'U': dy < -0.05 and abs(dx) < abs(dy)}[direction]
    if ok and quad:
        cx, cy = part['x'], part['y']
        for q in quad:
            ok = ok and {'T': ya < cy - 0.05, 'B': ya > cy + 0.05, 'L': xa < cx - 0.05, 'R': xa > cx + 0.05}[q]
    return ok

for part in d.PARTS:
    ref = part['ref']
    fp = load_fp(part['fp'])
    fp.SetReference(ref)
    fp.SetValue(part['value'])
    fp.SetFPIDAsString(part['fp'])
    fp.SetPath(P.KIID_PATH('/' + kgen.uid(d, 'sym', ref)))
    fp.SetField('Datasheet', part['ds'] or '~')
    fp.SetField('Description', part['desc'])
    for k, v in (('LCSC', part['lcsc']), ('MPN', part['mpn']), ('Manufacturer', part['maker'])):
        if v and part['lcsc']:
            fp.SetField(k, v)
            f = fp.GetField(k)
            if f is not None: f.SetVisible(False)
    fp.SetExcludedFromBOM(not part['bom'])
    if ref in getattr(d, 'SOLID_ZONE', ()):
        fp.SetLocalZoneConnection(P.ZONE_CONNECTION_FULL)   # e.g. connector shells: solid to the ground pour
    board.Add(fp)
    x, y = bx(part['x'], part['side']), part['y']
    fp.SetPosition(V(x, y))
    if part['side'] == 'B':
        fp.Flip(V(x, y), P.FLIP_DIRECTION_LEFT_RIGHT)
    if part['orient']:
        for ang in (0, 90, 180, 270):
            fp.SetOrientationDegrees(ang)
            if orient_ok(fp, part): break
        else:
            raise SystemExit('cannot orient %s as %s' % (ref, part['orient']))
    else:
        fp.SetOrientationDegrees(part['rot'])
    for pd in fp.Pads():
        n = nets.get((ref, pd.GetNumber()))
        if n: pd.SetNet(netinfo[n])
    rt = fp.Reference()
    rt.SetTextSize(V(0.8, 0.8)); rt.SetTextThickness(mm(0.12))
    if getattr(d, 'HIDE_REFS', False):
        rt.SetVisible(False)
    elif part.get('ref_at'):
        rx, ry = part['ref_at']
        rt.SetPosition(V(bx(rx, part['side']), ry)); rt.SetTextAngle(P.EDA_ANGLE(0, P.DEGREES_T))
    vt = fp.Value(); vt.SetVisible(False)

# ------------------------------------------------------------------ silkscreen, drawings, copper extras
LAYER = {'F.SilkS': P.F_SilkS, 'B.SilkS': P.B_SilkS, 'Dwgs.User': P.Dwgs_User, 'F.Fab': P.F_Fab, 'B.Fab': P.B_Fab,
         'F.Cu': P.F_Cu, 'B.Cu': P.B_Cu, 'F.Mask': P.F_Mask, 'B.Mask': P.B_Mask, 'Cmts.User': P.Cmts_User}
for t in getattr(d, 'TEXTS', []):
    s, x, y, layer = t[:4]; size = t[4] if len(t) > 4 else 1.0
    back = layer.startswith('B.')
    tx = P.PCB_TEXT(board); tx.SetText(s); tx.SetPosition(V(W - x if back else x, y)); tx.SetLayer(LAYER[layer])
    tx.SetTextSize(V(size, size)); tx.SetTextThickness(mm(max(0.12, size * 0.15))); tx.SetMirrored(back); board.Add(tx)
for (layer, x1, y1, x2, y2, back_view) in getattr(d, 'RECTS', []):
    s = P.PCB_SHAPE(board, P.SHAPE_T_RECT); s.SetLayer(LAYER[layer]); s.SetWidth(mm(0.12))
    if back_view: x1, x2 = W - x2, W - x1
    s.SetStart(V(x1, y1)); s.SetEnd(V(x2, y2))
    if layer in ('F.Mask', 'B.Mask', 'F.Cu', 'B.Cu'):
        s.SetFilled(True); s.SetWidth(0)
    board.Add(s)
for (net, layer, width, pts) in getattr(d, 'TRACKS', []):      # hand-drawn copper (board coordinates)
    for (x1, y1), (x2, y2) in zip(pts[:-1], pts[1:]):
        tr = P.PCB_TRACK(board); tr.SetStart(V(x1, y1)); tr.SetEnd(V(x2, y2)); tr.SetWidth(mm(width))
        tr.SetLayer(LAYER[layer]); tr.SetNet(netinfo[net]); board.Add(tr)
for k in getattr(d, 'KEEPOUTS', []):                           # rule areas: no copper / no tracks / no vias
    z = P.ZONE(board); z.SetIsRuleArea(True)
    z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowZoneFills(True)
    z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    ls = P.LSET(); [ls.AddLayer(LAYER[l]) for l in k['layers']]; z.SetLayerSet(ls)
    ol = z.Outline(); ol.NewOutline()
    x1, y1, x2, y2 = k['rect']
    for px, py in ((x1, y1), (x2, y1), (x2, y2), (x1, y2)): ol.Append(mm(px), mm(py))
    z.SetZoneName(k.get('name', 'keepout')); board.Add(z)

P.SaveBoard(pcb_path, board)
if getattr(d, 'ROUTE', True):
    dsn = os.path.join(d.PROJ, 'route', d.NAME + '.dsn')
    if not P.ExportSpecctraDSN(board, dsn): raise SystemExit('DSN export failed')
print('board: %d footprints, %d nets' % (len(board.GetFootprints()), len(netinfo)))
print('  orientation: ' + ', '.join('%s %s%d' % (p['ref'], 'B' if p['side'] == 'B' else '', board.FindFootprintByReference(p['ref']).GetOrientationDegrees())
                                    for p in d.PARTS if p['orient'] and p['ref'][0] in 'UQJ'))
