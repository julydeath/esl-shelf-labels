# POC plan: status against the POC brief (rev 2)

_Updated 3 Dec 2026. The brief: [POC-BRIEF-rev2.md](POC-BRIEF-rev2.md). Legend: ✅ done · 🟡 started · ⬜ not started. "Done" means designed and checked in software; nothing has been built or tested on hardware yet unless it says so._

## The eight POCs
| # | POC | Status | What exists | What's next |
|---|---|---|---|---|
| P1 | Bus on dev boards | 🟡 ready to run | Protocol [BUS-PROTOCOL.md](BUS-PROTOCOL.md); tag firmware `firmware/bus_tag_ch32` (CH32V003, 2.3 KB); gateway `firmware/bus_gateway` (ESP32-C3); laptop tool `tools/esl_bus.py`; self-test `tools/bus_selftest.py` (all pass) | Run it on the bench: [P1-BUS-TEST.md](P1-BUS-TEST.md). Buy 9 more CH32V003 dev boards for the 10-tag test |
| P2 | Rail and contacts | 🟡 | Rail strip ESL-RAIL Rev A (12 mm, 4 mm pitch, ENIG) | **Update to the brief:** 15-20 mm strip, 5.00 mm pitch, lanes ≥ 3 mm, 30 cm sections, a gold and a tin version. Find a stamped spring contact part |
| P3 | Gateway and laptop tool | 🟡 | Gateway firmware + laptop tool (above); main box ESL-BOX Rev A (8 ports, fuses, 12 V-proof DATA) | Gateway adapter for the XH-C3M with **3.3 V / 5 V pull-up select** (or add it to ESL-BOX); 2 gateways for P7 |
| P4 | LCD tag | 🟡 board ready | **ESL-LCD Rev A** ([README](../hardware/esl-lcd-revA/README.md)): HT1621 SSOP-48, glass socket 2×20, bench-module header, contrast trimmer, RGB locate light, 5 mm contacts. ERC/DRC 0 | LCD firmware (configs L1-L6); glass adapter boards when the samples' pin-outs are known; order glass (TN, HTN, FSTN, stock Lumex) |
| P5 | E-paper tag | 🟡 board needs updates | ESL-EPD Rev A (CH32V003, raw 2.13"-2.9" panels, level-shifted DATA) | **Update to the brief:** locate light (front, past the panel edge), 5.00 mm contacts with stamped-contact pads, footprints for both booster transistors (E5). Decide: keep the CH32V003 (pass-through, E1) or add a CH32V203 build |
| P6 | Locate light | 🟡 | On ESL-LCD (driven from 12 V: green and blue need 2.8-3.4 V); firmware does colour, pattern, level and time-out | Add to the e-paper tag; test D1-D4 |
| P7 | QR code and location | 🟡 | Laptop tool: `bind` (accepts the QR link), `price` by product, `where`, `qr` (prints the sticker links); gateways carry aisle and side | Print stickers; a second gateway |
| P8 | Display comparison | ⬜ | LED digit (bench), LCD tag and e-paper tag boards designed | Glass samples; photo rig at shelf heights |

## Answers already found (for the report)
- **Q2, one dead tag:** a tag that holds DATA low stops its own rail; a single wire can't avoid that. The main box gives each shelf its own port, so one bad tag silences one shelf, not the rack.
- **24-pin HT1621 (C20627216):** brings out only 14 segment lines (SEG9-22): at most 56 segments with 4-way sharing. The middle layout (57) doesn't fit; the minimum layout needs 3-way. The POC board uses the 48-pin part (32 lines).
- **DATA protection:** the brief's BAT54S + resistor can't meet its own rules on a 3.3 V tag. 12 V on DATA leaks into the 3.3 V supply, and an unpowered tag loads the bus. Both tag boards use a one-transistor level shifter (AO3400A, gate at 3.3 V) instead: it survives 12 V forever and is off when unpowered.
- **Locate light at 3.3 V:** green and blue LEDs need 2.8-3.4 V (XL-5050RGBC datasheet), so they barely light from 3.3 V. The tags drive them from the 12 V side.
- **Rail voltage:** at these currents a 5 m, 3 mm copper lane drops only about 0.1-0.2 V, even with lights flashing. 24 V brings no benefit, and needs a 26 V surge part and higher-voltage capacitors everywhere.
- **Regulator:** UMW HT7533-1 (C347186) is $0.026 against Holtek's $0.076, with the same 30 V input and 3 µA. It's used on the LCD tag; the e-paper tag will switch to it in its update.

## Order of work
1. **P1** on the bench (this week, parts on hand).
2. **Update ESL-EPD, ESL-RAIL and ESL-BOX** to the brief (items above), then **one JLCPCB order:**
   - 10 × ESL-LCD.
   - 5 × ESL-EPD.
   - 2 × ESL-BOX, or 2 gateway adapters.
   - 1.5 m of rail.
3. **Firmware v2:** LCD driving (HT1621, L1-L6), e-paper drawing (pass-through), sleep.
4. **P2-P8** as boards and glass arrive; write the report (brief section 14).
