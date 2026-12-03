# POC plan: status against the POC brief (rev 2)

_Updated 3 Dec 2026. The brief: [POC-BRIEF-rev2.md](POC-BRIEF-rev2.md). Legend: ✅ done · 🟡 started · ⬜ not started. "Done" means designed and checked in software; nothing has been built or tested on hardware yet unless it says so._

## The eight POCs
| # | POC | Status | What exists | What's next |
|---|---|---|---|---|
| P1 | Bus on dev boards | 🟡 ready to run | Protocol [BUS-PROTOCOL.md](BUS-PROTOCOL.md); tag firmware `firmware/bus_tag_ch32` (CH32V003, 2.3 KB); gateway `firmware/bus_gateway` (ESP32-C3); laptop tool `tools/esl_bus.py`; self-test `tools/bus_selftest.py` (all pass) | Run it on the bench: [P1-BUS-TEST.md](P1-BUS-TEST.md). Buy 9 more CH32V003 dev boards for the 10-tag test |
| P2 | Rail and contacts | 🟡 board ready | **ESL-RAIL Rev B** ([README](../hardware/esl-rail-revB/README.md)): 300 × 16 mm, 3.2 mm lanes on 5.00 mm pitch; order one ENIG and one HASL batch. Both tags have 5 mm pads that take a pogo pin or a stamped contact | Find a stamped spring contact part (config C6) |
| P3 | Gateway and laptop tool | 🟡 board ready | Gateway firmware + laptop tool (above); **ESL-BOX Rev B** ([README](../hardware/esl-box-revB/README.md)) is the gateway adapter: 8 fused ports, **J4 jumper 3.3 V / 5 V pull-up** (C3), 50 V input caps (C2) | Port the gateway firmware to the box (TX inverted, one port at a time); order 2 (C8) |
| P4 | LCD tag | 🟡 board ready | **ESL-LCD Rev A** ([README](../hardware/esl-lcd-revA/README.md)): HT1621 SSOP-48, glass socket 2×20, bench-module header, contrast trimmer, RGB locate light, 5 mm contacts. ERC/DRC 0 | LCD firmware (configs L1-L6); glass adapter boards when the samples' pin-outs are known; order glass (TN, HTN, FSTN, stock Lumex) |
| P5 | E-paper tag | 🟡 board ready | **ESL-EPD Rev B** ([README](../hardware/esl-epd-revB/README.md)): 2.13" raw panel, CH32V003 (pass-through test E1), RGB locate light on a front tab, 5 mm contacts, Si1308EDL-family booster switch (E5: TECH PUBLIC fitted, Vishay on 2 boards) | E-paper firmware (pass-through drawing) |
| P6 | Locate light | 🟡 boards ready | On ESL-LCD and ESL-EPD Rev B (XL-5050RGBC from 12 V: green and blue need 2.8-3.4 V); firmware does colour, pattern, level and time-out | Test D1-D4 (the built-in-controller LED of D1 is a 5 V part that draws current when off: not fitted) |
| P7 | QR code and location | 🟡 | Laptop tool: `bind` (accepts the QR link), `price` by product, `where`, `qr` (prints the sticker links); gateways carry aisle and side | Print stickers; a second gateway |
| P8 | Display comparison | ⬜ | LED digit (bench), LCD tag and e-paper tag boards designed | Glass samples; photo rig at shelf heights |

## Answers already found (for the report)
- **Q2, one dead tag:** a tag that holds DATA low stops its own rail; a single wire can't avoid that. The main box gives each shelf its own port, so one bad tag silences one shelf, not the rack.
- **24-pin HT1621 (C20627216):** brings out only 14 segment lines (SEG9-22): at most 56 segments with 4-way sharing. The middle layout (57) doesn't fit; the minimum layout needs 3-way. The POC board uses the 48-pin part (32 lines).
- **DATA protection:** the brief's BAT54S + resistor can't meet its own rules on a 3.3 V tag. 12 V on DATA leaks into the 3.3 V supply, and an unpowered tag loads the bus. Both tag boards use a one-transistor level shifter (AO3400A, gate at 3.3 V) instead: it survives 12 V forever and is off when unpowered.
- **Locate light at 3.3 V:** green and blue LEDs need 2.8-3.4 V (XL-5050RGBC datasheet), so they barely light from 3.3 V. The tags drive them from the 12 V side.
- **Rail voltage:** at these currents a 5 m, 3 mm copper lane drops only about 0.1-0.2 V, even with lights flashing. 24 V brings no benefit, and needs a 26 V surge part and higher-voltage capacitors everywhere.
- **Regulator:** UMW HT7533-1 (C347186) is $0.026 against Holtek's $0.076, with the same 30 V input and 3 µA. Both tags use it.
- **The brief's low-cost Si1308EDL (C4355112, VBsemi) is a 20 V part.** The booster switch node reaches about 20 V, and the panel datasheets ask for at least 30 V, so it isn't safe. Use TECH PUBLIC SI1308EDL (C7603347, 30 V, $0.054) for the E5 low-cost test; Vishay C469327 is the reference.

## Order of work
1. **P1** on the bench (this week, parts on hand).
2. ✅ ESL-EPD, ESL-RAIL and ESL-BOX updated to the brief (Rev B, 3 Dec). Next, **one JLCPCB order:**
   - 10 × ESL-LCD Rev A.
   - 5 × ESL-EPD Rev B (2 of them with the Vishay switch).
   - 2 × ESL-BOX Rev B.
   - 5 × ESL-RAIL Rev B, in both ENIG and HASL.
   - Plus 2.13" panels (Good Display GDEY0213B74), LCD glass samples, and 9 CH32V003 dev boards for P1.
3. **Firmware v2:** LCD driving (HT1621, L1-L6), e-paper drawing (pass-through), sleep.
4. **P2-P8** as boards and glass arrive; write the report (brief section 14).
