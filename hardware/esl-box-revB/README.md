# ESL-BOX Rev B: main box / gateway (rack controller)

**Rev B** (3 Dec 2026), for the POC brief ([docs/POC-BRIEF-rev2.md](../../docs/POC-BRIEF-rev2.md), section 6.2), replaces [Rev A](../esl-box-revA/README.md). For the POC it is the **gateway adapter**; order 2 for the location test (config C8).

**New in Rev B:**
- **DATA pull-up voltage jumper J4 (config C3):** 1-2 = **3.3 V**, 2-3 = **5 V**, for every shelf at once. U4, an HT7550-1 (UMW, C347189), makes the 5 V from the 12 V input.
  - The ESP32 never sees 5 V: it sends through the 2N7002s and receives through the B5819W diode-AND.
  - The tags' level shifters take either level.
- **50 V input capacitors:** 3 × 10 µF 1206, C13585.
  - The **24 V rail test (config C2)** then only needs these swaps: 26 V clamps instead of SMAJ15A (D2) and SMF15A (D11-D28), and the same on the tags.
  - The TPS54202 takes up to 28 V; the fuses, diodes and 2N7002s are all rated 30 V or more.

One per rack. It joins the shop's Wi-Fi, serves the price page and API (like the bench demos), and runs up to **8 shelf rails** of e-paper labels ([ESL-EPD](../esl-epd-revA/README.md)) over 3 wires each. The system overview is in [docs/EPAPER-SYSTEM.md](../../docs/EPAPER-SYSTEM.md).

| Check | Result |
|---|---|
| Schematic netlist vs `scripts/design.py` | ✅ identical |
| ERC / DRC / unrouted / board vs schematic | ✅ 0 / 0 / 0 / 0 |
| Parts per box | **$4.52** ([PARTS.md](PARTS.md)): $3.76 machine-soldered + $0.76 terminals and header soldered by hand |

![Main box](fab/render/esl-box-3d.png)

## What's on it
- **Board:** 120 × 84 mm, 1.6 mm, 2 layers, ground pour on both sides, 4 × M3 holes.
- **ESP32-C3-WROOM-02-N4** (U2), at the right edge with its antenna over a copper-free area. Keep metal away from that edge in the enclosure.
- **12 V in:** J1 screw terminal (pin 1 +12 V, pin 2 GND), then:
  - **D1** SS34 wrong-way diode.
  - **D2** SMAJ15A surge clamp.
  - 2 × 22 µF.
- **3.3 V:** TPS54202 buck (U1, 4.5-28 V in, 2 A) with a 10 µH inductor. It runs from 12 V, or from USB alone through D4, which is handy for programming on the desk.
  - Output 3.40 V, set by R1/R2 = 4.7 k/1 k. The ESP32-C3 accepts 3.0-3.6 V.
- **USB-C (J2):** programming and the serial log (native USB on IO18/IO19), with USBLC6-2SC6 ESD protection and 5.1 k CC resistors.
- **Buttons and light:**
  - RESET (SW1).
  - BOOT (SW2: hold it, press RESET, then flash).
  - Red status LED on IO21 (low = on).

## The 8 shelf ports
Each port **n** has a 3-pin screw terminal **J1n**: +12V, GND, DATA, from left to right. It's wired to the feed end of a rail strip.

| Part | Job |
|---|---|
| F1n, 0.5 A resettable fuse | A shorted shelf cuts itself off; the other 7 keep working |
| D1n, SMF15A | Surge clamp on the shelf's +12 V |
| D2n, SMF15A | Surge clamp on DATA; DATA also survives a 12 V short |
| Q1n, 2N7002 (60 V) | Sends: pulls the shelf's DATA low when its IO pin is high |
| R1n 1 k, R2n 100 k | Gate resistor; keeps the shelf quiet while the ESP32 starts |
| R3n, 4.7 k | DATA pull-up to 3.3 V (DATA idles high) |
| D3n, B5819W | Receives: all 8 shelves join the one RX pin (IO20) through these diodes; 12 V can't get back |

| Shelf | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Send pin | IO0 | IO1 | IO3 | IO4 | IO5 | IO6 | IO7 | IO10 |

- **Receive:** IO20, shared, with a 10 k pull-up.
- **The firmware talks to one shelf at a time.** It sets that shelf's send pin as the UART TX, inverted, and keeps the other send pins low, so their shelves stay idle and high. Each message comes back on RX as an echo; the firmware ignores the echo.
- **Power budget:**
  - Tags draw a few mA (LCD all the time, e-paper while refreshing), so a 12 V 1-2 A adapter covers about 100 tags.
  - **Locate lights:** each tag's light takes up to about 27 mA (all three colours). Each port has a 0.5 A fuse, so the firmware should light at most about 15 tags per shelf at once.

## Order from JLCPCB
1. **Gerbers:** upload `fab/esl-box-revB-gerbers.zip`. 2 layers, 1.6 mm. HASL is fine; ENIG isn't needed here.
2. **Assembly:**
   - Assembly side: **Top**.
   - BOM: `fab/esl-box-revB-BOM-JLCPCB.csv`. CPL: `fab/esl-box-revB-CPL-JLCPCB.csv`.
   - The ESP32 module is in the BOM; JLCPCB places it.
3. **By hand:** solder the 9 screw terminals and the J4 1×3 header (fit a jumper on 1-2 for 3.3 V).
   - KF301-5.0-2P (LCSC C474881) for 12 V in.
   - 8 × KF301-5.0-3P (LCSC C474882) for the shelves.
   - The footprint is the MaiXu MX126 5.0 mm one; KF301 has the same pin spacing. **Check that the wire opening faces the board edge before soldering.**
4. **Check the placement preview** for U1, U2, U3, J2 and the 2N7002s against `fab/esl-box-revB-assembly-front.pdf`.

## Rebuild
```bash
hardware/esl-box-revB/build.sh
```
- **What it does:** schematic, placement, autorouting (about 30 s), ground pours, ERC/DRC (both must be zero) and all `fab/` files, from `scripts/design.py`.
- **Don't edit the KiCad files by hand.**

## Still to do or check
- **Firmware** (ESP32-C3): Wi-Fi and web page from `firmware/esl_epaper`, port switching, label protocol, refresh scheduler. **Not written yet.**
- **Enclosure:** use `fab/esl-box-revB.step`; nothing metal near the antenna edge.
- **Measure on the first box:** idle power from the wall (the electricity estimate assumes 0.6 W), and 3.3 V ripple under Wi-Fi load.
- **Optional:** the TPS54202 datasheet adds a 56 pF capacitor across R1 for faster transient response. It isn't fitted; add it if the 3.3 V dips during Wi-Fi bursts.
