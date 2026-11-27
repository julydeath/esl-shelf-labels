# Cheapest label: display shortlist (27 Nov 2026)

Live LCSC data (the Shenzhen distributor JLCPCB assembles from), filtered to **red, common anode, in stock**. Visual version, drawn to scale: https://claude.ai/artifact/6Fik7DrKRkfXvdSMq7n8rf (private to the owner). ₹88 = $1. Prices change daily; recheck before ordering.

## Recommendation for the first 5 boards
**2 × ARKLED SP410561N (0.56", 3 digits, red CA, LCSC C98924) + TM1637 (TA2007), LCSC C5337160.**
- Same 0.56" digit size the client approved on the bench.
- One part number for all 6 digits (one JLCPCB extended-part fee), about 24 through-hole joints.
- Display + driver about $1.37 (₹120) per label for 5 labels; about $0.74–0.81 at 1,000.

## Options (6 digits, price shown 1299.50)
| | Parts (LCSC) | Face mm | Mount | Joints | Digits/label, 5 labels | at ~1k |
|---|---|---|---|---|---|---|
| **C (pick)** | 2 × SP410561N C98924 (stock 1,484; $0.5604 → $0.3099 @1,001+) | 75.2 × 19 | THT | 24 | $1.12 | $0.62 |
| B | SR410561N/32 C33545970 (4-dig, stock 944, $0.7007 → $0.3922) + SN450561N C193143 (2-dig, stock 2,761, min 11, $0.3276 → $0.1827) | 75.3 × 19 | THT | 22 | $1.03 | $0.58 |
| A | 6 × SM410561N C141368 (stock 5,455, $0.1743 → $0.0887); alt FJ5161BH C8092 (stock 15,020) | 75.6 × 19 | THT | 60 | $1.05 | $0.53 |
| E | 2 × SP410361N C98923 (0.36", stock 3,646, $0.3791 → $0.2061) | 44 × 14 | THT | 24 | $0.76 | $0.41 |
| F | XL-SB3491SRWC C49652880 (0.39" 4-dig SMD, 100 mcd) + XL-SB3291SRWC C49652876 (2-dig) | 59.3 × 15 | SMD | 22 | $2.64 | $1.50 |
| D | 3 × GS5624AR-G C27636716 (0.56" 2-dig SMD, 50 mcd); alt SLS0561FR1A1BD C2913079 (single, 105 mcd) | 75.3 × 19 | SMD | 30 | $3.11 | $1.56 |

JLCPCB through-hole assembly: $0.0164 per joint + $3.58 per order; SMD about $0.0016 per joint.

## Driver chips (LCSC "Display Drivers", in stock)
| Chip | LCSC | Digits | Type | Supply | Price small → 3k+ | Fit |
|---|---|---|---|---|---|---|
| **TM1637 (TA2007)** | C5337160 (stock 9,822) | 6 | common anode | 4.5–5.5 V | $0.2485 → $0.1139 | ✅ pick |
| TM1640 | C5337152 | 16 | common cathode | 4.5–5.5 V | $0.1971 → $0.0904 | 7–8 digit labels with CC digits |
| GN1650 | C427456 | 4 | | 3–5.5 V | $0.1157 → $0.0573 | too few digits |
| CH455G | C89818 | 4 | | 2.7–5 V | $0.1564 → $0.0851 | too few digits |
| MAX7219 clone | C49443603 | 8 | common cathode | 4–5.5 V | $0.3321 → $0.1695 | wrong type |

TM1637 needs 5 V, so the label runs at 5 V. CH32V003 (2.7–5.5 V) and SIT3088 (C601074: 3–5.5 V, 256 nodes, ±15 kV ESD, $0.2639 @5+) both accept it.

## Open before drawing the PCB
- Pin numbers of SP410561N from its LCSC datasheet (3-digit 0.56" parts are usually 12 pins, one unused).
- Red or green? Red has by far the most stock; green CA multi-digit parts are rare on LCSC.
- Digit count (6 assumed) and decimal point position.
