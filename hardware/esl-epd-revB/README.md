# ESL-EPD Rev B: e-paper tag (Tag B) for the POC

The e-paper tag from the POC brief ([docs/POC-BRIEF-rev2.md](../../docs/POC-BRIEF-rev2.md), section 8): a raw **2.13"** black-and-white panel, the rail contacts and a locate light. It replaces [Rev A](../esl-epd-revA/README.md); status of every POC: [docs/POC-PLAN.md](../../docs/POC-PLAN.md).

| Check | Result |
|---|---|
| Schematic netlist vs `scripts/design.py` | ✅ identical |
| ERC / DRC / unrouted / board vs schematic | ✅ 0 / 0 / 0 / 0 |
| Parts per tag | **$0.95** ([PARTS.md](PARTS.md)); the panel is extra |

![Back of the e-paper tag](fab/render/esl-epd-3d.png)

## What changed from Rev A
| | Rev A | Rev B | Why (brief) |
|---|---|---|---|
| Locate light | none | XL-5050RGBC on a front tab past the panel, driven from 12 V (1 k + AO3400A per colour) | Section 9; green and blue need 2.8–3.4 V, so 3.3 V can't light them |
| Board | 56 × 27 mm, any 2.13"–2.9" panel | **68 × 27 mm**: the extra 8 mm is the light's tab | Tag B is 2.13". A bigger panel would cover the light |
| Rail contacts | 4 mm apart, pogo only | **5.00 mm apart**; each pad takes a pogo pin or a stamped spring contact | Section 5, config C6 |
| Booster switch | AO3400A (SOT-23) | **Si1308EDL family (SOT-323)**: TECH PUBLIC clone fitted, Vishay as the reference | Config E5 |
| Fuse | 50 mA | 200 mA | Headroom for the light |
| Regulator | Holtek HT7533-1 | UMW HT7533-1 (same part, $0.026 instead of $0.076) | Section 5 |
| Panel pins | CS PC4, DC PC3, RES PC2, BUSY PC1 | CS PC0, DC PC1, RES PC2, **BUSY PD4** | PC3/PC4 are now the light, the same pins as the LCD tag |

**Don't fit the VBsemi SI1308EDL-VB (LCSC C4355112) that the brief lists as the low-cost option.** It's rated 20 V. The booster's switch node reaches about 20 V, and the panel datasheets ask for at least 30 V. The 30 V low-cost clone is TECH PUBLIC SI1308EDL (C7603347, $0.054). For the E5 comparison, order 2 of the 5 boards with Vishay SI1308EDL-T1-GE3 (C469327) on the same pads.

## The board
- **Front:**
  - Bare under the panel: tape the 2.13" panel there, with its cable at the left edge.
  - The RGB LED sits on the right-hand tab, past the panel.
- **Back:** all SMD parts.

| Part | Where (back) | Notes |
|---|---|---|
| J1, panel connector | Right edge, pin 1 marked at the top | **Panel pin k = connector contact 25 − k**, because the cable wraps 180° round the edge. Top-contact AFC07-S24ECC-00 (C11092); the bottom-contact twin AFC07-S24FCC-00 (C11057) fits the same footprint |
| Booster | Top right | The panel datasheet's reference circuit: 47 µH, Si1308EDL, 3 × MBR0530, 2.2 Ω on RESE, 1 MΩ on GDR, 4.7 µF and 1 µF capacitors |
| P1–P3, rail contacts | Middle, 5 mm apart | +12 V, GND, DATA from the top |
| Power | Top left | Fuse, clamp, wrong-way diode, regulator |
| MCU | Left | CH32V003 |
| ID jumpers | Bottom left | Two, for the panel code |
| Test pads | Bottom left | SWIO, 3V3, GND, NRST, 2.54 mm apart |
| Light switches | Far left, behind the LED | One AO3400A per colour |

- **MCU pins:**

  | MCU pin | Use |
  |---|---|
  | PD5 | Bus, through the AO3400A level shifter |
  | PC5 / PC6 | Panel SCK / SDA |
  | PC0 / PC1 / PC2 / PD4 | Panel CS / D/C / RES / BUSY |
  | PC3 / PC4 / PD2 | Light R / G / B |
  | PA1 / PA2 | ID jumpers |
  | PD1 / PD7 | SWIO / NRST |

## Chip choice (config E1)
- **This board uses the $0.14 CH32V003**, so it answers the brief's question directly: can the cheap chip drive the panel in pass-through mode?
  - The firmware draws the price and name in strips straight into the panel's own memory.
  - It needs well under 2 KB of RAM.
- **If that fails:** the CH32V006F8P6 has the same pins and 8 KB RAM, enough to hold the whole 2.13" picture. It's out of stock today; watch LCSC/JLCPCB.
- **The brief's "safe" CH32V203** is a different 48-pin chip and would need its own board.

## Order from JLCPCB
1. **Gerbers:** `fab/esl-epd-revB-gerbers.zip`. 2 layers, **1.0 mm thick**, HASL is fine.
2. **Assembly:** side **Bottom**. Files: `fab/esl-epd-revB-BOM-JLCPCB.csv` and `fab/esl-epd-revB-CPL-JLCPCB.csv`.
   - For the E5 boards, change Q1's part to C469327.
3. **Check pin 1 in the preview** for U1, J1, Q1 (SOT-323), U2 and the SOT-23s, against `fab/esl-epd-revB-assembly-back.pdf`.
4. **Fit by hand on the front:** D20 (XL-5050RGBC, C2843868). Pin 1 is at the cut corner.
5. **First panel:** check the cable's contact side, as in Rev A.

## Rebuild
```bash
hardware/esl-epd-revB/build.sh
```
All the data is in `scripts/design.py`. Don't edit the KiCad files by hand.
