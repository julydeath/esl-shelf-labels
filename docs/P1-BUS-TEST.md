# P1: single-wire bus test on dev boards (bench guide)

_3 Dec 2026. Proof of concept P1 from the POC brief (docs/POC-BRIEF-rev2.md): show that one DATA wire works between the ESP32 gateway and CH32V003 tags **before any PCB is made**. The same firmware and laptop tool are used later for P2, P3, P6 and P7 on the real boards._

**Status:**
- **Software:** written and checked without hardware: the protocol host test, both firmwares compile, and the laptop tool runs end to end against simulated gateways (`python3 tools/bus_selftest.py --gateway`).
- **Hardware:** **not yet run.**

## What you need
| Item | Have it? |
|---|---|
| ESP32-C3 board (XH-C3M) | ✅ on the bench |
| CH32V003 dev board(s) + WCH-LinkE | ✅ 1 dev board. **Buy 9 more cheap CH32V003 dev boards** for the 10-tag tests |
| 4.7 kΩ resistor, jumper wires, breadboard | ✅ |
| 3 × LED + 330 Ω (red, green, blue) per tag | for the locate-light test |
| A long 3-core wire (1.5 m and 5 m) | for the rail-length test (config C4) before the rail PCBs arrive |

## Wiring
```
 ESP32-C3 (XH-C3M)                         each CH32V003 dev board
   GPIO4 ─────┐                              PD5 ── DATA
   GPIO5 ─────┼──────── DATA wire ───────────┘
   3V3 ── 4.7 kΩ ──┘                         GND ── GND
   GND ──────────────── GND wire ─────────── 3V3 ── 3V3 (or power the board from its own USB)
                                             PC3 / PC4 / PD2 ── LED + 330 Ω to GND (red / green / blue)
```
- **GPIO4** is the gateway's open-drain sender and **GPIO5** its receiver. Join both to the DATA wire.
- **Use the 3.3 V pull-up only.** The ESP32 pins aren't 5 V-tolerant. The 5 V pull-up test (config C3) needs the main box or the tag PCBs.
- **More tags:** connect PD5 and GND of every tag to the same two wires.

## Build and flash
**Gateway (ESP32-C3):**
```bash
arduino-cli compile --upload -p <port> --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc firmware/bus_gateway
```

**Tags (CH32V003):** build once.
```bash
python3 firmware/bus_tag_ch32/build.py
```
- This makes `firmware/bus_tag_ch32/build/bus_tag.hex` and `.bin`.
- It uses the RISC-V compiler that comes with the Arduino ESP32 core, so there's nothing new to install.
- On Windows, run it with `py`.

Then flash each tag with the WCH-LinkE (connect SWIO, GND, 3V3):
- **Windows:** WCH-LinkUtility → chip CH32V003 → open `bus_tag.hex` → Program.
- **Mac/Linux:** `minichlink -w firmware/bus_tag_ch32/build/bus_tag.bin flash -b`. minichlink comes from the ch32fun project (cnlohr/ch32fun) and needs `brew install libusb`. `wlink flash firmware/bus_tag_ch32/build/bus_tag.bin` also works.

Every tag gets the same firmware; each one finds its own id from its chip.

## Laptop tool
```bash
python3 -m pip install pyserial        # once
python3 tools/esl_bus.py ports         # find the gateway
python3 tools/esl_bus.py gw --port <port> --name GW1 --aisle 1 --side L
python3 tools/esl_bus.py scan          # finds every tag
python3 tools/esl_bus.py list
python3 tools/esl_bus.py text <tag> '$3.99'     then: gettext <tag>
python3 tools/esl_bus.py flash <tag> g 10 --pattern fast
python3 tools/esl_bus.py stress <tag> --count 10000
python3 tools/esl_bus.py watch --seconds 60     # unplug/plug tags and watch
```
- **Logs:** everything goes to `logs/esl_bus_<date>.log`.
- **Bindings:** tag-to-product bindings are kept in `esl_bus_db.json`.
- **Without hardware:** add `--sim 2x5` to any command to try it.
- **Raw commands:** you can type them into the gateway's serial monitor (115200). Type `help` for the list.

## Tests to run and record (POC brief section 12)
Record the configuration for each result: baud, number of tags, wire length, pull-up voltage.

| Brief test | How | Pass mark |
|---|---|---|
| 1 Bus reliability | `stress <tag> --count 10000` at 9,600, 19,200 and 38,400 (`baud <rate>`); with 2, then 10 tags on the wire; 1.5 m and 5 m of wire | under 1 failure per 1,000 at 19,200 |
| 2 Discovery | `scan` with all tags | every tag found, no manual ids |
| 3 Hot plug | `watch`, then plug a tag onto the wires | appears within 5 s, others unaffected |
| 4 Hot swap | plug and unplug one tag 100 times while `stress` runs on another | no lost messages on the other tag |
| 6 12 V on DATA | **not on dev boards**: they have no protection. Run on the tag PCBs | — |
| 8 DATA shorted to GND | short one tag's PD5 to GND, then `stress` another | record: we expect the bus to stop (single wire) |
| 9 Far-end voltage | measure 3V3 and DATA idle at the far end of 5 m | record |
| 23 Light latency | time from `flash` to light | under 1 s |
| 26 Light time-out | `flash <tag> r 30`, then pull the DATA wire | light stops after 30 s by itself |

## What's next after P1
- **Tag PCBs:** the same firmware runs on the LCD tag (ESL-LCD Rev A) and the e-paper tag. On the LCD tag, build with `--type lcd`.
- **LCD driving, e-paper drawing, sleep:** added in firmware v2.
- **Main box (ESL-BOX):** the gateway code moves to it with `BUS_TX_INVERT 1` and per-shelf pins.
