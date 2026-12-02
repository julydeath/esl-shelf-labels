#!/usr/bin/env python3
"""Writes the schematic, project file (net classes, rules) and library tables from design.py.
Usage: python3 hardware/common/sch.py hardware/<board>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kgen
d = kgen.load_design(sys.argv[1])
n, flags = kgen.write_schematic(d)
kgen.write_project(d)
print('schematic: %d parts, %d nets, %d power flags' % (n, len(set(d.NETS.values())), flags))
