"""ESL-EPD Rev A: wired e-paper shelf label for raw 2.13"-2.9" panels. All data for the KiCad build.

One PCB for every SSD1680-family raw panel with the standard 24-pin 0.5 mm FPC (datasheets checked 2 Dec 2026):
  Good Display GDEY0213B74 (2.13" 250x122), GDEY0266T90 (2.66" 296x152), GDEY027T91 (2.7" 264x176),
  GDEY029T94 (2.9" 296x128, = Waveshare 2.9" V2), GDEY029T71H (2.9" 384x168, SSD1685), GDEM0213B74WT (2.13", -25 C).
The board (56 x 27 mm) is smaller than the smallest panel (2.13", 59.2 x 29.2 mm). The panel is taped to the bare
front of the PCB; its FPC tail wraps 180 deg around the PCB's right edge (back view) into J1 on the back.

Back (rail side), as you look at it: J1 (FPC) at the right edge, pin 1 at the top; e-paper booster top right;
3 spring pins in the middle, stacked 4 mm apart (+12 V, GND, DATA from top to bottom) for the shelf rail;
3.3 V regulator and input protection top left; MCU left; test pads at the left edge.

Bus: +12 V, GND, DATA. DATA idles at 3.3 V (4.7k pull-up in the main box), open-drain, 19,200 baud single-wire UART.
Q2 (AO3400A, gate at 3.3 V) is a level shifter between DATA and the MCU pin: low passes both ways, but 12 V on
DATA (label forced on upside down) can't reach the 3.3 V side. Nothing leaks from it at idle.

Panel booster: the datasheet reference circuit (47 uH, Si1308-class MOSFET, 3 x MBR0530, 2.2 ohm on RESE,
1 MOhm on GDR, 4.7 uF input and pump capacitors, 1 uF on VSH2/VCI/VDD/VSH1/VGH/VSL/VGL/VCOM, BS1 low = 4-wire SPI).
AO3400A replaces the Si1308EDL (Good Display's DESPI-C02 adapter lists it as the substitute; JLCPCB Basic part).
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'common'))
from kgen import part, box_symbol, fp_header

NAME = 'esl-epd'
REV = 'A'
TITLE = 'ESL-EPD e-paper shelf label (2.13-2.9 in raw panels)'
DATE = '2026-12-02'
SHEET = 'A2'
INR = 88
PRICE_NOTE = 'LCSC unit price at about 1,000 pcs, read 2 Dec 2026 (the e-paper panel is bought separately, not included)'
BOARD = dict(w=56.0, h=27.0, corner=1.0, thickness=1.0, finish='ENIG')
ROUTE = True
HIDE_REFS = True
ISO_SIDE = 'bottom'          # the 3D picture shows the back, where all the parts are
ISO_ROT = '35,0,-25'

R0603 = 'Resistor_SMD:R_0603_1608Metric'
C0603 = 'Capacitor_SMD:C_0603_1608Metric'
C0805 = 'Capacitor_SMD:C_0805_2012Metric'
SOT23 = 'Package_TO_SOT_SMD:SOT-23'
SOD123 = 'Diode_SMD:D_SOD-123'
SOD123F = 'Diode_SMD:D_SOD-123F'
DS_GD = 'https://www.good-display.com/product/389.html'

# ------------------------------------------------------------------ custom symbols and footprints
# PANEL PIN k = CONNECTOR CONTACT (25 - k). The tail leaves the panel with pin 1 at the top (front view) and wraps
# 180 deg round the PCB edge into J1 on the back; seen from the back, J1's contact 24 is at the top. The 24 contacts
# are identical, so the schematic simply wires panel pin k to contact 25 - k. Symbol pins are named "Pk NAME".
def E(k):
    return 'J1.%d' % (25 - k)

EPD_PINS = ['NC', 'GDR', 'RESE', 'NC', 'VSH2', 'TSCL', 'TSDA', 'BS1', 'BUSY', 'RES#', 'D/C#', 'CS#',
            'SCL', 'SDA', 'VDDIO', 'VCI', 'VSS', 'VDD', 'VPP', 'VSH1', 'VGH', 'VSL', 'VGL', 'VCOM']
SYMBOLS = {
    'EPD_FPC24': box_symbol('EPD_FPC24', 'J', 'EPD FPC 24P', 'Connector_FFC-FPC:Jushuo_AFC07-S24FCA-00_1x24-1MP_P0.50_Horizontal', DS_GD,
                            'Raw e-paper panel FPC, 24 pins 0.5 mm, SSD1680 family pin-out (Good Display / Waveshare)',
                            left=[('P', str(24 - i), 'P%d %s' % (i + 1, n)) for i, n in enumerate(EPD_PINS[:12])],
                            right=[('P', str(12 - i), 'P%d %s' % (i + 13, n)) for i, n in enumerate(EPD_PINS[12:])] + [('P', 'MP', 'MOUNT')]),
    'SpringPin': box_symbol('SpringPin', 'P', 'SpringPin', 'esl:SpringPin_D2.0_SMD', 'https://www.lcsc.com/datasheet/C2826549.pdf',
                            'SMD spring (pogo) pin, presses on a rail lane', right=[('P', '1', 'PIN')], w=7.62),
}
FOOTPRINTS = {
    'SpringPin_D2.0_SMD': fp_header('SpringPin_D2.0_SMD', 'SMD pogo pin BAT WIRELESS BWCD-L5.0W2.0H2.5 (LCSC C2826549): flange 2.0 mm, barrel 1.5 mm, 5.0 mm tall, 1.5 A 30 V',
                                    'pogo spring pin') +
    '  (fp_circle (center 0 0) (end 1.0 0) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))\n'
    '  (fp_circle (center 0 0) (end 0.45 0) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))\n'
    '  (fp_circle (center 0 0) (end 1.6 0) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))\n'
    '  (fp_text user "${REFERENCE}" (at 0 0 0) (layer "F.Fab") (effects (font (size 0.5 0.5) (thickness 0.08))))\n'
    '  (pad "1" smd circle (at 0 0) (size 2.4 2.4) (layers "F.Cu" "F.Paste" "F.Mask"))\n)\n',
}

# ------------------------------------------------------------------ parts (x, y: back view, mm from the top-left as you look at the back)
B = 'B'
PARTS = [
    # spring pins for the rail
    part('P1', 'esl:SpringPin', 'esl:SpringPin_D2.0_SMD', 'Spring pin', lcsc='C2826549', mpn='BWCD-L5.0W2.0H2.5', maker='BAT WIRELESS', price=0.0464,
         group='Rail contacts', side=B, x=28.0, y=9.5, purpose='Spring pin: +12 V from the top rail lane'),
    part('P2', 'esl:SpringPin', 'esl:SpringPin_D2.0_SMD', 'Spring pin', lcsc='C2826549', mpn='BWCD-L5.0W2.0H2.5', maker='BAT WIRELESS', price=0.0464,
         group='Rail contacts', side=B, x=28.0, y=13.5, purpose='Spring pin: ground, middle lane'),
    part('P3', 'esl:SpringPin', 'esl:SpringPin_D2.0_SMD', 'Spring pin', lcsc='C2826549', mpn='BWCD-L5.0W2.0H2.5', maker='BAT WIRELESS', price=0.0464,
         group='Rail contacts', side=B, x=28.0, y=17.5, purpose='Spring pin: DATA, bottom lane'),
    # power in: fuse, surge clamp, wrong-way diode, 3.3 V regulator
    part('F1', 'Device:Polyfuse', 'Fuse:Fuse_1206_3216Metric', '50mA PTC', lcsc='C2830235', mpn='JK-nSMD005/60V', maker='Jinrui', price=0.0182,
         group='Power', side=B, x=24.0, y=6.5, orient=('1', '2', 'U'), purpose='Resettable fuse: a shorted label cuts itself off, the shelf keeps working'),
    part('D1', 'Device:D_Zener', SOD123F, 'SMF15A', lcsc='C19077509', mpn='SMF15A', maker='R+O', price=0.0177,
         group='Power', side=B, x=23.6, y=2.0, orient=('2', '1', 'L'), purpose='Surge clamp on +12 V (15 V)'),
    part('D2', 'Device:D_Schottky', SOD123, 'MBR0530', lcsc='C7436545', mpn='MBR0530T1G', maker='FUXINSEMI', price=0.0114,
         group='Power', side=B, x=17.8, y=2.0, orient=('2', '1', 'L'), purpose='Wrong-way diode: +12 V only flows in'),
    part('C1', 'Device:C', C0603, '1uF 50V', lcsc='C15849', mpn='CL10A105KB8NNNC', maker='Samsung', price=0.0068,
         group='Power', side=B, x=14.0, y=6.5, orient=('1', '2', 'D'), purpose='Regulator input capacitor'),
    part('U2', 'Regulator_Linear:HT75xx-1-SOT89', 'Package_TO_SOT_SMD:SOT-89-3', 'HT7533-1', lcsc='C14289', mpn='HT7533-1', maker='Holtek', price=0.0764,
         group='Power', side=B, x=18.6, y=6.6, orient=('1', '3', 'D', 'L'), purpose='3.3 V regulator: 30 V in, only 2.5 uA idle',
         ds='https://www.lcsc.com/datasheet/C14289.pdf'),
    part('C2', 'Device:C', C0805, '10uF 25V', lcsc='C15850', mpn='CL21A106KAYNNNE', maker='Samsung', price=0.0193,
         group='Power', side=B, x=21.6, y=11.6, orient=('1', '2', 'D'), purpose='3.3 V output capacitor'),
    # bus
    part('D3', 'Device:D_Zener', SOD123F, 'SMF15A', lcsc='C19077509', mpn='SMF15A', maker='R+O', price=0.0177,
         group='Bus', side=B, x=22.6, y=24.6, orient=('2', '1', 'L'), purpose='Surge / static clamp on DATA'),
    part('Q2', 'Transistor_FET:Q_NMOS_GSD', SOT23, 'AO3400A', lcsc='C20917', mpn='AO3400A', maker='AOS', price=0.0463,
         group='Bus', side=B, x=22.6, y=20.0, orient=('1', '2', 'D', 'L'), purpose='DATA level shifter: passes 0/3.3 V both ways, blocks 12 V'),
    part('R3', 'Device:R', R0603, '10k', lcsc='C25804', mpn='0603WAF1002T5E', maker='UNI-ROYAL', price=0.0011,
         group='Bus', side=B, x=18.6, y=20.0, orient=('1', '2', 'D'), purpose='Pull-up on the MCU side of the level shifter'),
    # MCU
    part('U1', 'MCU_WCH_RiscV:CH32V003FxPx', 'Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm', 'CH32V003F4P6', lcsc='C5187096', mpn='CH32V003F4P6', maker='WCH',
         price=0.1733, group='MCU', side=B, x=12.0, y=13.5, orient=('1', '2', 'D', 'L'),
         purpose='The label brain: listens on DATA, draws the price, drives the panel. CH32V006F8P6 (8 KB RAM) is pin-compatible',
         ds='https://www.lcsc.com/datasheet/C5187096.pdf'),
    part('C6', 'Device:C', C0603, '100nF', lcsc='C14663', mpn='CC0603KRX7R9BB104', maker='YAGEO', price=0.004,
         group='MCU', side=B, x=6.6, y=15.4, orient=('1', '2', 'D'), purpose='MCU supply decoupling'),
    part('JP1', 'Jumper:SolderJumper_2_Open', 'Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm', 'ID0', bom=False, jlc=False,
         group='MCU', side=B, x=6.0, y=21.0, orient=('1', '2', 'R'), purpose='Panel size code bit 0 (solder to close)'),
    part('JP2', 'Jumper:SolderJumper_2_Open', 'Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm', 'ID1', bom=False, jlc=False,
         group='MCU', side=B, x=6.0, y=24.0, orient=('1', '2', 'R'), purpose='Panel size code bit 1 (solder to close)'),
    part('TP1', 'Connector:TestPoint', 'TestPoint:TestPoint_Pad_D1.5mm', 'SWIO', bom=False, jlc=False, group='MCU', side=B, x=2.0, y=9.7,
         purpose='Programming: WCH-LinkE SWIO'),
    part('TP2', 'Connector:TestPoint', 'TestPoint:TestPoint_Pad_D1.5mm', '+3V3', bom=False, jlc=False, group='MCU', side=B, x=2.0, y=12.24,
         purpose='Programming / measure 3.3 V'),
    part('TP3', 'Connector:TestPoint', 'TestPoint:TestPoint_Pad_D1.5mm', 'GND', bom=False, jlc=False, group='MCU', side=B, x=2.0, y=14.78,
         purpose='Programming: ground'),
    part('TP4', 'Connector:TestPoint', 'TestPoint:TestPoint_Pad_D1.5mm', 'NRST', bom=False, jlc=False, group='MCU', side=B, x=2.0, y=17.32,
         purpose='Programming: reset'),
    # e-paper connector and booster
    part('J1', 'esl:EPD_FPC24', 'Connector_FFC-FPC:Jushuo_AFC07-S24FCA-00_1x24-1MP_P0.50_Horizontal', 'AFC07-S24ECC-00', lcsc='C11092',
         mpn='AFC07-S24ECC-00', maker='JUSHUO', price=0.0595, group='E-paper', side=B, x=52.3, y=13.5, orient=('24', '1', 'D', 'L'),
         purpose='Panel connector, top contact (the tail wraps round the PCB edge). Bottom-contact twin: AFC07-S24FCC-00 (C11057), same footprint',
         ds='https://www.lcsc.com/datasheet/C11092.pdf'),
    part('L1', 'Device:L', 'Inductor_SMD:L_APV_ANR4030', '47uH', lcsc='C54731', mpn='SWPA4030S470MT', maker='Sunlord', price=0.0423,
         group='E-paper', side=B, x=39.0, y=4.0, orient=('1', '2', 'R'), purpose='Booster inductor 47 uH (panel datasheet value)'),
    part('Q1', 'Transistor_FET:Q_NMOS_GSD', SOT23, 'AO3400A', lcsc='C20917', mpn='AO3400A', maker='AOS', price=0.0463,
         group='E-paper', side=B, x=44.0, y=4.0, orient=('1', '2', 'U', 'R'), purpose='Booster switch, driven by the panel (GDR)'),
    part('R1', 'Device:R', R0603, '1M', lcsc='C22935', mpn='0603WAF1004T5E', maker='UNI-ROYAL', price=0.0011,
         group='E-paper', side=B, x=47.3, y=7.0, orient=('1', '2', 'D'), purpose='Keeps the booster switch off when the panel sleeps'),
    part('R2', 'Device:R', R0603, '2.2R', lcsc='C22939', mpn='0603WAF220KT5E', maker='UNI-ROYAL', price=0.0021,
         group='E-paper', side=B, x=47.3, y=3.0, orient=('1', '2', 'D'), purpose='Booster current sense (2.2 ohm for SSD1680 panels)'),
    part('C3', 'Device:C', C0805, '4.7uF 25V', lcsc='C1779', mpn='CL21A475KAQNNNE', maker='Samsung', price=0.0135,
         group='E-paper', side=B, x=35.5, y=4.0, orient=('1', '2', 'D'), purpose='Charge-pump capacitor (makes the negative voltages)'),
    part('C4', 'Device:C', C0805, '4.7uF 25V', lcsc='C1779', mpn='CL21A475KAQNNNE', maker='Samsung', price=0.0135,
         group='E-paper', side=B, x=37.5, y=11.0, orient=('1', '2', 'R'), purpose='Booster input capacitor on 3.3 V'),
    part('D4', 'Device:D_Schottky', SOD123, 'MBR0530', lcsc='C7436545', mpn='MBR0530T1G', maker='FUXINSEMI', price=0.0114,
         group='E-paper', side=B, x=32.5, y=11.0, orient=('1', '2', 'R'), purpose='Charge pump: makes PREVGL (about -20 V)'),
    part('D5', 'Device:D_Schottky', SOD123, 'MBR0530', lcsc='C7436545', mpn='MBR0530T1G', maker='FUXINSEMI', price=0.0114,
         group='E-paper', side=B, x=32.5, y=8.4, orient=('2', '1', 'R'), purpose='Charge pump: clamps the pump node to ground'),
    part('D6', 'Device:D_Schottky', SOD123, 'MBR0530', lcsc='C7436545', mpn='MBR0530T1G', maker='FUXINSEMI', price=0.0114,
         group='E-paper', side=B, x=39.0, y=8.4, orient=('2', '1', 'R'), purpose='Booster: makes PREVGH (about +20 V)'),
    part('C5', 'Device:C', C0603, '1uF 50V', lcsc='C15849', mpn='CL10A105KB8NNNC', maker='Samsung', price=0.0068,
         group='E-paper', side=B, x=44.0, y=8.4, orient=('1', '2', 'R'), purpose='PREVGH / VGH capacitor'),
]
for ref, y, net, what in (('C10', 10.4, 'VSH2', 'VSH2'), ('C11', 14.6, '+3V3', 'VCI'), ('C12', 16.4, 'EPD_VDD', 'VDD (panel core)'),
                          ('C13', 18.2, 'EPD_VSH1', 'VSH1'), ('C14', 20.0, 'EPD_VSL', 'VSL'), ('C15', 21.8, 'EPD_PREVGL', 'VGL / PREVGL'),
                          ('C16', 23.6, 'EPD_VCOM', 'VCOM')):
    PARTS.append(part(ref, 'Device:C', C0603, '1uF 50V', lcsc='C15849', mpn='CL10A105KB8NNNC', maker='Samsung', price=0.0068,
                      group='E-paper', side=B, x=47.0, y=y, orient=('1', '2', 'L'), purpose='Panel supply capacitor: %s' % what))

# ------------------------------------------------------------------ connections (symbol pin numbers)
CONN = [
    ('+12V_IN', 'P1.1 F1.1'),
    ('V12_F', 'F1.2 D1.1 D2.2'),
    ('V12_P', 'D2.1 C1.1 U2.2'),
    ('+3V3', 'U2.3 C2.1 U1.9 C6.1 R3.1 Q2.1 TP2.1 L1.1 C4.1 ' + E(15) + ' ' + E(16) + ' C11.1'),
    ('GND', 'P2.1 D1.2 C1.2 U2.1 C2.2 D3.2 U1.7 C6.2 JP1.2 JP2.2 TP3.1 ' + E(8) + ' ' + E(17) + ' J1.MP R1.2 R2.2 C4.2 C5.2 D5.1 '
            'C10.2 C11.2 C12.2 C13.2 C14.2 C15.2 C16.2'),
    ('DATA', 'P3.1 D3.1 Q2.3'),
    ('DATA_MCU', 'Q2.2 R3.2 U1.2'),
    ('SWIO', 'U1.18 TP1.1'),
    ('NRST', 'U1.4 TP4.1'),
    ('ID0', 'U1.5 JP1.1'),
    ('ID1', 'U1.6 JP2.1'),
    ('EPD_BUSY', '' + E(9) + ' U1.11'),
    ('EPD_RST', '' + E(10) + ' U1.12'),
    ('EPD_DC', '' + E(11) + ' U1.13'),
    ('EPD_CS', '' + E(12) + ' U1.14'),
    ('EPD_SCK', '' + E(13) + ' U1.15'),
    ('EPD_SDA', '' + E(14) + ' U1.16'),
    ('EPD_GDR', '' + E(2) + ' Q1.1 R1.1'),
    ('EPD_RESE', '' + E(3) + ' Q1.2 R2.1'),
    ('EPD_SW', 'L1.2 Q1.3 C3.1 D6.2'),
    ('EPD_PUMP', 'C3.2 D4.1 D5.2'),
    ('EPD_PREVGH', 'D6.1 C5.1 ' + E(21) + ''),
    ('EPD_PREVGL', 'D4.2 C15.1 ' + E(23) + ''),
    ('VSH2', '' + E(5) + ' C10.1'),
    ('EPD_VDD', '' + E(18) + ' C12.1'),
    ('EPD_VSH1', '' + E(20) + ' C13.1'),
    ('EPD_VSL', '' + E(22) + ' C14.1'),
    ('EPD_VCOM', '' + E(24) + ' C16.1'),
]
GROUPS = ['Rail contacts', 'Power', 'Bus', 'MCU', 'E-paper']
NOTES = [
    'ESL-EPD Rev A: e-paper label for raw 2.13-2.9 in SSD1680-family panels (24-pin 0.5 mm FPC). 56 x 27 x 1.0 mm, 2 layers, ENIG. All parts on the back.',
    'Rail: P1 +12V (top), P2 GND, P3 DATA (bottom), spring pins 4 mm apart. DATA: 3.3 V open-drain, 4.7k pull-up in the main box, 19200 baud.',
    'Q2 level shifter (gate = 3.3 V): DATA low <-> MCU PD5 low; 12 V on DATA stays on the drain side. PD5 = USART1 half-duplex TX.',
    'Panel SPI: PC5 SCK, PC6 SDA, PC4 CS, PC3 D/C, PC2 RES, PC1 BUSY. BS1 = GND (4-wire SPI). ID0/ID1 (PA1/PA2) jumpers: panel size code.',
    'Booster = panel datasheet reference: 47 uH, MOSFET, 3 x MBR0530, 2.2 ohm RESE, 1M GDR. Programming: WCH-LinkE on TP1 SWIO, TP3 GND, TP2 3V3.',
]
DEFAULT_TRACK = 0.2; CLEARANCE = 0.15; MIN_TRACK = 0.15; VIA = (0.6, 0.3)
NETCLASSES = [
    ('Power', 0.4, ['+12V_IN', 'V12_F', 'V12_P', '+3V3', 'GND', 'EPD_SW', 'EPD_RESE', 'EPD_PUMP']),
]
ZONES = [dict(net='GND', layers=['B.Cu'], clearance=0.25)]   # all parts are on the back; the front is bare under the panel
TEXTS = [('ESL-EPD Rev A', 13.0, 25.6, 'B.SilkS', 0.8), ('JLCJLCJLCJLC', 36.0, 25.6, 'B.SilkS', 0.8),
         ('+12V', 24.6, 9.9, 'B.SilkS', 0.8), ('GND', 24.8, 13.9, 'B.SilkS', 0.8), ('DATA', 24.6, 17.9, 'B.SilkS', 0.8),
         ('PANEL PIN 1', 49.0, 1.0, 'B.SilkS', 0.8),
         ('FRONT: panel side. Tape the e-paper here; its cable wraps round the left edge.', 28.0, 13.5, 'F.SilkS', 0.8)]
COST_NOTES = [
    'Not included above: the e-paper panel (bought separately; 2.13" is $5.07 for one, an estimated $2-3.50 in bulk;',
    'see docs/EPAPER-SYSTEM.md), the bare PCB (about $0.05-0.08), JLCPCB assembly (about $0.12-0.20) and the plastic case.',
    '',
    'Cost-down options: HT7533S in SOT-23 (UMW, C347215, $0.028) instead of HT7533-1 saves about $0.05 (footprint change);',
    'CH32V006F8P6 costs about the same as CH32V003F4P6 and is a drop-in (more memory) once it is back in stock.',
]
