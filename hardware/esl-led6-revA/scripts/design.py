"""ESL-LED6 Rev A: shared design data for the KiCad build.

Loads the parts, positions and netlist from docs/generate/make_label_pcb.py (the single source of
truth for the Rev A package) and adds what KiCad needs: library symbol, footprint and the mapping
from the package's pin names to KiCad pin numbers.

Works under both the system Python 3 and KiCad's bundled Python 3.9 (no newer syntax).
"""
import os, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)                       # hardware/esl-led6-revA
REPO = os.path.dirname(os.path.dirname(PROJ))      # repo root
NAME = 'esl-led6'

# ---- load the Rev A data (everything above the "write CSVs" marker; nothing is written)
_src = open(os.path.join(REPO, 'docs', 'generate', 'make_label_pcb.py')).read()
_data = _src.split('# ---------------------------------------------------------------- write CSVs')[0]
_ns = {'__file__': os.path.join(REPO, 'docs', 'generate', 'make_label_pcb.py')}
exec(compile(_data, 'make_label_pcb.py (data part)', 'exec'), _ns)
BOARD = _ns['BOARD']; PARTS = _ns['PARTS']; TESTPADS = _ns['TESTPADS']; CONTACTS = _ns['CONTACTS']
HOLES = _ns['HOLES']; KEEPOUT_BACK = _ns['KEEPOUT_BACK']; NET = _ns['NET']; DISP_PIN = _ns['DISP_PIN']
disp_pins = _ns['disp_pins']

# Sockets J2-J5 share the display holes; they are a prototype assembly option, not separate board parts.
SOCKETS = ('J2', 'J3', 'J4', 'J5')

# ---- KiCad library symbol and footprint per part
KICAD = {
 'DS1': ('esl:SP410561N', 'esl:SP410561N_THT'), 'DS2': ('esl:SP410561N', 'esl:SP410561N_THT'),
 'U1': ('MCU_WCH_RiscV:CH32V003FxPx', 'Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm'),
 'U2': ('esl:TM1637', 'Package_SO:SOIC-20W_7.5x12.8mm_P1.27mm'),
 'U3': ('esl:78M05_TO252', 'Package_TO_SOT_SMD:TO-252-2'),
 'F1': ('Device:Polyfuse', 'Fuse:Fuse_1206_3216Metric'),
 'D1': ('Device:D_Schottky', 'Diode_SMD:D_SOD-123'),
 'D2': ('Device:D_Zener', 'Diode_SMD:D_SMA'),
 'D3': ('Diode:BAT54S', 'Package_TO_SOT_SMD:SOT-23'),
 'R1': ('Device:R', 'Resistor_SMD:R_0603_1608Metric'), 'R2': ('Device:R', 'Resistor_SMD:R_0603_1608Metric'),
 'R3': ('Device:R', 'Resistor_SMD:R_0805_2012Metric'),
 'C1': ('Device:C', 'Capacitor_SMD:C_0603_1608Metric'), 'C2': ('Device:C', 'Capacitor_SMD:C_0805_2012Metric'),
 'C3': ('Device:C', 'Capacitor_SMD:C_0805_2012Metric'), 'C4': ('Device:C', 'Capacitor_SMD:C_1206_3216Metric'),
 'C5': ('Device:C', 'Capacitor_SMD:C_0603_1608Metric'), 'C6': ('Device:C', 'Capacitor_SMD:C_0603_1608Metric'),
 'C7': ('Device:C', 'Capacitor_SMD:C_0603_1608Metric'), 'C8': ('Device:C', 'Capacitor_SMD:C_0603_1608Metric'),
 'P1': ('esl:Contact', 'esl:ContactPad_3x6mm'), 'P2': ('esl:Contact', 'esl:ContactPad_3x6mm'),
 'P3': ('esl:Contact', 'esl:ContactPad_3x6mm'),
 'TP1': ('Connector:TestPoint', 'TestPoint:TestPoint_Pad_D1.5mm'), 'TP2': ('Connector:TestPoint', 'TestPoint:TestPoint_Pad_D1.5mm'),
 'TP3': ('Connector:TestPoint', 'TestPoint:TestPoint_Pad_D1.5mm'), 'TP4': ('Connector:TestPoint', 'TestPoint:TestPoint_Pad_D1.5mm'),
 'H1': ('Mechanical:MountingHole', 'esl:KeyHole_3.0mm'),
 'H2': ('Mechanical:MountingHole', 'esl:KeyHole_2.2mm'),
}
# Package pin names -> KiCad pin numbers (only where they differ)
PIN_MAP = {
 'D1': {'K': '1', 'A': '2'},        # D_Schottky / SOD-123: pad 1 = cathode
 'D2': {'K': '1', 'A': '2'},        # TVS / SMA: pad 1 = cathode (band)
 'U3': {'TAB': '2'},                # 78M05 TO-252: 1 IN, 2 GND (tab), 3 OUT
}

def kicad_pin(ref, pin):
    return PIN_MAP.get(ref, {}).get(str(pin), str(pin))

# ---- nets per (ref, kicad pin), sockets and NC left out
def pin_nets():
    out = {}
    for ref, pin, name, net in NET:
        if ref in SOCKETS:
            continue
        out[(ref, kicad_pin(ref, pin))] = net
    return out

# ---- every part on the board: ref -> dict
def board_parts():
    parts = {}
    for p in PARTS:
        ref = p[0]
        if ref in SOCKETS:
            continue
        parts[ref] = dict(ref=ref, value=p[1], package=p[2], side=p[3], x=p[4], y=p[5], rot=p[6],
                          lcsc=p[10], mpn=p[11], maker=p[12], note=p[13], prod=p[14])
    for ref, net, x, y, w, h in CONTACTS:
        parts[ref] = dict(ref=ref, value=('+12V' if net == '+12V_IN' else net) + ' contact', package='pad 3x6 mm', side='B',
                          x=x, y=y, rot=0, lcsc='', mpn='', maker='', note='ENIG, no paste', prod='pad')
    for ref, net, x, y, d in TESTPADS:
        parts[ref] = dict(ref=ref, value=net, package='test pad 1.5 mm', side='B', x=x, y=y, rot=0,
                          lcsc='', mpn='', maker='', note='', prod='pad')
    for ref, x, y, d, plated, purpose in HOLES:
        parts[ref] = dict(ref=ref, value='Key hole %.1f mm' % d, package='NPTH', side='B', x=x, y=y, rot=0,
                          lcsc='', mpn='', maker='', note=purpose, prod='hole')
    for ref, (sym, fp) in KICAD.items():
        parts[ref]['symbol'] = sym
        parts[ref]['footprint'] = fp
    return parts

def front_x(part):
    """Board (front-view) X for a part: back parts are stored in back-view coordinates."""
    return part['x'] if part['side'] == 'F' else BOARD['w'] - part['x']

# stable UUIDs, so the schematic and the board always agree
NS = uuid.UUID('6f1c0a52-3b7e-4c2e-9a1d-5e5c1e5d0001')
def uid(*parts):
    return str(uuid.uuid5(NS, '/'.join(str(p) for p in parts)))
ROOT_UUID = uid('root-sheet')

# ---- nets exactly as KiCad named them (includes unconnected-(...) nets of unused pins)
def kicad_netlist(path):
    import re
    t = open(path).read()
    t = t[t.find('(nets'):]
    out = {}
    for blk in re.split(r'\(net\s*\(code', t)[1:]:
        name = re.search(r'\(name "([^"]*)"\)', blk).group(1)
        for r, p in re.findall(r'\(node\s*\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', blk):
            out[(r, p)] = name
    return out

DATASHEETS = {'U1': 'https://www.lcsc.com/datasheet/C5187096.pdf', 'U2': 'https://www.lcsc.com/datasheet/C5337160.pdf',
              'U3': 'https://www.lcsc.com/datasheet/C347278.pdf', 'DS1': 'https://www.lcsc.com/datasheet/C98924.pdf',
              'DS2': 'https://www.lcsc.com/datasheet/C98924.pdf'}
