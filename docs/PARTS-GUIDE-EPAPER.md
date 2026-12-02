# Parts guide: e-paper label, main box and rail

_For founders, the CTO and technicians. Written 2 Dec 2026 for **ESL-EPD, ESL-BOX and ESL-RAIL Rev A**._

What every part does, in plain words, and what it costs. The full part-by-part tables are generated from the designs, so they're always current:

| Board | Part-by-part table (purpose + price) | Parts per board |
|---|---|---|
| E-paper label ESL-EPD | [hardware/esl-epd-revA/PARTS.md](../hardware/esl-epd-revA/PARTS.md) | **$0.80** (+ the panel) |
| Main box ESL-BOX | [hardware/esl-box-revA/PARTS.md](../hardware/esl-box-revA/PARTS.md) | **$4.39** per box |
| Rail ESL-RAIL | no parts: bare gold-plated PCB | PCB only |

Costs for a whole installed label and the electricity bill are in [EPAPER-SYSTEM.md](EPAPER-SYSTEM.md), sections 4 and 5.

---

## 1. The label in one picture

```
 FRONT: the e-paper panel is taped on            BACK (rail side, as you look at it)
 ┌──────────────────────────────────┐            ┌──────────────────────────────────┐
 │  ┌────────────────────────────┐  │            │ power  3.3V      +12 o   booster │
 │  │  1299.50                   │  │            │ MCU              GND o    ┌───┐  │
 │  │  Basmati rice 5 kg         │◀─┼── cable ───┼─ test            DATA o   │J1 │◀─┼─ cable wraps
 │  └────────────────────────────┘  │   wraps    │ pads   level shifter      └───┘  │   round the edge
 └──────────────────────────────────┘   round    └──────────────────────────────────┘
        panel 2.13" to 2.9"                            PCB 56 x 27 mm, same for every size
```

How it works, in five steps:
1. **Power:** 12 V comes from the rail through the top spring pin.
2. **Safety:** a fuse, a surge clamp and a wrong-way diode protect the label and the shelf.
3. **3.3 V:** a tiny regulator makes 3.3 V. It wastes almost nothing while idle (2.5 µA).
4. **Data:** the brain (CH32V003) sleeps until the main box calls its serial number on the DATA wire. Then it wakes, draws the new price and sends it to the panel.
5. **Picture:** the **booster** makes the ±20 V the panel needs to move its ink. The panel then keeps the picture **with no power at all**.

---

## 2. Label parts, by job

| Job | Parts | In plain words | $ per label |
|---|---|---|---|
| **Rail contacts** | P1-P3: SMD spring pins | 3 gold spring-loaded pins, 4 mm apart, press on the rail's 3 lanes. They slide along the rail. | 0.14 |
| **Protection** | F1 resettable fuse, D1 and D3 surge clamps, D2 wrong-way diode | If a label shorts, its fuse opens (and resets) so the shelf keeps working. The clamps soak up static and spikes. | 0.07 |
| **3.3 V supply** | U2 HT7533-1, C1, C2 | Turns 12 V into 3.3 V. Chosen because it accepts up to 30 V and idles at 2.5 µA. | 0.10 |
| **Data level shifter** | Q2 AO3400A, R3 | Lets the 3.3 V brain talk on the DATA wire, and blocks 12 V if a label is ever forced on upside down. | 0.05 |
| **Brain** | U1 CH32V003F4P6, C6 | A 15-rupee 32-bit chip. Its factory serial number is the label's address, so nobody sets addresses. The CH32V006 (more memory) is a drop-in upgrade. | 0.18 |
| **Panel connector** | J1 AFC07 24-pin, 0.5 mm | The panel's flat cable plugs in here after wrapping round the PCB edge. | 0.06 |
| **Booster** | L1 inductor, Q1 switch, D4-D6 diodes, R1, R2, C3-C5 | The panel's own chip switches Q1 on and off quickly. Energy stored in L1 pumps up to about +20 V and down to about −20 V. Copied from the panel datasheet. | 0.16 |
| **Panel capacitors** | C10-C16, 1 µF each | Small energy tanks on each of the panel's internal supplies. | 0.05 |
| **Setup** | JP1, JP2 solder jumpers, TP1-TP4 test pads | Tell the label its panel size; pads for the programming jig. | 0 |
| | | **All label parts** (rows are rounded) | **0.80** |
| **E-paper panel** | bought separately | The display itself: 2.13" to 2.9", black and white. | **$5-6.50 for 1; est. $2-3.50 in bulk** |

## 3. Main box parts, by job

| Job | Parts | In plain words | $ per box |
|---|---|---|---|
| **Brain + Wi-Fi** | ESP32-C3-WROOM-02 module | The same chip as our bench board, as a certified module with its own antenna. | 2.21 |
| **12 V input** | screw terminal, SS34 diode, SMAJ15A clamp, 2 × 22 µF | Takes 12 V from a wall adapter, protected against wrong polarity and spikes. | 0.22 |
| **3.3 V supply** | TPS54202 buck, 10 µH inductor, capacitors, 2 resistors | An efficient (about 90 %) converter from 12 V to 3.3 V for the ESP32 (plus its supply capacitors). | 0.32 |
| **USB** | USB-C socket, ESD chip, 2 resistors | Plug in a laptop to program the box and see its log. | 0.19 |
| **Buttons and light** | 2 buttons, red LED, resistors | Reset, boot (for programming), status light, pull-ups. | 0.05 |
| **8 shelf ports** | per port: screw terminal, 0.5 A fuse, 2 clamps, 2N7002, 3 resistors, 1 diode | Each shelf gets its own fuse and protection. The 2N7002 "talks" on the shelf's DATA wire, and the diode "listens". | 1.41 |
| | | **All box parts** (rows are rounded) | **4.39** |

**Not included per box:** PCB and assembly (about $3-4 for small runs), a 12 V 1-2 A adapter (about $2-3) and an enclosure.

## 4. The rail

| Part | In plain words | Cost |
|---|---|---|
| ESL-RAIL strip, 500 × 12 mm | A long thin circuit board with 3 exposed gold lanes: +12 V, GND, DATA. It slides into a standard plastic price channel on the shelf edge. | PCB only. Production would be an extruded plastic rail with brass strips (needs a quote). |

---

## Words you'll see
The LED [parts guide](PARTS-GUIDE.md) has the basic words (LCSC, JLCPCB, BOM, ENIG, TVS, PTC, Schottky, pull-up, open-drain...). New ones here:

| Word | Meaning |
|---|---|
| **E-paper / EPD** | Electronic paper. Tiny black and white particles move when the panel is driven, then stay put with no power. |
| **Raw panel** | The bare e-paper glass with its flat cable, no driver board. Cheapest, but our PCB must make its high voltages. |
| **FPC** | Flexible printed circuit: the panel's thin flat cable. Ours has 24 contacts, 0.5 mm apart. |
| **Booster** | A small circuit that makes higher voltages (here about ±20 V) from 3.3 V. |
| **Charge pump** | The part of the booster that makes the negative voltage, using a capacitor and two diodes. |
| **Level shifter** | A one-transistor gate between two voltage levels. Here it protects the 3.3 V brain from the 12 V wire. |
| **SSD1680** | The chip inside most 2.13"-2.9" panels. Our firmware talks to it over SPI. |
| **Full / partial refresh** | Full: the whole screen flashes black and white to clean it (about 3 s). Partial: only the changed part updates (about 0.3-0.4 s). |
| **Buck converter** | An efficient switching regulator that steps a voltage down (12 V to 3.3 V). |
| **ESP32-C3** | The Wi-Fi chip in the main box, and on our bench board. |
