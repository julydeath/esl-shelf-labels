"""ESL-LCD Rev A: Tag A, the segment-LCD shelf tag, proof-of-concept board (Nitin's brief rev 2, section 7).

What it is for: try every LCD glass sample on the real tag electronics, on the real rail.
- The glass is NOT soldered on. All 4 commons and all 32 segment lines of the HT1621 driver go to a 2x20 2.54 mm
  socket (J2) on the front; each glass sample sits on its own small adapter board that plugs in. Two ID lines on
  J2 let an adapter tell the firmware which glass it carries.
- J3 (front, 1x6) carries the driver's CS / WR / DATA in the bench LCD module's own pin order
  (CS, WR, DATA, GND, VCC, LED+), so the existing 6-digit bench module works on day one.
- RV1 trims the LCD voltage (VLCD) to find the best contrast for each glass at 3.3 V (config L4).
- Locate light: XL-5050RGBC (front, top left). Its green and blue need 2.8-3.4 V, so the LED runs from the 12 V
  side through 1 k resistors and three AO3400A switches; the MCU's PWM sets brightness. Off = no current.
- Rail contacts: 3 in a vertical line, 5.00 mm apart (+12 V top, GND, DATA bottom). Each pad takes either the
  SMD pogo pin (fitted, LCSC C2826549) or a stamped spring contact on its right-hand half (config C6).
- Power and DATA protection as on the e-paper label: 200 mA PTC, 15 V clamp, wrong-way diode, HT7533-1 3.3 V;
  AO3400A level shifter on DATA (12 V on DATA can't reach the 3.3 V side; an unpowered tag doesn't load the bus).
MCU pins (same as firmware/bus_tag_ch32): PD5 bus, PC3/PC4/PD2 light R/G/B, PC5 CS, PC6 WR, PC7 DATA, PC0 RD,
PA1/PA2 glass ID, PD1 SWIO, PD7 NRST.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'common'))
from kgen import part, box_symbol, fp_header

NAME = 'esl-lcd'
REV = 'A'
TITLE = 'ESL-LCD segment-LCD tag, POC (glass on plug-in adapters)'
DATE = '2026-12-03'
SHEET = 'A1'
INR = 88
PRICE_NOTE = 'LCSC unit price at about 1,000 pcs, read 2-3 Dec 2026; hand-fitted parts "est."'
BOARD = dict(w=64.0, h=40.0, corner=1.5, thickness=1.6, finish='HASL (lead free)')
ROUTE = True
HIDE_REFS = True
ISO_SIDE = 'bottom'
ISO_ROT = '35,0,-25'

R0603 = 'Resistor_SMD:R_0603_1608Metric'
R0805 = 'Resistor_SMD:R_0805_2012Metric'
C0603 = 'Capacitor_SMD:C_0603_1608Metric'
C0805 = 'Capacitor_SMD:C_0805_2012Metric'
SOT23 = 'Package_TO_SOT_SMD:SOT-23'
SOD123 = 'Diode_SMD:D_SOD-123'
SOD123F = 'Diode_SMD:D_SOD-123F'
B, F = 'B', 'F'

# ------------------------------------------------------------------ custom symbols and footprints
def seg_pin(n):
    """HT1621 SSOP-48 (MSKSEMI datasheet): SEG7..SEG0 = pins 1..8, SEG31..SEG8 = pins 25..48."""
    return 8 - n if n <= 7 else 56 - n

HT_LEFT = [('P', '9', 'CS'), ('P', '10', 'RD'), ('P', '11', 'WR'), ('P', '12', 'DATA'), ('I', '17', 'VDD'), ('I', '13', 'VSS'),
           ('P', '16', 'VLCD'), ('P', '15', 'OSCI'), ('P', '14', 'OSCO'), ('P', '18', 'IRQ'), ('P', '19', 'BZ'), ('P', '20', 'BZn')] + \
          [('P', str(21 + i), 'COM%d' % i) for i in range(4)]
HT_RIGHT = [('P', str(seg_pin(n)), 'SEG%d' % n) for n in range(32)]
LED_PINS = [('P', '5', 'R+'), ('P', '4', 'G+'), ('P', '6', 'B+'), ('P', '2', 'R-'), ('P', '3', 'G-'), ('P', '1', 'B-')]
SYMBOLS = {
    'HT1621_SSOP48': box_symbol('HT1621_SSOP48', 'U', 'HT1621', 'Package_SO:SSOP-48_7.5x15.9mm_P0.635mm', 'https://www.lcsc.com/datasheet/C20627217.pdf',
                                'LCD driver 32 x 4 (HT1621 compatible), SSOP-48', left=HT_LEFT, right=HT_RIGHT),
    'LED_RGB_6P': box_symbol('LED_RGB_6P', 'D', 'RGB LED', 'esl:LED_RGB_5050_6P', 'https://www.lcsc.com/datasheet/C2843868.pdf',
                             'RGB LED 5050, separate anode and cathode per colour', left=LED_PINS[:3], right=LED_PINS[3:]),
    'RailContact': box_symbol('RailContact', 'P', 'RailContact', 'esl:RailContact_Pogo_or_Spring', 'https://www.lcsc.com/datasheet/C2826549.pdf',
                              'Rail contact: SMD pogo pin, or a stamped spring contact on the same pad', right=[('P', '1', 'PIN')], w=7.62),
}
led_pads = ''.join('  (pad "%d" smd roundrect (at %.2f %.2f) (size 1.3 1.2) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.15))\n' % (n, x, y)
                   for n, x, y in ((1, 2.2, 1.7), (2, 2.2, 0), (3, 2.2, -1.7), (4, -2.2, -1.7), (5, -2.2, 0), (6, -2.2, 1.7)))
FOOTPRINTS = {
    'LED_RGB_5050_6P': fp_header('LED_RGB_5050_6P', 'XINGLIGHT XL-5050RGBC (LCSC C2843868) 5.0 x 5.0 x 1.6 mm. 1 B-, 2 R-, 3 G-, 4 G+, 5 R+, 6 B+; datasheet land 1.3 x 1.2 mm',
                               'LED RGB 5050') +
    '  (fp_rect (start -2.5 -2.5) (end 2.5 2.5) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))\n'
    '  (fp_line (start 1.6 2.5) (end 2.5 1.6) (stroke (width 0.1) (type solid)) (layer "F.Fab"))\n'
    '  (fp_line (start 3.2 2.9) (end 3.2 0.9) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))\n'
    '  (fp_rect (start -3.1 -3.0) (end 3.1 3.0) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))\n'
    '  (fp_text user "${REFERENCE}" (at 0 0 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))\n' + led_pads + ')\n',
    'RailContact_Pogo_or_Spring': fp_header('RailContact_Pogo_or_Spring', 'Rail contact pad 5.0 x 2.4 mm: SMD pogo pin (LCSC C2826549, flange 2.0 mm) at the origin, or a stamped spring contact on the right-hand half',
                                            'pogo spring contact') +
    '  (fp_circle (center 0 0) (end 1.0 0) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))\n'
    '  (fp_rect (start 1.4 -1.0) (end 3.6 1.0) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))\n'
    '  (fp_text user "S" (at 2.5 0 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))\n'
    '  (fp_rect (start -1.5 -1.5) (end 4.1 1.5) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))\n'
    '  (pad "1" smd roundrect (at 1.3 0) (size 5.0 2.4) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2))\n)\n',
}

# ------------------------------------------------------------------ parts. Front parts: front-view mm; back parts: back-view mm
PARTS = [
    # rail contacts (back, 5.00 mm apart)
    part('P1', 'esl:RailContact', 'esl:RailContact_Pogo_or_Spring', 'Pogo pin', lcsc='C2826549', mpn='BWCD-L5.0W2.0H2.5', maker='BAT WIRELESS', price=0.0464,
         group='Rail contacts', side=B, x=30.0, y=6.0, rot=0, purpose='Rail contact +12 V (top lane)'),
    part('P2', 'esl:RailContact', 'esl:RailContact_Pogo_or_Spring', 'Pogo pin', lcsc='C2826549', mpn='BWCD-L5.0W2.0H2.5', maker='BAT WIRELESS', price=0.0464,
         group='Rail contacts', side=B, x=30.0, y=11.0, rot=0, purpose='Rail contact GND (middle lane)'),
    part('P3', 'esl:RailContact', 'esl:RailContact_Pogo_or_Spring', 'Pogo pin', lcsc='C2826549', mpn='BWCD-L5.0W2.0H2.5', maker='BAT WIRELESS', price=0.0464,
         group='Rail contacts', side=B, x=30.0, y=16.0, rot=0, purpose='Rail contact DATA (bottom lane)'),
    # power
    part('F1', 'Device:Polyfuse', 'Fuse:Fuse_1206_3216Metric', '200mA PTC', lcsc='C69680', mpn='nSMD020-30V', maker='TECHFUSE', price=0.0298,
         group='Power', side=B, x=24.5, y=10.5, orient=('1', '2', 'U'), purpose='Resettable fuse (200 mA: room for the locate light)'),
    part('D1', 'Device:D_Zener', SOD123F, 'SMF15A', lcsc='C19077509', mpn='SMF15A', maker='R+O', price=0.0177,
         group='Power', side=B, x=20.6, y=10.5, orient=('1', '2', 'D'), purpose='Surge clamp on +12 V (fit SMF26A for the 24 V rail test, config C2)'),
    part('D2', 'Device:D_Schottky', SOD123, 'MBR0530', lcsc='C7436545', mpn='MBR0530T1G', maker='FUXINSEMI', price=0.0114,
         group='Power', side=B, x=17.0, y=10.5, orient=('2', '1', 'D'), purpose='Wrong-way diode: +12 V only flows in'),
    part('C1', 'Device:C', C0603, '1uF 50V', lcsc='C15849', mpn='CL10A105KB8NNNC', maker='Samsung', price=0.0068,
         group='Power', side=B, x=14.0, y=10.5, orient=('1', '2', 'D'), purpose='Regulator input capacitor'),
    part('U3', 'Regulator_Linear:HT75xx-1-SOT89', 'Package_TO_SOT_SMD:SOT-89-3', 'HT7533-1', lcsc='C347186', mpn='HT7533-1', maker='UMW', price=0.0264,
         group='Power', side=B, x=9.0, y=11.0, orient=('1', '3', 'D', 'L'), purpose='3.3 V regulator, 30 V in, 3 uA idle', ds='https://www.lcsc.com/datasheet/C347186.pdf'),
    part('C2', 'Device:C', C0805, '10uF 25V', lcsc='C15850', mpn='CL21A106KAYNNNE', maker='Samsung', price=0.0193,
         group='Power', side=B, x=3.5, y=11.0, orient=('1', '2', 'D'), purpose='3.3 V output capacitor'),
    # bus
    part('Q4', 'Transistor_FET:Q_NMOS_GSD', SOT23, 'AO3400A', lcsc='C20917', mpn='AO3400A', maker='AOS', price=0.0463,
         group='Bus', side=B, x=36.5, y=17.0, orient=('1', '2', 'D', 'L'), purpose='DATA level shifter: 0/3.3 V both ways, blocks 12 V; unpowered = off'),
    part('R4', 'Device:R', R0603, '10k', lcsc='C25804', mpn='0603WAF1002T5E', maker='UNI-ROYAL', price=0.0011,
         group='Bus', side=B, x=40.5, y=17.0, orient=('1', '2', 'D'), purpose='Pull-up on the MCU side of the level shifter'),
    part('D3', 'Device:D_Zener', SOD123F, 'SMF15A', lcsc='C19077509', mpn='SMF15A', maker='R+O', price=0.0177,
         group='Bus', side=B, x=37.0, y=12.5, orient=('2', '1', 'R'), purpose='Surge / static clamp on DATA'),
    # MCU
    part('U1', 'MCU_WCH_RiscV:CH32V003FxPx', 'Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm', 'CH32V003F4P6', lcsc='C5187096', mpn='CH32V003F4P6', maker='WCH',
         price=0.1733, group='MCU', side=B, x=51.0, y=19.0, orient=('1', '2', 'D', 'L'), purpose='The tag brain: bus, LCD driver, locate light',
         ds='https://www.lcsc.com/datasheet/C5187096.pdf'),
    part('C6', 'Device:C', C0603, '100nF', lcsc='C14663', mpn='CC0603KRX7R9BB104', maker='YAGEO', price=0.004,
         group='MCU', side=B, x=45.5, y=19.0, orient=('1', '2', 'D'), purpose='MCU supply decoupling'),
    part('TP1', 'Connector:TestPoint', 'TestPoint:TestPoint_Pad_D1.5mm', 'SWIO', bom=False, jlc=False, group='MCU', side=B, x=61.5, y=15.5, purpose='Programming: SWIO'),
    part('TP2', 'Connector:TestPoint', 'TestPoint:TestPoint_Pad_D1.5mm', '+3V3', bom=False, jlc=False, group='MCU', side=B, x=61.5, y=18.04, purpose='Programming: 3.3 V'),
    part('TP3', 'Connector:TestPoint', 'TestPoint:TestPoint_Pad_D1.5mm', 'GND', bom=False, jlc=False, group='MCU', side=B, x=61.5, y=20.58, purpose='Programming: ground'),
    part('TP4', 'Connector:TestPoint', 'TestPoint:TestPoint_Pad_D1.5mm', 'NRST', bom=False, jlc=False, group='MCU', side=B, x=61.5, y=23.12, purpose='Programming: reset'),
    # LCD driver and glass
    part('U2', 'esl:HT1621_SSOP48', 'Package_SO:SSOP-48_7.5x15.9mm_P0.635mm', 'HT1621', lcsc='C20627217', mpn='HT1621(SSOP48)', maker='MSKSEMI', price=0.1978,
         group='LCD', side=B, x=32.0, y=26.0, orient=('1', '2', 'L', 'T'), purpose='LCD driver: 32 segment lines x 4 commons, holds the picture by itself',
         ds='https://www.lcsc.com/datasheet/C20627217.pdf'),
    part('C7', 'Device:C', C0603, '100nF', lcsc='C14663', mpn='CC0603KRX7R9BB104', maker='YAGEO', price=0.004,
         group='LCD', side=B, x=25.0, y=18.5, orient=('1', '2', 'D'), purpose='LCD driver decoupling'),
    part('C8', 'Device:C', C0805, '10uF 25V', lcsc='C15850', mpn='CL21A106KAYNNNE', maker='Samsung', price=0.0193,
         group='LCD', side=B, x=21.5, y=18.5, orient=('1', '2', 'D'), purpose='LCD driver supply reservoir (datasheet: 47 uF suggested; 10 uF ceramic here)'),
    part('RV1', 'Device:R_Potentiometer_Trim', 'Potentiometer_THT:Potentiometer_Bourns_3386P_Vertical', '10k trim', mpn='3386P-1-103', maker='Bourns (or any 3386P clone)',
         price=0.05, group='LCD', side=F, x=20.0, y=8.5, rot=0, jlc=False, purpose='Contrast: sets the LCD voltage VLCD (POC only; production uses a fixed resistor)'),
    part('J2', 'Connector_Generic:Conn_02x20_Odd_Even', 'Connector_PinSocket_2.54mm:PinSocket_2x20_P2.54mm_Vertical', 'GLASS 2x20', mpn='2x20 female header 2.54 mm',
         price=0.10, group='LCD', side=F, x=7.87, y=34.73, orient=('1', '3', 'R'), jlc=False,
         purpose='Glass adapter socket: SEG0-31, COM0-3, 2 ID lines, GND, 3V3 (glass samples plug in on their own boards)'),
    part('J3', 'Connector_Generic:Conn_01x06', 'Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical', 'BENCH LCD', mpn='1x6 male header 2.54 mm',
         price=0.02, group='LCD', side=F, x=40.0, y=4.5, orient=('1', '2', 'R'), jlc=False,
         purpose='Bench LCD module (PDC-6X1) plugs in straight: CS, WR, DATA, GND, VCC, LED+ (unpowered)'),
    # locate light (front LED, drivers on the back)
    part('D20', 'esl:LED_RGB_6P', 'esl:LED_RGB_5050_6P', 'XL-5050RGBC', lcsc='C2843868', mpn='XL-5050RGBC', maker='XINGLIGHT', price=0.0314,
         group='Locate light', side=F, x=6.0, y=6.0, rot=0, jlc=False, purpose='Locate light, front-facing RGB (hand-soldered on the POC; machine-placed in production)'),
]
for i, (c, gx, rx) in enumerate((('R', 50.0, 50.0), ('G', 54.5, 54.5), ('B', 59.0, 59.0))):
    PARTS += [
        part('Q%d' % (i + 1), 'Transistor_FET:Q_NMOS_GSD', SOT23, 'AO3400A', lcsc='C20917', mpn='AO3400A', maker='AOS', price=0.0463,
             group='Locate light', side=B, x=gx, y=4.0, orient=('1', '2', 'D', 'L'), purpose='Locate light switch, %s' % {'R': 'red', 'G': 'green', 'B': 'blue'}[c]),
        part('R%d' % (5 + i), 'Device:R', R0805, '1k', lcsc='C17513', mpn='0805W8F1001T5E', maker='UNI-ROYAL', price=0.002,
             group='Locate light', side=B, x=rx, y=9.0, orient=('1', '2', 'R'), purpose='Locate light current, %s (about 8-9 mA from 12 V)' % c),
        part('R%d' % (11 + i), 'Device:R', R0603, '100k', lcsc='C25803', mpn='0603WAF1003T5E', maker='UNI-ROYAL', price=0.0011,
             group='Locate light', side=B, x=rx, y=12.0, orient=('1', '2', 'R'), purpose='Keeps the %s switch off while the MCU starts' % c),
    ]

# ------------------------------------------------------------------ connections (symbol pin numbers)
CONN = [
    ('+12V_IN', 'P1.1 F1.1'),
    ('V12_F', 'F1.2 D1.1 D2.2'),
    ('V12_P', 'D2.1 C1.1 U3.2 D20.4 D20.5 D20.6'),
    ('+3V3', 'U3.3 C2.1 U1.9 C6.1 R4.1 Q4.1 TP2.1 U2.17 C7.1 C8.1 RV1.1 J2.40 J3.5'),
    ('GND', 'P2.1 D1.2 C1.2 U3.1 C2.2 D3.2 U1.7 C6.2 TP3.1 U2.13 C7.2 C8.2 Q1.2 Q2.2 Q3.2 R11.2 R12.2 R13.2 J2.39 J3.4'),
    ('DATA', 'P3.1 D3.1 Q4.3'),
    ('DATA_MCU', 'Q4.2 R4.2 U1.2'),
    ('SWIO', 'U1.18 TP1.1'),
    ('NRST', 'U1.4 TP4.1'),
    ('LED_R_G', 'U1.13 Q1.1 R11.1'), ('LED_G_G', 'U1.14 Q2.1 R12.1'), ('LED_B_G', 'U1.19 Q3.1 R13.1'),
    ('LED_R_K', 'D20.2 R5.1'), ('LED_G_K', 'D20.3 R6.1'), ('LED_B_K', 'D20.1 R7.1'),
    ('LED_R_D', 'R5.2 Q1.3'), ('LED_G_D', 'R6.2 Q2.3'), ('LED_B_D', 'R7.2 Q3.3'),
    ('HT_CS', 'U1.15 U2.9 J3.1'), ('HT_WR', 'U1.16 U2.11 J3.2'), ('HT_DATA', 'U1.17 U2.12 J3.3'), ('HT_RD', 'U1.10 U2.10'),
    ('VLCD', 'U2.16 RV1.2 RV1.3'),
    ('GLASS_ID0', 'U1.5 J2.37'), ('GLASS_ID1', 'U1.6 J2.38'),
]
# J2: pin 1+n = SEGn (1-32), 33-36 = COM0-3: the same order as the driver's pins, so the lines run straight
CONN += [('SEG%d' % n, 'U2.%d J2.%d' % (seg_pin(n), 1 + n)) for n in range(32)]
CONN += [('COM%d' % i, 'U2.%d J2.%d' % (21 + i, 33 + i)) for i in range(4)]

GROUPS = ['Rail contacts', 'Power', 'Bus', 'MCU', 'LCD', 'Locate light']
NOTES = [
    'ESL-LCD Rev A: segment-LCD tag POC. 64 x 40 x 1.6 mm, 2 layers. SMD parts on the back (JLCPCB); J2, J3, RV1 and the RGB LED on the front by hand.',
    'J2 glass socket: 1-32 SEG0-31, 33-36 COM0-3, 37-38 GLASS_ID0/1 (MCU PA1/PA2, adapter ties to GND), 39 GND, 40 3V3.',
    'J3 bench LCD (PDC-6X1 order): 1 CS, 2 WR, 3 DATA, 4 GND, 5 3V3, 6 LED+ (not powered). Same CS/WR/DATA as the on-board HT1621.',
    'Rail: P1 +12V, P2 GND, P3 DATA, 5.00 mm apart; pad fits a pogo pin (left) or a stamped contact (right). Q4 = DATA level shifter.',
    'Locate light: V12_P -> LED anode; cathode -> 1k -> AO3400A (PC3 R, PC4 G, PD2 B, PWM). MCU pins match firmware/bus_tag_ch32.',
]
DEFAULT_TRACK = 0.2; CLEARANCE = 0.18; MIN_TRACK = 0.15; VIA = (0.6, 0.3)   # wide enough that no track squeezes between SSOP-48 pads
NETCLASSES = [('Power', 0.4, ['+12V_IN', 'V12_F', 'V12_P', '+3V3', 'GND'])]
ZONES = [dict(net='GND', layers=['F.Cu', 'B.Cu'], clearance=0.25)]
SOLID_ZONE = ['J2', 'J3', 'RV1']
KEEPOUTS = [dict(name='edge', layers=['F.Cu', 'B.Cu'], rect=r) for r in ((0, 0, 64.0, 0.6), (0, 39.4, 64.0, 40.0), (0, 0, 0.6, 40.0), (63.4, 0, 64.0, 40.0))]
TEXTS = [('ESL-LCD Rev A', 10.0, 30.5, 'B.SilkS', 0.9), ('JLCJLCJLCJLC', 52.0, 29.5, 'B.SilkS', 0.8),
         ('+12V', 25.6, 4.4, 'B.SilkS', 0.8), ('GND', 25.6, 11.0, 'B.SilkS', 0.8), ('DATA', 25.4, 14.6, 'B.SilkS', 0.8),
         ('SWIO 3V3 GND NRST', 56.0, 26.6, 'B.SilkS', 0.8),
         ('GLASS ADAPTER  pin 1 = SEG0', 32.0, 31.4, 'F.SilkS', 0.9), ('CONTRAST', 20.0, 12.2, 'F.SilkS', 0.8),
         ('BENCH LCD: CS WR DATA GND 3V3 -', 46.4, 8.2, 'F.SilkS', 0.8), ('LOCATE', 6.0, 10.2, 'F.SilkS', 0.8)]
COST_NOTES = [
    'Glass not included (custom glass: about $0.07-1.11 each, see Nitin\'s brief section 7.2).',
    'POC-only parts: J2 socket, J3 header and RV1 trimmer (about $0.17); production solders the glass and uses a fixed resistor for VLCD.',
    'Cost-down for production: HT1621 SSOP-24 ($0.08) only brings out 14 segment lines (SEG9-SEG22): 56 segments at 4-way sharing, not enough for the middle layout (57).',
]
