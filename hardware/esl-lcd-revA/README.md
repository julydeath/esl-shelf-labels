# ESL-LCD Rev A: segment-LCD tag (Tag A), proof-of-concept board

The POC board for Tag A in the POC brief ([docs/POC-BRIEF-rev2.md](../../docs/POC-BRIEF-rev2.md), section 7). Its job is to try **every LCD glass sample** on the real tag electronics, on the real rail. The glass isn't soldered on: each sample sits on its own small adapter board that plugs into a 2×20 socket.

| Check | Result |
|---|---|
| Schematic netlist vs `scripts/design.py` | ✅ identical |
| ERC / DRC / unrouted / board vs schematic | ✅ 0 / 0 / 0 / 0 |
| Parts per board | **$1.06** ([PARTS.md](PARTS.md)): $0.86 machine-placed + $0.20 POC-only socket, header and trimmer. The glass is extra |

![Back of the LCD tag](fab/render/esl-lcd-3d.png)

## The board
- **Size:** 64 × 40 × 1.6 mm, 2 layers.
  - **Back:** all SMD parts, one-sided JLCPCB assembly.
  - **Front:** fitted by hand (J2, J3, RV1, the RGB LED).
- **J2, glass adapter socket** (front, 2×20, 2.54 mm):

  | J2 pins | Signal |
  |---|---|
  | 1–32 | SEG0–SEG31 |
  | 33–36 | COM0–COM3 |
  | 37, 38 | GLASS_ID0, GLASS_ID1 (pulled up in the MCU; an adapter ties them to GND to say which glass it carries) |
  | 39 | GND |
  | 40 | 3V3 |

- **J3, bench LCD module** (front, 1×6, in the module's own order): CS, WR, DATA, GND, 3V3, LED+.
  - LED+ is left unpowered; the backlight isn't needed.
  - The existing 6-digit bench module plugs straight in, so firmware can be tried on day one, before any glass sample arrives.
- **U2, LCD driver:** HT1621-compatible, SSOP-48 (MSKSEMI, LCSC C20627217). 32 segment lines × 4 commons, so it covers every layout up to 128 segments with 4-way sharing. Firmware sets 2, 3 or 4 commons and 1/2 or 1/3 bias (configs L2, L3).
- **RV1, contrast:** a trimmer on VLCD (config L4). Production replaces it with the fixed resistor this test finds.
- **Locate light:** XL-5050RGBC on the front, top left.
  - **Why 12 V:** green and blue need 2.8–3.4 V, so the LED runs from the 12 V side through 1 kΩ (about 8–9 mA each) and three AO3400A switches.
  - **Brightness:** set by PWM on PC3 / PC4 / PD2.
  - **Off:** draws nothing.
- **Rail contacts:** 3 on the back in a vertical line, **5.00 mm apart**: +12 V, GND, DATA from the top. They match [ESL-RAIL Rev B](../esl-rail-revB/README.md).
  - Each pad takes the SMD pogo pin (fitted) on its left part, or a stamped spring contact on its right part (config C6).
- **Protection:**
  - 200 mA resettable fuse, 15 V surge clamp, wrong-way diode, HT7533-1 3.3 V regulator (UMW).
  - **DATA:** an AO3400A level shifter with a surge clamp. 12 V on DATA can't reach the 3.3 V side, and an unpowered tag doesn't load the bus.
  - **24 V rail test (config C2):** fit SMF26A instead of SMF15A.
- **MCU pins** (the same as `firmware/bus_tag_ch32`):

  | MCU pin | Use |
  |---|---|
  | PD5 | Bus |
  | PC3 / PC4 / PD2 | Light R / G / B |
  | PC5 / PC6 / PC7 / PC0 | LCD CS / WR / DATA / RD |
  | PA1 / PA2 | Glass ID |
  | PD1 / PD7 | SWIO / NRST (test pads, 2.54 mm apart, right edge of the back) |

## Findings for the brief
- **The cheap 24-pin HT1621 (LCSC C20627216) brings out only 14 segment lines** (SEG9–SEG22) and 4 commons.
  - The most it can drive is 56 segments at 4-way sharing, 42 at 3-way and 28 at 2-way.
  - **The middle layout (about 57 segments) doesn't fit at any sharing; the minimum layout (31) needs 3-way.**
  - So the production cost line "24-pin driver" only works for the minimum layout, or a slightly trimmed middle one.
- **Stock is thin:** 220 of the 48-pin part and 65 of the 24-pin, from MSKSEMI. The Holtek original (C7532, $0.335) is the back-up.

## Order from JLCPCB
1. **Gerbers:** `fab/esl-lcd-revA-gerbers.zip`. 2 layers, 1.6 mm, HASL is fine.
2. **Assembly:** side **Bottom**. Files: `fab/esl-lcd-revA-BOM-JLCPCB.csv` and `fab/esl-lcd-revA-CPL-JLCPCB.csv`.
3. **Check pin 1 in the preview** for U1 (TSSOP-20), U2 (SSOP-48), U3 (SOT-89) and the SOT-23s, against `fab/esl-lcd-revA-assembly-back.pdf`.
4. **Fit by hand on the front:**
   - J2: 2×20 female header, 2.54 mm.
   - J3: 1×6 male header.
   - RV1: 10 kΩ 3386P trimmer.
   - D20: XL-5050RGBC (LCSC C2843868). Mind pin 1, at the cut corner, bottom right.

## Programming
Use a WCH-LinkE on the test pads: SWIO, 3V3, GND, NRST. For the bus tests, flash the P1 firmware built for this board:

```bash
python3 firmware/bus_tag_ch32/build.py --type lcd
```

LCD driving comes in firmware v2.

## Still to do
- **Glass adapter boards:** one per sample. They wait for the glass pin-outs.
  - **Until then:** wire stock glass (e.g. Lumex LCD-S401M16KR) to a 2×20 male header on perfboard, following the J2 table above.
- **LCD firmware:** HT1621 setup per glass (commons, bias), digits and icons, the contrast test.
- **Rebuild:** `hardware/esl-lcd-revA/build.sh`. All the data is in `scripts/design.py`.
