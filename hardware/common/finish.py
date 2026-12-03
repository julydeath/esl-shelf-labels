#!/usr/bin/env python3
"""Imports the autorouted tracks (route/<name>.ses) if routed, pours the copper zones from design.ZONES,
fills them and saves. Usage: <kicad python> hardware/common/finish.py hardware/<board>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kgen
import pcbnew as P
d = kgen.load_design(sys.argv[1])
pcb = os.path.join(d.PROJ, d.NAME + '.kicad_pcb')
board = P.LoadBoard(pcb)
ses = os.path.join(d.PROJ, 'route', d.NAME + '.ses')
if getattr(d, 'ROUTE', True) and os.environ.get('SKIP_ROUTE') != '1':
    if not os.path.exists(ses) or not P.ImportSpecctraSES(board, ses):
        raise SystemExit('SES import failed')
W, H = d.BOARD['w'], d.BOARD['h']
# The autorouter sometimes necks a track below the minimum width where it passes a pad. Widen those to the
# minimum; DRC (clearance) then confirms the wider track still fits.
mt = P.FromMM(d.MIN_TRACK)
widened = 0
for t in board.GetTracks():
    if t.GetClass() == 'PCB_TRACK' and t.GetWidth() < mt:
        t.SetWidth(mt); widened += 1
if widened:
    print('widened %d necked-down track segments to %.2f mm' % (widened, d.MIN_TRACK))
for z in getattr(d, 'ZONES', []):
    for layer in z['layers']:
        zone = P.ZONE(board)
        zone.SetLayer({'F.Cu': P.F_Cu, 'B.Cu': P.B_Cu}[layer]); zone.SetNet(board.FindNet(z['net'])); zone.SetIsFilled(False)
        zone.SetLocalClearance(P.FromMM(z.get('clearance', 0.3))); zone.SetMinThickness(P.FromMM(0.25))
        zone.SetPadConnection(P.ZONE_CONNECTION_THT_THERMAL)
        zone.SetThermalReliefGap(P.FromMM(0.3)); zone.SetThermalReliefSpokeWidth(P.FromMM(0.4))
        zone.SetAssignedPriority(z.get('priority', 0))
        zone.SetIslandRemovalMode(P.ISLAND_REMOVAL_MODE_ALWAYS)   # no floating copper islands
        zone.SetZoneName('%s_%s' % (z['net'], layer[0]))
        ol = zone.Outline(); ol.NewOutline()
        x1, y1, x2, y2 = z.get('rect', (0.2, 0.2, W - 0.2, H - 0.2))
        for x, y in ((x1, y1), (x2, y1), (x2, y2), (x1, y2)):
            ol.Append(P.FromMM(x), P.FromMM(y))
        board.Add(zone)
P.ZONE_FILLER(board).Fill(board.Zones())
P.SaveBoard(pcb, board)
tracks = [t for t in board.GetTracks() if t.GetClass() == 'PCB_TRACK']
vias = [t for t in board.GetTracks() if t.GetClass() == 'PCB_VIA']
print('board saved: %d track segments, %d vias, %d zones' % (len(tracks), len(vias), len([z for z in board.Zones() if not z.GetIsRuleArea()])))
