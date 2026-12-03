# ESL-BOX Rev A: main box (rack controller)

> **Superseded on 3 Dec 2026 by [Rev B](../esl-box-revB/README.md) (3.3 / 5 V pull-up jumper, 50 V input capacitors)**, for the POC brief rev 2. Kept for reference; order Rev B.

One per rack. It joins the shop's Wi-Fi, serves the price page and API (like the bench demos), and runs up to **8 shelf rails** of e-paper labels ([ESL-EPD](../esl-epd-revA/README.md)) over 3 wires each. The system overview is in [docs/EPAPER-SYSTEM.md](../../docs/EPAPER-SYSTEM.md).

| Check | Result |
|---|---|
| Schematic netlist vs `scripts/design.py` | ✅ identical: 268 pins on 52 nets |
| ERC / DRC / unrouted / board vs schematic | ✅ 0 / 0 / 0 / 0 |
| Parts per box | **$4.39** ([PARTS.md](PARTS.md)): $3.65 machine-soldered + $0.74 terminals soldered by hand |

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
- **Power budget:** e-paper labels draw a few mA only while refreshing. A 12 V 1-2 A adapter covers about 100 labels with room to spare.

## Order from JLCPCB
1. **Gerbers:** upload `fab/esl-box-revA-gerbers.zip`. 2 layers, 1.6 mm. HASL is fine; ENIG isn't needed here.
2. **Assembly:**
   - Assembly side: **Top**.
   - BOM: `fab/esl-box-revA-BOM-JLCPCB.csv`. CPL: `fab/esl-box-revA-CPL-JLCPCB.csv`.
   - The ESP32 module is in the BOM; JLCPCB places it.
3. **By hand:** solder the 9 screw terminals.
   - KF301-5.0-2P (LCSC C474881) for 12 V in.
   - 8 × KF301-5.0-3P (LCSC C474882) for the shelves.
   - The footprint is the MaiXu MX126 5.0 mm one; KF301 has the same pin spacing. **Check that the wire opening faces the board edge before soldering.**
4. **Check the placement preview** for U1, U2, U3, J2 and the 2N7002s against `fab/esl-box-revA-assembly-front.pdf`.

## Rebuild
```bash
hardware/esl-box-revA/build.sh
```
- **What it does:** schematic, placement, autorouting (about 30 s), ground pours, ERC/DRC (both must be zero) and all `fab/` files, from `scripts/design.py`.
- **Don't edit the KiCad files by hand.**

## Still to do or check
- **Firmware** (ESP32-C3): Wi-Fi and web page from `firmware/esl_epaper`, port switching, label protocol, refresh scheduler. **Not written yet.**
- **Enclosure:** use `fab/esl-box-revA.step`; nothing metal near the antenna edge.
- **Measure on the first box:** idle power from the wall (the electricity estimate assumes 0.6 W), and 3.3 V ripple under Wi-Fi load.
- **Optional:** the TPS54202 datasheet adds a 56 pF capacitor across R1 for faster transient response. It isn't fitted; add it if the 3.3 V dips during Wi-Fi bursts.
