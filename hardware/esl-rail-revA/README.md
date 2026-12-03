# ESL-RAIL Rev A: shelf contact rail strip

> **Superseded on 3 Dec 2026 by [Rev B](../esl-rail-revB/README.md) (16 mm strip, 3.2 mm lanes on 5 mm pitch, 300 mm)**, for the POC brief rev 2. Kept for reference; order Rev B.

The copper "track" that runs along the shelf edge. Labels click on anywhere and slide along it; their 3 spring pins press on the 3 gold lanes. This is the **prototype rail**: a long, thin PCB that slides into a standard plastic price channel. Production would use an extruded plastic profile with brass strips pressed in (see [the wiring page](../../docs/reports/2026-12-01-slide-anywhere-wiring.html)).

| Check | Result |
|---|---|
| Electrical rules check (ERC) | ✅ 0 |
| Design rules check (DRC) | ✅ 0 |
| Board vs schematic | ✅ 0 differences |

![Rail strip](fab/render/esl-rail-3d.png)

## What it is
- **Board:** 500 × 12 mm, 1.6 mm thick, 2 layers, **ENIG (gold)**. The length is a setting: `RAIL_LEN=300 ./build.sh` makes a 300 mm strip.
- **Front, top to bottom:**
  - **+12 V** lane, centre 2 mm from the top edge.
  - **GND** lane, centre 6 mm.
  - **DATA** lane, centre 10 mm.
  - Each lane is 2.4 mm wide with the solder mask opened along its whole length, on a 4.0 mm pitch. This matches the spring pins on the e-paper label ([ESL-EPD Rev A](../esl-epd-revA/README.md)).
- **Both ends:** 3 plated holes (1.0 mm) on the lane centres, 3 mm from the end.
  - **Feed end:** solder the 3 wires from the main box port here: +12V, GND, DATA.
  - **Joining:** a short 3-wire jumper links one strip to the next.
- **No parts.** Nothing to assemble; order the bare board.

## Order from JLCPCB
1. Upload `fab/esl-rail-revA-gerbers.zip`.
2. Set the options:
   - **Layers:** 2. **Thickness:** 1.6 mm.
   - **Surface finish: ENIG.** Required: the spring pins slide on the gold.
   - **Remove order number:** "Specify a location". The `JLCJLCJLCJLC` text is on the back.
3. **Long boards:** JLCPCB prices strips over 100 mm differently. Get the quote for 500 mm and also for 300 mm. Two 300 mm strips per shelf may cost less.

## Notes
- **Wear:** ENIG gold is thin (about 0.05 µm). It's fine for prototypes and for labels that move now and then. For thousands of moves, production should use the extruded rail with brass or phosphor-bronze strips, or ask for hard gold.
- **Current:** each lane carries well under 0.5 A on an e-paper shelf (about 20 labels, a few mA each while refreshing).
- **Polarity:** if a label is forced on upside down, its +12 V pin lands on DATA and its DATA pin on +12 V. The label survives that (see the label README). The plastic channel and label case should be keyed so it can't happen.

## Rebuild
```bash
hardware/esl-rail-revA/build.sh
```
All the data is in `scripts/design.py`. The shared generator is in [`hardware/common/`](../common/kgen.py). Don't edit the KiCad files by hand.
