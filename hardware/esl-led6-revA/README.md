# ESL-LED6 Rev A: KiCad project and factory files

The real PCB for the 6-digit LED shelf label, made in **KiCad 10.0.8** from the Rev A design package
([`docs/pcb/esl-led6-revA/`](../../docs/pcb/esl-led6-revA/README.md)). Same parts, same positions, same nets.

| Check | Result |
|---|---|
| Schematic netlist vs Rev A netlist | ✅ identical: 88 pins on 25 nets |
| Electrical rules check (ERC) | ✅ 0 errors, 0 warnings |
| Design rules check (DRC) | ✅ 0 errors, 0 warnings |
| Unrouted connections | ✅ 0 |
| Board vs schematic | ✅ 0 differences |

![Back of the board](fab/render/esl-led6-back.png)

## Order 5 boards from JLCPCB
1. **Gerbers:** go to jlcpcb.com → Order now → upload `fab/esl-led6-revA-gerbers.zip`.
2. **PCB options:** set these:
   - **Layers:** 2. The size, 86 × 25 mm, is read from the file.
   - **Thickness:** 1.6 mm.
   - **Surface finish: ENIG.** Required, because the gold pads touch spring pins.
   - **Solder mask:** green. **Silkscreen:** white.
   - **Remove order number:** "Specify a location". The `JLCJLCJLCJLC` text on the back marks the spot.
   - **Quantity:** 5.
3. **Assembly:** turn on **PCB Assembly**.
   - **Assembly side: Bottom.** All machine-placed parts are on the back.
   - Upload `fab/esl-led6-revA-BOM-JLCPCB.csv` (parts list) and `fab/esl-led6-revA-CPL-JLCPCB.csv` (placement).
4. **Check the placement preview:** compare each chip's pin 1 with `fab/esl-led6-revA-assembly-back.pdf`, and rotate in the preview if a chip is turned.
   - **U1** (CH32V003): pin 1 bottom-left.
   - **U2** (TM1637): pin 1 bottom-right.
   - **U3** (78M05): leads at the bottom, tab at the top.
   - **D1, D2:** band at the top.
   - **D3:** pin 3 at the top.
5. **Hand assembly:** you or a local shop fit the displays and sockets, per `fab/esl-led6-revA-hand-assembly.csv`.
   - **Prototype:** solder the 4 sockets J2–J5 (LCSC C40877) on the front, then plug in DS1 and DS2 with the decimal points at the bottom right. Pin 1 is the square pad.
   - **Production:** solder the displays directly.
   - **Either way:** trim every pin tail on the back to 1.5 mm or less.

## Files in `fab/`
| File | For |
|---|---|
| `esl-led6-revA-gerbers.zip` | PCB maker: copper, mask, silkscreen, paste, outline, drill (PTH and NPTH separate) |
| `esl-led6-revA-BOM-JLCPCB.csv` | Assembly: SMD parts with LCSC numbers |
| `esl-led6-revA-CPL-JLCPCB.csv` | Assembly: SMD positions and rotations (bottom side) |
| `esl-led6-revA-hand-assembly.csv` | Displays and sockets (through-hole, by hand) |
| `esl-led6-revA-schematic.pdf` | Schematic, A3 |
| `esl-led6-revA-assembly-back.pdf`, `-front.pdf` | Where each part goes |
| `esl-led6-revA.step` | 3D model of the board, for designing the plastic case |
| `render/esl-led6-back.png`, `render/esl-led6-front.png` | Pictures |
| `erc.json`, `drc.json` | KiCad check reports (all zero) |

## The board
- **Board:**
  - 86.0 × 25.0 × 1.6 mm (8.6 × 2.5 cm), 2 layers, ENIG.
  - Ground fill on both layers.
  - Tracks at least 0.15 mm, gaps at least 0.2 mm. JLCPCB's standard minimum is 0.127 mm.
  - Power tracks 0.5 mm; digit lines 0.4 mm.
- **Front:**
  - DS1 and DS2, 0.56" 3-digit red LEDs (ARKLED SP410561N), showing 6 digits.
  - The two key holes sit under the display bodies, so tap pegs must be 1.5 mm long or less.
- **Back:**
  - CH32V003F4P6 brain, TM1637 display driver, 78M05 regulator.
  - Input protection: fuse, surge diode, reverse-polarity diode.
  - DATA-line protection: R3 and BAT54S.
  - 3 gold contact pads: +12 V, GND, DATA.
  - 2 key holes: Ø3.0 and Ø2.2 mm.
  - 4 test pads: SWIO, +5V, GND, NRST.
- **Bus:** +12 V, GND, DATA.
  - DATA is 5 V open-drain, with a 4.7 kΩ pull-up in the main box, at 19,200 baud.
  - **Programming:** WCH-LinkE on TP1 (SWIO) and TP3 (GND), with 12 V fed to the contact pads.

## Rebuild (Mac)
Everything is generated; don't edit the KiCad files by hand. To change the design:
1. Edit the data in `docs/generate/make_label_pcb.py`, or in the scripts here.
2. Run:

```bash
hardware/esl-led6-revA/build.sh
```

It rebuilds the schematic, checks the netlist, places parts, autoroutes, pours ground, runs ERC and DRC (it stops unless both are zero), and exports every file in `fab/`.

**What it needs:**
- KiCad 10 in `/Applications/KiCad`.
- Freerouting 2.5.0 jar in `~/.local/share/freerouting-2.5.0/`.
- Java 25 or newer (Homebrew `openjdk`).

The Freerouting native Mac CLI 2.5.0 crashes during routing; use the jar.

| Script | Does |
|---|---|
| `scripts/design.py` | Reads the Rev A data; KiCad symbols, footprints and pin mapping |
| `scripts/build_sch.py` | Custom symbols (TM1637, SP410561N, 78M05, contact pad), schematic, project rules |
| `scripts/check_netlist.py` | KiCad netlist vs Rev A netlist, pin by pin |
| `scripts/build_pcb.py` | Custom footprints, outline, placement and pin-1 orientation, nets, silkscreen, routing export |
| `scripts/finish_pcb.py` | Imports the routed tracks and pours ground |
| `scripts/make_jlc.py` | JLCPCB BOM and CPL, hand-assembly list |

**On Windows:** open `esl-led6.kicad_pro` in KiCad 10 to view or edit it. `build.sh` uses Mac paths.

## Still to check on the first boards
- **Socket fit:** display pins (0.51 mm round) in square-hole sockets.
- **Data wire:** DATA over a real 9 m shelf cable with 10+ labels.
- **Brightness:** under shop lights.
- **JLCPCB rotations:** their placement preview, for the 6 chips listed above.
