# Work log

Newest entry at the top. Each entry covers: what changed, what was **tested on hardware** (and the result), and what's still open.

---

## 2026-12-03 (later): e-paper tag, rail and main box updated to the POC brief (Rev B)
**Changed** (new folders; Rev A kept and marked superseded)
- `hardware/esl-epd-revB`: 68 x 27 x 1.0 mm, 2.13" panel. XL-5050RGBC locate light on a front tab past the panel, driven from 12 V (1 k + AO3400A x 3); 5.00 mm combined pogo / stamped contact pads; booster switch in SOT-323 (TECH PUBLIC SI1308EDL C7603347 fitted, Vishay C469327 for E5); 200 mA PTC; UMW HT7533-1; panel pins moved (CS PC0, D/C PC1, RES PC2, BUSY PD4) so the light uses PC3/PC4/PD2 like the LCD tag and firmware. Parts $0.95. ERC/DRC 0.
- `hardware/esl-rail-revB`: 300 x 16 mm, 3.2 mm lanes on 5.00 mm pitch, 1.2 mm end holes; order ENIG and HASL batches (C7). ERC/DRC 0.
- `hardware/esl-box-revB`: J4 jumper selects the DATA pull-up 3.3 V or 5 V for all shelves (C3), U4 UMW HT7550-1 (C347189) makes the 5 V; input caps 10 uF 50 V (C13585) so the 24 V test (C2) only needs 26 V clamps. Parts $4.52. ERC/DRC 0.
- READMEs for the three Rev B boards; POC-PLAN, START-HERE, AGENTS, EPAPER-SYSTEM updated.

**Findings**
- The brief's low-cost Si1308EDL, VBsemi SI1308EDL-VB (C4355112), is a 20 V part. The booster switch node reaches about 20 V (datasheets ask >= 30 V), so it is not used; TECH PUBLIC C7603347 is 30 V.
- Locate lights: up to 27 mA per tag (all colours). With the 0.5 A port fuses, firmware should light at most about 15 tags per shelf at once.

**Tested**
- All boards ERC/DRC 0 (generator checks). Nothing built or run on hardware.

**Open**
- One JLCPCB order (list in docs/POC-PLAN.md); stamped spring contact part (C6); gateway firmware port to ESL-BOX; LCD and e-paper display firmware.

---

## 2026-12-03: Nitin's POC brief rev 2; P1 bus test software; LCD tag board
**Why**
- The team's brief (copied to `docs/POC-BRIEF-rev2.md`): Tag A segment LCD + Tag B e-paper on one rail, locate light, QR, location; eight POCs (P1-P8). The user asked to start with P1 (bus on dev boards) and the LCD tag. Status map: `docs/POC-PLAN.md`.

**Changed**
- `firmware/bus_proto/esl_bus_proto.h`: frame format (0x55 preamble, SOF 0xA5, LEN, 32-bit addr, cmd, payload <= 32, CRC-16/CCITT-FALSE), parser with 5 ms gap reset, commands PING/INFO/ECHO/SET_TEXT/FLASH/GET_TEXT/DISCOVER/REGISTER/FORGET_ALL/SET_BAUD. Host test `test_proto.c` (round trip all lengths, every 1-bit error caught, gaps, back-to-back).
- `firmware/bus_tag_ch32`: bare-metal CH32V003 tag (own startup, linker script, register map, libgcc helpers), USART1 single-wire half-duplex on PD5, polled at 24 MHz, random-slot discovery, keeps registration 60 s, baud fallback, locate light on PC3/PC4/PD2 with software PWM and self time-out. `build.py` uses the Arduino ESP32 core's riscv32-esp-elf-gcc with -march=rv32ec_zicsr -mabi=ilp32e -nostdlib (checked: entry 0x0, RVE flag, no M instructions, no x16-x31). 2,330 B flash, 192 B RAM.
- `firmware/bus_gateway`: ESP32-C3, GPIO4 open-drain TX + GPIO5 RX, JSON-lines USB commands (scan, list, ping, tinfo, text, gettext, flash, stress, baud, set name/aisle/side), hot-plug discovery every 3 s, keep-alive pings, lost-tag events, Preferences for name/aisle/side.
- `tools/esl_bus.py`: laptop tool for several gateways (auto-detects Espressif USB), bind by QR link, price by product, where, qr, stress with pass/fail per 1,000, full logging; `--sim GxT` simulated gateways. `tools/bus_selftest.py` runs everything without hardware.
- `hardware/esl-lcd-revA`: LCD tag POC, 64 x 40 mm. HT1621 SSOP-48 (MSKSEMI C20627217; pin-out read from its datasheet), 2x20 glass socket (SEG0-31 on 1-32, COM0-3 on 33-36, 2 ID lines), bench-module header in PDC-6X1 order, VLCD trimmer, XL-5050RGBC locate light driven from 12 V via AO3400A, 5.00 mm combined pogo/stamped contact pads, UMW HT7533-1, AO3400A DATA level shifter. Parts $1.06. ERC/DRC 0.
- `hardware/common`: post-route widening of necked tracks to the minimum width (DRC then confirms clearance); docs BUS-PROTOCOL, P1-BUS-TEST, POC-PLAN; START-HERE and AGENTS updated.

**Findings**
- 24-pin HT1621 (C20627216) brings out only SEG9-SEG22 (14 lines): max 56 segments at 4-way; the brief's middle layout (57) doesn't fit.
- XL-5050RGBC green/blue Vf 2.8-3.4 V: locate light must run from 12 V, not 3.3 V.
- The brief's BAT54S + resistor DATA clamp can't meet "12 V forever" and "unpowered doesn't load the bus" on a 3.3 V tag; level shifter used instead.

**Tested**
- Software only: protocol host test, tag build, gateway compile, laptop tool vs simulated gateways (bus_selftest: ALL PASSED). All four boards ERC/DRC 0. **Nothing run on hardware.**

**Open**
- Run P1 on the bench (docs/P1-BUS-TEST.md); buy 9 more CH32V003 dev boards.
- Update ESL-EPD (locate light, 5 mm contacts, stamped pads, both booster FETs), ESL-RAIL (15-20 mm, 5 mm pitch, 3 mm lanes, 30 cm, gold + tin) and ESL-BOX / gateway adapter (3.3/5 V pull-up select) to the brief; then one JLCPCB order.
- Firmware v2: HT1621 LCD driving (L1-L6), e-paper pass-through drawing, sleep. Glass adapter boards once glass pin-outs are known.

---

## 2026-12-02: direction change to e-paper; label, main box and rail PCBs
**Why**
- LED labels rejected by the team for electricity use (20-30k labels per shop). Custom LCD (FSTN/STN) on hold until the display spec is ready. E-paper raw panels 2.13"-2.9" now; one label PCB for every size.

**Repo**
- The local folder had lost its `.git` and root `.gitignore` (the `../ESL` folder next to it is an empty, failed clone of the Azure repo). Restored the git data from GitHub with `git clone --no-checkout` + moving `.git` in (no files touched), and recreated `.gitignore` from HEAD so `secrets.h` stays ignored. User asked to commit here; nothing pushed.

**Changed**
- `hardware/common/`: shared KiCad generator (kgen.py, sch.py, check.py, pcb.py, finish.py, fab.py, build.sh). Each board keeps all data in `scripts/design.py`; build = schematic, netlist check, placement with pin-1 orientation search, Freerouting jar, zones, ERC/DRC (fails unless zero), Gerbers, JLCPCB BOM/CPL, priced BOM, generated `PARTS.md`, PDFs, renders, STEP. Derived library symbols are expanded; power flags added automatically.
- `hardware/esl-epd-revA/`: e-paper label, 56 x 27 x 1.0 mm, all parts on the back. CH32V003F4P6 (CH32V006F8P6 is pin-compatible but out of stock), HT7533-1 (30 V, 2.5 uA), PTC + SMF15A + MBR0530 input protection, AO3400A level shifter on DATA (12 V can't reach 3.3 V side), panel booster per Good Display reference (47 uH, AO3400A, 3x MBR0530, 2.2R, 1M, 4.7 uF + 1 uF caps), AFC07-S24ECC-00 top-contact FPC, 3 SMD spring pins 4 mm apart. Parts $0.80. FPC tail wraps round the PCB edge, so **panel pin k = connector contact 25-k** (checked against the GDEY0213B74 and GDEY029T94 drawings: pin 1 at the top, tail on the left, contacts on the screen side).
- `hardware/esl-box-revA/`: 120 x 84 mm main box. ESP32-C3-WROOM-02-N4 (KiCad footprint copied with 0.3 mm vias), TPS54202 buck (3.40 V), USB-C + USBLC6, 12 V terminal, SS34 + SMAJ15A, 8 shelf ports (KF301 terminal, 0.5 A PTC, 2x SMF15A, 2N7002 sender, 4.7k pull-up, B5819W diode-AND to RX on IO20). Parts $4.39. DC jack dropped (LCSC stock 2,290).
- `hardware/esl-rail-revA/`: 500 x 12 mm rail strip, 3 ENIG lanes at 4 mm pitch with mask open, wiring holes at both ends (`RAIL_LEN` sets the length).
- `docs/EPAPER-SYSTEM.md` (main doc), `docs/PARTS-GUIDE-EPAPER.md`, `docs/generate/epaper_power.py` (10,000 labels: about 45 kWh/month, 97 % main boxes), START-HERE and AGENTS updated, LED docs marked on hold.
- Part data: two research agents read LCSC/JLCPCB pages and the Good Display, Waveshare and SSD1680 datasheets (2 Dec). 1 MOhm C22935 and 2.2 ohm C22939 checked by hand.

**Tested**
- All three boards: KiCad netlist == design.py, ERC 0, DRC 0, unconnected 0, schematic parity 0. Nothing built or tested on hardware.

**Open**
- Panel price at 10k/100k (quote needed); it is about 70 % of the label cost.
- First boards: cable wrap and connector contact side with a real panel (bottom-contact twin C11057 fits the same footprint), booster voltages, idle current, DATA over 9 m with 30+ labels, KF301 wire opening direction on the box.
- Firmware for the label (CH32V003) and the main box (ESP32-C3) not written. Plastic case and production rail not designed.
- Main box power (0.6 W assumed) to be measured; it dominates the electricity bill.

---

## 2026-12-01 (evening): team reading map and parts guide
**Changed**
- New `START-HERE.md` (repo root): status at 1 Dec, then what to read in order for founders/CTO, technicians, and PCB/enclosure designers + factory; which docs are out of date; how to open .md/.html/.pdf/KiCad files; folder map.
- New `docs/PARTS-GUIDE.md`: every Rev A part grouped by job (display, brain + driver, power, protection, on-board pads), with what it does, why that part, LCSC number and price per label from `bom.csv`; whole-label estimate ($1.22 parts + PCB $0.09 + SMT $0.12 + hand-soldering 24 display pins $0.39 = **$1.83 / ₹161** at 1k; earlier quoted loosely as $1.81); path to $1; Rev B changes; rail and main box (not designed); glossary.
- `README.md`, `AGENTS.md`: point to START-HERE and the parts guide. `docs/PROJECT.md`: banner saying it's the 18 Nov e-paper/RS-485 plan, kept for history.

**Tested**
- Docs only. All relative links in the new and edited files resolve; every per-part price in the guide matches `bom.csv`.

**Open**
- `docs/PARTS-GUIDE.md` is hand-written: update it when `bom.csv` changes (Rev B).
- Rev B, rail strip, main box, CH32V003 firmware (see the entry below).

---

## 2026-12-01 (later): wiring idea, slide-anywhere contact rail
**Why**
- The user wants labels placed and moved anywhere along 1-2 m of shelf wiring, many times, no tools, nothing live exposed. An insulated cable can't be contacted without piercing, and piercing taps leave holes on every move.

**Proposal (not built)**
- A shelf-edge contact rail: plastic strip with 3 slots along its length, copper strip at the bottom of each (+12 V, GND middle, DATA). The label's spring pins dip into the slots; the label clips on and slides anywhere. This is how Pricer Avenue, RTC Industries' patents and Häfele Loox power devices along a shelf.
- **Needs label Rev B:** the 3 contacts must be stacked top to bottom (Rev A has them side by side, fine for a fixed clip but not for sliding); spring pins go on the label; key holes go.
- Prototype rail: long PCB strips with 3 ENIG lanes in a standard price channel. Production: extruded profile with pressed-in brass strips.
- Explainer: `docs/reports/2026-12-01-slide-anywhere-wiring.html` (online link in docs/reports/README.md).

**Open**
- User to confirm the rail. Then: label Rev B contacts, rail PCB strip, controller box circuit.

---

## 2026-12-01: KiCad PCB Rev A built and checked, ready to order
**Changed**
- Freed disk (npm cache, 17 GB). Installed KiCad 10.0.8 to /Applications/KiCad from the verified Homebrew download (the cask needs sudo for its demos; copied the suite instead). Installed KiCad's default global library tables in ~/Library/Preferences/kicad/10.0.
- New `hardware/esl-led6-revA/`: KiCad project generated by scripts from `docs/generate/make_label_pcb.py`: custom symbols (TM1637, SP410561N, 78M05, contact) and footprints (display THT with pin rows 15.24 mm, 3 x 6 mm contact pad, key holes), schematic with global net labels, placement with pin-1 orientation checks, Freerouting autoroute, GND pours, exports. `build.sh` runs it all and fails unless ERC/DRC are zero.
- Rev A data change: TP2/TP3 moved to (12.8, 22.9)/(15.6, 22.9) back view (courtyards overlapped). Contact-pad copper clearance 0.25 mm; min track 0.15 mm (router necks down at TSSOP pins).
- Routing: Freerouting **native CLI 2.5.0 for macOS crashes** (GraalVM serialization, ComponentOutline/ObstacleArea) and then idles at 0% CPU. Use the **jar** with Homebrew openjdk 27: routes all 63 connections in ~10 s, 0 violations.

**Tested**
- KiCad netlist = Rev A netlist (88 pins, 25 nets). ERC 0, DRC 0, unconnected 0, schematic parity 0.

**Open**
- Order 5 boards at JLCPCB (steps in hardware/esl-led6-revA/README.md); check part rotations in JLCPCB's preview.
- First-board checks: socket fit, DATA over a real shelf cable, brightness. Firmware for CH32V003. Tap and main box designs.

---

## 2026-11-27 (late): Windows demo kit
**Changed**
- `docs/DEMO-WINDOWS.md`: demo-day guide for a Windows PC: no-PC quick start (board already holds firmware + hotspot), one-time setup, manual arduino-cli commands, wiring table for circuit 16, a 2-minute demo script, troubleshooting.
- `tools/windows/flash.ps1`: installs arduino-cli (winget), ESP32 core 3.3.13 and the tested library versions, asks for the hotspot and writes the git-ignored `secrets.h`, finds the COM port (Espressif VID 303A), uploads, opens the serial log.
- AGENTS.md and README point at the guide.

**Tested on hardware**
- User reports `esl_mixed` running with all displays (3 e-papers + 2 LCDs) controlled from the phone.
- ❌ `flash.ps1` not run on Windows yet (written on the Mac, no PowerShell here). Manual commands in the guide are the fallback.

**Open**
- First Windows run: confirm the script, the COM-port detection and that the native-USB port appears without a driver.

---

## 2026-11-27 (late night): label PCB Rev A design package
**Changed**
- Added `docs/pcb/esl-led6-revA/` (README.md maker notes, bom.csv, placement.csv, netlist.csv, design.html with 3D view, drawings, schematic), all generated by `docs/generate/make_label_pcb.py` + `docs/generate/label_pcb_template.html`. Old reports untouched.
- Board 86.0 × 25.0 × 1.6 mm, 2-layer, ENIG. Front: 2 × SP410561N (sockets J2–J5 for the prototype, soldered in production). Back: CH32V003F4P6, TM1637, 78M05 (TO-252, chosen over 78L05 because a full digit pulls ~120–140 mA), PTC + SMAJ15A + B5819W input protection, R3 470 Ω + BAT54S on DATA, 3 gold pads +12V/GND/DATA (5.00 mm pitch) with keyed holes Ø3.0/Ø2.2, keep-out for the tap, test pads SWIO/+5V/GND/NRST.
- All pinouts read from datasheets (display C98924, TM1637 C5337160, CH32V003 C5187096, 78M05 C347278); all LCSC numbers checked.
- KiCad not installed (Mac had 3.2 GB free; KiCad needs a 1.4 GB download + ~5 GB). User chose to skip it for now.

**Open**
- Route copper and export Gerbers (KiCad, or the PCB maker's layout service) from this package.
- Tap (clip) design, main box, CH32V003 firmware (single-wire UART on PD5, TM1637 on PC2/PC1, factory serial number for auto-addressing).
- First-board checks: socket fit, DATA over a real shelf cable with 10+ labels, brightness.

---

## 2026-11-27 (night): click-on contacts concept
**Changed**
- User's idea: label = bare PCB with 3 contacts; flat 3-wire cable along the shelf with movable clamp-on (IDC) taps carrying 3 spring pins. Designed it as +12 V / GND (middle) / DATA single-wire bus, keyed against reversal; SIT3088 and XH connectors removed from the label.
- Animated explainer + separate label-only and wiring costs: `docs/reports/2026-11-27-click-on-contacts.html` (online link in `docs/reports/README.md`).

**Open**
- Bench test: single-wire half-duplex UART, ESP32 main box ↔ CH32V003, 10 m of 3-core wire, 9,600–19,200 baud. Check the CH32V003 USART half-duplex mode in the WCH reference manual.
- Quotes: flat 3-core cable (per metre), tap mould, spring pins at volume.

---

## 2026-11-27 (evening): round-2 display report
**Changed**
- Whole-label costing (LCSC + JLCPCB live prices) for every display type: LED layouts, LCD glass, 0.96"–1.9" screens, custom icon glass, e-paper. Sizes in cm with a 3D view. Saved both report rounds as standalone HTML in `docs/reports/` (index in `docs/reports/README.md`).
- Findings: base parts every label needs ≈ $0.79 at 1k, so nothing is under $1 at 1k. 0.96" colour IPS screen (C18723032) ≈ same whole-label cost as 6 LED digits. Proposed line-up: E (0.36" LED), C (0.56" LED), T1 (0.96" colour), T5 (1.9" mono LCD), P2 (2.13" e-paper).

**Open**
- Factory quotes at 1 lakh (ARKLED/ZHIHAO, WCH, SIT, Good Display panels). Decide whether to drop TM1637 (direct drive). SP410561N pinout.

---

## 2026-11-27 (later still): display shortlist for the cheapest label
**Changed**
- Read LCSC live (LED Character and Numeric, Display Drivers): 93 red common-anode displays in stock, driver chips, SIT3088. Wrote `docs/DISPLAY-CHOICES.md` and a to-scale visual page (artifact link in that file).
- Pick for the first 5 PCBs: 2 × ARKLED SP410561N (0.56" 3-digit red CA, C98924) + TM1637 (TA2007, C5337160), label at 5 V.

**Open**
- SP410561N pinout from datasheet; red vs green; digit count.

---

## 2026-11-27 (later): label PCB options researched
**Changed**
- Added `docs/LABEL-OPTIONS.md` and `docs/label-options.svg` (generator `docs/generate/make_label_options.py`): three label tiers on one shared design (rack cable in/out, 12 V → LDO, SIT3088 RS-485, CH32V003; CH32V203 for e-paper). 1A LED digits + TM1637 (≈ ₹110–160), 1B segment LCD glass + HT1621B (≈ ₹100–170), 2 128×64 ST7567 COG LCD (≈ ₹190–280), 3 bare 2.13" e-paper + own booster (≈ ₹380–560). Prices from LCSC/JLCPCB/Indian shops on this date, ±30%.

**Open**
- User/client decisions listed in section 5 of LABEL-OPTIONS.md (digits, which tier 1, volume, size, cable, assembler).
- `esl_mixed`: LCD on GPIO 6 not confirmed; user parked it. E-paper 1 not answering (its own wires).

---

## 2026-11-27: e-papers + LCDs on one board
**Why**
- The user wants the 2 HT1621 LCDs on the same board and phone page as the e-papers.

**Pin budget**
- 13 usable pins (18/19 are USB). 4 e-papers use 12 (CLK, DIN, DC, RST + CS/BUSY ×4), leaving only GPIO 2.
- LCD WR/DATA can share the e-paper CLK/DIN (each display listens only while its CS is LOW), so each LCD costs one CS pin.
- Options: A) 3 e-papers + 2 LCDs (chosen), B) 4 e-papers + 1 LCD, C) 4 + 2 by moving the e-paper RST to 3.3V and using the software reset (untested; hot-plug "Find new labels" may stop working), D) second ESP32 for the LCDs.

**Changed**
- Added `firmware/esl_mixed` (copy of `esl_epaper`, which is unchanged): slot 3 switched off (`SLOT_ON`), LCD 1 CS GPIO 2, LCD 2 CS GPIO 7, WR = GPIO 10, DATA = GPIO 3. To bit-bang an LCD it calls `SPI.end()`, draws, then `SPI.begin()` again, only from `loop()` (never during an e-paper refresh). LCD state in the same Preferences namespace (`eslepd`, keys `lm/lp/lt` + n). New `/api/lcd?l=1..2&m=price|sale|unsale|text|clear|identify&v=`; `/api/state` has a `lcds` array; the page shows LCD cards under the e-paper cards.
- Added circuit 16 (`docs/circuits/16-esp32-3-epapers-2-lcds.svg`). The generator now wraps device boxes into rows of 4.

**Tested on hardware**
- ❌ First version: LCD updates stopped after the first e-paper refresh (12.49 drawn at boot, then frozen). Cause: `SPI.end()` + `pinMode`/`digitalWrite` on GPIO 10/3; the core's pin manager blocks `digitalWrite` on pins it thinks belong to SPI. **Fix:** `withLcdPins()` now saves the GPIO-matrix output routing of 10 and 3, switches them to plain GPIO (`SIG_GPIO_OUT_IDX`), bit-bangs, then restores the saved routing; SPI is never stopped. The LCD driver is a local copy, `HT1621m.h/.cpp` (MIT), using `gpio_set_level`. ✅ The LCD on CS 7 then worked fully (price, SALE, text, clear) while e-papers 2 and 4 kept working.
- ❌ The LCD on **GPIO 2** never received anything, whichever physical LCD was on it (the other LCD worked once moved to GPIO 7). LCD 1 CS moved to **GPIO 6** (free since slot 3 is off). Not yet confirmed on hardware.
- ❌ E-paper 1 disappeared after the LCD wires were moved: log says "no answer: BUSY never went HIGH", while slots 2 and 4 on the same shared wires work, so it's one of e-paper 1's own wires (CS 9, BUSY RX, VCC, GND). Startup now logs why each slot isn't found.

**Open**
- Confirm LCD 1 on GPIO 6 and e-paper 1 after re-seating its wires (then tap Find new labels).
- Watch that e-paper pictures stay clean with the LCDs sharing CLK/DIN.

---

## 2026-11-26: LED direct test on hardware, e-paper wipe
**Changed**
- `firmware/led_direct_test`: counts 1 2 3 4 5 6 7 8 9 0 on every digit, then all segments, then the segment walk. New `ALL_ON` switch at the top (currently `true`) keeps "8." lit on all digits to find loose wires.
- Added `firmware/epd_clear`: wipes every connected e-paper to white (white/black ×2 + white, full refresh), then hibernates. No Wi-Fi. Prints a wiring check first: BUSY level at rest and whether BUSY pulses after a reset ("panel is alive"). `FORCE_ALL = true` also cleans slots that weren't detected. Doesn't erase `esl_epaper`'s saved content.

**Tested on hardware**
- ✅ LED direct, 1 digit (second ESP32-C3 board, use its **"USB"** socket; the "COM" socket is a CH340 the Mac has no driver for).
- ⚠️ LED direct, 5 digits: digits 1, 2, 4, 5 count correctly; some segments drop out when wires are touched (loose aluminium jumpers). **Digit 3 (middle, COM on GPIO 2) stays fully dark**, even with ALL_ON. Not solved; next step is swapping its COM wire onto TX, then swapping the digit, to see if it's the wire, the hole or the digit.
- ✅ `esl_epaper` ghosting fixed: **Clear** now does a full black pass + full white refresh (one press clears label 2 completely; before, partial refresh left faint old digits). Every saved change from the phone, a new photo, and each slideshow page now also use a **full** refresh, because partial refresh left the old layout faint behind the new one (e.g. adding SALE moved the name down). Partial refresh stays only for countdown, flash and identify.
- ✅ `epd_clear`: slots 1, 2 (2.9" V2) and 4 (2.13" V3/V4) wiped white; slot 3 empty. The first runs found nothing (BUSY never pulsed on any slot) until the board and wires were re-plugged: when **every** slot fails at once, look at the shared 3.3V/GND/RST wires and the USB connection first.

**Open**
- Find why LED digit 3 stays dark.
- The e-paper board still runs `epd_clear`; re-upload `esl_epaper` for phone control (it redraws its saved prices).
- Label design for the rack (discussed, not written up): CH32V003 is enough for LED-digit labels (8 segments + up to 7 COMs + UART/DE fits its 18 pins), with one PNP transistor per digit and a resistor per segment, plus a 1/8-unit-load RS-485 chip for 60–80 labels per cable and 12/24 V on the cable.

---

## 2026-11-25 (later): quick LED version with only wires
**Why**
- The user has no shift registers, resistors or capacitors yet, and wants a demo with the parts on hand: ESP32, digits, wires.

**Design**
- 5 digits multiplexed directly: segments a–g and DP on GPIO 4, 5, 6, 7, 10, 3, 1, 0 (LOW = on).
- Digit COMs on GPIO 21 (TX), 20 (RX), 2, 8, 9 (HIGH = on).
- An esp_timer drives the scan: 400 µs ticks, 5 ticks per digit, and brightness = how many of the 5 ticks the digit is lit.
- All pins at `GPIO_DRIVE_CAP_0`, as the current limit since there are no resistors.

**Changed**
- Circuits 13–14.
- `firmware/led_direct_test`.
- `firmware/esl_led_direct`: built from `esl_led7`, same page and API, one label.

**Tested on hardware**
- ❌ Not yet (compiles only).

**Open**
- Build circuit 13 (1 digit), run `led_direct_test`, then circuit 14 and `esl_led_direct`.
- Strapping pins 2, 8, 9 are used as COM outputs. If the board won't boot with digits attached, unplug the GPIO 9 wire, power up, and plug it back in.

---

## 2026-11-25: switch to 0.56" LED digits (client decision)
**Context**
- The client dropped e-paper for now because of cost.
- New parts: 20 × 0.56" single-digit 7-segment LEDs (10 red, 10 green), Star Glow 056 RCA and Sun 056 CA, both **common anode**.
- A label is 5 digits, so 20 digits = 4 labels.

**Design**
- One **74HCT595** per digit, all chips in ONE chain: DATA GPIO 3, CLOCK GPIO 10, LATCH GPIO 1, OE GPIO 0 (PWM brightness).
- Static drive, so no multiplexing and no flicker.
- **Chain return:** the last chip's pin 9 goes to RX (GPIO 20) through a 10k/20k divider. The firmware counts the chips by pushing a single 1 through the chain, without disturbing the display, so new labels appear automatically.
- Segment map: QA→a … QG→g, QH→DP. Common anode means a segment is ON when its output is LOW (the firmware inverts).

**Changed**
- Circuits 9–12 (digit pinout, 1 digit, 1 label, 4 labels) and the parts table in `docs/circuits/README.md`.
- `firmware/led7_test`: wiring test.
- `firmware/esl_led7`: the phone app.

**Tested on hardware**
- ❌ Nothing yet. Both sketches compile; the page was checked in a browser with pretend data.
- E-paper (`esl_epaper`): the 2.9" panels showed scrambled pictures once a 2.13" HAT shared the CLK/DIN wires. Unresolved, parked.

**Open**
- Confirm the digits really are common anode (1-minute test in circuit 9).
- Buy 74HCT595 ×20, 330 Ω ×160, 0.1 µF ×20, 10k ×2, 20k ×1, and a 5 V 2 A adapter.
- Build circuit 10 → run `led7_test` → circuit 11 → `esl_led7`.

---

## 2026-11-22: e-paper app with auto-detect, first e-paper hardware tests
**Changed**
- `firmware/epd_test`: no-Wi-Fi test that draws "E-PAPER 1/2" and logs how long each refresh took.
- `firmware/esl_epaper` (new main app): up to 4 e-paper slots (CS 9/21/7/5, BUSY 20/8/6/4).
  - **Auto-detect:** BUSY pin with a pull-down, plus a SWRESET command; a real panel pulses BUSY.
  - **New panels:** found at startup, or with the **Find new labels** button (pulses the shared RST, which flashes every label once).
  - **Panel type per slot** is set in Settings on the page; default 2.9" V2 for slots 1–2 and 2.13" V3/V4 for slots 3–4.
  - **Features:** name, price, SALE with the old price crossed out and % off, badges, EAN-13 barcode, QR code, phone photo (dithered on the phone), invert, countdown, flash, slideshow, message, identify.
  - **Robustness:** SPI at 1 MHz; the web server is served during refreshes (GxEPD2 busy callback); a label whose refresh times out is marked "Not answering" and skipped; the page shows "Updating shelf…" / "On shelf ✓" per label.
- Added circuit 8 (`docs/circuits/08-esp32-4-epapers.svg`).

**Tested on hardware**
- ✅ Two 2.9" (SKU 12956, V2 driver) on slots 1–2, and one 2.13" HAT (V3/V4 driver) on slot 4: all found and drawn. Photos sent from Android Chrome over the phone hotspot.
- ❌ **Don't** pulse the shared RST periodically: it broke labels 1–2 mid-update. Hot-plug without a reset doesn't find a newly powered panel, hence the button.
- ❌ Lowering GPIO drive strength on CLK/DIN (`GPIO_DRIVE_CAP_0`) made the 2.9" panels undetectable; reverted.
- ⚠️ Saw one `Busy Timeout!` on slot 2 (a 20 s freeze) after the 3rd panel was added, with garbled pictures. Probably signal quality on the long shared CLK/DIN jumpers. The 1 MHz SPI and the timeout skip are the mitigations; still to confirm over a longer run.

**Open**
- Slot 3 not tested (the 4th panel wasn't detected yet; check its CS 7 / BUSY 6 wiring).
- If garbled pictures continue: shorten the CLK/DIN wires, or add about 100 Ω in series on CLK at the ESP32.

---

## 2026-11-18: 4-label firmware, circuits, handoff
**Changed**
- Added `firmware/esl_4labels`: 2 LCDs + 2 × 2.9" e-paper, one phone page with an All / LCD / E-paper filter.
- Added `firmware/lcd_test4`, a wiring test for up to 4 LCDs.
- Added `docs/circuits/` with 7 full-pinout diagrams (generated by `docs/generate/make_circuits.py`).
- Added `docs/PROJECT.md`, `AGENTS.md`, and the rack and label architecture diagrams.

**Tested on hardware**
- ✅ Circuits 1 and 2: `lcd_price`, `lcd_test`, and `esl_wifi_demo` with phone control over a phone hotspot (Android, Chrome).
- ❌ Not tested: `esl_4labels` (the e-paper modules had just arrived, not wired yet), `lcd_test4`, RS-485.
- The web page for `esl_4labels` was only checked in a desktop browser with pretend data.

**Open**
- Wire Circuit 5/6, upload `esl_4labels`, and check that both e-papers draw. If a panel is blank, try the V1 driver (see AGENTS.md).
- Confirm the 2.9" module version (V1/V2) from the sticker on the back.
