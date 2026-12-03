# E-paper shelf label system (Dec 2026)

_Written 2 Dec 2026. The current direction; it replaces the LED label for now._

> **3 Dec 2026:** the POC brief rev 2 ([POC-BRIEF-rev2.md](POC-BRIEF-rev2.md)) now defines two tags, LCD and 2.13" e-paper. The boards below were updated to Rev B for it: [esl-epd-revB](../hardware/esl-epd-revB/README.md), [esl-box-revB](../hardware/esl-box-revB/README.md), [esl-rail-revB](../hardware/esl-rail-revB/README.md). Status: [POC-PLAN.md](POC-PLAN.md). The costs and electricity figures here still hold.

**In one line:** wired e-paper labels that click onto a shelf rail anywhere. One label PCB fits every raw 2.13" to 2.9" panel; one main box per rack runs about 100 labels from the shop's Wi-Fi. For 10,000 labels the electricity is about **45 kWh a month (≈ ₹450)**, and almost all of that is the main boxes.

---

## 1. Why e-paper now

- **LED labels were rejected.** With 20,000-30,000 labels per shop, LEDs lit all day cost far too much electricity. The team's own estimate was about $10,000 a month. Our estimate for the LED Rev A design, worked out by the same method as section 5, is in that section.
- **Custom LCD glass (FSTN/STN, wide viewing angle) is on hold** until the team finishes the display spec. Nothing here depends on it.
- **E-paper uses power only while the picture changes.** The rest of the time it keeps showing the price with zero power, readable from any angle like paper.
- **Raw panels, not modules.** We buy the bare glass with its flat cable, not a module with a driver board, and put the driver circuit (the "booster") on our own label PCB. That's the cheapest way at volume.

## 2. The system at a glance

```
 Shop Wi-Fi                 one per rack                    one per shelf          many per shelf
 ┌────────┐   Wi-Fi    ┌──────────────────────┐   3 wires   ┌─────────────────┐   spring pins   ┌───────────┐
 │ phone / │ ─────────▶ │ MAIN BOX  ESL-BOX    │ ──────────▶ │ RAIL  ESL-RAIL  │ ◀────────────── │ LABEL     │
 │ laptop  │           │ ESP32-C3, 12 V in,    │ +12V GND    │ 3 gold lanes on │  click on and   │ ESL-EPD + │
 └────────┘            │ 8 shelf ports         │ DATA        │ the shelf edge  │  slide anywhere │ e-paper   │
                       └──────────────────────┘             └─────────────────┘                 └───────────┘
```

| Board | What it is | Status | Files |
|---|---|---|---|
| **ESL-EPD Rev A** | The label: 56 × 27 mm PCB behind any 2.13"-2.9" raw panel | Designed, checked (ERC/DRC 0), ready to order | [hardware/esl-epd-revA](../hardware/esl-epd-revA/README.md) |
| **ESL-BOX Rev A** | Main box: Wi-Fi, 12 V in, 8 shelf ports | Designed, checked (ERC/DRC 0), ready to order | [hardware/esl-box-revA](../hardware/esl-box-revA/README.md) |
| **ESL-RAIL Rev A** | Prototype shelf rail: 500 × 12 mm strip with 3 gold lanes | Designed, checked (ERC/DRC 0), ready to order | [hardware/esl-rail-revA](../hardware/esl-rail-revA/README.md) |

- **The wires:** +12 V, GND and one shared DATA wire. DATA is open-drain, idle at 3.3 V, 19,200 baud. Each label is found by the chip's factory serial number, so nobody sets addresses.
- **How a label clicks on:** see [the wiring page](reports/2026-12-01-slide-anywhere-wiring.html). Its 3 spring pins, stacked 4 mm apart top to bottom, press on the rail's 3 lanes.

## 3. Which panels one PCB supports

All of these use the same 24-pin, 0.5 mm flat cable, the same pin-out and the same reference driver circuit. We checked the Good Display datasheets on 2 Dec 2026. Prices are for a single panel.

| Size | Panel (Good Display) | Pixels | Panel outline (mm) | Price for 1 | Notes |
|---|---|---|---|---|---|
| 2.13" | GDEY0213B74 | 250 × 122 | 59.2 × 29.2 × 1.0 | $5.07 | Same size as our Waveshare 2.13" (V4) |
| 2.13" | GDEM0213B74WT | 250 × 122 | 59.2 × 29.2 × 1.0 | quote | **Works down to −25 °C**: for chillers |
| 2.66" | GDEY0266T90 | 296 × 152 | 71.8 × 36.3 × 1.0 | $5.27 | |
| 2.7" | GDEY027T91 | 264 × 176 | 70.4 × 45.8 × 1.0 | $7.23 | Longer cable (24 mm): fold the extra |
| 2.9" | GDEY029T94 | 296 × 128 | 79.0 × 36.7 × 1.2 | $6.46 | = Waveshare 2.9" V2, our bench panel |
| 2.9" | GDEY029T71H | 384 × 168 | 80.0 × 35.6 × 1.0 | quote | Sharper (SSD1685 chip) |

- **Not supported:** the 2.15" (GDEW0215T12: 34-pin cable) and 3.1" (GDEY031T10: 25-pin, 0.3 mm). No 3.0" mono panel with this cable was found.
- **How one board fits them all:** the PCB (56 × 27 mm) is smaller than the smallest panel. The panel is taped to the bare front of the PCB, and its flat cable wraps round the PCB edge into the connector on the back. The plastic case is different for each size; the PCB is the same.
- **Telling the label its size:** two solder jumpers (ID0, ID1) on the back give 4 size codes, and the main box can also set it.
- **Normal temperature range:** most panels are rated 0-50 °C. For chiller and freezer shelves, use the −25 °C panel.

## 4. What a label costs

The parts list with prices is generated from the design: [hardware/esl-epd-revA/PARTS.md](../hardware/esl-epd-revA/PARTS.md). Rows marked "est." are estimates until we have factory quotes.

| Per 2.13" label | at 1,000 | at 10,000+ | Source |
|---|---|---|---|
| PCB parts (38 parts, LCSC) | $0.80 | ~$0.70 | PARTS.md; LCSC volume tiers 10-15 % lower |
| Bare PCB, 56 × 27 mm, ENIG | ~$0.08 est. | ~$0.05 est. | JLCPCB area pricing |
| Machine assembly (one side) | ~$0.20 est. | ~$0.12 est. | JLCPCB |
| **E-paper panel 2.13"** | **$2.50-3.50 est.** | **$1.80-2.50 est.** | $5.07 for one; **quote needed** |
| Plastic case + clip (not designed) | ~$0.20 est. | ~$0.15 est. | |
| Share of rail (about 11 labels per metre) | ~$0.10 est. | ~$0.05 est. | Production rail needs a quote |
| Share of main box (100 labels per box) | ~$0.12 | ~$0.10 | Box parts $4.39 + PCB, assembly, adapter, case |
| **Whole label, installed** | **≈ $4.0-5.0 (₹350-440)** | **≈ $3.0-3.7 (₹260-330)** | |

- **The panel is about 70 % of the cost.** Everything else is about $1.30. A 2.9" panel adds about $1.
- **The $1 target isn't possible with e-paper.** Even the cheapest panel costs more than that. The LED label was about $1.83 at 1,000 but used far more power. Published figures for complete commercial e-paper tags are $2-8 at 10,000+, which is weak evidence; our $3-3.7 sits in that range.
- **To lower the cost:** get a Good Display factory quote at 10k / 100k (biggest lever); buy the CH32V006 when it's back in stock (same price, more memory, no change); use a SOT-23 regulator (−$0.05); use a production rail.

## 5. Electricity: 10,000 labels for a month

The numbers come from `python3 docs/generate/epaper_power.py`. Every input is listed in that file with its datasheet source; change the update rate or tariff with `--updates` and `--tariff`.

| Per label | Value |
|---|---|
| Idle current (all day) | 14 µA at 12 V = 0.17 mW |
| Energy per full update | 0.18 J (3 s refresh at 3.5 mA + MCU 3 mA for 1.5 s, at 12 V) |
| Energy per day | 4.2 mWh (idle all day + 4 updates) |

| 10,000 labels, one month | kWh | ₹ at ₹10/kWh | $ |
|---|---|---|---|
| Labels (incl. adapter loss) | 1.5 | 15 | 0.17 |
| 100 main boxes (Wi-Fi on all the time) | 43.2 | 432 | 4.91 |
| **Total** | **45** | **447** | **5** |

| 30,000 labels, one month | kWh | ₹ at ₹10/kWh | $ |
|---|---|---|---|
| Labels | 4.5 | 45 | 0.51 |
| 300 main boxes | 129.6 | 1,296 | 14.73 |
| **Total** | **134** | **1,341** | **15** |

- **The whole 10,000-label system uses about 62 W on average,** about as much as 3 LED tube lights. 97 % of that is the main boxes' Wi-Fi and adapters. The labels add only 2 W in total.
- **For comparison, the LED Rev A label by the same method** (25-60 mA each at 12 V, an estimate, not measured): 2,500-6,100 kWh a month for 10,000 labels, or ₹25,000-61,000.
- **Lowering the boxes' share:** fewer, bigger boxes (one per aisle), Wi-Fi power-save mode, or a wired link to the boxes. The main box assumption (0.6 W) needs to be measured on the first boards.

## 6. Speed and capacity

- **One price change:** about 20 bytes on the DATA wire (≈ 10 ms), then the label refreshes by itself for about 3 s (1.5 s in fast mode).
- **A whole rack of 100 labels:** labels refresh in parallel, so about 10-20 s. The refresh power is tiny: 100 × 3.5 mA is about 0.35 A spread over 8 ports.
- **Per main box:** 8 shelf ports with a 0.5 A fuse each. We plan about 100 labels per box and 30-50 per DATA line; the DATA line count is an estimate until the rail test.
- **Panel rules** (datasheets):
  - At least 180 s between refreshes of the same label.
  - A full refresh after 5 fast or partial ones.
  - Refresh at least once every 24 h, and store panels showing white.
  - The firmware will enforce these.

## 7. What's built and what isn't

| Item | Status |
|---|---|
| Label PCB, main box PCB, rail PCB | ✅ Designed in KiCad 10, ERC/DRC zero, Gerbers + JLCPCB BOM/CPL in each `fab/` |
| Label firmware (CH32V003) | ❌ Not written. Plan: wake on DATA, draw the price in strips (2 KB RAM), SSD1680 driver per size code |
| Main box firmware (ESP32-C3) | ❌ Not written. Plan: reuse the `esl_epaper` web page; add port switching and the label protocol |
| Plastic case and rail profile | ❌ Not designed. The STEP files in each `fab/` are the starting point |
| Bench test of a raw panel | Possible today: the Waveshare 2.13" driver HAT on the bench takes raw panels on its flat-cable socket, with the existing `firmware/esl_epaper` |

## 8. First prototype order (suggested)

| What | Qty | Where | Approx. |
|---|---|---|---|
| GDEY0213B74 (2.13") and GDEY029T94 (2.9") raw panels | 5 + 5 | Good Display store (buy-lcd) | $60 |
| ESL-EPD label, assembled | 10 | JLCPCB, `hardware/esl-epd-revA/fab/` | $40-70 with setup |
| AFC07-S24FCC-00 (bottom-contact connector), loose | 10 | LCSC C11057 | $1, in case the panel cable needs the other contact side |
| ESL-BOX main box, assembled | 2 | JLCPCB, `hardware/esl-box-revA/fab/` | $40-70 with setup |
| ESL-RAIL strips (300 or 500 mm) | 5 | JLCPCB, bare board | quote |
| 12 V 1-2 A adapter, 3-core wire | 2 | local | ₹500 |

## 9. Risks and open questions

1. **Panel price at volume.** It decides the product price. Ask Good Display (and a second maker) for 10k and 100k quotes.
2. **Cable wrap and connector contact side.** Check with a real panel before ordering more than 10 boards. The fallback connector shares the same footprint.
3. **Label memory.** The CH32V003 has 2 KB RAM, so it draws in strips. The CH32V006 (8 KB) is pin-compatible but out of stock today.
4. **Rail wear.** ENIG gold on the prototype rail is thin; the production rail needs brass or hard-gold strips.
5. **DATA over long rails.** Test 9 m with 30-50 labels before the bigger order.
6. **Temperature.** Most panels are rated 0-50 °C; chillers need the −25 °C panel.
