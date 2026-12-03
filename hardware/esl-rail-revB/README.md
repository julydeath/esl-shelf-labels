# ESL-RAIL Rev B: shelf contact rail strip (POC)

The copper rail along the shelf edge, sized to the POC brief ([docs/POC-BRIEF-rev2.md](../../docs/POC-BRIEF-rev2.md), section 6.1). Tags click on anywhere and slide; their 3 contacts press on the 3 lanes. It replaces [Rev A](../esl-rail-revA/README.md).

| Check | Result |
|---|---|
| ERC / DRC / board vs schematic | ✅ 0 / 0 / 0 |

![Rail strip](fab/render/esl-rail-3d.png)

## What it is
- **Board:** 300 × **16** mm, 1.6 mm thick, 2 layers. The length is a setting: `RAIL_LEN=500 ./build.sh` makes a 500 mm strip.
- **Front, top to bottom:** **+12 V**, **GND**, **DATA** lanes.
  - Each lane is **3.2 mm** wide, on a **5.00 mm** pitch (centres at 3, 8 and 13 mm from the top edge).
  - The solder mask is open along their whole length.
  - This matches the contacts on both tags (ESL-LCD Rev A, ESL-EPD Rev B).
- **Both ends:** 3 plated holes (1.2 mm) on the lane centres, 3 mm from the end. Use them for the feed wires from the main box, or for a short 3-wire jumper to the next strip.
- **No parts.**

## Order from JLCPCB (brief: 5 m in total, start with 1.5 m)
1. **Gerbers:** upload `fab/esl-rail-revB-gerbers.zip`. 2 layers, 1.6 mm.
2. **Finish (config C7, wear test):** order **one batch in ENIG (gold)** and **one in HASL lead-free (tin)**. The files are the same; only the order option differs.
3. **Quantity:** 1.5 m is 5 strips; 5 m is 17 strips of 300 mm. Ask for a panel of several strips if it's cheaper.
4. **Remove order number:** "Specify a location". The `JLCJLCJLCJLC` text is on the back.

## Notes
- **Contact wear test (brief test 10):** slide a tag 500 times on each finish and photograph the lanes.
- **Voltage drop:**
  - A 3.2 mm lane of 35 µm copper is about 0.15 Ω per metre per lane. Over 5 m the round trip is about 1.5 Ω.
  - With 30 tags drawing a few mA each, the drop is under 0.1 V. With several locate lights on, it's a few tenths of a volt.
  - So 12 V is plenty; the 24 V test (C2) brings no benefit here.
- **Production:** an extruded plastic rail with brass or phosphor-bronze strips (needs a quote).

## Rebuild
```bash
hardware/esl-rail-revB/build.sh
```
