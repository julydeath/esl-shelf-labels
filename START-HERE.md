# Start here

_Reading map for the team. Updated 3 Dec 2026._

> **New (3 Dec): Nitin's POC brief rev 2** ([docs/POC-BRIEF-rev2.md](docs/POC-BRIEF-rev2.md)): two tags on one rail. **Tag A is LCD** (low cost), **Tag B is e-paper**, and both get a locate light, a QR code and a location. **Status per POC:** [docs/POC-PLAN.md](docs/POC-PLAN.md). Built for it so far:
> - **Boards, all to the brief and ready to order:** LCD tag ([esl-lcd-revA](hardware/esl-lcd-revA/README.md)), e-paper tag ([esl-epd-revB](hardware/esl-epd-revB/README.md)), main box / gateway ([esl-box-revB](hardware/esl-box-revB/README.md)) and rail ([esl-rail-revB](hardware/esl-rail-revB/README.md)).
> - **The P1 bus test:** firmware + laptop tool, [docs/P1-BUS-TEST.md](docs/P1-BUS-TEST.md).

Find your role below and read the files in order. Each line says what you get from it.

---

## Where we are (2 Dec 2026)

- **Product:** wired electronic shelf labels. Prices change from a phone or computer, so nobody swaps paper labels.
- **Direction change (2 Dec):**
  - **LED digits were rejected:** too much electricity for 20,000-30,000 labels per shop.
  - **A custom LCD (FSTN/STN glass) is on hold** until the team finalises the display spec.
  - **We're building e-paper now:** raw 2.13" to 2.9" black-and-white panels. They use power only while the picture changes.
- **Done:**
  - Bench demos on an ESP32: LCD, e-paper and LED, all controlled from a phone over Wi-Fi.
  - **Three new PCBs designed and checked in KiCad (ERC/DRC zero), ready to order:**
    - E-paper label **ESL-EPD**: one PCB for every 2.13"-2.9" panel.
    - Main box **ESL-BOX**: one per rack, Wi-Fi, 8 shelves.
    - Shelf rail strip **ESL-RAIL**.
- **Decided:**
  - **3 wires to every label:** +12 V, GND, DATA.
  - **Slide-anywhere contact rail** on the shelf edge: labels click on and slide anywhere, no tools.
- **Next:**
  1. Order prototypes: panels from Good Display, plus the 3 PCBs from JLCPCB.
  2. Label firmware (CH32V003).
  3. Main box firmware (ESP32-C3).
  4. Plastic case and rail profile.
  5. Panel price quote at 10k/100k.
- **Cost and power:**
  - **≈ $4-5 per installed 2.13" label at 1,000, ≈ $3-3.7 at 10,000+.** The e-paper panel is about 70 % of that.
  - **Electricity for 10,000 labels: about 45 kWh a month (≈ ₹450).**
  - Details: [docs/EPAPER-SYSTEM.md](docs/EPAPER-SYSTEM.md).

---

> **Looking at the boards in KiCad:** [docs/KICAD-GUIDE.md](docs/KICAD-GUIDE.md) shows how to open each board, find any part, follow a connection and see it in 3D, with a "where is what" table for every board.

## Founders and CTO: what we're building, why, and what it costs

About 45 minutes in total.

| # | Read | You get |
|---|---|---|
| 1 | This page, "Where we are" | Status and next steps |
| 2 | [docs/POC-BRIEF-rev2.md](docs/POC-BRIEF-rev2.md) and [docs/POC-PLAN.md](docs/POC-PLAN.md) | **Nitin's plan** (LCD tag + e-paper tag, eight POCs, cost targets) and where each POC stands |
| 2b | [docs/EPAPER-SYSTEM.md](docs/EPAPER-SYSTEM.md) | **The main document:** why e-paper, supported panel sizes, the 3 boards, cost per label, electricity for 10,000 labels, speed, risks, first order |
| 3 | [docs/PARTS-GUIDE-EPAPER.md](docs/PARTS-GUIDE-EPAPER.md) | Every part on the label and main box by job, in plain words, with prices |
| 4 | [docs/reports/2026-12-01-slide-anywhere-wiring.html](docs/reports/2026-12-01-slide-anywhere-wiring.html) | How labels get power and data on the shelf, and why it has to be a rail |
| 5 | [docs/reports/README.md](docs/reports/README.md) | List of every decision so far, with dates and private online links |

**CTO, also read:**
- The three board READMEs: [label](hardware/esl-epd-revA/README.md), [main box](hardware/esl-box-revA/README.md), [rail](hardware/esl-rail-revA/README.md). They cover check results, circuits, ordering and what to test first.
- [docs/generate/epaper_power.py](docs/generate/epaper_power.py): the electricity model. Every input has its source; you can rerun it with your own numbers.
- [docs/LOG.md](docs/LOG.md): what was tried day by day, what worked, what failed.

---

## Technicians: building, flashing and testing

**First, what the parts are:** [docs/PARTS-GUIDE-EPAPER.md](docs/PARTS-GUIDE-EPAPER.md). It has a jargon table at the bottom.

### Run the P1 bus test now (no PCB needed)
[docs/P1-BUS-TEST.md](docs/P1-BUS-TEST.md): wiring, building and flashing, the laptop tool, the tests to record. The protocol is in [docs/BUS-PROTOCOL.md](docs/BUS-PROTOCOL.md).

### The e-paper and LCD boards
- **LCD tag (Tag A):** [hardware/esl-lcd-revA/README.md](hardware/esl-lcd-revA/README.md). Glass socket pin-out, bench LCD header, contrast trimmer, ordering.

| # | Read | You get |
|---|---|---|
| 1 | [hardware/esl-epd-revA/README.md](hardware/esl-epd-revA/README.md) | The label: how the panel and its cable go on, the panel size jumpers, ordering, programming, first checks |
| 2 | [hardware/esl-box-revA/README.md](hardware/esl-box-revA/README.md) | The main box: power, USB programming, the 8 shelf ports and which pin drives which |
| 3 | [hardware/esl-rail-revA/README.md](hardware/esl-rail-revA/README.md) | The rail strip: lanes, feed wires, joining strips |
| 4 | `hardware/<board>/fab/*-assembly-*.pdf`, `*-schematic.pdf` | Where every part goes; the circuit for fault-finding |
| 5 | `hardware/<board>/PARTS.md` | Every part, what it does and its LCSC number |

**Not ready yet:** firmware for the label and the main box.

**Test you can do now:** a raw e-paper panel works on the bench with the Waveshare driver HAT's flat-cable socket and the existing `firmware/esl_epaper`.

### The bench demos (ESP32)
| # | Read | You get |
|---|---|---|
| 1 | [AGENTS.md](AGENTS.md) | Tools to install, how to flash, which program is for which test |
| 2 | [docs/circuits/README.md](docs/circuits/README.md) | Wiring diagrams and pin tables for every bench setup |
| 3 | [docs/DEMO-WINDOWS.md](docs/DEMO-WINDOWS.md) | The same on a Windows PC, with a one-command flash script |
| 4 | [docs/LOG.md](docs/LOG.md) | What's tested and what's open. **Add an entry after every session.** |

**Tools:**
- **KiCad 10** (free; Windows, Mac or Linux) to look at the boards.
- **arduino-cli** for the ESP32.
- **WCH-LinkE** (we have one) for the label chip.
- **A multimeter.**

---

## PCB designers, enclosure designers and the factory

| # | Share | What it is |
|---|---|---|
| 1 | [hardware/esl-lcd-revA/](hardware/esl-lcd-revA/README.md), [hardware/esl-epd-revB/](hardware/esl-epd-revB/README.md), [hardware/esl-box-revB/](hardware/esl-box-revB/README.md), [hardware/esl-rail-revB/](hardware/esl-rail-revB/README.md) (the Rev A e-paper, box and rail folders are superseded) | KiCad 10 projects: schematic, board, project symbols and footprints, README |
| 2 | `hardware/<board>/fab/` | Factory files: Gerbers zip, JLCPCB BOM + CPL, priced BOM, PDFs, **STEP 3D model** for the case |
| 3 | [docs/EPAPER-SYSTEM.md](docs/EPAPER-SYSTEM.md) | Panel sizes and outlines the case must fit, the system, the risks |
| 4 | [docs/reports/2026-12-01-slide-anywhere-wiring.html](docs/reports/2026-12-01-slide-anywhere-wiring.html) | The rail and label contact idea |

**Tell them two things:**
1. **One label PCB, many cases.** The PCB is the same for 2.13"-2.9". Each panel size needs its own case, which must hold the panel, the PCB and the folded flat cable, and clip onto the rail.
2. **Scripts generate these KiCad files.** Each board's data is in `scripts/design.py`; `build.sh` (Mac) rebuilds everything through the shared [hardware/common/kgen.py](hardware/common/kgen.py).
   - If an outside designer takes over, they edit the KiCad files directly from then on, and we stop running the scripts.
   - Agree who owns the files before anyone edits.

---

## On hold or history (don't hand out as current)

| File | Why |
|---|---|
| [hardware/esl-led6-revA/](hardware/esl-led6-revA/README.md), [docs/pcb/esl-led6-revA/](docs/pcb/esl-led6-revA/README.md), [docs/PARTS-GUIDE.md](docs/PARTS-GUIDE.md) | LED label: complete, but rejected for power (2 Dec). Kept in case it's needed |
| [docs/LABEL-OPTIONS.md](docs/LABEL-OPTIONS.md), round 1 and 2 reports | Display option studies from 27 Nov (LED, LCD, screens, e-paper), useful background for the custom-LCD decision |
| [docs/PROJECT.md](docs/PROJECT.md) | The 18 Nov plan: e-paper on an RS-485 cable |
| [README.md](README.md) (below its "Start here" line) | The first demo: two LCDs on an ESP32 |
| [docs/rack-architecture.svg](docs/rack-architecture.svg), [docs/label-and-box.svg](docs/label-and-box.svg) | Drawn for the RS-485 plan |

---

## How to open the files

| Type | How |
|---|---|
| `.md` | Click it on GitHub (or Azure DevOps); it shows as a formatted page. |
| `.html` | Download it and double-click to open in a browser. The decision pages also have private online links in [docs/reports/README.md](docs/reports/README.md). |
| `.pdf`, `.csv`, `.png` | Any PDF reader; Excel or Google Sheets; any image viewer. |
| `.kicad_pro` | KiCad 10 (free, kicad.org). Look, but don't save changes. Walk-through: [docs/KICAD-GUIDE.md](docs/KICAD-GUIDE.md). |
| `.step` | Any CAD program (Fusion, FreeCAD, SolidWorks), for the case design. |

## Folder map

| Folder | What's in it |
|---|---|
| `hardware/esl-lcd-revA/`, `esl-epd-revB/`, `esl-box-revB/`, `esl-rail-revB/` | **Current:** LCD tag, e-paper tag, main box / gateway, rail (KiCad + factory files). The Rev A e-paper, box and rail folders are superseded |
| `hardware/common/` | The shared generator that builds those projects |
| `hardware/esl-led6-revA/` | LED label (on hold) |
| `docs/` | System document, parts guides, log, decision reports |
| `docs/generate/` | Scripts that make diagrams, packages and the power model. Edit these, not their output. |
| `firmware/` | ESP32 bench demos; **`bus_tag_ch32`** (tag firmware), **`bus_gateway`** (gateway), **`bus_proto`** (shared protocol) |
| `tools/esl_bus.py`, `tools/bus_selftest.py` | Laptop tool for the bus tests; self-test without hardware |
| `docs/circuits/` | Bench wiring diagrams |
| `tools/` | Serial log viewer, Windows flash script, RS-485 test sender |
