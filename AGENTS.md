# Guide for AI agents (and humans) working on this repo

> **Demo on a Windows PC (friend's house)?** Go straight to [`docs/DEMO-WINDOWS.md`](docs/DEMO-WINDOWS.md): no-PC quick start, one-command flash script `tools/windows/flash.ps1`, wiring check, demo script, troubleshooting.

Read this first. Then read [`docs/PROJECT.md`](docs/PROJECT.md) for the full design and decisions, and [`docs/circuits/README.md`](docs/circuits/README.md) for the wiring.

**PCB work:** the label options under discussion (cheap LED / LCD glass, mid-range graphic LCD, e-paper; parts, pins, costs) are in [`docs/LABEL-OPTIONS.md`](docs/LABEL-OPTIONS.md).

## What this is
An electronic shelf label (ESL) proof of concept.

> **Direction change (25 Nov 2026):** the client wants **0.56" 7-segment LED digits** for the PoC; e-paper is on hold because of cost. Labels are 5 digits each, driven by one 74HCT595 per digit in a single chain. See circuits 9–12 and `firmware/esl_led7`. **Quick version with only wires** (no chips/resistors, max one 5-digit label): circuits 13–14 and `firmware/esl_led_direct`.
- **Now:** one ESP32-C3 drives 7-segment LCDs and Waveshare 2.9" e-paper modules. A phone on the same Wi-Fi changes the prices from a web page that the ESP32 serves.
- **Later:** a rack of about 100 e-paper labels on an RS-485 cable, with one ESP32 "main box" per rack. See PROJECT.md sections 4–6.

## Hardware on the bench
- **ESP32-C3 board: XH-C3M V0.4** (ESP32-C3-MINI-1), native USB, **2.4 GHz Wi-Fi only**.
  - Use the pinout in `docs/circuits/` (all 30 pins drawn). Don't assume another board's pinout.
  - The board's TX and RX pins are GPIO 21 and 20.
- 2 × HT1621 6-digit 7-segment LCD (PDC-6X1).
- 2 × **Waveshare 2.9" e-paper module, SKU 12956**: black/white, 296×128, SPI, driver circuit on the module.
  - The code assumes the **V2** panel (GxEPD2 class `GxEPD2_290_T94_V2`).
  - If a panel stays blank or shows garbage, try `GxEPD2_290` (V1) in `firmware/esl_4labels/esl_4labels.ino`.
- Red MAX3485 RS-485 board (3.3 V, OK to use). Blue HW-097 MAX485 (5 V, **don't use with the ESP32**). CH340 USB-RS485 converter.
- CH32V003 dev board + WCH-LinkE programmer + 5 bare CH32V003F4P6 chips: for later RS-485 label work. Too little RAM (2 KB) for e-paper; the plan is CH32V203.
- Waveshare 2.13" e-paper + driver HAT (version not checked yet). A 3" 26-pin e-paper (on hold, no matching driver).

## Toolchain (macOS)
```bash
brew install arduino-cli
arduino-cli core update-index
arduino-cli core install esp32:esp32                       # tested: 3.3.13
arduino-cli lib install "HT1621" "GxEPD2" "Adafruit GFX Library"   # tested: HT1621 2.1.2, GxEPD2 1.6.9, Adafruit GFX 1.13.0
```
- **FQBN:** `esp32:esp32:esp32c3:CDCOnBoot=cdc`. CDC On Boot is needed for serial over native USB.
- **Port:** `arduino-cli board list`; it was `/dev/cu.usbmodem21101`.
- **Compile + upload:**
  ```bash
  arduino-cli compile --upload -p <port> --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc firmware/<sketch>
  ```
- **Serial log:** `python3 tools/serial_watch.py` (needs `pip install pyserial`), 115200 baud.

## Wi-Fi credentials
- Each Wi-Fi sketch folder needs a `secrets.h`: copy `secrets.example.h` and fill in the name and password.
- **`secrets.h` is git-ignored. Never commit it, print it, or paste its contents anywhere.**
- The network must be **2.4 GHz**. **A phone hotspot works.**
- Routers with a captive "pay your bill" page don't work.
- The ESP32's own access-point mode didn't work with Android Chrome.

## Firmware map
| Sketch | Circuit | Status |
|---|---|---|
| `firmware/lcd_price` | 1 | ✅ Tested |
| `firmware/lcd_test` | 2 | ✅ Tested |
| `firmware/esl_wifi_demo` | 1–2 | ✅ Tested: phone controls 2 LCDs |
| `firmware/lcd_test4` | 3 | ⚠️ Untested on hardware |
| `firmware/esl_4labels` | 4, 5, 6 | ⚠️ Compiles; **next thing to test**. The web page is in `page.h` |
| `firmware/epd_test` | 5 | ✅ Tested: both 2.9" e-papers draw |
| `firmware/epd_clear` | 8 | ✅ Tested: wipes every connected e-paper to white, prints a wiring check |
| `firmware/esl_epaper` | 8 | ✅ Main e-paper app: up to 4 e-papers, auto-detected, photo/QR/barcode/sale/animations |
| `firmware/esl_mixed` | 16 | ✅ Demo app (user: all 5 displays working, LCD 1 CS on GPIO 6). Windows: `docs/DEMO-WINDOWS.md`. Was ⚠️ Compiles: 3 e-papers (slots 1, 2, 4) + 2 LCDs on one phone page; LCDs share e-paper CLK/DIN |
| `firmware/led7_test` | 10–12 | ⚠️ Not built yet: wiring test for LED digits (counts chips, shows positions, segment walk) |
| `firmware/esl_led7` | 11–12 | ⚠️ Compiles, not built yet: **main LED app**, auto-counts digits, 5 per label, price / word+price / text / blink / brightness |
| `firmware/led_direct_test` | 13–14 | ⚠️ 1 digit ✅; 5 digits: digit 3 dark (open). QUICK test, digits wired straight to the ESP32; `ALL_ON` switch |
| `firmware/esl_led_direct` | 14 | ⚠️ Compiles, not built yet: **QUICK phone app**, one 5-digit label, only wires, multiplexed |
| `firmware/rs485_label` + `tools/send_price.py` | 7 | ⚠️ Untested on hardware |

### esl_4labels quick facts
- Labels 1–2 are LCDs, labels 3–4 are e-papers.
- **Startup:** LCD 1 flashes the IP (`IP  10`, `IP 156`…), e-paper 1 shows "Open on your phone: http://…", and the serial log prints it too.
- **HTTP API:**
  - `GET /` serves the page.
  - `GET /api/state` returns `{labels:[{type, mode, price, text, name}]}`.
  - `GET /api/set?s=1..4&m=price|sale|text|name|clear|identify&v=...` changes a label.
- **Refresh:** e-paper uses partial refresh, with a full refresh every 8 updates. Redraws happen in `loop()`, after the HTTP reply has been sent.
- **Storage:** values are saved in flash (Preferences namespace `esl4`).

## Next steps (in order)
1. Wire **Circuit 5 or 6**, upload `esl_4labels`, and get both 2.9" e-papers working from the phone.
2. Wire Circuit 7 and test RS-485: `tools/send_price.py 01 12.49` should change the LCD.
3. Get a CH32V203 dev board driving one e-paper over RS-485. That's the label "brain" for the rack design.
4. Design label PCB v1 (block diagram in `docs/label-and-box.svg`).

## Rules for working here
- **Keep old sketches working.** Add new sketches in new folders instead of rewriting tested ones.
- **Don't commit `secrets.h`.**
- **Diagrams:** if you change pins, update `docs/generate/make_circuits.py` and regenerate (`python3 docs/generate/make_circuits.py`), so the code, the diagrams and `docs/circuits/README.md` stay in sync.
- **Log your work:** when you finish a session, add an entry to [`docs/LOG.md`](docs/LOG.md) covering what you changed, what you tested on hardware, the results, and what's still open. This is how the next agent picks up.
