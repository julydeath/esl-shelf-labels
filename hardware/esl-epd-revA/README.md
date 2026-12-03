# ESL-EPD Rev A: e-paper shelf label PCB

> **Superseded on 3 Dec 2026 by [Rev B](../esl-epd-revB/README.md) (locate light, 5 mm contacts, SOT-323 booster switch, 2.13" only)**, for the POC brief rev 2. Kept for reference; order Rev B.

One PCB for every raw 2.13" to 2.9" e-paper panel with the standard 24-pin flat cable (SSD1680 family). It clicks onto the shelf rail ([ESL-RAIL](../esl-rail-revA/README.md)) and is run by the main box ([ESL-BOX](../esl-box-revA/README.md)). The system overview, costs and power are in [docs/EPAPER-SYSTEM.md](../../docs/EPAPER-SYSTEM.md).

| Check | Result |
|---|---|
| Schematic netlist vs `scripts/design.py` | ✅ identical: 101 pins on 28 nets |
| Electrical rules check (ERC) | ✅ 0 |
| Design rules check (DRC) | ✅ 0 |
| Unrouted connections | ✅ 0 |
| Board vs schematic | ✅ 0 differences |
| Parts per label | **$0.80** at 1,000 ([PARTS.md](PARTS.md)); the panel is extra |

![Back of the label](fab/render/esl-epd-3d.png)

## The board
- **Size:** 56 × 27 mm, **1.0 mm** thick, 2 layers, ENIG (gold).
- **Front:** bare, no parts. The panel is taped here with thin double-sided foam tape.
- **Back (rail side), all parts here, so it's one-sided machine assembly:**
  - **J1**, the panel connector, at the right edge. "PANEL PIN 1" is marked at the top.
  - **E-paper booster**, top right: the circuit that makes the panel's ±15-20 V from 3.3 V.
  - **P1-P3**, 3 spring pins in the middle, 4 mm apart: **+12 V (top), GND, DATA (bottom)**.
  - **Power input and 3.3 V regulator**, top left.
  - **MCU** (CH32V003) on the left.
  - **Test pads TP1-TP4** at the left edge, 2.54 mm apart, for a pogo programming jig: SWIO, +3V3, GND, NRST.
  - **Solder jumpers ID0 and ID1**, bottom left: the panel size code.
- **Tallest parts:** spring pins 5.0 mm (they compress about 1 mm on the rail), inductor 3.0 mm, connector 2.0 mm.

## How the panel goes on
1. Lay the panel face down. Its flat cable points left, with pin 1 at the top (front view).
2. Tape the PCB's **front** onto the back of the panel. The **connector edge goes against the cable edge**, and the PCB sits in the middle of the panel's height.
3. Fold the cable **180° round the PCB edge** onto the back. Bend it 1.0-1.5 mm from the glass, and never at the chip on the glass.
4. Slide it into J1 with the gold contacts facing **away** from the PCB, then push the lock closed.

Because the cable wraps round the edge, **panel pin k lands on connector contact 25 − k**. The schematic is wired that way, and its connector pins are labelled "P1 NC … P24 VCOM" by panel pin.

**Connector contact side:** J1 is the top-contact AFC07-S24ECC-00 (LCSC C11092), which suits the wrap. If a panel's gold contacts turn out to face the other way, fit the bottom-contact twin **AFC07-S24FCC-00 (LCSC C11057)**. It uses the same footprint. **Check this with the first real panel before ordering more than 10 boards.**

## Panel size code (solder jumpers)
| ID1 | ID0 | Panel |
|---|---|---|
| open | open | 2.13" 250×122 (GDEY0213B74 / GDEM0213B74WT) |
| open | closed | 2.66" 296×152 (GDEY0266T90) |
| closed | open | 2.9" 296×128 (GDEY029T94) |
| closed | closed | Other: set by the main box (2.7" GDEY027T91, 2.9" GDEY029T71H) |

This table is the plan for the firmware, which isn't written yet.

## Circuit, in short
- **Power:** P1 +12 V → **F1** 50 mA resettable fuse → **D1** 15 V surge clamp → **D2** wrong-way diode → **U2** HT7533-1 (30 V in, 3.3 V out, 2.5 µA idle).
- **DATA:** P3 → **D3** surge clamp → **Q2** (AO3400A, gate at 3.3 V) → MCU pin PD5, with a 10 k pull-up. Q2 is a level shifter: a low passes in both directions, but 12 V on DATA (label forced on upside down) stays on the far side. It draws nothing when idle.
- **MCU (CH32V003F4P6):**
  - PD5 is the single-wire half-duplex UART on the bus.
  - SPI to the panel: PC5 SCK, PC6 SDA, PC4 CS, PC3 D/C, PC2 RES, PC1 BUSY.
  - PA1 and PA2 read the ID jumpers.
  - PD1 is SWIO (programming), PD7 is NRST.
  - The CH32V006F8P6 (8 KB RAM, 62 KB flash) has exactly the same pin-out and can replace it when it's back in stock.
- **Booster:** the panel datasheet's reference circuit. Part names are in [PARTS.md](PARTS.md).
  - **L1** 47 µH inductor; **Q1** AO3400A switch, driven by the panel's GDR pin.
  - **R2** 2.2 Ω current sense on RESE; **R1** 1 MΩ keeps the switch off.
  - **D6** makes +20 V (PREVGH); **C3, D4, D5** are the charge pump that makes −20 V (PREVGL).
  - 1 µF capacitors on VSH2, VCI, VDD, VSH1, VGH, VSL, VGL and VCOM.
  - **BS1 to ground** selects 4-wire SPI.
- **Older UC8151 panels** (now end of life) need 0.47 Ω instead of 2.2 Ω and 10 µH. Rev A doesn't support them.

## Order from JLCPCB
1. **Gerbers:** upload `fab/esl-epd-revA-gerbers.zip`.
2. **PCB options:**
   - 2 layers, **1.0 mm thick**, **ENIG**.
   - Remove order number: "Specify a location". The `JLCJLCJLCJLC` text is on the back.
3. **Assembly:**
   - PCB Assembly, **assembly side: Bottom**.
   - Upload `fab/esl-epd-revA-BOM-JLCPCB.csv` and `fab/esl-epd-revA-CPL-JLCPCB.csv`.
4. **Check the placement preview against `fab/esl-epd-revA-assembly-back.pdf`:**
   - **U1** pin 1 is top-left.
   - **J1** contacts face the board's middle, and its slot faces the right edge.
   - **Q1, Q2** (SOT-23) and **U2** (SOT-89) match the drawing.
   - **D1-D6:** the band is the cathode.
5. **Programming:** a WCH-LinkE on TP1 SWIO, TP3 GND and TP2 3V3, with 3.3 V from the LinkE or 12 V on the spring pins.

## Files
| File | For |
|---|---|
| `fab/esl-epd-revA-gerbers.zip` | PCB maker |
| `fab/esl-epd-revA-BOM-JLCPCB.csv`, `-CPL-JLCPCB.csv` | JLCPCB assembly |
| `fab/esl-epd-revA-BOM-priced.csv`, [PARTS.md](PARTS.md) | Every part with its purpose and price |
| `fab/esl-epd-revA-schematic.pdf` | Schematic |
| `fab/esl-epd-revA-assembly-back.pdf` | Where each part goes (back) |
| `fab/esl-epd-revA.step` | 3D model, for designing the case |
| `fab/render/` | Pictures |

## Rebuild
```bash
hardware/esl-epd-revA/build.sh
```
- **What it does:** generates the schematic and board from `scripts/design.py`, autoroutes, pours ground, runs ERC/DRC (it stops unless both are zero) and exports everything above.
- **What it needs:** KiCad 10, Freerouting 2.5.0 jar and Java 25+. The shared generator is [`hardware/common/kgen.py`](../common/kgen.py).
- **Don't edit the KiCad files by hand.**

## Still to check on the first boards
- Cable wrap and contact side with a real 2.13" and 2.9" panel (see above).
- Booster voltages with the panel refreshing: PREVGH about +20 V, PREVGL about −20 V.
- Idle current at 12 V: target under 20 µA.
- Spring-pin contact on the rail strip, label sliding.
- DATA over a 9 m rail with 30+ labels.
