# How to open and read our boards in KiCad

_3 Dec 2026. For the team and Nitin. It takes about 30 minutes to go through all four boards._

## 1. Get KiCad and the files
1. **Install KiCad 10** (free) from kicad.org, for Windows, Mac or Linux. The boards were saved by KiCad 10, so **KiCad 9 or older can't open them.**
2. **Get the repo:**
   - On GitHub: `github.com/julydeath/esl-shelf-labels`, branch **`feature/epaper-4-labels`**. Use **Code → Download ZIP**, or `git clone`.
   - On Manoj's Mac it's already in `~/Developer/github/julydeath/esl-shelf-labels`.
3. **Unzip** it anywhere. Every board has its own folder under `hardware/`.

## 2. Which board is where
| Board | Folder | Open this file | Status |
|---|---|---|---|
| **LCD tag (Tag A)** | `hardware/esl-lcd-revA/` | `esl-lcd.kicad_pro` | ✅ current |
| **E-paper tag (Tag B)** | `hardware/esl-epd-revB/` | `esl-epd.kicad_pro` | ✅ current |
| **Main box / gateway** | `hardware/esl-box-revB/` | `esl-box.kicad_pro` | ✅ current |
| **Shelf rail strip** | `hardware/esl-rail-revB/` | `esl-rail.kicad_pro` | ✅ current |
| Old versions | `esl-epd-revA`, `esl-box-revA`, `esl-rail-revA`, `esl-led6-revA` (LED label) | | superseded or on hold: don't order |

**What's in each board folder:**

| Item | What it is |
|---|---|
| `*.kicad_pro` | The project: **double-click this one** |
| `*.kicad_sch` | The circuit (schematic) |
| `*.kicad_pcb` | The board layout |
| `README.md` | What the board is, how to order it, what to check |
| `PARTS.md` | Every part: what it does, LCSC number, price |
| `fab/` | Factory files: Gerbers zip, JLCPCB BOM and placement, **PDFs**, **pictures** (`fab/render/`), 3D model (`.step`) |
| `lib/` | Our own symbols and footprints (for example the RGB LED and the rail contacts) |
| `scripts/design.py` | The data the board is generated from (see section 7) |

**No KiCad?** Everything can be read without it:
- `fab/*-schematic.pdf` is the circuit.
- `fab/*-assembly-back.pdf` and `-front.pdf` show where each part goes.
- `fab/render/*.png` are pictures of the board.
- `PARTS.md` is the parts list.

## 3. Opening a board
1. **Double-click** `esl-lcd.kicad_pro` (or another board's `.kicad_pro`). The KiCad **project window** opens, with the file list on the left and big buttons on the right.
2. **Open the editors:**
   - **Schematic Editor** shows the circuit.
   - **PCB Editor** shows the board.
   - Open both: clicking a part in one highlights it in the other.
3. **Another board:** File → Open Project, then pick the next `.kicad_pro`. KiCad shows one project at a time.
4. **On a Mac,** use **Cmd** wherever this guide says Ctrl.

> **Please don't save changes.** These files are generated: anything you change by hand is overwritten the next time the board is rebuilt (section 7). Look, measure and print freely; close without saving. If KiCad says a file is "locked" from an earlier session, choose to open it anyway.

## 4. Reading the schematic (Schematic Editor)
- **Layout:**
  - The sheet is grouped by job, with a bold heading for each: **Rail contacts, Power, Bus, MCU, LCD / E-paper, Locate light**.
  - **Notes** at the bottom of the sheet summarise the board, its pins and its rules.
  - The **title block** (bottom right) has the board name, revision and date.
- **How the wiring reads:** there are almost no long wires. Every pin has a short stub with a **net name label** (for example `+3V3`, `DATA`, `SEG12`), and **pins with the same label are connected**.
  - **To follow a net:** put the mouse on a label and press **`** (the backtick key, left of 1). Everything on that net lights up, in the schematic and on the board. Press **~** to clear it.
- **To find a part:** press **Ctrl+F** and type its name, for example `U2`, `Q1`, `J2` or `HT1621`.
- **To see a part's details:** hover over it and press **E**, or double-click it. The window shows:
  - the value and footprint;
  - **LCSC** number, manufacturer and part number;
  - **Description**: what it's for, in plain words;
  - **Datasheet** link.
- **To move around:** scroll to zoom and drag with the middle button. **Home** fits the whole sheet (on a Mac without a Home key, use View → Zoom to Fit).
- **To check:** Inspect → **Electrical Rules Checker** → Run. It shows **0 errors** on every current board.

## 5. Reading the board (PCB Editor)
- **Front and back:**
  - On the tags, almost all parts are on the **back** (the side that faces the rail). The front faces the shopper.
  - **To look at the back the right way round:** View → **Flip Board View**. Use it again to go back.
- **Layers:**
  - Use the **Appearance** panel on the right. **F.Cu** (red) is the front copper; **B.Cu** (blue) is the back copper.
  - Untick a layer to hide it. Hiding F.Cu makes the back easier to read.
- **To find a part:** **Ctrl+F**, then type `U1` and so on. It zooms to the part and selects it.
  - Selecting it in the schematic also selects it here, and the other way round.
- **Part details:** hover and press **E**. The same LCSC and description fields as in the schematic.
- **Following connections:**
  - **`** (backtick) on a pad or track lights up the whole net.
  - Clicking a pad shows its net name at the bottom of the window.
- **To measure:** **Ctrl+Shift+M**, then click two points. The distance is shown in mm.
- **3D view:** **Alt+3** (Option+3 on a Mac), or View → 3D Viewer.
  - Drag to turn it, and scroll to zoom.
  - The toolbar buttons show the top, bottom and other sides.
  - Some parts have no 3D model and show as bare pads: the pogo pins, the panel connector and some headers. That's normal.
- **To check:** Inspect → **Design Rules Checker** → Run DRC. It shows **0 errors and 0 unconnected** on every current board.

## 6. Where everything is on each board
Positions are given **as you look at the back** (after View → Flip Board View), unless they say "front".

### LCD tag: `esl-lcd-revA` (64 × 40 mm)
| Look for | Where | Find it with |
|---|---|---|
| Glass sample socket (2×20) | **Front**, along the bottom edge. Pins 1–32 SEG0–31, 33–36 COM0–3, 37–38 glass ID, 39 GND, 40 3V3 | `J2` |
| Bench LCD module header (1×6) | **Front**, top right: CS, WR, DATA, GND, 3V3, LED+ | `J3` |
| Contrast knob | **Front**, top middle | `RV1` |
| Locate light (RGB LED) | **Front**, top left | `D20` |
| LCD driver (HT1621, 48 pins) | Back, bottom middle, just above the socket pins | `U2` |
| Brain (CH32V003) | Back, right | `U1` |
| Rail contacts +12 V / GND / DATA | Back, middle column, 5 mm apart | `P1`, `P2`, `P3` |
| Power (fuse, clamp, diode, 3.3 V regulator) | Back, top left | `F1 D1 D2 U3` |
| Data level shifter | Back, right of the contacts | `Q4` |
| Light switches | Back, top right | `Q1 Q2 Q3` |
| Programming pads | Back, right edge: SWIO, 3V3, GND, NRST | `TP1`–`TP4` |

### E-paper tag: `esl-epd-revB` (68 × 27 mm)
| Look for | Where | Find it with |
|---|---|---|
| Area where the 2.13" panel is taped | **Front**, everything except the right-hand tab | — |
| Locate light | **Front**, the tab on the right | `D20` |
| Panel cable connector | Back, right edge. **Panel pin k = connector contact 25 − k**; pin 1 is marked at the top | `J1` |
| Panel booster (makes ±20 V) | Back, top right: inductor, transistor, 3 diodes | `L1 Q1 D4 D5 D6` |
| Panel capacitors | Back, column beside the connector | `C10`–`C16` |
| Rail contacts | Back, middle, 5 mm apart | `P1 P2 P3` |
| Brain | Back, left | `U1` |
| Power | Back, top middle-left | `F1 D1 D2 U2` |
| Light switches | Back, far left, behind the LED | `Q5 Q6 Q7` |
| Panel size jumpers, programming pads | Back, bottom left | `JP1 JP2`, `TP1`–`TP4` |

### Main box / gateway: `esl-box-revB` (120 × 84 mm, all on the top)
| Look for | Where | Find it with |
|---|---|---|
| ESP32-C3 module (Wi-Fi) | Right edge; antenna over the copper-free corner | `U2` |
| 12 V input terminal | Left edge, top | `J1` |
| USB-C (programming, log) | Left edge, bottom | `J2` |
| 3.3 V converter | Left middle | `U1 L1` |
| 8 shelf terminals (+12 V, GND, DATA) | 4 along the top edge, 4 along the bottom | `J11`–`J18` |
| Per-shelf fuse, clamps, sender, receiver | Just inside each terminal | `F1n D1n D2n Q1n D3n` (n = 1–8) |
| **Pull-up jumper**: 1–2 = 3.3 V, 2–3 = 5 V | Middle | `J4` (and `U4` for 5 V) |
| Reset and boot buttons, status LED | Middle right | `SW1 SW2 D5` |

### Rail strip: `esl-rail-revB` (300 × 16 mm)
| Look for | Where |
|---|---|
| 3 gold lanes | The front: +12 V top, GND middle, DATA bottom; 3.2 mm wide, 5 mm apart |
| Wiring holes | Both ends, `J1` (feed end) and `J2` (far end) |

## 7. How these files are made (for engineers)
- **Nobody draws these boards by hand.** Each board's parts, prices, positions and connections are listed in **`scripts/design.py`**.
- **`build.sh`** then generates the whole KiCad project. It:
  - draws the schematic;
  - places the parts;
  - routes the tracks;
  - checks ERC and DRC (it stops unless both are zero);
  - writes every file in `fab/`.
- **To change a board:** edit `design.py`, run `hardware/<board>/build.sh` on the Mac, and look at the result in KiCad. The shared code is in `hardware/common/`.
- **If an outside PCB designer takes over:** they can edit the KiCad files directly from then on. After that we stop using the scripts for that board.

## 8. For Nitin: brief section → file
| Brief | Look at |
|---|---|
| 4: what to build | [POC-PLAN.md](POC-PLAN.md), "Order of work" |
| 5: shared platform (contacts, fuse, regulator, DATA rules) | Both tag schematics, groups "Rail contacts", "Power", "Bus" |
| 6.1: rail | `esl-rail-revB` |
| 6.2: gateway adapter | `esl-box-revB` (pull-up jumper J4) |
| 6.3: laptop tool | `tools/esl_bus.py`, [P1-BUS-TEST.md](P1-BUS-TEST.md) |
| 7: LCD tag | `esl-lcd-revA` and its README ("Findings for the brief") |
| 8: e-paper tag | `esl-epd-revB` and its README |
| 9: locate light | `D20` and `Q` switches on both tags |
| 12: tests | [P1-BUS-TEST.md](P1-BUS-TEST.md) (bus tests), each board README ("Still to check") |
| 13: costs | Each board's `PARTS.md` |
