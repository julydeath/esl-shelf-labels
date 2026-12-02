"""kgen: shared KiCad generator for the ESL boards (e-paper label, main box, shelf rail).

Each board keeps ALL of its data in hardware/<board>/scripts/design.py (parts, LCSC numbers, prices,
positions, nets, rules). The scripts in this folder turn that data into a real KiCad 10 project:

  sch.py     schematic, project file (net classes, rules), library tables, custom symbols
  check.py   KiCad's exported netlist == design.py nets, pin by pin
  pcb.py     board outline, footprints, placement, pin-1 orientation, nets, silkscreen, DSN for routing
  finish.py  imports the autorouted tracks, pours copper zones
  fab.py     JLCPCB BOM + CPL, priced BOM, PARTS.md cost table

build.sh runs them in order with kicad-cli checks and exports; it fails unless ERC and DRC are zero.
Works under the system Python 3 and KiCad's bundled Python 3.9 (pcbnew).
"""
import importlib.util, json, math, os, re, uuid

APP = os.environ.get('KICAD_APP', '/Applications/KiCad/KiCad.app')
KSYM = os.path.join(APP, 'Contents', 'SharedSupport', 'symbols')
KFP = os.path.join(APP, 'Contents', 'SharedSupport', 'footprints')
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
G = 2.54


# ===================================================================== design loading
def load_design(board_dir):
    board_dir = os.path.abspath(board_dir)
    path = os.path.join(board_dir, 'scripts', 'design.py')
    spec = importlib.util.spec_from_file_location('design', path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.PROJ = board_dir
    m.NETS = net_map(m)
    return m


def part(ref, sym, fp, value, lcsc='', mpn='', maker='', price=0.0, purpose='', group='', side='F', x=0.0, y=0.0,
         orient=None, rot=0, bom=True, jlc=True, ds='', desc='', ref_at=None, qty_note=''):
    """One part. x, y in mm as seen from the part's own side (back parts: back view, x from the left as you
    look at the back). orient = (pad_a, pad_b, 'R'|'L'|'U'|'D', quadrant of pad_a or None): the direction from
    pad_a to pad_b, as seen from that side; the build turns the part until it matches. Otherwise rot (deg)."""
    return dict(ref=ref, sym=sym, fp=fp, value=value, lcsc=lcsc, mpn=mpn, maker=maker, price=price, purpose=purpose,
                group=group, side=side, x=x, y=y, orient=orient, rot=rot, bom=bom, jlc=jlc, ds=ds, desc=desc or purpose,
                ref_at=ref_at, qty_note=qty_note)


def net_map(d):
    """design.CONN: list of (net, 'REF.PIN REF.PIN ...') -> {(ref, pin): net}; checks for duplicates."""
    out = {}
    refs = {p['ref'] for p in d.PARTS}
    for net, pins in d.CONN:
        for rp in pins.split():
            ref, pin = rp.split('.', 1)
            if ref not in refs:
                raise SystemExit('net %s: unknown part %s' % (net, ref))
            if (ref, pin) in out:
                raise SystemExit('pin %s.%s is on two nets: %s and %s' % (ref, pin, out[(ref, pin)], net))
            out[(ref, pin)] = net
    return out


def uid(d, *parts):
    ns = uuid.uuid5(uuid.NAMESPACE_URL, 'esl-shelf-labels/' + d.NAME)
    return str(uuid.uuid5(ns, '/'.join(str(p) for p in parts)))


# ===================================================================== s-expression helpers
def block(text, start):
    """The balanced (...) block that starts at text[start]."""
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
    raise ValueError('unbalanced s-expression')


_libtext = {}
def _lib(path):
    if path not in _libtext:
        _libtext[path] = open(path).read()
    return _libtext[path]


def _raw_symbol(path, name):
    t = _lib(path)
    i = t.find('(symbol "%s"' % name)
    while i >= 0 and t[i + len('(symbol "%s"' % name)] not in ' \n\t\r':
        i = t.find('(symbol "%s"' % name, i + 1)
    if i < 0:
        raise KeyError('%s in %s' % (name, path))
    return block(t, i)


def resolved_symbol(path, name):
    """Library symbol text; a derived symbol (extends) is expanded from its parent."""
    b = _raw_symbol(path, name)
    m = re.search(r'\(extends "([^"]+)"\)', b[:800])
    if not m:
        return b
    pname = m.group(1)
    pb = resolved_symbol(path, pname)
    pb = pb.replace('(symbol "%s"' % pname, '(symbol "%s"' % name, 1)
    pb = pb.replace('(symbol "%s_' % pname, '(symbol "%s_' % name)
    for pm in re.finditer(r'\(property "([^"]+)" "((?:[^"\\]|\\.)*)"', b):
        key, val = pm.group(1), pm.group(2)
        pat = re.compile(r'(\(property "%s" ")((?:[^"\\]|\\.)*)(")' % re.escape(key))
        if pat.search(pb):
            pb = pat.sub(lambda mm: mm.group(1) + val + mm.group(3), pb, count=1)
    return pb


PIN_RE = re.compile(r'\(pin (\w+) \w+\s*\(at ([-\d.]+) ([-\d.]+)(?: (\d+))?\)\s*\(length ([\d.]+)\)')
def pins_of(sym):
    out = []
    for m in PIN_RE.finditer(sym):
        rest = sym[m.end():m.end() + 700]
        num = re.search(r'\(number "([^"]*)"', rest).group(1)
        name = re.search(r'\(name "([^"]*)"', rest).group(1)
        out.append(dict(num=num, name=name, type=m.group(1), x=float(m.group(2)), y=float(m.group(3)),
                        a=int(m.group(4) or 0), len=float(m.group(5))))
    return out


# ===================================================================== custom symbols
def _font(sz=1.27): return '(effects (font (size %s %s)))' % (sz, sz)
def _prop(k, v, x, y, hide=False):
    return '(property "%s" "%s" (at %s %s 0) (effects (font (size 1.27 1.27))%s))' % (k, v, x, y, ' (hide yes)' if hide else '')
def _pin(typ, x, y, a, num, name, length=G):
    return '(pin %s line (at %s %s %d) (length %s) (name "%s" %s) (number "%s" %s))' % (typ, x, y, a, length, name, _font(), num, _font())

PTYPE = {'P': 'passive', 'I': 'power_in', 'O': 'power_out', 'B': 'bidirectional', 'N': 'no_connect',
         'i': 'input', 'o': 'output'}

def box_symbol(name, ref, value, fp, ds, desc, left=(), right=(), top=(), bottom=(), w=None, in_bom=True):
    """Rectangle symbol. Pin lists: (type letter, number, name), spaced 2.54 mm."""
    def nlen(lst): return max([len(p[2]) for p in lst] + [0])
    if w is None:
        w = max(10.16, math.ceil((nlen(left) + nlen(right)) * 1.05 / G + 2) * G, (max(len(top), len(bottom)) + 1) * G)
    h = max(len(left), len(right), 1) * G + G
    x0, y0 = -w / 2.0, h / 2.0
    ps = []
    for i, (t, n, nm) in enumerate(left):
        ps.append(_pin(PTYPE[t], round(x0 - G, 2), round(y0 - G * (i + 1), 2), 0, n, nm))
    for i, (t, n, nm) in enumerate(right):
        ps.append(_pin(PTYPE[t], round(-x0 + G, 2), round(y0 - G * (i + 1), 2), 180, n, nm))
    for i, (t, n, nm) in enumerate(bottom):
        ps.append(_pin(PTYPE[t], round(x0 + G * (i + 1), 2), round(-y0 - G, 2), 90, n, nm))
    for i, (t, n, nm) in enumerate(top):
        ps.append(_pin(PTYPE[t], round(x0 + G * (i + 1), 2), round(y0 + G, 2), 270, n, nm))
    rect = '(rectangle (start %s %s) (end %s %s) (stroke (width 0.254) (type default)) (fill (type background)))' % (x0, y0, -x0, -y0)
    return ('(symbol "%s" (pin_names (offset 0.762)) (exclude_from_sim no) (in_bom %s) (on_board yes) %s %s %s %s %s '
            '(symbol "%s_0_1" %s) (symbol "%s_1_1" %s))') % (
        name, 'yes' if in_bom else 'no', _prop('Reference', ref, 0, round(y0 + 1.27, 2)), _prop('Value', value, 0, round(-y0 - 1.27, 2)),
        _prop('Footprint', fp, 0, 0, True), _prop('Datasheet', ds, 0, 0, True), _prop('Description', desc, 0, 0, True),
        name, rect, name, ' '.join(ps))


# ===================================================================== schematic
def _sym_block(d, lib_id):
    lib, name = lib_id.split(':')
    if lib == 'esl':
        if name not in d.SYMBOLS:
            raise KeyError('custom symbol ' + name)
        b = d.SYMBOLS[name]
    else:
        b = resolved_symbol(os.path.join(KSYM, lib + '.kicad_sym'), name)
    return b.replace('(symbol "%s"' % name, '(symbol "%s:%s"' % (lib, name), 1)


def _label_w(net): return len(net) * 1.05 + 2.5


def write_schematic(d):
    libdir = os.path.join(d.PROJ, 'lib'); os.makedirs(libdir, exist_ok=True)
    if getattr(d, 'SYMBOLS', None):
        open(os.path.join(libdir, 'esl.kicad_sym'), 'w').write(
            '(kicad_symbol_lib (version 20241209) (generator "esl_kgen") (generator_version "1.0")\n  %s\n)\n'
            % '\n  '.join(d.SYMBOLS[k] for k in sorted(d.SYMBOLS)))
    nets = d.NETS
    blocks = {}
    out = []
    U = lambda *k: uid(d, 'sch', *k)

    def wire(x1, y1, x2, y2, key):
        out.append('(wire (pts (xy %.2f %.2f) (xy %.2f %.2f)) (stroke (width 0) (type default)) (uuid "%s"))' % (x1, y1, x2, y2, U('w', key)))

    def label(name, x, y, ang, key):
        just = {0: 'left', 90: 'left', 180: 'right', 270: 'right'}[ang]
        out.append('(global_label "%s" (shape passive) (at %.2f %.2f %d) (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify %s)) (uuid "%s") '
                   '(property "Intersheetrefs" "${INTERSHEET_REFS}" (at %.2f %.2f 0) (effects (font (size 1.27 1.27)) (hide yes))))' % (name, x, y, ang, just, U('l', key), x, y))

    def extents(blk, pin_net):
        """bbox (left, top, right, bottom) relative to the symbol origin in sheet orientation, incl. labels."""
        ps = pins_of(blk)
        xs = [0.0]; ys = [0.0]
        for p in ps:
            X, Y = p['x'], -p['y']
            dx, dy = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[p['a']]
            ix, iy = X - dx * p['len'], Y - dy * p['len']
            xs += [X, ix]; ys += [Y, iy]
            net = pin_net(p['num'])
            ext = G + (_label_w(net) if net not in (None, 'NC') else 1.5)
            xs.append(X + dx * ext); ys.append(Y + dy * (ext if dy else 0))
        for m in re.finditer(r'\((?:start|end|center|xy) ([-\d.]+) ([-\d.]+)\)', blk):
            xs.append(float(m.group(1))); ys.append(-float(m.group(2)))
        return min(xs) - 2.0, min(ys) - 4.5, max(xs) + 2.0, max(ys) + 4.5

    def place(ref, lib_id, value, fp, at, fields, pin_net, ds='', desc='', in_bom=True, on_board=True):
        if lib_id not in blocks:
            blocks[lib_id] = _sym_block(d, lib_id)
        blk = blocks[lib_id]
        sx, sy = at
        def lib_at(field, dy):
            m = re.search(r'\(property "%s" "[^"]*"\s*\(at ([-\d.]+) ([-\d.]+)' % field, blk)
            return (sx + float(m.group(1)), sy - float(m.group(2))) if m else (sx, sy + dy)
        (rx, ry), (vx, vy) = lib_at('Reference', -5.08), lib_at('Value', 5.08)
        props = [('Reference', ref, rx, ry, False), ('Value', value, vx, vy, False), ('Footprint', fp, sx, sy, True),
                 ('Datasheet', ds or '~', sx, sy, True), ('Description', desc, sx, sy, True)]
        props += [(k, v, sx, sy, True) for k, v in fields]
        s = ['(symbol (lib_id "%s") (at %.2f %.2f 0) (unit 1) (exclude_from_sim no) (in_bom %s) (on_board %s) (dnp no) (uuid "%s")' % (
            lib_id, sx, sy, 'yes' if in_bom else 'no', 'yes' if on_board else 'no', uid(d, 'sym', ref))]
        for k, v, px, py, hide in props:
            s.append('(property "%s" "%s" (at %.2f %.2f 0) (effects (font (size 1.27 1.27))%s))' % (k, str(v).replace('"', '\\"'), px, py, ' (hide yes)' if hide else ''))
        pins = pins_of(blk)
        for p in pins:
            s.append('(pin "%s" (uuid "%s"))' % (p['num'], uid(d, 'pin', ref, p['num'])))
        s.append('(instances (project "%s" (path "/%s" (reference "%s") (unit 1))))' % (d.NAME, uid(d, 'root'), ref))
        s.append(')')
        out.append(' '.join(s))
        done = set()
        for p in pins:
            X, Y = sx + p['x'], sy - p['y']
            key = (round(X, 2), round(Y, 2))
            net = pin_net(p['num'])
            if key in done:        # stacked pins (same number drawn twice): connected once
                continue
            done.add(key)
            if net in (None, 'NC'):
                out.append('(no_connect (at %.2f %.2f) (uuid "%s"))' % (X, Y, U('nc', ref, p['num'])))
                continue
            dx, dy = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[p['a']]
            X2, Y2 = X + dx * G, Y + dy * G
            wire(X, Y, X2, Y2, ref + '.' + p['num'])
            label(net, X2, Y2, {(-1, 0): 180, (1, 0): 0, (0, 1): 270, (0, -1): 90}[(dx, dy)], ref + '.' + p['num'])
        return pins

    # --- check every design pin exists on its symbol
    pinsets = {}
    for p in d.PARTS:
        if p['ref'] not in pinsets:
            if p['sym'] not in blocks:
                blocks[p['sym']] = _sym_block(d, p['sym'])
            pinsets[p['ref']] = {q['num'] for q in pins_of(blocks[p['sym']])}
    for (ref, pin), net in nets.items():
        if pin not in pinsets[ref]:
            raise SystemExit('%s has no pin %s (net %s). Pins: %s' % (ref, pin, net, sorted(pinsets[ref])))

    # --- power flags: nets with power inputs but no power output
    types = {}
    for p in d.PARTS:
        for q in pins_of(blocks[p['sym']]):
            n = nets.get((p['ref'], q['num']))
            if n: types.setdefault(n, set()).add(q['type'])
    flag_nets = sorted(n for n, t in types.items() if 'power_in' in t and 'power_out' not in t)

    # --- auto layout: groups in order, rows left to right
    W, H = {'A4': (297, 210), 'A3': (420, 297), 'A2': (594, 420), 'A1': (841, 594)}[d.SHEET]
    items = []
    for p in d.PARTS:
        pn = (lambda r: (lambda n: nets.get((r, n), 'NC')))(p['ref'])
        items.append((p.get('group', ''), p['ref'], p, extents(blocks[p['sym']], pn)))
    blocks.setdefault('power:PWR_FLAG', _sym_block(d, 'power:PWR_FLAG'))
    for i, n in enumerate(flag_nets):
        items.append(('Power flags', '#FLG%02d' % (i + 1), dict(ref='#FLG%02d' % (i + 1), sym='power:PWR_FLAG', net=n),
                      extents(blocks['power:PWR_FLAG'], lambda _n, n=n: n)))
    order = []
    for g in getattr(d, 'GROUPS', []) + ['Power flags']:
        if g not in order: order.append(g)
    for it in items:
        if it[0] not in order: order.append(it[0])
    x, y, rowh = 15.0, 22.0, 0.0
    pos = {}
    for g in order:
        grp = [it for it in items if it[0] == g]
        if not grp: continue
        if x > 15.0:
            x, y, rowh = 15.0, y + rowh + 6.0, 0.0
        if g: out.append('(text "%s" (exclude_from_sim no) (at %.2f %.2f 0) (effects (font (size 2.2 2.2) (bold yes)) (justify left bottom)) (uuid "%s"))' % (g, x, y, U('grp', g)))
        y += 4.0
        for _, ref, p, (l, t, r, b) in grp:
            w, h = r - l, b - t
            if x + w > W - 15.0 and x > 15.0:
                x, y, rowh = 15.0, y + rowh + 3.0, 0.0
            sx = math.ceil((x - l) / G) * G; sy = math.ceil((y - t) / G) * G
            pos[ref] = (sx, sy)
            x = sx + r + 3.0
            rowh = max(rowh, sy + b - y)
    if y + rowh > H - 40:
        raise SystemExit('schematic does not fit on %s (needs %.0f mm); use a bigger SHEET' % (d.SHEET, y + rowh + 40))

    for p in d.PARTS:
        ref = p['ref']
        fields = [('LCSC', p['lcsc']), ('MPN', p['mpn']), ('Manufacturer', p['maker'])] if p['lcsc'] else []
        pn = (lambda r: (lambda n: nets.get((r, n), 'NC')))(ref)
        place(ref, p['sym'], p['value'], p['fp'], pos[ref], fields, pn, ds=p['ds'], desc=p['desc'], in_bom=p['bom'])
    for i, n in enumerate(flag_nets):
        ref = '#FLG%02d' % (i + 1)
        place(ref, 'power:PWR_FLAG', 'PWR_FLAG', '', pos[ref], [], lambda _n, n=n: n, in_bom=False, on_board=False)

    ny = H - 12.0 - 5.08 * len(d.NOTES)
    for i, n in enumerate(d.NOTES):
        out.append('(text "%s" (exclude_from_sim no) (at 15 %.2f 0) (effects (font (size 1.6 1.6)) (justify left bottom)) (uuid "%s"))' % (n.replace('"', "'"), ny + i * 5.08, U('note', i)))

    sch = '''(kicad_sch
	(version 20250114)
	(generator "esl_kgen")
	(generator_version "1.0")
	(uuid "%s")
	(paper "%s")
	(title_block (title "%s") (date "%s") (rev "%s") (company "ESL shelf labels") (comment 1 "Generated by hardware/common/kgen.py from hardware/%s/scripts/design.py. Do not edit by hand."))
	(lib_symbols
		%s
	)
	%s
	(sheet_instances (path "/" (page "1")))
	(embedded_fonts no)
)
''' % (uid(d, 'root'), d.SHEET, d.TITLE, d.DATE, d.REV, os.path.basename(d.PROJ),
       '\n\t\t'.join(blocks[k] for k in sorted(blocks)), '\n\t'.join(out))
    open(os.path.join(d.PROJ, d.NAME + '.kicad_sch'), 'w').write(sch)
    return len(d.PARTS), len(flag_nets)


def write_project(d):
    open(os.path.join(d.PROJ, 'sym-lib-table'), 'w').write(
        '(sym_lib_table\n  (version 7)\n  (lib (name "esl")(type "KiCad")(uri "${KIPRJMOD}/lib/esl.kicad_sym")(options "")(descr "Project symbols"))\n)\n')
    open(os.path.join(d.PROJ, 'fp-lib-table'), 'w').write(
        '(fp_lib_table\n  (version 7)\n  (lib (name "esl")(type "KiCad")(uri "${KIPRJMOD}/lib/esl.pretty")(options "")(descr "Project footprints"))\n)\n')

    def nc(name, track, clearance, via_d=0.6, via_drill=0.3, prio=0):
        return {"name": name, "clearance": clearance, "track_width": track, "via_diameter": via_d, "via_drill": via_drill,
                "microvia_diameter": 0.3, "microvia_drill": 0.1, "diff_pair_gap": 0.25, "diff_pair_width": 0.2, "diff_pair_via_gap": 0.25,
                "wire_width": 6, "bus_width": 12, "line_style": 0, "pcb_color": "rgba(0, 0, 0, 0.000)",
                "schematic_color": "rgba(0, 0, 0, 0.000)", "priority": prio}
    classes = [nc('Default', d.DEFAULT_TRACK, d.CLEARANCE, d.VIA[0], d.VIA[1], 2147483647)]
    patterns = []
    for i, (name, track, nets) in enumerate(d.NETCLASSES):
        classes.append(nc(name, track, d.CLEARANCE, d.VIA[0], d.VIA[1], i))
        patterns += [{"netclass": name, "pattern": n} for n in nets]
    rules = {"min_clearance": d.CLEARANCE, "min_track_width": d.MIN_TRACK, "min_via_diameter": 0.5, "min_via_annular_width": 0.13,
             "min_through_hole_diameter": 0.3, "min_hole_to_hole": 0.25, "min_copper_edge_clearance": 0.3,
             "min_hole_clearance": 0.25, "min_silk_clearance": 0.0, "min_text_height": 0.8, "min_text_thickness": 0.12}
    sev = {"silk_overlap": "ignore", "silk_over_copper": "ignore", "silk_edge_clearance": "ignore"}
    sev.update(getattr(d, 'DRC_SEVERITIES', {}))
    pro = {
        "board": {"design_settings": {"defaults": {"board_outline_line_width": 0.1, "copper_line_width": 0.2},
                                      "rules": rules, "rule_severities": sev,
                                      "track_widths": [0.0] + sorted({d.DEFAULT_TRACK} | {c[1] for c in d.NETCLASSES}),
                                      "via_dimensions": [{"diameter": 0.0, "drill": 0.0}, {"diameter": d.VIA[0], "drill": d.VIA[1]}]}},
        "erc": {"rule_severities": getattr(d, 'ERC_SEVERITIES', {})},
        "meta": {"filename": d.NAME + ".kicad_pro", "version": 3},
        "net_settings": {"classes": classes, "meta": {"version": 4}, "netclass_patterns": patterns},
        "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},
        "sheets": [[uid(d, 'root'), "Root"]],
    }
    open(os.path.join(d.PROJ, d.NAME + '.kicad_pro'), 'w').write(json.dumps(pro, indent=2) + '\n')


# ===================================================================== netlist
def kicad_netlist(path):
    t = open(path).read()
    t = t[t.find('(nets'):]
    out = {}
    for blk in re.split(r'\(net\s*\(code', t)[1:]:
        name = re.search(r'\(name "([^"]*)"\)', blk).group(1)
        for r, p in re.findall(r'\(node\s*\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', blk):
            out[(r, p)] = name
    return out


# ===================================================================== footprints
def write_footprints(d):
    fpdir = os.path.join(d.PROJ, 'lib', 'esl.pretty'); os.makedirs(fpdir, exist_ok=True)
    for name, body in getattr(d, 'FOOTPRINTS', {}).items():
        open(os.path.join(fpdir, name + '.kicad_mod'), 'w').write(body)


def fp_header(name, descr, tags='', attr='smd'):
    return ('(footprint "%s"\n  (version 20241229) (generator "esl_kgen") (generator_version "1.0") (layer "F.Cu")\n'
            '  (descr "%s")\n  (tags "%s")\n'
            '  (property "Reference" "REF**" (at 0 -3 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))\n'
            '  (property "Value" "%s" (at 0 3 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))\n'
            '  (property "Footprint" "" (at 0 0 0) (layer "F.Fab") (hide yes) (effects (font (size 1 1) (thickness 0.15))))\n'
            '  (attr %s)\n') % (name, descr, tags, name, attr)
