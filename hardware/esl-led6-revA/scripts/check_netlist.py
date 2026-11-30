#!/usr/bin/env python3
"""Compare KiCad's netlist (exported from the schematic) with the Rev A netlist in design.py."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D
t = open(sys.argv[1]).read()
t = t[t.find('(nets'):]
got = {}
for blk in re.split(r'\(net\s*\(code', t)[1:]:
    name = re.search(r'\(name "([^"]*)"\)', blk).group(1)
    for r, p in re.findall(r'\(node\s*\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', blk):
        if not r.startswith('#') and not name.startswith('unconnected'):
            got[(r, p)] = name
want = {k: v for k, v in D.pin_nets().items() if v != 'NC'}
bad = sorted((k, v, got.get(k)) for k, v in want.items() if got.get(k) != v)
extra = sorted((k, v) for k, v in got.items() if k not in want)
print('pins on nets: schematic %d, Rev A %d' % (len(got), len(want)))
print('nets:', len(set(got.values())), sorted(set(got.values())))
print('MISMATCH' if bad or extra else 'MATCH: every pin is on the same net as the Rev A netlist')
for b in bad[:20]: print('  differs', b)
for e in extra[:20]: print('  extra', e)
sys.exit(1 if bad or extra else 0)
