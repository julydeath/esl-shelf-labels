#!/usr/bin/env python3
"""Imports the autorouter's tracks (route/esl-led6.ses), adds the GND copper pours on both
layers, fills them and saves the board. Run with KiCad's Python (see build.sh)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D
import pcbnew as P

pcb = os.path.join(D.PROJ, D.NAME + '.kicad_pcb')
board = P.LoadBoard(pcb)
ses = os.path.join(D.PROJ, 'route', D.NAME + '.ses')
if not P.ImportSpecctraSES(board, ses):
    raise SystemExit('SES import failed')
W, H = D.BOARD['w'], D.BOARD['h']
gnd = board.FindNet('GND')
for layer in (P.F_Cu, P.B_Cu):
    z = P.ZONE(board)
    z.SetLayer(layer); z.SetNet(gnd); z.SetIsFilled(False)
    z.SetLocalClearance(P.FromMM(0.3)); z.SetMinThickness(P.FromMM(0.25))
    z.SetPadConnection(P.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(P.FromMM(0.3)); z.SetThermalReliefSpokeWidth(P.FromMM(0.4))
    z.SetZoneName('GND_' + ('F' if layer == P.F_Cu else 'B'))
    ol = z.Outline(); ol.NewOutline()
    for x, y in ((0.2, 0.2), (W - 0.2, 0.2), (W - 0.2, H - 0.2), (0.2, H - 0.2)):
        ol.Append(P.FromMM(x), P.FromMM(y))
    board.Add(z)
P.ZONE_FILLER(board).Fill(board.Zones())
P.SaveBoard(pcb, board)
tracks = [t for t in board.GetTracks() if t.GetClass() == 'PCB_TRACK']
vias = [t for t in board.GetTracks() if t.GetClass() == 'PCB_VIA']
print('routed board saved: %d track segments, %d vias, %d zones' % (len(tracks), len(vias), len(board.Zones())))
