#!/bin/bash
# Rebuild the ESL-LED6 Rev A KiCad project from docs/generate/make_label_pcb.py.
# Usage: hardware/esl-led6-revA/build.sh            (schematic + placed board + routing + checks + fab files)
set -euo pipefail
cd "$(dirname "$0")"
KC=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
KP=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
JAVA=${JAVA:-/opt/homebrew/opt/openjdk/bin/java}   # Java 25+ (Homebrew openjdk); the native freerouting-cli 2.5.0 crashes on macOS
FR=${FREEROUTING:-$HOME/.local/share/freerouting-2.5.0/freerouting-2.5.0.jar}
quiet() { grep -v -i -E "fontconfig|warning|wxApp" || true; }

python3 scripts/build_sch.py
"$KC" sch export netlist --format kicadsexpr -o fab/netlist.net esl-led6.kicad_sch 2>&1 | quiet
python3 scripts/check_netlist.py fab/netlist.net
"$KP" scripts/build_pcb.py 2>&1 | quiet
if [ "${SKIP_ROUTE:-0}" != "1" ]; then
  "$JAVA" -Djava.awt.headless=true -jar "$FR" --gui.enabled=false -de route/esl-led6.dsn -do route/esl-led6.ses \
      --router.autorouter.max_passes=40 > route/freerouting.log 2>&1
  grep -E "Auto-routing stage completed|Job .* finished" route/freerouting.log | sed -E "s/.*INFO +//"
  "$KP" scripts/finish_pcb.py 2>&1 | quiet
fi

# ---- checks (must be zero) and factory files
"$KC" sch erc --format json --severity-all -o fab/erc.json esl-led6.kicad_sch 2>&1 | quiet
"$KC" pcb drc --format json --severity-all --schematic-parity --refill-zones -o fab/drc.json esl-led6.kicad_pcb 2>&1 | quiet
python3 - <<'PY'
import json, sys
e = json.load(open('fab/erc.json')); d = json.load(open('fab/drc.json'))
n = (sum(len(s['violations']) for s in e['sheets']), len(d['violations']), len(d['unconnected_items']), len(d['schematic_parity']))
print('ERC %d | DRC %d | unconnected %d | schematic mismatches %d' % n)
sys.exit(1 if any(n) else 0)
PY
rm -rf fab/gerbers && mkdir -p fab/gerbers fab/render
"$KC" pcb export gerbers --layers "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts" --subtract-soldermask -o fab/gerbers/ esl-led6.kicad_pcb 2>&1 | quiet >/dev/null
"$KC" pcb export drill --format excellon --excellon-separate-th --excellon-units mm --generate-map --map-format pdf -o fab/gerbers/ esl-led6.kicad_pcb 2>&1 | quiet >/dev/null
(cd fab/gerbers && rm -f ../esl-led6-revA-gerbers.zip && zip -q ../esl-led6-revA-gerbers.zip ./*.g* ./*.drl)
"$KC" pcb export pos --format csv --units mm --side both --exclude-fp-th -o fab/pos_kicad.csv esl-led6.kicad_pcb 2>&1 | quiet >/dev/null
"$KC" sch export bom --fields 'Reference,Value,Footprint,LCSC,MPN,Manufacturer,${QUANTITY}' --labels "Designator,Value,Footprint,LCSC,MPN,Manufacturer,Qty" --group-by "Value,Footprint,LCSC" --exclude-dnp -o fab/bom_kicad.csv esl-led6.kicad_sch 2>&1 | quiet >/dev/null
python3 scripts/make_jlc.py
"$KC" sch export pdf -o fab/esl-led6-revA-schematic.pdf esl-led6.kicad_sch 2>&1 | quiet >/dev/null
"$KC" pcb export pdf --layers "B.Fab,B.SilkS,B.Cu,Edge.Cuts" --mirror --mode-single --include-border-title -o fab/esl-led6-revA-assembly-back.pdf esl-led6.kicad_pcb 2>&1 | quiet >/dev/null
"$KC" pcb export pdf --layers "F.Fab,F.SilkS,Edge.Cuts" --mode-single --include-border-title -o fab/esl-led6-revA-assembly-front.pdf esl-led6.kicad_pcb 2>&1 | quiet >/dev/null
"$KC" pcb render --side bottom --width 1800 --height 800 --quality high --zoom 1.6 -o fab/render/esl-led6-back.png esl-led6.kicad_pcb 2>&1 | quiet >/dev/null
"$KC" pcb render --side top --width 1800 --height 800 --quality high --zoom 1.6 -o fab/render/esl-led6-front.png esl-led6.kicad_pcb 2>&1 | quiet >/dev/null
"$KC" pcb export step --subst-models -o fab/esl-led6-revA.step esl-led6.kicad_pcb 2>&1 | quiet >/dev/null
echo "factory files in fab/: gerbers zip, JLCPCB BOM + CPL, hand-assembly list, schematic + assembly PDFs, renders, STEP"
