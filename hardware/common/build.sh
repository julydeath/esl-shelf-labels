#!/bin/bash
# Shared build for the ESL e-paper boards. Usage: hardware/common/build.sh hardware/<board>
# Schematic -> netlist check -> placed board -> autoroute -> copper pours -> ERC/DRC (must be zero) -> factory files.
set -euo pipefail
B="$(cd "$1" && pwd)"; C="$(cd "$(dirname "$0")" && pwd)"
NAME=$(sed -n "s/^NAME *= *'\(.*\)'.*/\1/p" "$B/scripts/design.py"); REV=$(sed -n "s/^REV *= *'\(.*\)'.*/\1/p" "$B/scripts/design.py")
ROUTE=$(grep -q "^ROUTE *= *False" "$B/scripts/design.py" && echo 0 || echo 1)
ISO_SIDE=$(sed -n "s/^ISO_SIDE *= *'\(.*\)'.*/\1/p" "$B/scripts/design.py"); ISO_SIDE=${ISO_SIDE:-top}
ISO_ROT=$(sed -n "s/^ISO_ROT *= *'\(.*\)'.*/\1/p" "$B/scripts/design.py"); ISO_ROT=${ISO_ROT:--35,0,25}
KC=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
KP=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
JAVA=${JAVA:-/opt/homebrew/opt/openjdk/bin/java}   # Java 25+; the native freerouting-cli 2.5.0 crashes on macOS
FR=${FREEROUTING:-$HOME/.local/share/freerouting-2.5.0/freerouting-2.5.0.jar}
quiet() { grep -v -i -E "fontconfig|warning|wxApp" || true; }
cd "$B"; mkdir -p fab route

python3 "$C/sch.py" "$B"
"$KC" sch export netlist --format kicadsexpr -o fab/netlist.net "$NAME.kicad_sch" 2>&1 | quiet
python3 "$C/check.py" "$B" fab/netlist.net
"$KP" "$C/pcb.py" "$B" 2>&1 | quiet
if [ "$ROUTE" = "1" ] && [ "${SKIP_ROUTE:-0}" != "1" ]; then
  "$JAVA" -Djava.awt.headless=true -jar "$FR" --gui.enabled=false -de "route/$NAME.dsn" -do "route/$NAME.ses" \
      --router.autorouter.max_passes=${MAX_PASSES:-60} > route/freerouting.log 2>&1 || true
  grep -E "Auto-routing stage completed|Job .* finished|unrouted" route/freerouting.log | sed -E "s/.*INFO +//" | tail -3
fi
"$KP" "$C/finish.py" "$B" 2>&1 | quiet

"$KC" sch erc --format json --severity-all -o fab/erc.json "$NAME.kicad_sch" 2>&1 | quiet
"$KC" pcb drc --format json --severity-all --schematic-parity --refill-zones -o fab/drc.json "$NAME.kicad_pcb" 2>&1 | quiet
python3 - <<'PY'
import json, sys
e = json.load(open('fab/erc.json')); d = json.load(open('fab/drc.json'))
ev = [v for s in e['sheets'] for v in s['violations']]
n = (len(ev), len(d['violations']), len(d['unconnected_items']), len(d['schematic_parity']))
print('ERC %d | DRC %d | unconnected %d | schematic mismatches %d' % n)
for v in (ev + d['violations'] + d['unconnected_items'] + d['schematic_parity'])[:25]:
    print('   ', v['type'], '|', v['description'], '|', '; '.join(i['description'] for i in v.get('items', []))[:150])
sys.exit(1 if any(n) else 0)
PY
rm -rf fab/gerbers && mkdir -p fab/gerbers fab/render
"$KC" pcb export gerbers --layers "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts" --subtract-soldermask -o fab/gerbers/ "$NAME.kicad_pcb" 2>&1 | quiet >/dev/null
"$KC" pcb export drill --format excellon --excellon-separate-th --excellon-units mm --generate-map --map-format pdf -o fab/gerbers/ "$NAME.kicad_pcb" 2>&1 | quiet >/dev/null
(cd fab/gerbers && rm -f "../$NAME-rev$REV-gerbers.zip" && zip -q "../$NAME-rev$REV-gerbers.zip" ./*.g* ./*.drl)
"$KC" pcb export pos --format csv --units mm --side both --exclude-fp-th -o fab/pos_kicad.csv "$NAME.kicad_pcb" 2>&1 | quiet >/dev/null
python3 "$C/fab.py" "$B"
"$KC" sch export pdf -o "fab/$NAME-rev$REV-schematic.pdf" "$NAME.kicad_sch" 2>&1 | quiet >/dev/null
"$KC" pcb export pdf --layers "F.Fab,F.SilkS,F.Cu,Edge.Cuts" --mode-single --include-border-title -o "fab/$NAME-rev$REV-assembly-front.pdf" "$NAME.kicad_pcb" 2>&1 | quiet >/dev/null
"$KC" pcb export pdf --layers "B.Fab,B.SilkS,B.Cu,Edge.Cuts" --mirror --mode-single --include-border-title -o "fab/$NAME-rev$REV-assembly-back.pdf" "$NAME.kicad_pcb" 2>&1 | quiet >/dev/null
RW=${RENDER_W:-1800}; RH=${RENDER_H:-900}
"$KC" pcb render --side top --width $RW --height $RH --quality high -o "fab/render/$NAME-front.png" "$NAME.kicad_pcb" 2>&1 | quiet >/dev/null
"$KC" pcb render --side bottom --width $RW --height $RH --quality high -o "fab/render/$NAME-back.png" "$NAME.kicad_pcb" 2>&1 | quiet >/dev/null
"$KC" pcb render --side "$ISO_SIDE" --perspective --rotate "$ISO_ROT" --width $RW --height $RH --quality high -o "fab/render/$NAME-3d.png" "$NAME.kicad_pcb" 2>&1 | quiet >/dev/null || true
"$KC" pcb export step --subst-models -o "fab/$NAME-rev$REV.step" "$NAME.kicad_pcb" 2>&1 | quiet >/dev/null || true
echo "fab/: gerbers zip, JLCPCB BOM + CPL, priced BOM, schematic + assembly PDFs, renders, STEP; PARTS.md"
