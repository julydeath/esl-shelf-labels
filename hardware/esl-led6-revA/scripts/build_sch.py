#!/usr/bin/env python3
"""Writes the KiCad schematic, project file, library tables and the custom symbol library.

Run from anywhere:  python3 hardware/esl-led6-revA/scripts/build_sch.py
Every pin is connected by a short wire and a net label carrying the net name from design.py,
so the schematic cannot disagree with the Rev A netlist. Unused pins get a no-connect flag.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D

KLIB = '/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols'
LIBDIR = os.path.join(D.PROJ, 'lib')
os.makedirs(LIBDIR, exist_ok=True)

# ------------------------------------------------------------------ s-expression helpers
def block(text, start):
    """Return the balanced (...) block starting at index start."""
    d = 0; i = start; q = False
    while i < len(text):
        c = text[i]
        if q:
            if c == '\\': i += 1
            elif c == '"': q = False
        elif c == '"': q = True
        elif c == '(': d += 1
        elif c == ')':
            d -= 1
            if d == 0: return text[start:i + 1]
        i += 1
    raise ValueError('unbalanced')

def lib_symbol(lib, name):
    t = open(os.path.join(KLIB, lib + '.kicad_sym')).read() if lib != 'esl' else open(os.path.join(LIBDIR, 'esl.kicad_sym')).read()
    i = t.find('(symbol "%s"' % name)
    if i < 0: raise KeyError(lib + ':' + name)
    b = block(t, i)
    if '(extends' in b[:400]: raise ValueError('derived symbol not supported: ' + name)
    return b.replace('(symbol "%s"' % name, '(symbol "%s:%s"' % (lib, name), 1)

PIN_RE = re.compile(r'\(pin (\w+) \w+\s*\(at ([-\d.]+) ([-\d.]+) (\d+)\)\s*\(length ([\d.]+)\)')
def pins_of(sym_block):
    out = []
    for m in PIN_RE.finditer(sym_block):
        rest = sym_block[m.end():m.end() + 600]
        num = re.search(r'\(number "([^"]*)"', rest).group(1)
        name = re.search(r'\(name "([^"]*)"', rest).group(1)
        out.append(dict(num=num, name=name, type=m.group(1), x=float(m.group(2)), y=float(m.group(3)), a=int(m.group(4)), len=float(m.group(5))))
    return out

# ------------------------------------------------------------------ custom symbols (from datasheets)
def font(sz=1.27): return '(effects (font (size %s %s)))' % (sz, sz)
def prop(k, v, x, y, hide=False):
    return '(property "%s" "%s" (at %s %s 0) (effects (font (size 1.27 1.27))%s))' % (k, v, x, y, ' (hide yes)' if hide else '')
def pin(typ, x, y, a, num, name, length=2.54):
    return '(pin %s line (at %s %s %d) (length %s) (name "%s" %s) (number "%s" %s))' % (typ, x, y, a, length, name, font(), num, font())

def box_symbol(name, ref, value, fp, ds, desc, w, h, left, right, bottom=(), top=(), hide_names=False):
    """left/right/top/bottom: lists of (type, num, name); pins spaced 2.54 mm."""
    x0, y0 = -w / 2, h / 2
    g = ['(rectangle (start %s %s) (end %s %s) (stroke (width 0.254) (type default)) (fill (type background)))' % (x0, y0, -x0, -y0)]
    ps = []
    for i, (t, n, nm) in enumerate(left):
        ps.append(pin(t, round(x0 - 2.54, 2), round(y0 - 2.54 * (i + 1), 2), 0, n, nm))
    for i, (t, n, nm) in enumerate(right):
        ps.append(pin(t, round(-x0 + 2.54, 2), round(y0 - 2.54 * (i + 1), 2), 180, n, nm))
    for i, (t, n, nm) in enumerate(bottom):
        ps.append(pin(t, round(x0 + 2.54 * (i + 1), 2), round(-y0 - 2.54, 2), 90, n, nm))
    for i, (t, n, nm) in enumerate(top):
        ps.append(pin(t, round(x0 + 2.54 * (i + 1), 2), round(y0 + 2.54, 2), 270, n, nm))
    return ('(symbol "%s" %s(exclude_from_sim no) (in_bom yes) (on_board yes) %s %s %s %s %s '
            '(symbol "%s_0_1" %s) (symbol "%s_1_1" %s))') % (
        name, '(pin_names (offset 0.762)) ' if not hide_names else '(pin_names (hide yes)) ',
        prop('Reference', ref, 0, round(y0 + 1.27, 2)), prop('Value', value, 0, round(-y0 - 1.27, 2)),
        prop('Footprint', fp, 0, 0, True), prop('Datasheet', ds, 0, 0, True), prop('Description', desc, 0, 0, True),
        name, ' '.join(g), name, ' '.join(ps))

tm_left = [('power_in', '1', 'GND')] + [('output', str(n), 'SEG%d' % (n - 1)) for n in range(2, 10)] + [('output', '10', 'GRID6')]
tm_right = [('input', '20', 'K2'), ('input', '19', 'K1'), ('input', '18', 'CLK'), ('bidirectional', '17', 'DIO'),
            ('power_in', '16', 'VDD')] + [('output', str(n), 'GRID%d' % (16 - n)) for n in range(15, 10, -1)]
TM1637 = box_symbol('TM1637', 'U', 'TM1637', 'Package_SO:SOIC-20W_7.5x12.8mm_P1.27mm',
                    'https://www.lcsc.com/datasheet/C5337160.pdf', 'LED driver, 8 segments x 6 digits, common anode, 2-wire',
                    15.24, 27.94, tm_left, tm_right)
ds_left = [('input', '12', 'DIG1'), ('input', '9', 'DIG2'), ('input', '8', 'DIG3'), ('no_connect', '6', 'NC')]
ds_right = [('passive', '11', 'A'), ('passive', '7', 'B'), ('passive', '4', 'C'), ('passive', '2', 'D'),
            ('passive', '1', 'E'), ('passive', '10', 'F'), ('passive', '5', 'G'), ('passive', '3', 'DP')]
SP410561N = box_symbol('SP410561N', 'DS', 'SP410561N', 'esl:SP410561N_THT', 'https://www.lcsc.com/datasheet/C98924.pdf',
                       '0.56in 3-digit 7-segment LED, common anode, red', 12.7, 22.86, ds_left, ds_right)
REG = box_symbol('78M05_TO252', 'U', '78M05', 'Package_TO_SOT_SMD:TO-252-2', 'https://www.lcsc.com/datasheet/C347278.pdf',
                 '5 V 0.5-1 A linear regulator, TO-252, tab = GND', 10.16, 7.62,
                 [('power_in', '1', 'IN')], [('power_out', '3', 'OUT')], bottom=[('power_in', '2', 'GND')])
CONTACT = ('(symbol "Contact" (pin_names (hide yes)) (exclude_from_sim no) (in_bom no) (on_board yes) %s %s %s %s %s '
           '(symbol "Contact_0_1" (rectangle (start -1.27 1.27) (end 1.27 -1.27) (stroke (width 0.254) (type default)) (fill (type outline)))) '
           '(symbol "Contact_1_1" %s))') % (
    prop('Reference', 'P', 0, 2.54), prop('Value', 'Contact', 0, -2.54), prop('Footprint', 'esl:ContactPad_3x6mm', 0, 0, True),
    prop('Datasheet', '', 0, 0, True), prop('Description', 'Gold contact pad for the clip-on tap (spring pin)', 0, 0, True),
    pin('passive', 3.81, 0, 180, '1', '1'))

open(os.path.join(LIBDIR, 'esl.kicad_sym'), 'w').write(
    '(kicad_symbol_lib (version 20241209) (generator "esl_build") (generator_version "1.0")\n  %s\n  %s\n  %s\n  %s\n)\n' % (TM1637, SP410561N, REG, CONTACT))

# ------------------------------------------------------------------ placement on the sheet (A3, mm)
POS = {
 'P1': (25.4, 45.72), 'P2': (25.4, 63.5), 'P3': (25.4, 81.28),
 'F1': (66.04, 45.72), 'D2': (88.9, 63.5), 'D1': (106.68, 45.72), 'C1': (129.54, 63.5), 'C2': (147.32, 63.5),
 'U3': (180.34, 50.8), 'C3': (215.9, 63.5),
 'R3': (66.04, 111.76), 'D3': (106.68, 111.76),
 'U1': (88.9, 175.26), 'C6': (147.32, 175.26),
 'TP1': (147.32, 205.74), 'TP2': (165.1, 205.74), 'TP3': (182.88, 205.74), 'TP4': (200.66, 205.74),
 'U2': (271.78, 76.2), 'R1': (327.66, 55.88), 'R2': (345.44, 55.88), 'C7': (327.66, 88.9), 'C8': (345.44, 88.9),
 'C5': (363.22, 55.88), 'C4': (381.0, 55.88),
 'DS1': (264.16, 170.18), 'DS2': (340.36, 170.18),
 'H1': (373.38, 228.6), 'H2': (391.16, 228.6),
}
FLAGS = [('#FLG01', 'GND', (43.18, 101.6)), ('#FLG02', 'V12_P', (162.56, 33.02))]

parts = D.board_parts()
nets = D.pin_nets()
lib_blocks = {}
def sym_block(lib_id):
    if lib_id not in lib_blocks:
        lib, name = lib_id.split(':')
        lib_blocks[lib_id] = lib_symbol(lib, name)
    return lib_blocks[lib_id]

out = []  # schematic body items
def U(*k): return D.uid('sch', *k)
def wire(x1, y1, x2, y2, key):
    out.append('(wire (pts (xy %.2f %.2f) (xy %.2f %.2f)) (stroke (width 0) (type default)) (uuid "%s"))' % (x1, y1, x2, y2, U('w', key)))
def label(name, x, y, ang, key):
    # global labels: net names without a sheet prefix, so they match the board's net classes
    just = {0: 'left', 90: 'left', 180: 'right', 270: 'right'}[ang]
    out.append('(global_label "%s" (shape passive) (at %.2f %.2f %d) (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify %s)) (uuid "%s") '
               '(property "Intersheetrefs" "${INTERSHEET_REFS}" (at %.2f %.2f 0) (effects (font (size 1.27 1.27)) (hide yes))))' % (name, x, y, ang, just, U('l', key), x, y))
def noconn(x, y, key):
    out.append('(no_connect (at %.2f %.2f) (uuid "%s"))' % (x, y, U('nc', key)))

def place(ref, lib_id, value, footprint, xy, fields, pin_net, ds='', desc='', in_bom=True, on_board=True):
    blk = sym_block(lib_id)
    sx, sy = xy
    pins = pins_of(blk)
    def lib_at(field, dy):
        m = re.search(r'\(property "%s" "[^"]*"\s*\(at ([-\d.]+) ([-\d.]+)' % field, blk)
        return (sx + float(m.group(1)), sy - float(m.group(2))) if m else (sx, sy + dy)
    (rx, ry), (vx, vy) = lib_at('Reference', -6.35), lib_at('Value', 6.35)
    props = [('Reference', ref, rx, ry, False), ('Value', value, vx, vy, False),
             ('Footprint', footprint, sx, sy, True), ('Datasheet', ds or '~', sx, sy, True), ('Description', desc, sx, sy, True)]
    props += [(k, v, sx, sy, True) for k, v in fields]
    s = ['(symbol (lib_id "%s") (at %.2f %.2f 0) (unit 1) (exclude_from_sim no) (in_bom %s) (on_board %s) (dnp no) (uuid "%s")' % (
        lib_id, sx, sy, 'yes' if in_bom else 'no', 'yes' if on_board else 'no', D.uid('sym', ref))]
    for k, v, px, py, hide in props:
        s.append('(property "%s" "%s" (at %.2f %.2f 0) (effects (font (size 1.27 1.27))%s))' % (k, v.replace('"', '\\"'), px, py, ' (hide yes)' if hide else ''))
    for p in pins:
        s.append('(pin "%s" (uuid "%s"))' % (p['num'], D.uid('pin', ref, p['num'])))
    s.append('(instances (project "%s" (path "/%s" (reference "%s") (unit 1))))' % (D.NAME, D.ROOT_UUID, ref))
    s.append(')')
    out.append(' '.join(s))
    # connect every pin: short stub + net label, or no-connect flag
    for p in pins:
        X, Y = sx + p['x'], sy - p['y']
        net = pin_net(p['num'])
        if net in (None, 'NC'):
            noconn(X, Y, ref + p['num'])
            continue
        a = p['a']
        dx, dy = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[a]
        X2, Y2 = X + dx * 2.54, Y + dy * 2.54
        wire(X, Y, X2, Y2, ref + p['num'])
        ang = {(-1, 0): 180, (1, 0): 0, (0, 1): 270, (0, -1): 90}[(dx, dy)]
        label(net, X2, Y2, ang, ref + p['num'])
    return pins

all_pins = {}
for ref, part in sorted(parts.items()):
    lib_id, fp = part['symbol'], part['footprint']
    value = part['value']
    if ref == 'D2': value = 'SMAJ15A'
    if ref.startswith('H'): value = 'Key hole'
    fields = [('LCSC', part['lcsc']), ('MPN', part['mpn']), ('Manufacturer', part['maker'])] if part['lcsc'] else []
    ds = D.DATASHEETS.get(ref, '')
    in_bom = part['prod'] not in ('pad', 'hole')
    pn = (lambda r: (lambda n: nets.get((r, n), 'NC')))(ref)
    all_pins[ref] = place(ref, lib_id, value, fp, POS[ref], fields, pn, ds=ds, desc=part['note'], in_bom=in_bom)
for ref, net, xy in FLAGS:
    place(ref, 'power:PWR_FLAG', 'PWR_FLAG', '', xy, [], lambda n, net=net: net, in_bom=False, on_board=False)

# ------------------------------------------------------------------ notes on the sheet
notes = [
 'ESL-LED6 Rev A: 6-digit LED shelf label. Board 86.0 x 25.0 x 1.6 mm, 2 layers, ENIG.',
 'Bus contacts on the back (spring-pin tap): P1 +12V_IN, P2 GND, P3 DATA (5 V open-drain, 4.7k pull-up in the main box, 19200 baud).',
 'Prototype: DS1/DS2 plug into 1x6 2.54 mm sockets (LCSC C40877, 4 per board, J2-J5) in the same holes. Production: displays soldered.',
 'TM1637 drives the common-anode displays directly (no segment resistors, per its datasheet). GRID1-3 = DS1 digits 1-3, GRID4-6 = DS2 digits 4-6.',
 'U1 PD5 = single-wire half-duplex UART (open-drain). TM1637 CLK = PC2, DIO = PC1. Programming: TP1 SWIO + TP3 GND (WCH-LinkE).',
 'Wires with the same net label are connected. Pin numbers and pinouts from the datasheets in each symbol.',
]
for i, n in enumerate(notes):
    out.append('(text "%s" (exclude_from_sim no) (at 20.32 %.2f 0) (effects (font (size 1.6 1.6)) (justify left bottom)) (uuid "%s"))' % (n, 248.92 + i * 5.08, U('note', i)))

sch = '''(kicad_sch
	(version 20250114)
	(generator "esl_build")
	(generator_version "1.0")
	(uuid "%s")
	(paper "A3")
	(title_block (title "ESL-LED6 6-digit LED shelf label") (date "2026-12-01") (rev "A") (company "ESL shelf labels") (comment 1 "Generated by hardware/esl-led6-revA/scripts/build_sch.py from docs/generate/make_label_pcb.py"))
	(lib_symbols
		%s
	)
	%s
	(sheet_instances (path "/" (page "1")))
	(embedded_fonts no)
)
''' % (D.ROOT_UUID, '\n\t\t'.join(lib_blocks[k] for k in sorted(lib_blocks)), '\n\t'.join(out))
open(os.path.join(D.PROJ, D.NAME + '.kicad_sch'), 'w').write(sch)

# ------------------------------------------------------------------ library tables and project file
open(os.path.join(D.PROJ, 'sym-lib-table'), 'w').write(
    '(sym_lib_table\n  (version 7)\n  (lib (name "esl")(type "KiCad")(uri "${KIPRJMOD}/lib/esl.kicad_sym")(options "")(descr "ESL-LED6 project symbols"))\n)\n')
open(os.path.join(D.PROJ, 'fp-lib-table'), 'w').write(
    '(fp_lib_table\n  (version 7)\n  (lib (name "esl")(type "KiCad")(uri "${KIPRJMOD}/lib/esl.pretty")(options "")(descr "ESL-LED6 project footprints"))\n)\n')

def netclass(name, clearance, track, via_d, via_drill, prio):
    return {"name": name, "clearance": clearance, "track_width": track, "via_diameter": via_d, "via_drill": via_drill,
            "microvia_diameter": 0.3, "microvia_drill": 0.1, "diff_pair_gap": 0.25, "diff_pair_width": 0.2, "diff_pair_via_gap": 0.25,
            "wire_width": 6, "bus_width": 12, "line_style": 0, "pcb_color": "rgba(0, 0, 0, 0.000)",
            "schematic_color": "rgba(0, 0, 0, 0.000)", "priority": prio}
power_nets = ['+12V_IN', 'V12_F', 'V12_P', '+5V', 'GND']
grid_nets = ['DIG%d' % i for i in range(1, 7)]
pro = {
 "board": {"design_settings": {"defaults": {"board_outline_line_width": 0.1, "copper_line_width": 0.2},
            "rules": {"min_clearance": 0.2, "min_track_width": 0.15, "min_via_diameter": 0.6, "min_via_annular_width": 0.13,
                      "min_through_hole_diameter": 0.3, "min_hole_to_hole": 0.25, "min_copper_edge_clearance": 0.3,
                      "min_hole_clearance": 0.25, "min_silk_clearance": 0.0, "min_text_height": 0.8, "min_text_thickness": 0.12},
            "rule_severities": {"npth_inside_courtyard": "ignore"},
            "track_widths": [0.0, 0.25, 0.4, 0.5], "via_dimensions": [{"diameter": 0.0, "drill": 0.0}, {"diameter": 0.6, "drill": 0.3}]}},
 "meta": {"filename": D.NAME + ".kicad_pro", "version": 3},
 "net_settings": {"classes": [netclass("Default", 0.2, 0.25, 0.6, 0.3, 2147483647),
                              netclass("Power", 0.2, 0.5, 0.6, 0.3, 0),
                              netclass("Digit", 0.2, 0.4, 0.6, 0.3, 1)],
                  "meta": {"version": 4},
                  "netclass_patterns": [{"netclass": "Power", "pattern": n} for n in power_nets] +
                                       [{"netclass": "Digit", "pattern": n} for n in grid_nets]},
 "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},
 "sheets": [[D.ROOT_UUID, "Root"]],
}
open(os.path.join(D.PROJ, D.NAME + '.kicad_pro'), 'w').write(json.dumps(pro, indent=2) + '\n')
print('schematic: %d symbols, %d labels, %d no-connects' % (sum(1 for o in out if o.startswith('(symbol')), sum(1 for o in out if o.startswith('(global_label')), sum(1 for o in out if o.startswith('(no_connect'))))
