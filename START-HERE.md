# Start here

_Reading map for the team. Updated 1 Dec 2026._

Find your role below and read the files in order. Each line says what you get from it.

---

## Where we are (1 Dec 2026)

- **Product:** an electronic shelf label. Six red LED digits show the price (e.g. `1299.50`). Prices change from a phone or computer, so nobody swaps paper labels.
- **Done:**
  - Bench demos on an ESP32: LCD, e-paper and LED digits, all controlled from a phone over Wi-Fi.
  - Display chosen: 0.56" red LED digits (the client picked LED over e-paper on cost).
  - Label PCB **Rev A** designed and checked in KiCad. Ready to order, but **don't order it** if we go with the rail (next point).
- **Decided:**
  - **3 wires to every label:** +12 V, GND and one shared DATA wire.
  - **Slide-anywhere contact rail** along the shelf edge: labels click on and slide anywhere, no tools.
- **Next:**
  1. Label **Rev B**, with contacts that fit the rail.
  2. The rail itself (prototype: long PCB strips).
  3. The main box (one per rack).
  4. The label's program (CH32V003 firmware).
- **Cost:** about **$1.83 (₹161) per label** at 1,000 labels. The target is about $1. [docs/PARTS-GUIDE.md](docs/PARTS-GUIDE.md), sections 3 and 4, shows the breakdown and how to get closer.

---

## Founders and CTO: what we're building, why, and what it costs

About 45 minutes in total.

| # | Read | You get |
|---|---|---|
| 1 | This page, "Where we are" | Status and next steps |
| 2 | [docs/PARTS-GUIDE.md](docs/PARTS-GUIDE.md) | Every part on the label: what it does, why we chose it, its price; cost per label; path to $1 |
| 3 | [docs/reports/2026-11-27-round2-display-options.html](docs/reports/2026-11-27-round2-display-options.html) | All display types compared (LED, LCD, colour screen, e-paper) with whole-label costs, and why LED digits |
| 4 | [docs/pcb/esl-led6-revA/design.html](docs/pcb/esl-led6-revA/design.html) | What the label looks like: 3D view, front, back, and "How it works" |
| 5 | [docs/reports/2026-12-01-slide-anywhere-wiring.html](docs/reports/2026-12-01-slide-anywhere-wiring.html) | How labels get power and data on the shelf, and why it has to be a rail |
| 6 | [docs/reports/README.md](docs/reports/README.md) | List of every decision so far, with dates and private online links |

**CTO, also read:**
- [hardware/esl-led6-revA/README.md](hardware/esl-led6-revA/README.md): the real PCB, its check results, and how to order it.
- [docs/pcb/esl-led6-revA/README.md](docs/pcb/esl-led6-revA/README.md): the circuit, the DATA wire spec, and open questions.
- [docs/LOG.md](docs/LOG.md): what was tried day by day, what worked, what failed.

**Optional background:**
- [docs/LABEL-OPTIONS.md](docs/LABEL-OPTIONS.md): cheap, mid-range and e-paper label tiers. Written before the 3-wire decision, so its RS-485 parts are out of date.
- [docs/reports/2026-11-27-click-on-contacts.html](docs/reports/2026-11-27-click-on-contacts.html): the earlier clip-on-cable idea that the rail replaced.

---

## Technicians: building, flashing and testing

**First, what the parts are:** [docs/PARTS-GUIDE.md](docs/PARTS-GUIDE.md). The "Words you'll see" table at the bottom explains the jargon.

### The label PCB
| # | Read | You get |
|---|---|---|
| 1 | [hardware/esl-led6-revA/README.md](hardware/esl-led6-revA/README.md) | Ordering from JLCPCB, hand assembly (sockets, displays, which way round), and what to check on the first boards |
| 2 | [hardware/esl-led6-revA/fab/esl-led6-revA-assembly-back.pdf](hardware/esl-led6-revA/fab/esl-led6-revA-assembly-back.pdf) and [-front.pdf](hardware/esl-led6-revA/fab/esl-led6-revA-assembly-front.pdf) | Where every part goes |
| 3 | [hardware/esl-led6-revA/fab/esl-led6-revA-schematic.pdf](hardware/esl-led6-revA/fab/esl-led6-revA-schematic.pdf) | The circuit, for fault-finding with a meter |
| 4 | [hardware/esl-led6-revA/fab/esl-led6-revA-hand-assembly.csv](hardware/esl-led6-revA/fab/esl-led6-revA-hand-assembly.csv) | The parts soldered by hand |
| 5 | [docs/pcb/esl-led6-revA/README.md](docs/pcb/esl-led6-revA/README.md) | "Assembly", "Bus (shelf cable)" and "Check on the first boards" sections |

**Not ready yet:** the label's own program (CH32V003 firmware). It's needed before a finished label can show a price. Programming uses the WCH-LinkE on test pads TP1 (SWIO) and TP3 (GND).

### The bench demos (ESP32)
| # | Read | You get |
|---|---|---|
| 1 | [AGENTS.md](AGENTS.md) | Tools to install, how to flash, which program is for which test, and the bench parts |
| 2 | [docs/circuits/README.md](docs/circuits/README.md) | Wiring diagrams and pin tables for every bench setup |
| 3 | [docs/DEMO-WINDOWS.md](docs/DEMO-WINDOWS.md) | The same on a Windows PC, with a one-command flash script |
| 4 | [docs/LOG.md](docs/LOG.md) | What has been tested and what's open. **Add an entry after every session.** |

**Tools they need:**
- **KiCad 10** (free; Windows, Mac or Linux), to look at the board.
- **arduino-cli**, for the ESP32. The Windows script installs it.
- **A multimeter.**
- **WCH-LinkE**, which we already have, for the label chip later.

---

## PCB designers, enclosure designers and the factory

| # | Share | What it is |
|---|---|---|
| 1 | [hardware/esl-led6-revA/](hardware/esl-led6-revA/README.md) (whole folder) | KiCad 10 project: schematic, board, our own part symbols and footprints |
| 2 | [hardware/esl-led6-revA/fab/](hardware/esl-led6-revA/fab/) | Factory files: Gerbers zip, JLCPCB parts list (BOM) and placement (CPL), PDFs, and the 3D model (`.step`) for the plastic case |
| 3 | [docs/pcb/esl-led6-revA/design.html](docs/pcb/esl-led6-revA/design.html) | Drawings with dimensions, the contact interface, notes for the PCB maker and the assembler |
| 4 | [docs/pcb/esl-led6-revA/README.md](docs/pcb/esl-led6-revA/README.md) | Exact coordinates, parts list with LCSC numbers, the 3-wire bus spec, datasheet links |
| 5 | [docs/PARTS-GUIDE.md](docs/PARTS-GUIDE.md) | Why each part is there |
| 6 | [docs/reports/2026-12-01-slide-anywhere-wiring.html](docs/reports/2026-12-01-slide-anywhere-wiring.html) | The rail, and what it needs from label Rev B |

**Tell them two things:**
1. **Rev A is a reference, not the final board.** Rev B moves the contacts for the rail (3 spring pins stacked top to bottom, no key holes). The rest of the circuit stays the same.
2. **Scripts generate these KiCad files** (`hardware/esl-led6-revA/build.sh`, Mac). If an outside designer takes over, they edit the KiCad files directly from then on, and we stop running the scripts. Agree who owns the files before anyone edits.

---

## Out of date: keep for history, don't hand out

| File | Why |
|---|---|
| [docs/PROJECT.md](docs/PROJECT.md) | The 18 Nov plan: e-paper labels on an RS-485 cable. Both changed since. |
| [README.md](README.md) (below its "Start here" line) | The first demo: two LCDs on an ESP32 |
| [docs/rack-architecture.svg](docs/rack-architecture.svg), [docs/label-and-box.svg](docs/label-and-box.svg) | Drawn for the RS-485 / e-paper plan |

---

## How to open the files

| Type | How |
|---|---|
| `.md` | Click it on GitHub; it shows as a formatted page. |
| `.html` | GitHub shows these as code. Download the file (or clone the repo) and double-click it to open in a browser. For the decision pages there are also private online links in [docs/reports/README.md](docs/reports/README.md); share them from the claude.ai menu. |
| `.pdf`, `.csv` | Any PDF reader; Excel or Google Sheets. |
| `.kicad_pro` | KiCad 10 (free, kicad.org). Look, but don't save changes (see the PCB section above). |

## Folder map

| Folder | What's in it |
|---|---|
| `docs/reports/` | Decision pages, one per round, kept unchanged |
| `docs/pcb/` | Label design package: drawings, parts list, netlist (generated) |
| `hardware/` | KiCad projects and factory files |
| `firmware/` | ESP32 programs for the bench demos (and an early RS-485 label test) |
| `docs/circuits/` | Bench wiring diagrams |
| `tools/` | Serial log viewer, Windows flash script, RS-485 test sender |
| `docs/generate/` | Scripts that make the diagrams and the design package. Edit these, not their output. |
