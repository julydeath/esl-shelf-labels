"""ESL-EPD Rev B: Tag B, the e-paper shelf tag, for the POC brief rev 2 (docs/POC-BRIEF-rev2.md, section 8).

Changes from Rev A (hardware/esl-epd-revA):
- Locate light: XL-5050RGBC on the FRONT, on a tab past the 2.13" panel's far edge (front-view x 60-68), driven from
  the 12 V side through 1 k resistors and three AO3400A switches (PC3 R, PC4 G, PD2 B: the same pins as the LCD tag
  and firmware/bus_tag_ch32). The tab makes the board 68 mm wide, so this board is for the 2.13" panel (brief:
  Tag B = 2.13"); a larger panel would cover the light.
- Rail contacts 5.00 mm apart (brief 5), each pad taking a pogo pin or a stamped spring contact (config C6).
- Booster switch Q1 in SOT-323 for the Si1308EDL family (config E5): fitted = TECH PUBLIC clone (30 V, $0.054);
  reference = Vishay Si1308EDL-T1-GE3 (C469327), same footprint. NOT the VBsemi SI1308EDL-VB (C4355112) named in the
  brief: it is a 20 V part and the booster switch node reaches about 20 V (datasheets ask for >= 30 V).
- 200 mA fuse (the light), UMW HT7533-1 regulator ($0.026), panel SPI moved to PC0 CS, PC1 D/C, PC2 RES, PD4 BUSY
  (PC3/PC4 are now the light), SCK PC5 and SDA PC6 unchanged.
Unchanged: CH32V003F4P6 (pass-through drawing, brief config E1; the pin-compatible CH32V006F8P6 has 8 KB RAM),
panel connector kept (brief 8.1), datasheet reference booster, AO3400A DATA level shifter, FPC tail wraps round the
PCB edge so PANEL PIN k = CONNECTOR CONTACT 25 - k.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'common'))
from kgen import part, box_symbol, fp_header

NAME = 'esl-epd'
REV = 'B'
TITLE = 'ESL-EPD e-paper tag Rev B (2.13 in raw panel, locate light)'
DATE = '2026-12-03'
SHEET = 'A2'
INR = 88
PRICE_NOTE = 'LCSC unit price at about 1,000 pcs, read 2-3 Dec 2026 (the e-paper panel is bought separately, not included)'
BOARD = dict(w=68.0, h=27.0, corner=1.0, thickness=1.0, finish='HASL (lead free)')
ROUTE = True
HIDE_REFS = True
ISO_SIDE = 'bottom'
ISO_ROT = '35,0,-25'

R0603 = 'Resistor_SMD:R_0603_1608Metric'
R0805 = 'Resistor_SMD:R_0805_2012Metric'
C0603 = 'Capacitor_SMD:C_0603_1608Metric'
C0805 = 'Capacitor_SMD:C_0805_2012Metric'
SOT23 = 'Package_TO_SOT_SMD:SOT-23'
SOT323 = 'Package_TO_SOT_SMD:SOT-323_SC-70'
SOD123 = 'Diode_SMD:D_SOD-123'
SOD123F = 'Diode_SMD:D_SOD-123F'
DS_GD = 'https://www.good-display.com/product/391.html'
B, F = 'B', 'F'

# PANEL PIN k = CONNECTOR CONTACT (25 - k): the tail leaves the panel with pin 1 at the top (front view) and wraps
# 180 deg round the PCB edge into J1 on the back, where contact 24 is at the top. Symbol pins are named "Pk NAME".
def E(k):
    return 'J1.%d' % (25 - k)

EPD_PINS = ['NC', 'GDR', 'RESE', 'NC', 'VSH2', 'TSCL', 'TSDA', 'BS1', 'BUSY', 'RES#', 'D/C#', 'CS#',
            'SCL', 'SDA', 'VDDIO', 'VCI', 'VSS', 'VDD', 'VPP', 'VSH1', 'VGH', 'VSL', 'VGL', 'VCOM']
LED_PINS = [('P', '5', 'R+'), ('P', '4', 'G+'), ('P', '6', 'B+'), ('P', '2', 'R-'), ('P', '3', 'G-'), ('P', '1', 'B-')]
SYMBOLS = {
    'EPD_FPC24': box_symbol('EPD_FPC24', 'J', 'EPD FPC 24P', 'Connector_FFC-FPC:Jushuo_AFC07-S24FCA-00_1x24-1MP_P0.50_Horizontal', DS_GD,
                            'Raw e-paper panel FPC, 24 pins 0.5 mm, SSD1680 family pin-out (Good Display / Waveshare)',
                            left=[('P', str(24 - i), 'P%d %s' % (i + 1, n)) for i, n in enumerate(EPD_PINS[:12])],
                            right=[('P', str(12 - i), 'P%d %s' % (i + 13, n)) for i, n in enumerate(EPD_PINS[12:])] + [('P', 'MP', 'MOUNT')]),
    'RailContact': box_symbol('RailContact', 'P', 'RailContact', 'esl:RailContact_Pogo_or_Spring', 'https://www.lcsc.com/datasheet/C2826549.pdf',
                              'Rail contact: SMD pogo pin, or a stamped spring contact on the same pad', right=[('P', '1', 'PIN')], w=7.62),
    'LED_RGB_6P': box_symbol('LED_RGB_6P', 'D', 'RGB LED', 'esl:LED_RGB_5050_6P', 'https://www.lcsc.com/datasheet/C2843868.pdf',
                             'RGB LED 5050, separate anode and cathode per colour', left=LED_PINS[:3], right=LED_PINS[3:]),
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

# ------------------------------------------------------------------ parts. Back parts: back-view mm (from the top-left as you look at the back)
PARTS = [
    # rail contacts, 5.00 mm apart
    part('P1', 'esl:RailContact', 'esl:RailContact_Pogo_or_Spring', 'Pogo pin', lcsc='C2826549', mpn='BWCD-L5.0W2.0H2.5', maker='BAT WIRELESS', price=0.0464,
         group='Rail contacts', side=B, x=34.0, y=8.5, rot=180, purpose='Rail contact +12 V (top lane)'),
    part('P2', 'esl:RailContact', 'esl:RailContact_Pogo_or_Spring', 'Pogo pin', lcsc='C2826549', mpn='BWCD-L5.0W2.0H2.5', maker='BAT WIRELESS', price=0.0464,
         group='Rail contacts', side=B, x=34.0, y=13.5, rot=180, purpose='Rail contact GND (middle lane)'),
    part('P3', 'esl:RailContact', 'esl:RailContact_Pogo_or_Spring', 'Pogo pin', lcsc='C2826549', mpn='BWCD-L5.0W2.0H2.5', maker='BAT WIRELESS', price=0.0464,
         group='Rail contacts', side=B, x=34.0, y=18.5, rot=180, purpose='Rail contact DATA (bottom lane)'),
    # power
    part('F1', 'Device:Polyfuse', 'Fuse:Fuse_1206_3216Metric', '200mA PTC', lcsc='C69680', mpn='nSMD020-30V', maker='TECHFUSE', price=0.0298,
         group='Power', side=B, x=29.5, y=7.5, orient=('1', '2', 'U'), purpose='Resettable fuse (200 mA: room for the locate light)'),
    part('D1', 'Device:D_Zener', SOD123F, 'SMF15A', lcsc='C19077509', mpn='SMF15A', maker='R+O', price=0.0177,
         group='Power', side=B, x=28.6, y=2.0, orient=('2', '1', 'L'), purpose='Surge clamp on +12 V (fit SMF26A for the 24 V rail test, config C2)'),
    part('D2', 'Device:D_Schottky', SOD123, 'MBR0530', lcsc='C7436545', mpn='MBR0530T1G', maker='FUXINSEMI', price=0.0114,
         group='Power', side=B, x=23.5, y=2.0, orient=('2', '1', 'L'), purpose='Wrong-way diode: +12 V only flows in'),
    part('C1', 'Device:C', C0603, '1uF 50V', lcsc='C15849', mpn='CL10A105KB8NNNC', maker='Samsung', price=0.0068,
         group='Power', side=B, x=19.6, y=6.5, orient=('1', '2', 'D'), purpose='Regulator input capacitor'),
    part('U2', 'Regulator_Linear:HT75xx-1-SOT89', 'Package_TO_SOT_SMD:SOT-89-3', 'HT7533-1', lcsc='C347186', mpn='HT7533-1', maker='UMW', price=0.0264,
         group='Power', side=B, x=24.0, y=7.0, orient=('1', '3', 'D', 'L'), purpose='3.3 V regulator: 30 V in, 3 uA idle', ds='https://www.lcsc.com/datasheet/C347186.pdf'),
    part('C2', 'Device:C', C0805, '10uF 25V', lcsc='C15850', mpn='CL21A106KAYNNNE', maker='Samsung', price=0.0193,
         group='Power', side=B, x=27.5, y=12.5, orient=('1', '2', 'D'), purpose='3.3 V output capacitor'),
    # bus
    part('D3', 'Device:D_Zener', SOD123F, 'SMF15A', lcsc='C19077509', mpn='SMF15A', maker='R+O', price=0.0177,
         group='Bus', side=B, x=28.6, y=24.6, orient=('2', '1', 'L'), purpose='Surge / static clamp on DATA'),
    part('Q2', 'Transistor_FET:Q_NMOS_GSD', SOT23, 'AO3400A', lcsc='C20917', mpn='AO3400A', maker='AOS', price=0.0463,
         group='Bus', side=B, x=28.6, y=19.5, orient=('1', '2', 'D', 'L'), purpose='DATA level shifter: 0/3.3 V both ways, blocks 12 V; unpowered = off'),
    part('R3', 'Device:R', R0603, '10k', lcsc='C25804', mpn='0603WAF1002T5E', maker='UNI-ROYAL', price=0.0011,
         group='Bus', side=B, x=24.6, y=19.5, orient=('1', '2', 'D'), purpose='Pull-up on the MCU side of the level shifter'),
    # MCU
    part('U1', 'MCU_WCH_RiscV:CH32V003FxPx', 'Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm', 'CH32V003F4P6', lcsc='C5187096', mpn='CH32V003F4P6', maker='WCH',
         price=0.1733, group='MCU', side=B, x=16.0, y=13.5, orient=('1', '2', 'D', 'L'),
         purpose='The tag brain: bus, panel drawing (pass-through, config E1), locate light. CH32V006F8P6 (8 KB RAM) is pin-compatible',
         ds='https://www.lcsc.com/datasheet/C5187096.pdf'),
    part('C6', 'Device:C', C0603, '100nF', lcsc='C14663', mpn='CC0603KRX7R9BB104', maker='YAGEO', price=0.004,
         group='MCU', side=B, x=11.0, y=13.5, orient=('1', '2', 'D'), purpose='MCU supply decoupling'),
    part('JP1', 'Jumper:SolderJumper_2_Open', 'Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm', 'ID0', bom=False, jlc=False,
         group='MCU', side=B, x=13.0, y=20.6, orient=('1', '2', 'R'), purpose='Panel code bit 0 (solder to close)'),
    part('JP2', 'Jumper:SolderJumper_2_Open', 'Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm', 'ID1', bom=False, jlc=False,
         group='MCU', side=B, x=18.0, y=20.6, orient=('1', '2', 'R'), purpose='Panel code bit 1 (solder to close)'),
    part('TP1', 'Connector:TestPoint', 'TestPoint:TestPoint_Pad_D1.5mm', 'SWIO', bom=False, jlc=False, group='MCU', side=B, x=12.0, y=24.8, purpose='Programming: SWIO'),
    part('TP2', 'Connector:TestPoint', 'TestPoint:TestPoint_Pad_D1.5mm', '+3V3', bom=False, jlc=False, group='MCU', side=B, x=14.54, y=24.8, purpose='Programming: 3.3 V'),
    part('TP3', 'Connector:TestPoint', 'TestPoint:TestPoint_Pad_D1.5mm', 'GND', bom=False, jlc=False, group='MCU', side=B, x=17.08, y=24.8, purpose='Programming: ground'),
    part('TP4', 'Connector:TestPoint', 'TestPoint:TestPoint_Pad_D1.5mm', 'NRST', bom=False, jlc=False, group='MCU', side=B, x=19.62, y=24.8, purpose='Programming: reset'),
    # e-paper connector and booster (the reference circuit)
    part('J1', 'esl:EPD_FPC24', 'Connector_FFC-FPC:Jushuo_AFC07-S24FCA-00_1x24-1MP_P0.50_Horizontal', 'AFC07-S24ECC-00', lcsc='C11092',
         mpn='AFC07-S24ECC-00', maker='JUSHUO', price=0.0595, group='E-paper', side=B, x=64.3, y=13.5, orient=('24', '1', 'D', 'L'),
         purpose='Panel connector, top contact (the tail wraps round the PCB edge). Bottom-contact twin: AFC07-S24FCC-00 (C11057), same footprint',
         ds='https://www.lcsc.com/datasheet/C11092.pdf'),
    part('L1', 'Device:L', 'Inductor_SMD:L_APV_ANR4030', '47uH', lcsc='C54731', mpn='SWPA4030S470MT', maker='Sunlord', price=0.0423,
         group='E-paper', side=B, x=51.0, y=4.0, orient=('1', '2', 'R'), purpose='Booster inductor 47 uH (panel datasheet value)'),
    part('Q1', 'Transistor_FET:Q_NMOS_GSD', SOT323, 'Si1308EDL', lcsc='C7603347', mpn='SI1308EDL', maker='TECH PUBLIC', price=0.0541,
         group='E-paper', side=B, x=56.0, y=4.0, orient=('1', '2', 'U', 'R'),
         purpose='Booster switch, 30 V (config E5: low-cost part; reference Vishay SI1308EDL-T1-GE3 C469327 fits the same pads)'),
    part('R1', 'Device:R', R0603, '1M', lcsc='C22935', mpn='0603WAF1004T5E', maker='UNI-ROYAL', price=0.0011,
         group='E-paper', side=B, x=59.3, y=7.0, orient=('1', '2', 'D'), purpose='Keeps the booster switch off when the panel sleeps'),
    part('R2', 'Device:R', R0603, '2.2R', lcsc='C22939', mpn='0603WAF220KT5E', maker='UNI-ROYAL', price=0.0021,
         group='E-paper', side=B, x=59.3, y=3.0, orient=('1', '2', 'D'), purpose='Booster current sense (2.2 ohm for SSD1680 panels)'),
    part('C3', 'Device:C', C0805, '4.7uF 25V', lcsc='C1779', mpn='CL21A475KAQNNNE', maker='Samsung', price=0.0135,
         group='E-paper', side=B, x=47.5, y=4.0, orient=('1', '2', 'D'), purpose='Charge-pump capacitor (makes the negative voltages)'),
    part('C4', 'Device:C', C0805, '4.7uF 25V', lcsc='C1779', mpn='CL21A475KAQNNNE', maker='Samsung', price=0.0135,
         group='E-paper', side=B, x=49.5, y=11.0, orient=('1', '2', 'R'), purpose='Booster input capacitor on 3.3 V'),
    part('D4', 'Device:D_Schottky', SOD123, 'MBR0530', lcsc='C7436545', mpn='MBR0530T1G', maker='FUXINSEMI', price=0.0114,
         group='E-paper', side=B, x=44.5, y=11.0, orient=('1', '2', 'R'), purpose='Charge pump: makes PREVGL (about -20 V)'),
    part('D5', 'Device:D_Schottky', SOD123, 'MBR0530', lcsc='C7436545', mpn='MBR0530T1G', maker='FUXINSEMI', price=0.0114,
         group='E-paper', side=B, x=44.5, y=8.4, orient=('2', '1', 'R'), purpose='Charge pump: clamps the pump node to ground'),
    part('D6', 'Device:D_Schottky', SOD123, 'MBR0530', lcsc='C7436545', mpn='MBR0530T1G', maker='FUXINSEMI', price=0.0114,
         group='E-paper', side=B, x=51.0, y=8.4, orient=('2', '1', 'R'), purpose='Booster: makes PREVGH (about +20 V)'),
    part('C5', 'Device:C', C0603, '1uF 50V', lcsc='C15849', mpn='CL10A105KB8NNNC', maker='Samsung', price=0.0068,
         group='E-paper', side=B, x=56.0, y=8.4, orient=('1', '2', 'R'), purpose='PREVGH / VGH capacitor'),
    # locate light: LED on the front tab, switches on the back behind it
    part('D20', 'esl:LED_RGB_6P', 'esl:LED_RGB_5050_6P', 'XL-5050RGBC', lcsc='C2843868', mpn='XL-5050RGBC', maker='XINGLIGHT', price=0.0314,
         group='Locate light', side=F, x=64.0, y=13.5, rot=0, jlc=False, purpose='Locate light, front-facing RGB, beside the panel (hand-soldered on the POC)'),
]
for ref, y, net, what in (('C10', 10.4, 'VSH2', 'VSH2'), ('C11', 14.6, '+3V3', 'VCI'), ('C12', 16.4, 'EPD_VDD', 'VDD (panel core)'),
                          ('C13', 18.2, 'EPD_VSH1', 'VSH1'), ('C14', 20.0, 'EPD_VSL', 'VSL'), ('C15', 21.8, 'EPD_PREVGL', 'VGL / PREVGL'),
                          ('C16', 23.6, 'EPD_VCOM', 'VCOM')):
    PARTS.append(part(ref, 'Device:C', C0603, '1uF 50V', lcsc='C15849', mpn='CL10A105KB8NNNC', maker='Samsung', price=0.0068,
                      group='E-paper', side=B, x=59.0, y=y, orient=('1', '2', 'L'), purpose='Panel supply capacitor: %s' % what))
for i, (c, y) in enumerate((('R', 4.5), ('G', 13.5), ('B', 22.5))):
    PARTS += [
        part('Q%d' % (5 + i), 'Transistor_FET:Q_NMOS_GSD', SOT23, 'AO3400A', lcsc='C20917', mpn='AO3400A', maker='AOS', price=0.0463,
             group='Locate light', side=B, x=3.2, y=y, orient=('1', '2', 'U', 'R'), purpose='Locate light switch, %s' % {'R': 'red', 'G': 'green', 'B': 'blue'}[c]),
        part('R%d' % (5 + i), 'Device:R', R0805, '1k', lcsc='C17513', mpn='0805W8F1001T5E', maker='UNI-ROYAL', price=0.002,
             group='Locate light', side=B, x=7.0, y=y - 1.6, orient=('1', '2', 'R'), purpose='Locate light current, %s (about 8-9 mA from 12 V)' % c),
        part('R%d' % (11 + i), 'Device:R', R0603, '100k', lcsc='C25803', mpn='0603WAF1003T5E', maker='UNI-ROYAL', price=0.0011,
             group='Locate light', side=B, x=7.0, y=y + 1.6, orient=('1', '2', 'R'), purpose='Keeps the %s switch off while the MCU starts' % c),
    ]

# ------------------------------------------------------------------ connections (symbol pin numbers)
CONN = [
    ('+12V_IN', 'P1.1 F1.1'),
    ('V12_F', 'F1.2 D1.1 D2.2'),
    ('V12_P', 'D2.1 C1.1 U2.2 D20.4 D20.5 D20.6'),
    ('+3V3', 'U2.3 C2.1 U1.9 C6.1 R3.1 Q2.1 TP2.1 L1.1 C4.1 ' + E(15) + ' ' + E(16) + ' C11.1'),
    ('GND', 'P2.1 D1.2 C1.2 U2.1 C2.2 D3.2 U1.7 C6.2 JP1.2 JP2.2 TP3.1 ' + E(8) + ' ' + E(17) + ' J1.MP R1.2 R2.2 C4.2 C5.2 D5.1 '
            'C10.2 C11.2 C12.2 C13.2 C14.2 C15.2 C16.2 Q5.2 Q6.2 Q7.2 R11.2 R12.2 R13.2'),
    ('DATA', 'P3.1 D3.1 Q2.3'),
    ('DATA_MCU', 'Q2.2 R3.2 U1.2'),
    ('SWIO', 'U1.18 TP1.1'),
    ('NRST', 'U1.4 TP4.1'),
    ('ID0', 'U1.5 JP1.1'),
    ('ID1', 'U1.6 JP2.1'),
    ('EPD_BUSY', E(9) + ' U1.1'),      # PD4
    ('EPD_RST', E(10) + ' U1.12'),     # PC2
    ('EPD_DC', E(11) + ' U1.11'),      # PC1
    ('EPD_CS', E(12) + ' U1.10'),      # PC0
    ('EPD_SCK', E(13) + ' U1.15'),     # PC5
    ('EPD_SDA', E(14) + ' U1.16'),     # PC6
    ('EPD_GDR', E(2) + ' Q1.1 R1.1'),
    ('EPD_RESE', E(3) + ' Q1.2 R2.1'),
    ('EPD_SW', 'L1.2 Q1.3 C3.1 D6.2'),
    ('EPD_PUMP', 'C3.2 D4.1 D5.2'),
    ('EPD_PREVGH', 'D6.1 C5.1 ' + E(21)),
    ('EPD_PREVGL', 'D4.2 C15.1 ' + E(23)),
    ('VSH2', E(5) + ' C10.1'),
    ('EPD_VDD', E(18) + ' C12.1'),
    ('EPD_VSH1', E(20) + ' C13.1'),
    ('EPD_VSL', E(22) + ' C14.1'),
    ('EPD_VCOM', E(24) + ' C16.1'),
    ('LED_R_G', 'U1.13 Q5.1 R11.1'), ('LED_G_G', 'U1.14 Q6.1 R12.1'), ('LED_B_G', 'U1.19 Q7.1 R13.1'),
    ('LED_R_K', 'D20.2 R5.1'), ('LED_G_K', 'D20.3 R6.1'), ('LED_B_K', 'D20.1 R7.1'),
    ('LED_R_D', 'R5.2 Q5.3'), ('LED_G_D', 'R6.2 Q6.3'), ('LED_B_D', 'R7.2 Q7.3'),
]
GROUPS = ['Rail contacts', 'Power', 'Bus', 'MCU', 'E-paper', 'Locate light']
NOTES = [
    'ESL-EPD Rev B: e-paper tag for a raw 2.13 in SSD1680 panel (24-pin 0.5 mm FPC). 68 x 27 x 1.0 mm, 2 layers. SMD on the back; RGB LED on the front tab.',
    'Rail: P1 +12V (top), P2 GND, P3 DATA (bottom), 5.00 mm apart; each pad takes a pogo pin (left) or a stamped spring contact (right).',
    'Q2 level shifter (gate 3.3 V): DATA <-> PD5. Panel: PC5 SCK, PC6 SDA, PC0 CS, PC1 D/C, PC2 RES, PD4 BUSY, BS1 = GND. Light: PC3 R, PC4 G, PD2 B.',
    'Booster = panel datasheet reference: 47 uH, Si1308EDL-class 30 V switch (SOT-323), 3 x MBR0530, 2.2 ohm RESE, 1M GDR. Panel pin k = J1 contact 25-k.',
    'Programming: WCH-LinkE on TP1 SWIO, TP2 3V3, TP3 GND, TP4 NRST.',
]
DEFAULT_TRACK = 0.2; CLEARANCE = 0.15; MIN_TRACK = 0.15; VIA = (0.6, 0.3)
NETCLASSES = [('Power', 0.4, ['+12V_IN', 'V12_F', 'V12_P', '+3V3', 'GND', 'EPD_SW', 'EPD_RESE', 'EPD_PUMP'])]
ZONES = [dict(net='GND', layers=['B.Cu'], clearance=0.25)]   # all SMD parts are on the back; the front is bare under the panel
KEEPOUTS = [dict(name='edge', layers=['F.Cu', 'B.Cu'], rect=r) for r in ((0, 0, 68.0, 0.5), (0, 26.5, 68.0, 27.0), (0, 0, 0.5, 27.0))]
TEXTS = [('ESL-EPD Rev B', 40.0, 25.6, 'B.SilkS', 0.8), ('JLCJLCJLCJLC', 40.0, 1.3, 'B.SilkS', 0.8),
         ('+12V', 40.6, 8.9, 'B.SilkS', 0.8), ('GND', 40.4, 13.9, 'B.SilkS', 0.8), ('DATA', 40.8, 18.9, 'B.SilkS', 0.8),
         ('PANEL PIN 1', 61.0, 1.0, 'B.SilkS', 0.8),
         ('FRONT: tape the 2.13in panel here, cable round the left edge', 30.0, 13.5, 'F.SilkS', 0.8), ('LOCATE', 64.0, 19.0, 'F.SilkS', 0.8)]
COST_NOTES = [
    'Not included above: the e-paper panel (2.13" raw: $5.07 for one; brief planning figure $1.90 at 1 lakh), PCB, assembly, case.',
    'Config E5: TECH PUBLIC SI1308EDL (C7603347, 30 V, $0.054) is fitted; Vishay SI1308EDL-T1-GE3 (C469327, $0.144) is the reference.',
    'Do not use VBsemi SI1308EDL-VB (C4355112): 20 V rating, below the >= 30 V the panel datasheets ask for.',
    'Production (brief 8.3): solder the panel cable to the board and drop J1 (-$0.06).',
]
