# Demo day on a Windows PC

This is the setup to record a demo: **3 e-papers + 2 LCDs on one ESP32-C3**, with prices changed from a phone. The firmware is `firmware/esl_mixed`, wired as [circuit 16](circuits/16-esp32-3-epapers-2-lcds.svg).

> **For Claude on this PC:** read this file first, then [AGENTS.md](../AGENTS.md). Your job is to get the demo running, not to change the design.
> - Don't commit `secrets.h`, and don't print what's in it.
> - Don't rewire pins in code. Fix loose wires instead.
> - Note what you did in [docs/LOG.md](LOG.md).

---

## 0. The fastest way: no PC at all

The board **already has the firmware and the Wi-Fi name and password saved**. If you use **the same phone hotspot** (same name, same password), skip the PC completely:

1. On the phone, turn on the **hotspot**.
   - It must be **2.4 GHz**. On Android, turn on "Extend compatibility" or pick the 2.4 GHz band.
2. Power the board from **any USB**: a phone charger, a power bank or the PC. Use the board's **"USB"** socket.
3. Wait about 10 s. **E-paper 1** shows `Open on your phone: http://10.x.x.x` for 20 seconds.
   - Another way to get the address: the hotspot's **connected devices** list shows `esp32c3-…`.
4. Open that address in **Chrome on the phone** that runs the hotspot, or any phone joined to it.
5. If the page doesn't load, or a label stays blank, see **Troubleshooting** below.

You only need the PC to **change the Wi-Fi** (a different phone or hotspot name), to **re-upload** the firmware, or to **watch the serial log**.

---

## 1. One-time setup on the Windows PC (about 10 minutes)

1. Install **Git**, if needed:
   ```powershell
   winget install --id Git.Git -e
   ```
2. Clone the repo and switch to the branch with this work. If it was merged, use `main`.
   ```powershell
   git clone https://github.com/julydeath/esl-shelf-labels.git
   cd esl-shelf-labels
   git checkout feature/epaper-4-labels
   ```
3. Plug the ESP32 into the PC using the board's **"USB"** socket (not "COM").
   - Windows 10/11 has the driver built in.
   - It shows in Device Manager → Ports as **"USB Serial Device (COMx)"**.
4. Run the helper script:
   ```powershell
   powershell -ExecutionPolicy Bypass -File tools\windows\flash.ps1
   ```
   It does everything in one go:
   - installs `arduino-cli` (with winget), the ESP32 core 3.3.13 and the libraries;
   - **asks for the hotspot name and password**, and saves them in `firmware\esl_mixed\secrets.h` (git-ignored);
   - finds the COM port;
   - compiles and uploads;
   - opens the serial log. Look for `Connected. Open http://…`.

   Options:
   - `-Port COM5` sets the port yourself.
   - `-NewWifi` changes the hotspot.
   - `-NoMonitor` skips the log.
   - `-Sketch epd_clear` wipes every e-paper white.

> The script hasn't been run on Windows yet. It was written on a Mac. If it fails, use the manual commands below; they do the same thing.

### Manual commands (same as the script)
```powershell
winget install --id ArduinoSA.CLI -e
```
Close and reopen PowerShell so `arduino-cli` is found, then:
```powershell
arduino-cli core update-index
arduino-cli core install esp32:esp32@3.3.13
arduino-cli lib install "GxEPD2@1.6.9" "Adafruit GFX Library@1.13.0" "HT1621@2.1.2" "QRCodeGenerator@0.0.1"
copy firmware\esl_mixed\secrets.example.h firmware\esl_mixed\secrets.h
notepad firmware\esl_mixed\secrets.h
```
In Notepad, put in the hotspot name and password, then save.
```powershell
arduino-cli board list
```
Find the COM port of the ESP32, then upload (here, COM5):
```powershell
arduino-cli compile --upload -p COM5 --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc firmware\esl_mixed
arduino-cli monitor -p COM5 -c baudrate=115200
```

---

## 2. Wiring check before recording

Full diagram: [circuit 16](circuits/16-esp32-3-epapers-2-lcds.svg). Pin notes: [circuits/README.md](circuits/README.md).

Pins are listed with the board **label side up, antenna at the top**:
- Left side, top to bottom: GND, TX, RX, GND, 9, 8, GND, 7, 6, 5, 4, GND, 18, 19, GND.
- Right side, top to bottom: GND, 3.3V, 3.3V, 2, 3, GND, RST, GND, 0, 1, 10, GND, 5V out, 5V in, GND.

| Wire | Goes to |
|---|---|
| All e-papers: CLK / DIN / DC / RST | GPIO 10 / 3 / 1 / 0 (shared) |
| E-paper slot 1: CS / BUSY | GPIO 9 / RX (20) |
| E-paper slot 2: CS / BUSY | TX (21) / GPIO 8 |
| E-paper slot 4: CS / BUSY | GPIO 5 / GPIO 4 |
| LCD 1 (and LCD 2): WR / DATA | GPIO 10 / GPIO 3 (the same wires as the e-paper CLK/DIN) |
| LCD 1: CS | **GPIO 6** (not GPIO 2: GPIO 2 never worked on this board) |
| LCD 2: CS | GPIO 7 |
| Every VCC (and LCD LED+) | 3.3V. **Never 5V.** |
| Every GND | GND |

E-paper slot 3 is switched off in this firmware, because its pins (7 and 6) are used for the LCD CS lines.

**Travel tip:** jumper wires come loose in a bag. Take a phone photo of the wiring before you leave, and press every wire in again on arrival. On the Mac, one "dead" e-paper was just a loose wire.

---

## 3. What to show in the video (about 2 minutes)

1. **Power on.** E-paper 1 shows the address and the LCDs show `CONN`. Open the page on the phone.
2. **Identify.** Tap Identify on each label: e-papers show `LABEL n` and LCDs show `LCd 1` / `LCd 2`.
3. **Price change.** Set a new price on LCD 1; it changes in about a second. Do the same on an e-paper; it takes about 2–3 s, which is normal for e-paper.
4. **Sale.** Put an e-paper on Sale: the old price is crossed out and the % off is shown. Put an LCD on Sale: it alternates between `SALE` and the price.
5. **E-paper extras:** a product name, a QR code or barcode, and a **photo from the phone camera**.
6. **Power off.** Unplug the board. The e-papers **keep the picture with no power**, which is the point of e-paper.
7. **Power on again.** All prices come back, because they are saved in flash.
8. **Clear.** It does a black, then white full refresh, so no ghost is left.

---

## 4. Troubleshooting

| Problem | Fix |
|---|---|
| Phone page won't load | Phone and board must be on the **same hotspot**. Use `http://` and the exact IP. Don't use the ESP32's own access point; it doesn't work with Android Chrome. |
| Board never joins the hotspot (serial shows `joining....` again and again) | The hotspot must be 2.4 GHz. Check the name and password spelling. Re-run the script with `-NewWifi`. |
| No COM port on Windows | Use the board's **"USB"** socket. The "COM" socket is a CH340 chip. Try another cable, since some cables only charge. |
| Upload fails ("No serial data received", "port busy") | Close any open serial monitor. Hold **BOOT**, tap **RST**, release BOOT, then upload again. |
| One e-paper blank or "Not answering" on the page | Loose wire, most likely BUSY, CS or VCC. Re-seat it and tap **Find new labels** on the page. |
| E-paper shows garbage | Wrong panel type. In Settings on the page, pick the type for that slot: 2.9" V2 for the 2.9" modules, 2.13" V3/V4 for the 2.13" HAT. |
| An LCD shows nothing | Check its CS wire (LCD 1 → **GPIO 6**, LCD 2 → GPIO 7). Check that WR/DATA are on 10/3 and VCC is on 3.3V. Swap the two LCDs to tell a bad LCD from a bad wire. |
| Faint old text (ghosting) on an e-paper | Press **Clear** on that label, or upload `-Sketch epd_clear`, then upload `esl_mixed` again. |
| The board won't start with everything plugged in | Unplug the GPIO 8 wire (a strapping pin), power up, then plug it back in. |
