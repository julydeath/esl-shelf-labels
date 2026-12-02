# ESL Shelf Labels: project document and handoff

_Last updated: 18 Nov 2026_

> **Out of date (1 Dec 2026), kept for history.** This is the 18 Nov plan: e-paper labels on an RS-485 cable. The product is now 6-digit LED labels on 3 wires (+12 V, GND, DATA) with a slide-anywhere shelf rail. Start at [START-HERE.md](../START-HERE.md) and [PARTS-GUIDE.md](PARTS-GUIDE.md).

This is the single place to read before picking up the project. It covers what we're building, what works today, the design decisions with their reasons, and what comes next.

---

## 1. What we're building

**Electronic shelf labels (ESL)** for a shop. The prices on the shelf edge are small screens that update from a phone or computer, so nobody has to swap paper labels.

**Target shop**
- **50 racks.** Each rack is 30 ft long and about 10 ft high, with **5 floors**, and customers shop it **from both sides**.
- **10 labels per floor per side**, so **100 labels per rack** and **5,000 labels** in the shop.
- The final labels are **e-paper**. It shows the image with no power, is readable like paper, and only uses power when it changes.

---

## 2. What works today

| Date | Milestone | Code |
|---|---|---|
| 18 Nov 2026 | One HT1621 LCD shows `49.99`, then alternates `SALE` and the price | `firmware/lcd_price` |
| 18 Nov 2026 | Two LCDs on one ESP32 (shared WR/DATA, separate CS), checked with a test sketch | `firmware/lcd_test` |
| 18 Nov 2026 | **Phone controls both LCDs over Wi-Fi** (phone hotspot), with price, SALE, text, clear and identify | `firmware/esl_wifi_demo` |
| 18 Nov 2026 | RS-485 receiver label + PC sender written and compiled. **Not yet tested on hardware** | `firmware/rs485_label`, `tools/send_price.py` |
| In progress | **4 labels on one ESP32: 2 LCD + 2 × 2.9" e-paper**, one phone page with All / LCD / E-paper filter | `firmware/esl_4labels` |

Lessons from the Wi-Fi demo:
- The ESP32-C3 only does **2.4 GHz**.
- An unpaid router that shows a "service discontinued" page makes phones abandon that Wi-Fi.
- The ESP32's own access-point mode let the phone join, but Chrome on Android never loaded the page.
- **Using the phone's hotspot works.**

---

## 3. Hardware we have

| Part | Role | Status |
|---|---|---|
| ESP32-C3 (XH-C3M V0.4) × 3 | Demo controller now; **rack main box** later | ✅ In use |
| HT1621 7-segment LCD (PDC-6X1) × 2 | Quick proof of concept, numbers only | ✅ Working; kept for side-by-side demo |
| **Waveshare 2.9" e-paper module, SKU 12956** (arriving) | E-paper label for the demo. The driver circuit is on the module, so no HAT is needed | ✅ Main demo display |
| Waveshare 2.13" e-paper + driver HAT (24-pin) | Second e-paper option | ✅ Usable. Check the panel version (V2/V3/V4) before coding |
| 3" e-paper, 26-pin | Needs a 26-pin driver board | ⏸️ On hold, not wasted |
| Red MAX3485 RS-485 board (3.3 V) | RS-485 at the main box and for bus tests | ✅ Needed |
| Blue HW-097 MAX485 board (5 V) | Same job at 5 V. **Its output can damage 3.3 V chips** | ❌ Spare only |
| USB-RS485 converter (CH340) | Lets the laptop join the RS-485 cable for testing or listening | ✅ Development tool |
| CH32V003 dev board + WCH-LinkE | Learning the small label "brain". WCH-LinkE is the **programmer** for all CH32 chips | ✅ Needed (programmer) |
| CH32V003F4P6 bare chips × 5 | Tiny label brains for soldering onto a PCB | ⚪ OK for bus tests with LCDs. **Too little memory (2 KB) for e-paper** |
| Power adapter | Powers the rack cable | ✅ Voltage and amps still to confirm |

### Waveshare 2.9" e-paper module (SKU 12956): facts
- **Colours: black and white only.** Waveshare's own sample code can also show 4 grey levels. Red/black/white and red/yellow versions exist, but they are **different SKUs** (the "B", "C" and "G" models), not this one.
- **Resolution:** 296 × 128 pixels. **Active area:** 66.9 × 29.1 mm. **Module size:** 89.5 × 38 mm.
- **Power:** 3.3 V or 5 V. **Interface:** SPI, with 8 wires: VCC, GND, DIN, CLK, CS, DC, RST, BUSY.
- **Refresh:** full refresh about 2–3 s (flashes black/white); **partial refresh** under 1 s (no flashing).
- **Keeps the image with no power**, and draws power only while changing.
- One picture is 296 × 128 / 8 = **4.7 KB of memory**. This is why the label brain must have more than 2 KB of RAM.

---

## 4. The three ways to build a rack, and why we pick option 3

The key fact: **an e-paper is only a screen.** It needs a "brain" within a few cm of it to receive a message and draw it.

| | How | Good | Bad | Verdict |
|---|---|---|---|---|
| **1. One ESP32, many screens wired directly** | Short SPI wires from one ESP32 to each screen | Simplest; nothing extra | **About 8 screens max** (pins run out); wires only work up to **about 50 cm** | ✅ Demos only (today's 4-label demo) |
| **2. One ESP32 per label** | Every label has its own ESP32 on Wi-Fi (or ESP-NOW) | No cable between labels; same code as now | The most expensive brain × 100 per rack; Wi-Fi uses a lot of power; every label needs power or a battery | ⚪ Possible, but costly |
| **3. One main box per rack + RS-485 cable + small brain per label** | The box has the ESP32 (Wi-Fi). One cable runs label to label. Each label has a cheap brain, an RS-485 chip and an e-paper | **Cheapest per label at scale.** One cable carries messages and power; up to 1,200 m | Needs our own label PCB | ✅ **Chosen for the product** |

### Why every label needs both an RS-485 chip and a brain (option 3)
| Part | Job | Without it |
|---|---|---|
| RS-485 chip | Turns weak chip signals into strong cable signals and back. It's the label's "phone line" | The brain can't hear the cable; chip signals die after about 50 cm |
| Brain (MCU) | Hears "label 37: 12.49" and draws it | The RS-485 chip only passes signals; nothing can draw |
| E-paper | The screen | Nothing to see |

### Dev board vs bare chip
They are the **same chip**. The dev board has it pre-soldered with pins, for the breadboard **now**. Bare chips go onto **our PCB later**. The **WCH-LinkE** programs both.

### Better brain for e-paper
The **CH32V003 has 2 KB RAM**, which is too small for one 4.7 KB e-paper picture. Use the **CH32V203**: same maker, same WCH-LinkE programmer, similar price, **20 KB RAM**.

---

## 5. One rack (option 3)

![Rack architecture](rack-architecture.svg)

- **1 main box per rack** with **2 cables**, one per side, about 50 labels each.
- The cable runs **label to label** (a daisy chain) with **4 wires: A, B, +12 V, GND**. A network cable (CAT5/6) with RJ45 sockets works well.
- A **120 Ω terminator** goes at each end of each cable: one in the box, one at the last label.

### How many labels one main box can talk to
| RS-485 chip on the labels | Max labels per cable | Our need (50 per cable) |
|---|---|---|
| "Full load" (e.g. MAX3485, the red board) | 32 | ❌ |
| **"1/8 load"** (e.g. SN65HVD72-type, 3.3 V) | **256** | ✅ |

| Check | Our rack | Limit | OK |
|---|---|---|---|
| Labels per cable | 50 | 256 | ✅ |
| Cable length per side | about 50 m | 1,200 m | ✅ |
| Time to send prices to all 100 | under 1 s (about 15-byte messages) | — | ✅ |

---

## 6. What goes inside

![Main box and label](label-and-box.svg)

### Each label (our PCB, about 100 per rack)
1. **E-paper panel** on a ribbon connector (2.9" or 2.13")
2. **E-paper driver circuit**: a coil, a transistor, diodes and capacitors. This is the HAT's circuit copied onto our PCB.
3. **Brain:** CH32V203
4. **RS-485 chip:** 3.3 V, **1/8 load**
5. **Regulator:** 12 V → 3.3 V
6. **Cable IN and cable OUT sockets**
7. **Protection:** a fuse and surge diodes, so one bad label can't take down the rack
8. **Programming pins** for the WCH-LinkE
9. **ID**, from either a small switch or the chip's built-in serial number with a "pairing" step

### Main box (1 per rack)
- **ESP32**: joins shop Wi-Fi, runs the web page / receives prices, sends messages down the cables
- **2 × RS-485 chip**, one per cable
- **Power supply**, mains → 12 V, about 3 A. It powers the box and all labels through the cable.
- **120 Ω terminators** and **2 cable sockets**
- Optional status LED

### Things to design for
- **Power peaks:** e-paper draws more only while redrawing. The box updates labels **in batches of about 10**, not all 100 at once.
- **Shop level:** 50 boxes on Wi-Fi, with a central web app later that sends prices to every box.

---

## 7. Today's demo: 4 labels on one ESP32

![Wiring for the 4-label demo](circuits/06-esp32-2-lcds-2-epapers.svg)

All other circuits (1 LCD, 2 LCDs, 4 LCDs, e-paper only, RS-485) are in [circuits/](circuits/README.md).

| Display | Pins on the ESP32 |
|---|---|
| LCD 1 | CS 7, WR 4, DATA 6, VCC + LED+ 3.3V, GND |
| LCD 2 | CS 5, WR 4 (shared), DATA 6 (shared), VCC + LED+ 3.3V, GND |
| E-paper 1 | VCC 3.3V, GND, DIN 3, CLK 10, CS 9, DC 1, RST 0, BUSY RX (GPIO 20) |
| E-paper 2 | VCC 3.3V, GND, DIN 3, CLK 10, CS TX (GPIO 21), DC 1, RST 0, BUSY 8 (DIN/CLK/DC/RST shared) |

**Before wiring:**
- **Unplug the red RS-485 board**, because it uses pins 0, 1 and 3.
- On the 2.9" module, set the **interface switch to 4-wire SPI** ("0"), if it has one.
- The demo LCD wiring stays exactly as it is.

**Run it:**
1. Copy `firmware/esl_4labels/secrets.example.h` to `secrets.h` with the hotspot name and password.
2. Upload:
   ```bash
   arduino-cli lib install "GxEPD2" "Adafruit GFX Library" "HT1621"
   arduino-cli compile --upload -p /dev/cu.usbmodem21101 --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc firmware/esl_4labels
   ```
3. E-paper 1 shows "Open on your phone: http://…" and LCD 1 flashes the IP. Open it in Chrome on the phone.

**What the page does:**
- 4 cards with a filter: **All / 7-segment LCD / E-paper**.
- **LCD cards:** price, SALE (alternates the word and the price), 6-character text, clear, identify.
- **E-paper cards:** product name (20 characters), price, SALE (a black banner with the price, shown together), message (12 characters), clear, identify.

**If an e-paper stays blank or shows garbage:** the module may be an older V1. In `esl_4labels.ino`, change `#define EPD_DRIVER GxEPD2_290_T94_V2` to `GxEPD2_290`.

---

## 8. Next steps
1. **Today:** wire the 2 × 2.9" modules and run `esl_4labels`. That gives the side-by-side LCD vs e-paper demo.
2. **Bus test:** ESP32 + red RS-485 board → cable → CH32V003 dev board + RS-485 + LCD. This proves the rack protocol.
3. **Brain + e-paper:** order CH32V203 dev boards and get one driving a 2.9" e-paper.
4. **Label PCB v1**, based on the block diagram in section 6.
5. **Decisions still open:**
   - label size: all 2.9"?
   - black/white only, or a red version? Red is slower, about 15 s.
   - how labels mount on the shelf edge
   - connector type
   - power adapter rating

## 9. Repo map
```
firmware/esl_4labels/     4-label demo (2 LCD + 2 e-paper), page in page.h
firmware/esl_wifi_demo/   2-LCD Wi-Fi demo (working, kept as is)
firmware/lcd_price/       first LCD sketch
firmware/lcd_test/        LCD wiring test
firmware/rs485_label/     RS-485 label receiver (untested)
tools/send_price.py       RS-485 sender from the laptop
tools/serial_watch.py     serial log viewer
docs/                     this document, LOG.md, circuits/, generate/
firmware/lcd_test4/       wiring test for up to 4 LCDs
AGENTS.md                 start here (people and AI agents)
```
Wi-Fi credentials live in `secrets.h` in each sketch folder. It's **git-ignored**, so never commit it.
