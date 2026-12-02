# ESL Shelf Labels – PoC

> 👉 **New to the project? Read [START-HERE.md](START-HERE.md)**: who reads what (founders, technicians, PCB designers), current status and cost. Current design (e-paper, 2 Dec 2026): [docs/EPAPER-SYSTEM.md](docs/EPAPER-SYSTEM.md).
> The rest of this README describes the first demo (18 Nov 2026).

Electronic shelf label proof of concept: **one ESP32 drives two shelf LCDs**, and a **phone on the same Wi-Fi** changes prices from a web page.

Status (18 Nov 2026): the Wi-Fi demo works end to end. Both displays are controlled from an Android phone (Chrome) over the phone's own hotspot. Next: a 4-label demo (2 LCD + 2 × 2.9" e-paper) in `firmware/esl_4labels`.

📄 **Full project document, design decisions and rack plan: [docs/PROJECT.md](docs/PROJECT.md)**
🔌 **All circuit diagrams (1 LCD, 2 LCDs, 4 LCDs, 1–2 e-papers, LCD + e-paper, RS-485): [docs/circuits/](docs/circuits/README.md)**
🤖 **Picking this up (person or AI agent)? Start with [AGENTS.md](AGENTS.md), then log your work in [docs/LOG.md](docs/LOG.md).**
🪟 **Running the demo on Windows? [docs/DEMO-WINDOWS.md](docs/DEMO-WINDOWS.md)** (one command: `powershell -ExecutionPolicy Bypass -File tools\windows\flash.ps1`)

---

## Hardware

| Part | Notes |
|---|---|
| ESP32 board | **XH-C3M V0.4** (ESP32-C3-MINI-1), native USB. **2.4 GHz Wi-Fi only.** |
| LCD × 2 | HT1621 6-digit 7-segment LCD "PDC-6X1", 3.3 V |
| RS-485 (not used in the Wi-Fi demo) | Red MAX3485 board (3.3 V), USB-RS485 converter. The blue HW-097 MAX485 is a 5 V part, so don't use it. |
| Later | 2.13" e-paper HAT |

### ESP32 pinout (label side up, antenna at the top)

```
 Left            Right
 GND             GND
 TX              3.3V
 RX              3.3V
 GND             2
 9               3
 8               GND
 GND             RST
 7   ← LCD1 CS   GND
 6   ← DATA      0   (RS-485 DI)
 5   ← LCD2 CS   1   (RS-485 DE+RE)
 4   ← WR        10
 GND             GND
 18 (USB)        5V out
 19 (USB)        5V in
 GND             GND
```
Avoid 18/19 (USB), TX/RX, RST and the 5 V pins. Pins 2, 8 and 9 are strapping pins.

### Wiring: two LCDs

| LCD pin | LCD 1 | LCD 2 |
|---|---|---|
| CS | GPIO **7** | GPIO **5** |
| WR | GPIO **4** | GPIO **4** (shared) |
| DATA | GPIO **6** | GPIO **6** (shared) |
| VCC + LED+ | 3.3V | 3.3V |
| GND | GND | GND |

More LCDs: share WR and DATA, and give each LCD its own CS pin.

### Wiring: RS-485 (red MAX3485 board, for the wired-bus version)

| Red board | ESP32 |
|---|---|
| VCC | 3.3V |
| GND | GND |
| RO | GPIO 3 |
| DI | GPIO 0 |
| DE + RE (tied together) | GPIO 1 |
| A / B / GND terminal | A / B / GND of the USB-RS485 converter |

Fit a 120 Ω terminator only at the two ends of the bus.

---

## Repo layout

```
firmware/
  esl_4labels/     ← 2 LCDs + 2 × 2.9" e-paper, one phone page (All / LCD / E-paper)
  esl_wifi_demo/   ← Wi-Fi + phone web page, 2 LCDs (working)
  lcd_test4/       ← wiring check for up to 4 LCDs
  lcd_price/       ← step 1: one LCD alternates "SALE" and 49.99
  lcd_test/        ← wiring check: LCD1 shows 111111, LCD2 shows 222222
  rs485_label/     ← RS-485 receiver label (compiled, not yet tested on hardware)
docs/              ← PROJECT.md, LOG.md, circuits/ (all wiring diagrams), generate/ (diagram scripts)
tools/
  send_price.py    ← send "01 12.49" etc. over the USB-RS485 converter
  serial_watch.py  ← read the ESP32's serial log (115200 baud, auto-reconnects)
```

---

## Setup (macOS)

```bash
brew install arduino-cli
arduino-cli core update-index
arduino-cli core install esp32:esp32          # tested with 3.3.13
arduino-cli lib install "HT1621"              # valerionew, tested with 2.1.2
```

Python tools (pyserial):
```bash
uv venv --managed-python --python 3.12 .venv
uv pip install pyserial
```

Board settings:
- FQBN: `esp32:esp32:esp32c3:CDCOnBoot=cdc` (CDC On Boot is needed for serial output over native USB)
- Port: `/dev/cu.usbmodem…` (find it with `arduino-cli board list`)

---

## Run the Wi-Fi demo

1. **Wi-Fi details:** copy `firmware/esl_wifi_demo/secrets.example.h` to `secrets.h` and fill in the name and password. `secrets.h` is git-ignored.
   - It must be a **2.4 GHz** network. A phone hotspot works well; ours was on channel 1.
   - The name must match **exactly**, including spaces, brackets and capitals. If it's wrong, the serial log prints `hotspot NOT visible` followed by a list of the networks it can see.
2. **Upload:**
   ```bash
   arduino-cli compile --upload -p /dev/cu.usbmodem21101 \
     --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc firmware/esl_wifi_demo
   ```
3. **Find the address:** LCD 1 shows the IP at startup, one number at a time (`IP  10`, `IP 156`, …). It's also in the serial log:
   ```bash
   .venv/bin/python tools/serial_watch.py
   ```
4. **Phone:** stay on the same Wi-Fi, or be the hotspot yourself. Open `http://<that IP>` in Chrome. Type `http://` in full.

### The web page
One card per shelf, each with a live preview of the LCD:
- **Set price**: 0–9999.99, two decimals
- **SALE + price**: alternates `SALE` (1.5 s) and the price (3 s)
- **Show text**: up to 6 characters. It's a 7-segment display, so some letters look rough.
- **Clear**
- **Identify**: shows `SHELF1` / `SHELF2` for 2.5 s, to tell which display is which

Values are saved in flash (Preferences), so the labels show their last value after a power cut.

### HTTP API
| Request | What it does |
|---|---|
| `GET /` | The phone page |
| `GET /api/state` | JSON for both labels |
| `GET /api/set?s=1&m=price&v=12.49` | `s` = shelf 1 or 2, `m` = `price` / `sale` / `text` / `clear` / `identify` |
| `GET /hi` | Tiny test page |

---

## What we learned (troubleshooting)

- **"Only one LCD works":** upload `lcd_test`. Each LCD must show its own number. If one display shows both numbers, two CS wires are on the same pin. Both CS pins must be set HIGH **before** `begin()`, which the demo already does.
- **The ESP32 can't see 5 GHz networks.** Use 2.4 GHz.
- **An unpaid or captive router** (shows a "service discontinued" page) makes phones drop or bypass that Wi-Fi. Use a phone hotspot instead.
- **The ESP32's own network** (`USE_OWN_HOTSPOT 1`, "ShelfLabels-Demo", 192.168.4.1): the phone joined and the request reached the board, but **Chrome on Android still said "site can't be reached"**. We tried a DNS captive portal, answering the phone's internet checks, and lower TX power, and none of them made it reliable. We dropped it and used the phone hotspot.
- **The TX power is lowered** to 8.5 dBm (`WiFi.setTxPower`). Cheap ESP32-C3 boards are known to have trouble at full power, and it's plenty for a demo.
- **Serial log tags:** `[wifi] join failed, reason code 201` means the network wasn't found (wrong name or 5 GHz). `[http] button: …` appears for every tap on the page.

---

## Steps done so far

1. Installed the toolchain and showed `49.99` on one LCD (`lcd_price`).
2. Alternated `SALE` and the price.
3. Learned about RS-485, and wired and compiled an RS-485 receiver label (`rs485_label`) plus a PC sender (`tools/send_price.py`). Not yet tested end to end.
4. Wired a second LCD on CS 5, with WR/DATA shared, and verified both with `lcd_test`.
5. Built the Wi-Fi demo with the phone web page. Tried the ESP32's own hotspot (unreliable) and switched to the phone hotspot (works).

## Next ideas
- Test RS-485 end to end: `rs485_label` + `send_price.py` through the USB converter.
- Swap to the 2.13" e-paper HAT, which uses SPI and can show real text, graphics and barcodes.
- More labels per ESP32: one extra CS pin each.

### RS-485 quick test (when ready)
```bash
arduino-cli compile --upload -p /dev/cu.usbmodem21101 \
  --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc firmware/rs485_label
.venv/bin/python tools/send_price.py 01 12.49
.venv/bin/python tools/send_price.py 01 SALE
.venv/bin/python tools/send_price.py 01 CLR
```
The label replies `01 OK` or `01 ERR`.
