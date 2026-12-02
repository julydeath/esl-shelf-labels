# Parts guide: what each part does and what it costs

> **On hold (2 Dec 2026):** the LED label was rejected for electricity use. The current e-paper label, main box and rail are in [PARTS-GUIDE-EPAPER.md](PARTS-GUIDE-EPAPER.md).

_For founders, the CTO and technicians. Written 1 Dec 2026 for label **Rev A (ESL-LED6)**._

This explains every part on the label PCB in plain words: what it does, why we picked it, and its price. The shelf rail and the main box (controller) are at the end; they aren't designed yet.

- **Prices** are LCSC prices per piece when buying for 1,000 labels, read on 27 Nov 2026. ₹ uses ₹88 = $1.
- **The source data** is [`docs/pcb/esl-led6-revA/bom.csv`](pcb/esl-led6-revA/bom.csv) (opens in Excel). If that file changes, this page needs updating too.
- **Words you may not know** are explained at the bottom.

---

## 1. The label in one picture

```
 FRONT (shopper side)                 BACK (rail side, seen from behind)
 ┌────────────────────────────────┐    ┌────────────────────────────────┐
 │    ┌────────┐    ┌────────┐    │    │ power   contacts   brain driver│
 │    │ 1 2 9  │    │ 9.5 0  │    │    │ U3 F1   P1 P2 P3   U1    U2    │
 │    └────────┘    └────────┘    │    │ D1 D2   +12 GND DATA           │
 │       DS1           DS2        │    │ TP2 TP3            TP1 TP4     │
 └────────────────────────────────┘    └────────────────────────────────┘
        86 × 25 mm board, 1.6 mm thick, 2 copper layers, gold (ENIG) finish
```

How it works, in four steps:
1. **Power:** 12 V comes in from the shelf rail through the gold pads.
2. **Safety:** a fuse, a surge clamp and a wrong-way diode protect the label and the shelf.
3. **5 V:** a regulator turns the 12 V into 5 V for the chips and the LEDs.
4. **Data:** the **brain** (CH32V003) listens on the DATA wire for its own serial number, then tells the **LED driver** (TM1637) which digits to light.

Pictures, 3D view and the full circuit: [`docs/pcb/esl-led6-revA/design.html`](pcb/esl-led6-revA/design.html) (download and open in a browser).

---

## 2. Every part, by job

"Per label" is quantity × unit price. "Ref" is the name printed on the board and in the drawings.

### Display: what the shopper sees
| Ref | Part (LCSC) | What it does | Why this one | Per label |
|---|---|---|---|---|
| DS1, DS2 | **SP410561N**, 0.56" red 3-digit LED, ARKLED (C98924) | Two of them side by side show 6 digits with decimal points, e.g. `1299.50`. Digits are 14 mm tall. | Bright and readable from any angle (our LCDs were only readable straight on). Cheapest 0.56" 6-digit option in round 1. | $0.620 · ₹55 |
| J2–J5 | 6-pin socket strip, 2.54 mm (C40877) | Holds the displays so they can be pulled out and swapped. | **Prototype only**, so a bad display or wrong pin-out is easy to fix. Production solders the displays straight to the board. | $0.217 · ₹19 (prototype only) |

### Brain and LED driver
| Ref | Part (LCSC) | What it does | Why this one | Per label |
|---|---|---|---|---|
| U1 | **CH32V003F4P6**, WCH (C5187096) | The label's computer. Listens on the DATA wire, answers to its factory serial number (so nobody sets addresses by hand), and tells U2 what to show. | One of the cheapest 32-bit chips made, about 15 rupees. We already have its dev board and programmer (WCH-LinkE). | $0.173 · ₹15 |
| U2 | **TM1637**, Titan Micro (C5337160) | Lights the 6 digits by itself: switches each digit on in turn faster than the eye can see, with a steady current per segment and 8 brightness steps. | No resistor needed per segment, and the brain only needs 2 wires to it. Could be removed later to save money (see section 4). | $0.191 · ₹17 |
| R1, R2 | 10 kΩ resistors (C25804) | Hold U2's two control wires (CLK, DIO) at 5 V when nobody is talking. | Required by the TM1637 datasheet. | $0.002 · ₹0.2 |
| C7, C8 | 100 pF capacitors (C14858) | Filter electrical noise off those same two wires. | Required by the TM1637 datasheet. | $0.009 · ₹1 |
| C5, C6 | 100 nF capacitors (C14663) | One next to each chip's power pin. They supply the tiny instant bursts of current the chip needs, so it doesn't glitch. | Standard on every chip. | $0.005 · ₹0.4 |

### Power: 12 V in, 5 V out
| Ref | Part (LCSC) | What it does | Why this one | Per label |
|---|---|---|---|---|
| U3 | **78M05** 5 V regulator, TO-252 (C347278) | Turns 12 V from the rail into a steady 5 V. The extra voltage becomes a little heat. | Lighting a full digit takes about 120–140 mA for a moment. The smaller 78L05 only handles 100 mA; the 78M05 handles 1 A. | $0.050 · ₹4 |
| C1 | 1 µF capacitor, 50 V (C15849) | Steadies the 12 V side of the regulator. | Required by the regulator. Rated well above 12 V. | $0.008 · ₹1 |
| C2, C3 | 10 µF capacitors, 25 V (C15850) | C2 on the 12 V side, C3 on the 5 V side: smooth out ripples. | Required by the regulator. | $0.031 · ₹3 |
| C4 | 47 µF capacitor (C96123) | A small energy tank on the 5 V side. It covers the quick current pulses when digits switch, so they don't flicker. | Big enough for the LED pulses, still a small surface-mount part. | $0.048 · ₹4 |

### Protection: one bad label must not take down the shelf
| Ref | Part (LCSC) | What it does | Why this one | Per label |
|---|---|---|---|---|
| F1 | Resettable fuse, 200 mA (nSMD020-30V, C69680) | If the label shorts, it heats up and cuts the current. It resets by itself once cool. | All labels share the rail; without it one shorted label would pull down the whole shelf. | $0.030 · ₹3 |
| D2 | **SMAJ15A** surge clamp (TVS) (C113958) | Swallows voltage spikes above about 15 V: static from hands, switching the supply on, long wires. | Clamps just above our 12 V, so it never acts in normal use. | $0.033 · ₹3 |
| D1 | **B5819W** diode (C8598) | Lets current in only the right way. If power arrives the wrong way round, it blocks it from the chips (D2 and the fuse F1 deal with the rest), so nothing burns. | A Schottky diode wastes very little voltage. | $0.012 · ₹1 |
| R3 | 470 Ω resistor (C17710) | Sits between the DATA wire and the brain's pin and limits the current. | Even if 12 V lands on DATA by mistake, the brain survives. | $0.002 · ₹0.2 |
| D3 | **BAT54S** double diode (C19726) | Keeps the brain's DATA pin between 0 V and 5 V, whatever is on the wire. | Works together with R3. | $0.011 · ₹1 |

### On the board itself (no part to buy)
| Ref | What it is | What it does | Cost |
|---|---|---|---|
| P1, P2, P3 | Gold contact pads, 3 × 6 mm: +12 V, GND, DATA | Where the label gets power and data from the shelf. Gold (ENIG) because spring pins press on them many times. | In the PCB price |
| TP1–TP4 | Test pads: SWIO, +5V, GND, NRST | TP1 + TP3: load the brain's program with the WCH-LinkE. TP2 + TP3: check the 5 V with a meter. TP4: reset. | In the PCB price |
| H1, H2 | Key holes, Ø3.0 and Ø2.2 mm | Stop the label going on upside down. **Rev B removes them** (see section 5). | In the PCB price |
| — | The PCB: 86 × 25 mm, 2 layers, ENIG | Holds everything and connects it with copper tracks. | about $0.09 · ₹8 (est.) |

---

## 3. What one label costs (Rev A, at 1,000 labels)

| Line | $ | ₹ |
|---|---|---|
| Displays (DS1, DS2) | 0.62 | 55 |
| Brain + LED driver (U1, U2) | 0.36 | 32 |
| Power + protection + small parts (everything else) | 0.24 | 21 |
| **Parts subtotal** (from `bom.csv`) | **1.22** | **108** |
| PCB (est.) | 0.09 | 8 |
| Machine soldering of the small parts + setup (JLCPCB, est.) | 0.12 | 11 |
| Hand soldering of the 24 display pins ($0.0164 per pin, JLCPCB) | 0.39 | 35 |
| **Whole label, estimate** | **≈ 1.83** | **≈ 161** |

Rows are rounded, so they may not add up exactly.

- **The first 5 or 10 boards cost far more per board.** JLCPCB setup fees are $8–50 per order. Expect about ₹3,000–6,000 for 10 assembled boards with shipping ([LABEL-OPTIONS.md](LABEL-OPTIONS.md), section 4).
- **Prototype sockets** add $0.22 (₹19) per board and aren't in the total above.
- **Not included:** plastic case, the shelf rail, the main box, shipping and import duty.

---

## 4. How to get from $1.83 towards the $1 target

From the round-2 report ([`docs/reports/2026-11-27-round2-display-options.html`](reports/2026-11-27-round2-display-options.html), "Path to under $1"). All of these are estimates until we have factory quotes.

| Change | Saves per label (est.) |
|---|---|
| **No hand soldering:** a volume factory wave-solders the displays, or we use surface-mount displays | most of the $0.39 |
| **Drop the TM1637:** the brain lights the digits itself, using about 6 small transistors | about $0.15–0.19, minus $0.03 for the transistors |
| **Factory-direct prices** at 1 lakh+ (ARKLED, WCH, Titan Micro) | LCSC's own volume prices are already 10–45% lower |
| **Smaller board, many per panel:** JLCPCB charges by area | a few cents |

---

## 5. Coming in Rev B (for the slide-anywhere rail)

Explainer: [`docs/reports/2026-12-01-slide-anywhere-wiring.html`](reports/2026-12-01-slide-anywhere-wiring.html).

| Change | Why | Cost effect (est.) |
|---|---|---|
| **3 spring pins on the label** (e.g. LCSC C2826549), stacked top to bottom | They dip into the rail's 3 slots and press on its copper strips, anywhere along the shelf. | about +$0.11 (3 × $0.037 at 5,000 pcs) plus soldering |
| Gold pads P1–P3 and key holes H1, H2 removed | The rail has the copper now, and its shape stops a wrong fit. | none, or slightly less |
| Everything else stays | Displays, chips and circuit don't change. | none |

---

## 6. Outside the label (not designed yet)

### Shelf rail: one per shelf
- **What it does:** carries +12 V, GND and DATA along the shelf edge. The copper sits at the bottom of 3 narrow slots, so fingers can't reach it.
- **Prototype:** long thin PCB strips (e.g. 50 cm × 12 mm, 3 gold lanes) in a standard plastic price channel. A few dollars per metre in small batches.
- **Production:** an extruded plastic profile with brass strips pressed in. A one-time die cost, then cents per metre. **Needs a factory quote.**

### Main box (controller): one per rack
| Part | What it does |
|---|---|
| ESP32-C3 module | Wi-Fi and the phone web page. Sends prices down the DATA wires. Same chip as our bench board. |
| 12 V power supply, about 5 A | Powers every label on the rack. LEDs need about 3–4 A for 80 labels. |
| 3.3 V regulator | Powers the ESP32. |
| About 10 outputs, one per shelf: fuse + surge clamp + DATA driver (transistor with a 4.7 kΩ pull-up to 5 V) | A fault on one shelf can't kill the others, and the DATA wire gets the right levels. |

- **Capacity:** about 60–100 labels per box; an estimated 30–50 per DATA line.
- **Cost:** not priced yet. Spread over about 100 labels, it's an estimated $0.03–0.05 per label ([click-on contacts report](reports/2026-11-27-click-on-contacts.html)).

### Bench parts (proof of concept only, not in the product)
The ESP32 dev board, the HT1621 LCDs, the Waveshare e-papers and the RS-485 boards are listed in [AGENTS.md](../AGENTS.md), under "Hardware on the bench".

---

## Words you'll see

| Word | Meaning |
|---|---|
| **LCSC** | Chinese parts distributor. Every part has a number like C98924. JLCPCB uses LCSC parts for assembly. |
| **JLCPCB** | Factory that makes the bare boards and solders the small parts on. |
| **BOM** | Bill of materials: the parts list. |
| **CPL** | Placement list: where each part goes and which way round. |
| **Gerbers** | The drawing files the factory makes the board from. |
| **ENIG** | Gold surface finish on the copper. Needed where spring pins touch. |
| **SMD / THT** | Surface-mount (machine soldered on top) / through-hole (legs through the board, usually hand or wave soldered). |
| **Common anode (CA)** | All segments of one digit share the + side; the driver lights a segment by pulling its − side low. |
| **Regulator** | Turns a higher voltage into a steady lower one. |
| **TVS** | Surge clamp: does nothing until a spike arrives, then soaks it up. |
| **PTC fuse** | Fuse that resets itself after cooling. |
| **Schottky diode** | One-way valve for current that loses very little voltage. |
| **Pull-up** | A resistor that holds a wire at a known voltage when nothing drives it. |
| **Open-drain** | A pin that can only pull a wire down to 0 V. Many labels can share one wire this way without fighting. |
| **SWIO** | The CH32V003's one-wire programming pin. |
| **ERC / DRC** | KiCad's automatic checks: circuit rules / board layout rules. Both are zero on Rev A. |
