# Decision reports

Self-contained pages for sharing (open in any browser). Each round is kept unchanged so earlier recommendations stay on record.

| Date | Round | File | Online (private, share from its menu) | Pick |
|---|---|---|---|---|
| 27 Nov 2026 | 1: display-only shortlist, 6 LED layouts | [2026-11-27-round1-display-shortlist.html](2026-11-27-round1-display-shortlist.html) | https://claude.ai/artifact/6Fik7DrKRkfXvdSMq7n8rf | C: 2 × SP410561N + TM1637 |
| 2 Dec 2026 | **E-paper system: label, main box and rail PCBs, cost, electricity for 10,000 labels** (LED rejected for power; custom LCD on hold) | [../EPAPER-SYSTEM.md](../EPAPER-SYSTEM.md) | — | Raw 2.13"-2.9" panels, one label PCB; ≈ $4-5 per label at 1k; ≈ 45 kWh/month for 10,000 labels |
| 1 Dec 2026 | **Wiring: slide-anywhere contact rail** (why a wire with clips can't move; rail with 3 recessed copper strips; label Rev B contacts stacked vertically) | [2026-12-01-slide-anywhere-wiring.html](2026-12-01-slide-anywhere-wiring.html) | https://claude.ai/artifact/RpegieGC9b7KBMYgQjsooV | Proposal: rail; needs label Rev B contact change |
| 1 Dec 2026 | **KiCad PCB Rev A, ready to order**: schematic, routed board, Gerbers, JLCPCB BOM/CPL, PDFs, STEP | [../../hardware/esl-led6-revA/README.md](../../hardware/esl-led6-revA/README.md) | — | ERC/DRC zero |
| 27 Nov 2026 | **PCB Rev A design package (ESL-LED6)**: 3D view, drawings, schematic, BOM, placement, netlist, maker notes | [../pcb/esl-led6-revA/design.html](../pcb/esl-led6-revA/design.html) | https://claude.ai/artifact/63eo8y5UV9CjjXGpeWPoTg | 2 × SP410561N + TM1637 + CH32V003 + 78M05, 3 gold pads |
| 27 Nov 2026 | Contacts: 3-wire cable, movable clamp-on taps, 3 gold pads; label-only and wiring costs | [2026-11-27-click-on-contacts.html](2026-11-27-click-on-contacts.html) | https://claude.ai/artifact/FtsZxKwZ7TVygyWkKk8URY | 3 wires (+12 V, GND, DATA); SIT3088 removed |
| 27 Nov 2026 | 2: whole-label cost, all display types, sizes in cm, path to $1 | [2026-11-27-round2-display-options.html](2026-11-27-round2-display-options.html) | https://claude.ai/artifact/RZaTdV5jthFSETumJ9Yfkn | Line-up: E / C / T1 / T5 / P2 |

## Round 2 numbers (whole label, per label, LCSC + JLCPCB live prices, ₹88 = $1)
Base parts every label needs: $0.79 at 1k, $0.68 at LCSC's volume tier.

| Option | Whole label @1k | @volume tier | Display size (cm) |
|---|---|---|---|
| T1 0.96" colour IPS screen (C18723032) | $1.76 | $1.64 | 2.17 × 1.08 × 0.15 |
| E 0.36" LED, 2 × SP410361N | $1.82 | $1.52 | 4.40 × 1.40 × 0.72 |
| G stock LCD glass + HT1621 (est.) | $1.91 | $1.69 | varies |
| T2 0.96" OLED (burn-in risk) | $2.01 | $1.90 | 2.17 × 1.12 × 0.15 |
| B 0.56" LED 4 + 2 | $2.02 | $1.66 | 7.53 × 1.90 × 0.80 |
| **C 0.56" LED, 2 × SP410561N (round-1 pick)** | **$2.02** | **$1.73** | **7.52 × 1.90 × 0.80** |
| T4 1.77" colour screen | $2.33 | $2.22 | 2.80 × 3.50 × 0.25 |
| T3 1.14" colour IPS | $2.34 | $2.23 | — |
| U1 custom LCD with icons (est., + $1.2–1.8k tooling) | $2.34 | $2.19 | our choice |
| A 0.56" LED, 6 singles | $2.53 | $2.07 | 7.56 × 1.90 × 0.80 |
| F 0.39" SMD LED 4 + 2 | $2.56 | $2.35 | 5.93 × 1.50 × 0.37 |
| D 0.56" SMD LED 3 × 2 | $2.62 | $2.43 | 7.53 × 1.90 × 0.39 |
| T5 1.9" mono LCD 128×64 | $3.19 | $3.07 | 4.17 × 2.04 × 0.30 |
| P2 2.13" e-paper (retail panel price) | $6.09 | $5.98 | ≈ 5.9 × 2.9 × 0.1 |
| P1 1.54" e-paper (retail panel price) | $7.99 | $7.88 | 3.18 × 3.73 × 0.10 |
| U2 custom LED with icons | quote | quote | our choice |

Finished 0.56" LED label (estimate): about 8.5 × 2.9 × 1.6 cm.

At 1,000 labels nothing is under $1; the base parts are about $0.79. Under $1 needs factory quotes at 1 lakh+, wave soldering instead of hand soldering, and dropping the TM1637 (the CH32V003 can scan 6 digits itself). See the round-2 page, "Path to under $1".

## Click-on contacts (3 wires)
- Label = PCB + display + chips + 3 gold pads on the back (no case, no cable connectors). Bus: +12 V, GND, one shared DATA wire (single-wire half-duplex UART, LIN-style; one transistor + resistors replace the SIT3088).
- Label only, at 1k: C 0.56" LED $1.77 (₹156), E 0.36" LED $1.56 (₹137), T1 0.96" colour $1.48 (₹130). Was $2.02 / $1.82 / $1.76 with RS-485 + XH connectors.
- Wiring per label (separate, est.): 3 spring pins (LCSC C2826549, $0.037 each at 5k) + clamp-on tap body + ~0.9 m flat 3-core cable + main-box share ≈ $0.28–0.53 (₹25–47). Optional magnets +$0.28–0.32.
- Must bench-test the single data wire over 10 m before the PCB (ESP32 + CH32V003 dev board).
