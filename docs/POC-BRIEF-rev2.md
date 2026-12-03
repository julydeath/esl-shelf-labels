# ESL proof of concept: full brief for the engineering team

_Revision 2, 2 Dec 2026. From: Nitin. For: PCB design, firmware and bench test._
_Copied into the repo on 3 Dec 2026 as received. Status against this brief: [POC-PLAN.md](POC-PLAN.md)._

This replaces revision 1. It lists every proof of concept (POC) to build, every configuration to try, and every test to run.

## 1. Summary

We are building two shelf tags on one shared platform and one powered rail:

- **Tag A, LCD:** low-cost tag. Shows price and unit price on segment LCD glass. Product name and barcode are on a printed paper insert.
- **Tag B, e-paper:** full-information tag. Standard 2.13" black/white panel.

Every tag must have three things: a **locate light** for order pickers, a **QR code**, and an **approximate location** (aisle and side, known from its gateway).

Market: US grocery stores. Volume target: 1 lakh tags. Bulk prices will come from Shenzhen suppliers. **This POC has to prove everything else.**

The work is split into eight POCs (section 3). Together they answer "Gate 1" of the business plan in January 2027: does the bus work, and is the LCD readable?

**Factory cost targets (1 lakh units):** LCD tag about $1.15–1.25. E-paper tag $2.76 planning, $2.46 target. See section 12.

## 2. What is decided and what the POC must decide

| Item | Status | Value |
|---|---|---|
| Displays | Decided | Segment LCD (Tag A) and 2.13" B/W e-paper (Tag B) |
| Mounting | Decided | Rail with copper strips; tags snap in anywhere |
| Contacts | Decided | 3: +12 V, GND, DATA |
| Locate light, QR code, location | Decided | On every tag |
| NFC | Decided | Not in this version |
| Tag logic voltage | Proposed | 3.3 V on both tags (Rev A was 5 V) |
| Rail voltage | Proposed | 12 V for the POC; 24 V as a check (config C2) |
| Bus | Proposed | Single-wire, half-duplex UART, 19,200 baud, 8N1 |
| LCD glass type | **POC decides** | TN vs HTN vs FSTN |
| LCD layout | **POC decides** | Minimum, middle or maximum |
| LCD pin sharing | **POC decides** | 2-way, 3-way or 4-way |
| E-paper chip | **POC decides** | CH32V203 vs CH32V003 pass-through |
| Contact type | **POC decides** | Pogo pins vs stamped spring contacts |
| Locate light part | **POC decides** | Plain RGB LED vs built-in-controller type |
| LED tag (Rev A) | Fallback | Used only as the comparison in the display test |

## 3. The eight POCs

| # | POC | What it proves | Needs |
|---|---|---|---|
| P1 | Bus on dev boards | One data wire works between the ESP32 and CH32 chips, before any PCB is made | Parts on the bench today |
| P2 | Rail and contacts | Tags make reliable contact on a rail, and the contacts last | Rail PCB strips, both contact types |
| P3 | Gateway and laptop tool | Discovery, addressing, hot plug, fault recovery | Gateway adapter, laptop script |
| P4 | LCD tag | The LCD tag works on the rail; every glass sample can be tried on it | Tag A board, glass adapters |
| P5 | E-paper tag | The e-paper tag works on the rail; the cheap chip can drive it | Tag B board |
| P6 | Locate light | A picker can find a flashing tag; colours can be told apart | Light on both tag boards |
| P7 | QR code and location | A phone scan links a tag to a product; the system knows the aisle and side | QR stickers, two gateways |
| P8 | Display comparison | Which display reads best on a real shelf | Glass samples, e-paper tag, one LED digit |

Order: P1 this week with parts on hand. P2–P7 need the boards. P8 runs as glass samples arrive.

## 4. What to build

| Item | Quantity | Note |
|---|---|---|
| Tag A board (LCD) | 10 | Enough for the 10-tag bus test |
| Tag B board (e-paper) | 5 | |
| Glass adapter boards | One per glass sample | Small boards; see 7.1 |
| Rail PCB strips | 5 m in total, in sections of about 30 cm | Start with 1.5 m |
| Gateway adapter | 2 | Two are needed for the location test |
| Tag holder | A few | 3D-printed or cut plastic, so tags sit square on the rail |
| QR stickers | One per tag | Printed on paper for the POC |

Files to hand over: schematic PDF, parts list with LCSC numbers, placement file, Gerbers, firmware source, laptop tool, test report.

Run the electrical rules check and design rules check in KiCad or EasyEDA before fabrication.

## 5. Shared platform (both tags)

Reuse the Rev A blocks where they fit. Prices are LCSC listings read on 1 Dec 2026 unless marked "est.".

| Block | Part | LCSC | Price | Note |
|---|---|---|---|---|
| Contacts | 3 spring contacts on the tag back | Pogo: C2826549 | $0.074 (5+), $0.037 (5,000+) each | Fit pads for both pogo pins and a stamped contact |
| Fuse | PTC 200 mA, 30 V, 1206 | C69680 | $0.030 | As Rev A |
| Surge | SMAJ15A TVS | C113958 | $0.033 | Swap for a 26 V part in config C2 |
| Reverse block | B5819W Schottky | C8598 | $0.012 | As Rev A |
| Regulator | HT7533-1, 3.3 V, 30 V input | C347186 (UMW), C14289 (Holtek) | from $0.024 / from $0.076 | Replaces the 78M05. Check peak current for e-paper updates |
| Data clamp | BAT54S + series resistor | C19726 | $0.011 | See the DATA rules below |
| Locate light | RGB LED, front-facing | see section 9 | about $0.02–0.03 (est.) | |
| Programming | Test pads SWIO, 3V3, GND, NRST | — | — | WCH-LinkE, as Rev A |

**Rules for the DATA pin:**

- DATA must survive **+12 V applied to it forever**.
- The +12 V pin must survive **reverse polarity** forever.
- A tag with no power must **not load the bus** or pull DATA low.
- One dead or shorted tag must not stop the other tags talking. If one data wire cannot do this, say so in the report.
- Bus idle level is set by a pull-up in the gateway. Try both 3.3 V and 5 V (config C3).

**Contacts:** 3 in a vertical line on the tag back, 5.00 mm pitch, order top to bottom +12 V, GND, DATA. The rail has 3 horizontal strips at the same pitch. Change the pitch on both if you prefer another.

**Tag identity:** each tag is known by its chip's factory serial number. No switches, no per-tag firmware.

## 6. Rail and gateway

### 6.1 Rail

- PCB strips about 15–20 mm high with 3 exposed tracks, at least 3 mm wide.
- Finish: gold or tin, not bare copper. If cost allows, make one section of each to compare wear.
- Sections join end to end with short jumpers.

### 6.2 Gateway adapter

- Existing ESP32-C3 board (XH-C3M).
- 12 V input from a bench supply or adapter.
- Resettable fuse or current limit on the rail output. A dead short must not damage anything, and the rail must recover by itself.
- DATA pull-up, selectable 3.3 V or 5 V, and the same 12 V protection as the tags.
- USB serial to the laptop.
- Each gateway has its own ID and a setting for "aisle" and "side".

### 6.3 Laptop tool

A script that talks to the gateways over USB and can:

- List every tag found, with its serial number and gateway.
- Set a price, text or picture on one tag.
- Flash one tag, or all tags, in a chosen colour for a chosen time.
- Bind a tag to a product (section 10).
- Send 10,000 test messages and count failures.
- Log everything to a file.

## 7. Tag A: LCD

### 7.1 Electronics

| Block | Part | LCSC and price | Note |
|---|---|---|---|
| Main chip | CH32V003F4P6 | C5187096: $0.164 (500+), $0.149 (2,500+), $0.139 (4,000+) | As Rev A |
| LCD driver | HT1621-compatible, 32 lines × 4 commons | 24-pin C20627216: $0.091 (1,000+), $0.077 (5,000+). 48-pin C20627217: $0.180 (2,490+), $0.170 (5,010+). Holtek original C7532: $0.335 (1,000+) | Same family as the bench modules, so existing code works. Use the 48-pin part on the POC. **Check how many segment lines the 24-pin part brings out** |
| Contrast adjust | Trimmer on the driver's VLCD pin | POC only | Tune contrast for each glass sample |

**Glass connection:** do not solder glass to the main board. Bring all 4 common lines and all 32 segment lines to a **2 × 20 pin header (2.54 mm)**. Each glass sample sits on its own adapter board.

Also bring the driver's CS, WR and DATA to a 5-pin header (with 3V3 and GND), so the existing 6-digit bench module can be plugged in on day one.

### 7.2 Glass to obtain

All glass: **positive mode (dark digits on a light background), reflective, no backlight**, tuned for 3.0–3.3 V, metal pins.

| Type | Viewing angle (makers' figures) | Price per piece, China | Tooling, China | Role |
|---|---|---|---|---|
| TN | about 30–40° | ¥0.5–3 ($0.07–0.42) | ¥500–600 ($70–85) | Baseline; what the bench modules use |
| HTN | about 60–70° | TN + 5–10% | about ¥800 ($110) | **Main candidate** |
| FSTN | widest | ¥2–8 ($0.28–1.11) | ¥1,000–2,000 ($140–280) | Comparison only |

Prices are one Shenzhen supplier's guide, converted at an assumed ¥7.2 = $1.

Until custom samples arrive, use stock glass. One candidate: Lumex LCD-S401M16KR, 4 digits, reflective TN, 3 V, $1.74 each (DigiKey). Check its datasheet for drive type and pinout first.

### 7.3 The three layouts (for the custom glass order)

The left 60% of the tag is the paper insert. The LCD is the right 40%. Proposed glass outline: about 50 × 25 mm. Price digits at least 12 mm high; unit-price digits at least 5 mm.

| Layout | On the glass | Segments | Pin sharing | Glass pins |
|---|---|---|---|---|
| Minimum | "$", 4 price digits, decimal point, SALE | about 31 | 2-way | 18 |
| Middle (recommended) | Minimum + 3 unit-price digits, decimal point, "¢", "per oz / lb / ea" | about 57 | 2-way (limit is 64) | 31 |
| Maximum | Middle + "WAS" with 3 digits and strike-through, quantity digit with "FOR", CLUB, NEW, WIC | about 99 | 4-way | 29 |

```
Minimum                Middle                       Maximum
+----------------+     +----------------------+     +------------------------+
| SALE           |     | SALE  $  8 8 . 8 8   |     | SALE CLUB NEW WIC      |
|  $  8 8 . 8 8  |     |   88.8 ¢ per oz lb ea|     | WAS 8.88   $ 8 8 . 8 8 |
+----------------+     +----------------------+     | 8 FOR  88.8 ¢ per oz   |
                                                    +------------------------+
```

Icons are examples. We will confirm the list with a target store.

### 7.4 LCD configurations to try

Firmware must switch the driver between these without a rebuild.

| Config | Options | Why |
|---|---|---|
| L1 Glass type | TN, HTN, FSTN | Decides cost against reading angle |
| L2 Pin sharing | 2, 3 and 4 commons | Less sharing should give more contrast and a wider angle |
| L3 Bias | 1/2 and 1/3 | Pairs with L2 |
| L4 Contrast voltage | Trimmer from minimum to maximum | Find the best setting for each glass at 3.3 V |
| L5 Viewing direction | Glass upright and upside down | Tells us whether to order "read from above" or "read from below" |
| L6 Tilt | Tag flat, tilted 15° and 30° upward | The rail shape can tilt the tag for free |

## 8. Tag B: e-paper

### 8.1 Electronics

| Block | Part | LCSC and price | Note |
|---|---|---|---|
| Main chip | CH32V203C8T6 (20 KB RAM) | C3001172: $0.467 (1,000+) | Safe choice for the POC |
| Panel | 2.13", 250 × 122, B/W, SSD1680-class controller, 24-pin 0.5 mm cable. Reference: Good Display GDEY0213B74 | Section 12 | Some listings say SSD1680Z; confirm the exact controller |
| Panel connector | 24-pin, 0.5 mm | C19273968, C5213739: from $0.037–0.076 | Keep on the POC so panels can be swapped |
| Booster circuit | 1 transistor, 1 coil, 3 diodes, about 10 capacitors | Si1308EDL: C4355112 from $0.058; C469327 from $0.141 | Copy the panel maker's reference circuit exactly |

The panel is 3.3 V only. Use 6 pins: clock, data, chip select, data/command, reset, busy.

### 8.2 E-paper configurations to try

| Config | Options | Why |
|---|---|---|
| E1 Memory use | Full picture in memory; pass-through using under 2 KB | If pass-through works, the product uses the $0.14 chip and saves $0.33 |
| E2 Update type | Full update; fast (partial) update | Speed against ghosting |
| E3 Panel maker | Good Display sample; one other maker's sample when available | Keeps a second supplier possible |
| E4 Panel settings | Stored in the chip's memory, not fixed in code | One firmware for several panels |
| E5 Booster transistor | Vishay part; low-cost part | Saves about $0.05 if the low-cost part works |

### 8.3 Design for production (not on the POC board)

Plan for these now so the production board is a small step:

- Solder the panel cable straight to the board, with no connector.
- Smaller 2-layer board; the panel may overhang it inside the case.
- Welded case with no screws, shared with the LCD tag.

## 9. Locate light (both tags)

**Purpose:** a picker's app asks our system to flash an item's tag, so the picker can spot it in seconds.

**How it is used:**

- The light means "the item is here", not "this one is yours".
- The gateway sends "flash tag X, colour C, for N seconds". The tag stops by itself.
- Two pickers in one aisle get different colours. Four or five colours are enough.

| Item | Requirement |
|---|---|
| Position | Front face, visible from both ends of the aisle |
| Colours | At least 4 that are easy to tell apart |
| Brightness | Seen from 5 m in a brightly lit store; adjustable from firmware |
| Idle power | Zero when off |
| Time-out | Tag stops flashing by itself, even if the gateway goes silent |

**Configurations to try:**

| Config | Options |
|---|---|
| D1 Part | Plain RGB LED + 3 resistors (about $0.02–0.03, est.); built-in-controller type, XL-1615RGBC-2812B-S, LCSC C41413180 ($0.018 at 4,000+) |
| D2 Brightness | Three levels |
| D3 Pattern | Steady, slow flash, fast flash |
| D4 Window | Bare LED; behind a clear window or light pipe |

The plain RGB LED is proposed. The built-in type draws current when off and is normally a 5 V part; check both on its datasheet.

## 10. QR code and location

**QR code:** a sticker on each tag carries a web link with the tag's serial number. The sticker never changes; the server decides what the link opens.

- For the POC, print stickers on paper and place them where the case lens will be.
- Laptop tool flow to prove: scan the tag's QR with a phone, scan or type a product code, and the tag is bound to that product.
- After binding, setting a price "by product" must reach the right tag.

**Location:** the system knows which gateway each tag is on. Each gateway is set to an aisle and side.

- With two gateways and two rails, the tool must report the right aisle and side for every tag.
- Move a tag from rail 1 to rail 2. Its location must update by itself.
- Position along the shelf is not known automatically and is not required.

## 11. System configurations to try

| Config | Options | Why |
|---|---|---|
| C1 Bus speed | 9,600, 19,200 and 38,400 baud | Find the margin |
| C2 Rail voltage | 12 V; 24 V with the 26 V surge part fitted | Decides the product's rail voltage |
| C3 Bus idle level | 3.3 V and 5 V pull-up | Noise margin |
| C4 Rail length | 1.5 m and 5 m | 5 m is one 16-foot shelf |
| C5 Tags on the rail | 2, 10, and as many as were built | Loading |
| C6 Contact type | Pogo pins; stamped spring contacts | Stamped should save about $0.06 a tag |
| C7 Rail finish | Gold; tin | Wear and contact resistance |
| C8 Gateways | One; two on separate rails | Needed for the location test |

## 12. Tests and pass marks

Pass marks are proposals; adjust them if you have a reason. Record the configuration used for every result.

**Bus and rail (P1, P2, P3)**

| # | Test | Pass mark |
|---|---|---|
| 1 | Bus reliability: 10 or more tags on 5 m of rail, 10,000 messages, at each speed in C1 | Fewer than 1 failed message in 1,000 at 19,200 baud |
| 2 | Discovery: gateway finds every tag by serial number | All found, no manual IDs |
| 3 | Hot plug: add a tag to a live rail | Appears within 5 seconds; other tags unaffected |
| 4 | Hot swap: insert and remove one tag 100 times | No resets or lost messages on other tags |
| 5 | Short circuit: metal across +12 V and GND | Fuse trips; rail recovers when the short is removed |
| 6 | 12 V on DATA for 10 minutes | Nothing damaged; bus works afterwards |
| 7 | Tag fitted the wrong way round | Nothing damaged |
| 8 | One tag with DATA shorted to GND | Record whether the bus survives |
| 9 | Voltage at the far end of 5 m with 10 tags | Record it; tags still work |
| 10 | Contact wear: slide one tag 500 times, for each option in C6 and C7 | Contact still reliable; photograph the tracks |
| 11 | Rail at 24 V (C2) | Nothing overheats; all tests above still pass |

**LCD tag (P4, P8)**

| # | Test | Pass mark |
|---|---|---|
| 12 | Tag works on the rail: price, SALE, clear, identify | All work |
| 13 | Reading angle: photos from top-shelf and bottom-shelf height at 0.5 m and 1 m, for every combination of L1–L6, beside one LED digit and the e-paper tag | Record; this decides the glass |
| 14 | Same test under bright light and under dim light | Record |
| 15 | Power: mA at 12 V, idle | Record; target under 3 mA |

**E-paper tag (P5)**

| # | Test | Pass mark |
|---|---|---|
| 16 | Full update time, fast update time | Record |
| 17 | Picture held after power is removed for one hour | Unchanged |
| 18 | Pass-through build (E1): full update, fast update, and a message cut off halfway | Works and recovers, or does not |
| 19 | Second panel maker's sample (E3) with the same firmware | Works with a settings change only |
| 20 | Power: mA at 12 V, idle and during an update | Record |

**Locate light (P6)**

| # | Test | Pass mark |
|---|---|---|
| 21 | Seen from 5 m in a brightly lit room, from both ends of the rail | Yes or no, for each colour |
| 22 | 4 tags flashing 4 colours side by side | A person can name each colour from 5 m |
| 23 | Time from laptop command to first flash | Under 1 second |
| 24 | Flash 5 tags while sending 1,000 price messages, and during an e-paper update | No failed messages; e-paper picture is clean |
| 25 | Current with the light off, and while flashing | Off adds nothing to idle; record the flashing figure |
| 26 | Start a flash, then unplug the gateway's data line | Tag stops by itself |

**QR code and location (P7)**

| # | Test | Pass mark |
|---|---|---|
| 27 | Scan a tag's QR and bind it to a product | Price set "by product" reaches that tag |
| 28 | Two gateways, two rails | Tool shows the right aisle and side for every tag |
| 29 | Move a tag from rail 1 to rail 2 | Location updates by itself within 10 seconds |
| 30 | Swap a tag for a new one in the same place | New tag can be bound to the same product in one scan |

## 13. Cost targets at 1 lakh units (factory price)

"Planning" is the middle figure. Lines marked "est." have no price source. Nothing here is a factory quote.

### 13.1 LCD tag

| Line | Low | Planning | High | Basis |
|---|---|---|---|---|
| Main chip CH32V003 | $0.14 | $0.14 | $0.16 | LCSC |
| Power, protection, light, small parts | $0.13 | $0.16 | $0.19 | LCSC and Rev A parts list |
| Circuit board | $0.07 | $0.08 | $0.09 | est. |
| Machine assembly | $0.08 | $0.10 | $0.12 | est. |
| 3 spring pins | $0.11 | $0.11 | $0.22 | LCSC |
| Glass mounting | $0.03 | $0.045 | $0.06 | est. |
| Case and lens | $0.15 | $0.20 | $0.25 | est. |
| Final assembly and test | $0.05 | $0.075 | $0.10 | est. |
| **Common total** | **$0.76** | **$0.91** | **$1.19** | |

| Option | Driver | Glass (planning) | Low | Planning | High |
|---|---|---|---|---|---|
| Minimum layout, TN | $0.08 | $0.15 | $0.91 | **$1.14** | $1.69 |
| Minimum layout, HTN | $0.08 | $0.165 | $0.91 | **$1.16** | $1.73 |
| Middle layout, HTN | $0.08–0.17 | $0.165 | $0.91 | **$1.25** | $1.82 |
| Maximum layout, HTN | $0.17 | $0.165 | $1.00 | **$1.25** | $1.82 |
| Maximum layout, FSTN | $0.17 | $0.45 | $1.21 | **$1.53** | $2.47 |

To reach $1.00, find $0.15–0.25 from: stamped contacts, the 24-pin driver, a smaller case, volume chip pricing.

### 13.2 E-paper tag

Revision 1 said about $4.18. That used a small-order panel price and is replaced.

| Line | Revision 1 | Target | How |
|---|---|---|---|
| E-paper panel | $2.70 | $1.60 | Contract price from a module maker |
| Main chip | $0.47 | $0.14 | Pass-through firmware (E1) |
| Panel connector | $0.06 | $0.02 | Solder the cable to the board |
| Booster circuit | $0.20 | $0.15 | Low-cost transistor (E5) |
| Power, protection, light | $0.16 | $0.13 | Volume prices |
| Circuit board | $0.08 | $0.06 | Smaller board |
| Machine assembly | $0.12 | $0.10 | Fewer parts |
| 3 contacts | $0.11 | $0.05 | Stamped contacts (C6) |
| Case and lens | $0.20 | $0.15 | Welded case |
| Final assembly and test | $0.075 | $0.06 | Test fixture |
| **Total** | **$4.18** | **$2.46** | |

| Case | Panel | Rest of tag | Total |
|---|---|---|---|
| Planning (use until quotes arrive) | $1.90 | $0.86 | **$2.76** |
| Target | $1.60 | $0.86 | **$2.46** |
| Stretch | $1.30 | $0.86 | **$2.16** |

The $1.90 is a large module maker's 2025 average across all sizes. The target lines for "rest of tag" are estimates. Full reasoning is in `ESL-epaper-cost-down-brief.md`.

**So three POC results change the e-paper cost directly:** pass-through (E1, $0.33), stamped contacts (C6, $0.06) and the low-cost transistor (E5, $0.05).

### 13.3 Not included

Rail, gateway, cables, freight, US import duty, mould tooling, certification.

## 14. What the report must answer

1. Does one data wire work for 10 or more tags on 5 m of rail? At what speed?
2. Can one dead tag stop the bus? If yes, what would fix it?
3. Which rail voltage and bus idle level do you recommend?
4. Which glass type and pin sharing give a readable LCD at shelf height? Photos required.
5. Is the LCD good enough, or should the low-cost tag be something else?
6. Does the $0.14 chip drive the e-paper panel?
7. Which contact type and rail finish last?
8. Which locate-light part, and is it visible at 5 m?
9. Idle power per tag for both tags.
10. What would you change before a pilot in a real store?

## 15. Not in this POC

- A 2-wire rail (power and data on the same two strips).
- NFC.
- Custom LED displays.
- Freezer-rated parts.
- The plastic case, beyond a simple holder.
- Certification testing.

## 16. Sources

Part prices (read 1 Dec 2026; recheck before ordering):

- CH32V003F4P6: https://www.lcsc.com/product-detail/C5187096.html
- CH32V203C8T6: https://www.lcsc.com/product-detail/C3001172.html
- HT1621-compatible, 24-pin: https://www.lcsc.com/product-detail/C20627216.html
- HT1621-compatible, 48-pin: https://www.lcsc.com/product-detail/C20627217.html
- HT1621B, Holtek: https://www.lcsc.com/product-detail/C7532.html
- HT7533-1, UMW: https://www.lcsc.com/product-detail/Voltage-Regulators-Linear-Low-Drop-Out-LDO-Regulators_UMW-Youtai-Semiconductor-Co-Ltd-HT7533-1_C347186.html
- HT7533-1, Holtek: https://www.lcsc.com/product-detail/Linear-Voltage-Regulators-LDO_Holtek-Semicon-HT7533-1_C14289.html
- 24-pin panel connectors: https://www.lcsc.com/product-detail/FFC-FPC-Flat-Flexible-Connector-Assemblies_Hong-Cheng-HC-FPC-0-5-24P-CXH20_C19273968.html and https://www.lcsc.com/product-detail/FFC-FPC-Connectors_HCTL-HC-FPC-05-10-24RLTAG_C5213739.html
- Si1308EDL: https://www.lcsc.com/product-detail/C4355112.html and https://www.lcsc.com/product-detail/MOSFETs_Vishay-Intertech-SI1308EDL-T1-GE3_C469327.html
- RGB LED with built-in controller: https://jlcpcb.com/partdetail/XL-1615RGBC-2812B-S/C41413180
- Fuse, TVS, diodes, spring pins: Rev A parts list in `docs/pcb/esl-led6-revA/bom.csv` in the repo
- Lumex LCD-S401M16KR: https://www.digikey.com/en/products/detail/lumex-opto-components-inc/LCD-S401M16KR/7364561

LCD glass:

- Viewing angles by type: https://www.jda-display.com/news-show-625.html and https://fsdisplaytech.com/segment-lcd-displays-types-differences-and-how-to-choose/
- HTN premium over TN: https://www.phoenixdisplay.com/monochrome-displays/ and https://orientdisplay.com/knowledge-base/display-fundamentals/liquid-crystal-types/
- Pin sharing and contrast: https://orientdisplay.com/knowledge-base/display-fundamentals/how-lcds-are-driven/
- China glass and tooling prices: http://www.shuziad.com/product/47.html , http://www.yrlcd.com/articles/lcddmp8347.html , https://www.hzjingxian.com/m/view.php?aid=1739

E-paper:

- Module maker's average price: https://ee.ofweek.com/2026-07/ART-12001-2816-30692953.html
- Teardown showing a soldered panel cable and welded case: https://www.terenceang.com/blog/2026-08-18-hema-esl-clock
- Complete wireless 2.13" tag listing: https://www.alibaba.com/product-detail/Minew-BLE-5-0-Waterproof-2_1600088743177.html
