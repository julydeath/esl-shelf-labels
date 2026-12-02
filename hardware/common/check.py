#!/usr/bin/env python3
"""KiCad's exported netlist must put every pin on the same net as design.py, and no other pin on a net.
Usage: python3 hardware/common/check.py hardware/<board> fab/netlist.net"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kgen
d = kgen.load_design(sys.argv[1])
got = {k: v for k, v in kgen.kicad_netlist(os.path.join(d.PROJ, sys.argv[2])).items()
       if not k[0].startswith('#') and not v.startswith('unconnected')}
want = d.NETS
bad = sorted((k, v, got.get(k)) for k, v in want.items() if got.get(k) != v)
extra = sorted((k, v) for k, v in got.items() if k not in want)
single = sorted(n for n in set(want.values()) if list(want.values()).count(n) < 2)
print('netlist: %d pins on %d nets (design: %d pins)' % (len(got), len(set(got.values())), len(want)))
for b in bad[:20]: print('  differs', b)
for e in extra[:20]: print('  extra', e)
for s in single: print('  net with one pin only:', s)
print('MISMATCH' if bad or extra or single else 'MATCH: schematic netlist == design.py')
sys.exit(1 if bad or extra or single else 0)
