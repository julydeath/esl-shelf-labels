"""ESL-BOX Rev B: the main box (controller / gateway), one per rack. All data for the KiCad build.

Rev B, for the POC brief rev 2 (section 6.2, configs C2 and C3):
- DATA pull-up voltage selectable with a jumper on J4: 1-2 = 3.3 V, 2-3 = 5 V (U4 HT7550-1 makes the 5 V).
  The ESP32 only ever sees 3.3 V: sending is through the 2N7002s, receiving through the B5819W diode-AND.
- 50 V input capacitors (10 uF 1206), so the 24 V rail test (C2) only needs 26 V surge clamps fitted.

What it does:
- Talks to the shop's Wi-Fi (ESP32-C3) and serves the price page / API, like the bench demos.
- Feeds up to 8 shelf rails ("ports"). Each port carries +12 V, GND and one shared DATA wire.
- DATA: open-drain, 3.3 V idle via 4.7 kΩ in this box, 19,200 baud single-wire UART. The ESP32 pulls a port low
  through a 2N7002 (TXn); every port is read back through a Schottky diode onto one RX pin (diode-AND). The box
  talks to one port at a time, so idle ports stay high and don't disturb RX.
- Every port has its own resettable fuse on +12 V and surge clamps on +12 V and DATA, so a short or a wrong
  wire on one shelf can't take down the others or the ESP32. All port wires tolerate 12 V.
- Power: 12 V adapter (barrel jack or screw terminal), reverse-polarity diode, surge clamp, buck to 3.3 V.
  USB-C for programming and the serial log; the box also runs from USB alone (ports then get no 12 V).

ESP32-C3 pins: TX1-TX8 = IO0, IO1, IO3, IO4, IO5, IO6, IO7, IO10. RX = IO20. LED = IO21 (active low).
USB D- = IO18, D+ = IO19. BOOT = IO9 (button), EN (reset button). IO2, IO8 pulled up (strapping), spare.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'common'))
from kgen import part, box_symbol, KFP

NAME = 'esl-box'
REV = 'B'
TITLE = 'ESL-BOX main box / gateway Rev B'
DATE = '2026-12-03'
SHEET = 'A1'
INR = 88
PRICE_NOTE = 'LCSC unit price at 1,000 pcs (ESP32 module at 100 pcs), read 2 Dec 2026'
BOARD = dict(w=120.0, h=84.0, corner=2.0, thickness=1.6, finish='HASL (lead free)')
ROUTE = True
HIDE_REFS = False
PORTS = 8

R0603 = 'Resistor_SMD:R_0603_1608Metric'
C0603 = 'Capacitor_SMD:C_0603_1608Metric'
C0805 = 'Capacitor_SMD:C_0805_2012Metric'
C1206 = 'Capacitor_SMD:C_1206_3216Metric'
SOT23 = 'Package_TO_SOT_SMD:SOT-23'

# ------------------------------------------------------------------ parts that every box has
PARTS = [
    # power in
    part('J1', 'Connector:Screw_Terminal_01x02', 'TerminalBlock:TerminalBlock_MaiXu_MX126-5.0-02P_1x02_P5.00mm', '12V IN', lcsc='C474881', mpn='KF301-5.0-2P', maker='Kefa',
         price=0.0635, group='Power in', x=5.5, y=24.0, rot=90, jlc=False, purpose='12 V in from the wall adapter (pin 1 +12 V, pin 2 GND)'),
    part('D1', 'Device:D_Schottky', 'Diode_SMD:D_SMA', 'SS34', lcsc='C8678', mpn='SS34', maker='MDD', price=0.0246, group='Power in',
         x=18.0, y=29.0, orient=('2', '1', 'R'), purpose='Wrong-way protection: 12 V only flows in the right direction'),
    part('D2', 'Device:D_Zener', 'Diode_SMD:D_SMA', 'SMAJ15A', lcsc='C113958', mpn='SMAJ15A', maker='MDD', price=0.0295, group='Power in',
         x=18.0, y=35.0, orient=('2', '1', 'R'), purpose='Surge clamp on the 12 V input'),
    part('C1', 'Device:C', C1206, '10uF 50V', lcsc='C13585', mpn='CL31A106KBHNNNE', maker='Samsung', price=0.0594, group='Power in',
         x=24.0, y=30.0, orient=('1', '2', 'D'), purpose='12 V bulk capacitor'),
    part('C2', 'Device:C', C1206, '10uF 50V', lcsc='C13585', mpn='CL31A106KBHNNNE', maker='Samsung', price=0.0594, group='Power in',
         x=27.5, y=30.0, orient=('1', '2', 'D'), purpose='12 V bulk capacitor'),
    # 3.3 V
    part('D3', 'Device:D_Schottky', 'Diode_SMD:D_SOD-123', 'B5819W', lcsc='C8598', mpn='B5819W SL', maker='JSCJ', price=0.0153, group='3.3 V supply',
         x=18.0, y=41.0, orient=('2', '1', 'R'), purpose='Feeds the 3.3 V supply from 12 V'),
    part('D4', 'Device:D_Schottky', 'Diode_SMD:D_SOD-123', 'B5819W', lcsc='C8598', mpn='B5819W SL', maker='JSCJ', price=0.0153, group='3.3 V supply',
         x=18.0, y=52.0, orient=('2', '1', 'U'), purpose='Feeds the 3.3 V supply from USB when no 12 V'),
    part('U1', 'Regulator_Switching:TPS54202DDC', 'Package_TO_SOT_SMD:SOT-23-6', 'TPS54202', lcsc='C191884', mpn='TPS54202DDCR', maker='TI', price=0.0993,
         group='3.3 V supply', x=31.0, y=42.0, orient=('1', '2', 'D', 'L'), purpose='Buck converter: 12 V (or USB 5 V) to 3.3 V for the ESP32, about 90% efficient',
         ds='https://www.ti.com/lit/ds/symlink/tps54202.pdf'),
    part('C3', 'Device:C', C1206, '10uF 50V', lcsc='C13585', mpn='CL31A106KBHNNNE', maker='Samsung', price=0.0594, group='3.3 V supply',
         x=26.0, y=42.0, orient=('1', '2', 'D'), purpose='Buck input capacitor'),
    part('C4', 'Device:C', C0603, '100nF', lcsc='C14663', mpn='CC0603KRX7R9BB104', maker='YAGEO', price=0.004, group='3.3 V supply',
         x=35.0, y=38.0, orient=('1', '2', 'R'), purpose='Buck bootstrap capacitor'),
    part('L1', 'Device:L', 'Inductor_SMD:L_APV_ANR4030', '10uH', lcsc='C38117', mpn='SWPA4030S100MT', maker='Sunlord', price=0.0336,
         group='3.3 V supply', x=40.0, y=42.0, rot=0, purpose='Buck inductor 10 uH (TPS54202 datasheet value for 3.3 V)'),
    part('C5', 'Device:C', C1206, '22uF 25V', lcsc='C12891', mpn='CL31A226KAHNNNE', maker='Samsung', price=0.0516, group='3.3 V supply',
         x=46.0, y=39.0, orient=('1', '2', 'D'), purpose='3.3 V output capacitor'),
    part('C6', 'Device:C', C1206, '22uF 25V', lcsc='C12891', mpn='CL31A226KAHNNNE', maker='Samsung', price=0.0516, group='3.3 V supply',
         x=46.0, y=45.0, orient=('1', '2', 'D'), purpose='3.3 V output capacitor'),
    part('R1', 'Device:R', R0603, '4.7k', lcsc='C23162', mpn='0603WAF4701T5E', maker='UNI-ROYAL', price=0.0011, group='3.3 V supply',
         x=35.0, y=47.0, orient=('1', '2', 'R'), purpose='Sets 3.3 V (top of divider)'),
    part('R2', 'Device:R', R0603, '1k', lcsc='C21190', mpn='0603WAF1001T5E', maker='UNI-ROYAL', price=0.0011, group='3.3 V supply',
         x=35.0, y=50.0, orient=('1', '2', 'R'), purpose='Sets the output: 0.596 V x (1 + 4.7k/1k) = 3.40 V (ESP32-C3: 3.0-3.6 V)'),
    # USB
    part('J2', 'Connector:USB_C_Receptacle_USB2.0_16P', 'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12', 'USB-C', lcsc='C165948', mpn='TYPE-C-31-M-12', maker='HRO',
         price=0.1051, group='USB', x=4.5, y=64.0, orient=('A1', 'A12', 'D'), purpose='Programming and serial log from a laptop; can power the ESP32 alone'),
    part('U3', 'Power_Protection:USBLC6-2SC6', 'Package_TO_SOT_SMD:SOT-23-6', 'USBLC6-2SC6', lcsc='C7519', mpn='USBLC6-2SC6', maker='ST', price=0.0819,
         group='USB', x=15.0, y=64.0, orient=('1', '2', 'D', 'L'), purpose='Static (ESD) protection on the USB data lines'),
    part('R3', 'Device:R', R0603, '5.1k', lcsc='C23186', mpn='0603WAF5101T5E', maker='UNI-ROYAL', price=0.0011, group='USB',
         x=13.0, y=71.0, orient=('1', '2', 'R'), purpose='USB-C: tells the laptop to give 5 V (CC1)'),
    part('R4', 'Device:R', R0603, '5.1k', lcsc='C23186', mpn='0603WAF5101T5E', maker='UNI-ROYAL', price=0.0011, group='USB',
         x=13.0, y=74.0, orient=('1', '2', 'R'), purpose='USB-C: tells the laptop to give 5 V (CC2)'),
    # ESP32
    part('U2', 'RF_Module:ESP32-C3-WROOM-02', 'esl:ESP32-C3-WROOM-02_vias0.3', 'ESP32-C3-WROOM-02-N4', lcsc='C2934560', mpn='ESP32-C3-WROOM-02-N4', maker='Espressif',
         price=2.2064, group='ESP32-C3', x=120.0 - 12.85, y=42.0, orient=('9', '1', 'R'),
         purpose='The brain: Wi-Fi, web page, talks to every label', ds='https://www.espressif.com/sites/default/files/documentation/esp32-c3-wroom-02_datasheet_en.pdf'),
    part('C7', 'Device:C', C0805, '10uF 25V', lcsc='C15850', mpn='CL21A106KAYNNNE', maker='Samsung', price=0.0193, group='ESP32-C3',
         x=108.0, y=24.0, orient=('1', '2', 'R'), purpose='ESP32 supply capacitor (Wi-Fi current bursts)'),
    part('C8', 'Device:C', C0603, '100nF', lcsc='C14663', mpn='CC0603KRX7R9BB104', maker='YAGEO', price=0.004, group='ESP32-C3',
         x=108.0, y=21.5, orient=('1', '2', 'R'), purpose='ESP32 supply decoupling'),
    part('R5', 'Device:R', R0603, '10k', lcsc='C25804', mpn='0603WAF1002T5E', maker='UNI-ROYAL', price=0.0011, group='ESP32-C3',
         x=97.0, y=36.0, orient=('1', '2', 'D'), purpose='EN pull-up: ESP32 runs'),
    part('C9', 'Device:C', C0603, '1uF', lcsc='C15849', mpn='CL10A105KB8NNNC', maker='Samsung', price=0.0077, group='ESP32-C3',
         x=97.0, y=40.0, orient=('1', '2', 'D'), purpose='EN delay: clean start at power-up'),
    part('SW1', 'Switch:SW_Push', 'Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A', 'RESET', lcsc='C318884', mpn='TS-1187A-B-A-B', maker='XKB', price=0.013, group='ESP32-C3',
         x=80.0, y=38.0, rot=0, purpose='Reset button'),
    part('SW2', 'Switch:SW_Push', 'Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A', 'BOOT', lcsc='C318884', mpn='TS-1187A-B-A-B', maker='XKB', price=0.013, group='ESP32-C3',
         x=80.0, y=47.0, rot=0, purpose='Hold while pressing RESET to load new firmware over USB'),
    part('R6', 'Device:R', R0603, '10k', lcsc='C25804', mpn='0603WAF1002T5E', maker='UNI-ROYAL', price=0.0011, group='ESP32-C3',
         x=88.0, y=36.0, orient=('1', '2', 'D'), purpose='IO9 (BOOT) pull-up'),
    part('R7', 'Device:R', R0603, '10k', lcsc='C25804', mpn='0603WAF1002T5E', maker='UNI-ROYAL', price=0.0011, group='ESP32-C3',
         x=91.0, y=36.0, orient=('1', '2', 'D'), purpose='IO8 strapping pull-up (needed for USB download)'),
    part('R8', 'Device:R', R0603, '10k', lcsc='C25804', mpn='0603WAF1002T5E', maker='UNI-ROYAL', price=0.0011, group='ESP32-C3',
         x=94.0, y=36.0, orient=('1', '2', 'D'), purpose='IO2 strapping pull-up'),
    part('D5', 'Device:LED', 'LED_SMD:LED_0603_1608Metric', 'red', lcsc='C2286', mpn='KT-0603R', maker='KENTO', price=0.0059, group='ESP32-C3',
         x=66.0, y=48.0, orient=('2', '1', 'R'), purpose='Status light (Wi-Fi joined, traffic)'),
    part('R9', 'Device:R', R0603, '1k', lcsc='C21190', mpn='0603WAF1001T5E', maker='UNI-ROYAL', price=0.0011, group='ESP32-C3',
         x=66.0, y=51.0, orient=('1', '2', 'R'), purpose='Status light current limit'),
    part('R10', 'Device:R', R0603, '10k', lcsc='C25804', mpn='0603WAF1002T5E', maker='UNI-ROYAL', price=0.0011, group='Shelf ports',
         x=66.0, y=38.0, orient=('1', '2', 'D'), purpose='RX pull-up: the shared receive line idles high'),
    # DATA pull-up voltage (config C3)
    part('U4', 'Regulator_Linear:HT75xx-1-SOT89', 'Package_TO_SOT_SMD:SOT-89-3', 'HT7550-1', lcsc='C347189', mpn='HT7550-1', maker='UMW', price=0.0264,
         group='Shelf ports', x=60.5, y=29.5, orient=('1', '3', 'D', 'L'), purpose='5 V for the DATA pull-ups when J4 selects 5 V',
         ds='https://www.lcsc.com/datasheet/C347189.pdf'),
    part('C11', 'Device:C', C0603, '1uF 50V', lcsc='C15849', mpn='CL10A105KB8NNNC', maker='Samsung', price=0.0068, group='Shelf ports',
         x=56.5, y=29.5, orient=('1', '2', 'D'), purpose='5 V regulator input capacitor'),
    part('C12', 'Device:C', C0805, '10uF 25V', lcsc='C15850', mpn='CL21A106KAYNNNE', maker='Samsung', price=0.0193, group='Shelf ports',
         x=64.5, y=29.5, orient=('1', '2', 'D'), purpose='5 V output capacitor'),
    part('J4', 'Connector_Generic:Conn_01x03', 'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical', 'PULL-UP', mpn='1x3 male header 2.54 mm + jumper',
         price=0.02, group='Shelf ports', x=69.0, y=30.0, orient=('1', '2', 'R'), jlc=False,
         purpose='DATA pull-up voltage for all shelves: jumper 1-2 = 3.3 V, 2-3 = 5 V (config C3)'),
    # test points and holes
    part('TP1', 'Connector:TestPoint', 'TestPoint:TestPoint_Pad_D1.5mm', '+3V3', bom=False, jlc=False, group='Test', x=56.0, y=34.0, purpose='Measure 3.3 V'),
    part('TP2', 'Connector:TestPoint', 'TestPoint:TestPoint_Pad_D1.5mm', 'GND', bom=False, jlc=False, group='Test', x=56.0, y=38.0, purpose='Ground for the meter'),
    part('TP3', 'Connector:TestPoint', 'TestPoint:TestPoint_Pad_D1.5mm', '+12V', bom=False, jlc=False, group='Test', x=56.0, y=42.0, purpose='Measure 12 V after protection'),
    part('TP4', 'Connector:TestPoint', 'TestPoint:TestPoint_Pad_D1.5mm', 'RX', bom=False, jlc=False, group='Test', x=56.0, y=46.0, purpose='Scope the shared receive line'),
]
for i, (x, y) in enumerate(((4.0, 4.0), (116.0, 4.0), (4.0, 80.0), (116.0, 80.0))):
    PARTS.append(part('H%d' % (i + 1), 'Mechanical:MountingHole', 'MountingHole:MountingHole_3.2mm_M3', 'M3 hole', bom=False, jlc=False,
                      group='Mechanical', x=x, y=y, purpose='M3 screw to the enclosure'))

# ------------------------------------------------------------------ 8 shelf ports
GPIO_TX = ['IO0', 'IO1', 'IO3', 'IO4', 'IO5', 'IO6', 'IO7', 'IO10']
MOD_PIN = {'IO0': '18', 'IO1': '17', 'IO3': '15', 'IO4': '3', 'IO5': '4', 'IO6': '5', 'IO7': '6', 'IO10': '10',
           'IO20': '11', 'IO21': '12', 'IO18': '13', 'IO19': '14', 'IO2': '16', 'IO8': '7', 'IO9': '8', 'EN': '2', '3V3': '1'}
PORT_X = [24.0, 44.0, 64.0, 84.0]
for n in range(1, PORTS + 1):
    top = n <= 4
    px = PORT_X[(n - 1) % 4]
    ty = 5.0 if top else 79.0                 # terminal pin row
    s = 1 if top else -1                      # rows go inwards from the edge
    r1, r2, r3 = ty + s * 10.0, ty + s * 15.0, ty + s * 19.5
    PARTS += [
        part('J1%d' % n, 'Connector:Screw_Terminal_01x03', 'TerminalBlock:TerminalBlock_MaiXu_MX126-5.0-03P_1x03_P5.00mm', 'SHELF %d' % n,
             lcsc='C474882', mpn='KF301-5.0-3P', maker='Kefa', price=0.0849, group='Shelf ports', x=px, y=ty,
             rot=0, jlc=False, purpose='Shelf rail wires: +12V, GND, DATA', qty_note=''),
        part('F1%d' % n, 'Device:Polyfuse', 'Fuse:Fuse_1206_3216Metric', '0.5A PTC', lcsc='C720075', mpn='JK-nSMD050-30', maker='Jinrui', price=0.0265,
             group='Shelf ports', x=px, y=r1, orient=('1', '2', 'D' if top else 'U'), purpose='Shelf fuse: cuts a shorted rail, resets itself'),
        part('D1%d' % n, 'Device:D_Zener', 'Diode_SMD:D_SOD-123F', 'SMF15A', lcsc='C19077509', mpn='SMF15A', maker='R+O', price=0.0177,
             group='Shelf ports', x=px + 4.0, y=r1, orient=('1', '2', 'U' if top else 'D'), purpose='Surge clamp, shelf +12 V'),
        part('D2%d' % n, 'Device:D_Zener', 'Diode_SMD:D_SOD-123F', 'SMF15A', lcsc='C19077509', mpn='SMF15A', maker='R+O', price=0.0177,
             group='Shelf ports', x=px + 10.0, y=r1, orient=('1', '2', 'U' if top else 'D'), purpose='Surge clamp, shelf DATA (survives 12 V on DATA)'),
        part('Q1%d' % n, 'Transistor_FET:Q_NMOS_GSD', SOT23, '2N7002', lcsc='C8545', mpn='2N7002', maker='JSCJ', price=0.0116,
             group='Shelf ports', x=px + 10.0, y=r2, orient=('1', '2', 'R', 'B') if top else ('1', '2', 'L', 'T'), purpose='Pulls the shelf DATA wire low to send (60 V part)'),
        part('R1%d' % n, 'Device:R', R0603, '1k', lcsc='C21190', mpn='0603WAF1001T5E', maker='UNI-ROYAL', price=0.0011,
             group='Shelf ports', x=px + 6.0, y=r3, orient=('1', '2', 'R'), purpose='Gate resistor'),
        part('R2%d' % n, 'Device:R', R0603, '100k', lcsc='C25803', mpn='0603WAF1003T5E', maker='UNI-ROYAL', price=0.0011,
             group='Shelf ports', x=px + 10.0, y=r3, orient=('1', '2', 'R'), purpose='Keeps the shelf idle while the ESP32 starts'),
        part('R3%d' % n, 'Device:R', R0603, '4.7k', lcsc='C23162', mpn='0603WAF4701T5E', maker='UNI-ROYAL', price=0.0011,
             group='Shelf ports', x=px + 6.5, y=r2, orient=('1', '2', 'D' if top else 'U'), purpose='DATA pull-up: the shelf wire idles at 3.3 V or 5 V (J4)'),
        part('D3%d' % n, 'Device:D_Schottky', 'Diode_SMD:D_SOD-123', 'B5819W', lcsc='C8598', mpn='B5819W SL', maker='JSCJ', price=0.0153,
             group='Shelf ports', x=px + 14.0, y=r2, orient=('2', '1', 'D' if top else 'U'), purpose='Reads this shelf onto the shared RX line, blocks 12 V'),
    ]

# ------------------------------------------------------------------ connections (symbol pin numbers)
M = lambda io: 'U2.' + MOD_PIN[io]
CONN = [
    ('V12_IN', 'J1.1 D1.2'),
    ('GND', 'J1.2 D2.2 C1.2 C2.2 U1.1 C3.2 C5.2 C6.2 R2.2 J2.A1 J2.A12 J2.B1 J2.B12 J2.SH U3.2 R3.2 R4.2 U4.1 C11.2 C12.2 '
            'U2.9 U2.19 C7.2 C8.2 C9.2 SW1.2 SW2.2 TP2.1 ' + ' '.join('J1%d.2 D1%d.2 D2%d.2 Q1%d.2 R2%d.2' % ((n,) * 5) for n in range(1, PORTS + 1))),
    ('V12', 'D1.1 D2.1 C1.1 C2.1 D3.2 TP3.1 U4.2 C11.1 ' + ' '.join('F1%d.1' % n for n in range(1, PORTS + 1))),
    ('VIN_B', 'D3.1 D4.1 U1.3 C3.1'),
    ('BUCK_SW', 'U1.2 C4.2 L1.1'),
    ('BUCK_BOOT', 'U1.6 C4.1'),
    ('BUCK_FB', 'U1.4 R1.2 R2.1'),
    ('+3V3', 'L1.2 C5.1 C6.1 R1.1 U2.1 C7.1 C8.1 R5.1 R6.1 R7.1 R8.1 D5.2 R10.1 TP1.1 J4.1'),
    ('PU_V', 'J4.2 ' + ' '.join('R3%d.1' % n for n in range(1, PORTS + 1))),
    ('+5V_PU', 'U4.3 C12.1 J4.3'),
    ('VBUS', 'J2.A4 J2.A9 J2.B4 J2.B9 U3.5 D4.2'),
    ('USB_DP', 'J2.A6 J2.B6 U3.1 U3.6 ' + M('IO19')),
    ('USB_DN', 'J2.A7 J2.B7 U3.3 U3.4 ' + M('IO18')),
    ('USB_CC1', 'J2.A5 R3.1'),
    ('USB_CC2', 'J2.B5 R4.1'),
    ('EN', 'R5.2 C9.1 SW1.1 ' + M('EN')),
    ('BOOT', 'R6.2 SW2.1 ' + M('IO9')),
    ('IO8', 'R7.2 ' + M('IO8')),
    ('IO2', 'R8.2 ' + M('IO2')),
    ('LED_K', 'D5.1 R9.1'),          # Device:LED pin 1 = cathode, 2 = anode (+3V3)
    ('LED_DRV', 'R9.2 ' + M('IO21')),
    ('RX', 'R10.2 TP4.1 ' + M('IO20') + ' ' + ' '.join('D3%d.2' % n for n in range(1, PORTS + 1))),
]
for n in range(1, PORTS + 1):
    CONN += [
        ('SH%d_12V' % n, 'F1%d.2 J1%d.1 D1%d.1' % (n, n, n)),
        ('SH%d_DATA' % n, 'J1%d.3 D2%d.1 Q1%d.3 R3%d.2 D3%d.1' % ((n,) * 5)),
        ('TX%d' % n, 'R1%d.1 ' % n + M(GPIO_TX[n - 1])),
        ('TX%d_G' % n, 'R1%d.2 R2%d.1 Q1%d.1' % (n, n, n)),
    ]

GROUPS = ['Power in', '3.3 V supply', 'USB', 'ESP32-C3', 'Shelf ports', 'Test', 'Mechanical']
NOTES = [
    'ESL-BOX Rev B: rack controller / gateway. 120 x 84 mm, 2 layers. ESP32-C3-WROOM-02 (antenna at the right edge: no copper there).',
    '12 V in (J1 terminal) -> D1 reverse protection -> V12 -> 8 shelf ports through PTC fuses F11-F18. TPS54202 buck -> +3V3.',
    'Shelf port n: J1n = +12V / GND / DATA. Send: IOx -> R1n -> 2N7002 Q1n pulls DATA low. Receive: D3n diode-AND onto RX (IO20), 10k pull-up.',
    'DATA idles at 3.3 V or 5 V (J4 jumper, U4 HT7550-1) through R3n 4.7k. D2n clamps surges and lets DATA survive 12 V. One port is active at a time.',
    'TX1-TX8 = IO0, IO1, IO3, IO4, IO5, IO6, IO7, IO10. RX = IO20. Status LED = IO21 (low = on). USB D-/D+ = IO18/IO19.',
]
DEFAULT_TRACK = 0.25; CLEARANCE = 0.2; MIN_TRACK = 0.15; VIA = (0.6, 0.3)   # router necks down to 0.15 at fine-pitch pads
NETCLASSES = [
    ('Power', 0.8, ['V12_IN', 'V12', 'VIN_B', 'BUCK_SW']),
    ('Supply', 0.5, ['+3V3', 'VBUS', 'GND'] + ['SH%d_12V' % n for n in range(1, PORTS + 1)]),
]
ZONES = [dict(net='GND', layers=['F.Cu', 'B.Cu'], clearance=0.3)]
SOLID_ZONE = ['J2']   # USB-C shell: solid to ground
KEEPOUTS = [dict(name='antenna', layers=['F.Cu', 'B.Cu'], rect=(113.5, 26.0, 120.0, 58.0))]
TEXTS = [('ESL-BOX Rev B  JLCJLCJLCJLC', 66.0, 56.0, 'F.SilkS', 1.2), ('PULL-UP 1-2 3V3  2-3 5V', 71.5, 33.2, 'F.SilkS', 0.8), ('12V IN  1:+12 2:GND', 12.5, 16.0, 'F.SilkS', 0.9), ('USB', 4.5, 56.5, 'F.SilkS', 1.0)]
for n in range(1, PORTS + 1):
    px = PORT_X[(n - 1) % 4]
    TEXTS.append(('SHELF %d: +12 GND DATA' % n, px + 5.0, 11.0 if n <= 4 else 73.0, 'F.SilkS', 0.8))
COST_NOTES = [
    'Per box, not per label: one box serves about 100 labels on up to 8 shelves.',
    'Not included: PCB (~$1-2 at 100+), JLCPCB assembly (~$1-2), 12 V 1-2 A adapter (~$2-3), plastic enclosure (~$1-2).',
]

# KiCad's WROOM-02 footprint with its 0.2 mm ground vias opened to 0.3 mm (JLCPCB 2-layer standard minimum)
_wf = open(os.path.join(KFP, 'RF_Module.pretty', 'ESP32-C3-WROOM-02.kicad_mod')).read()
FOOTPRINTS = {'ESP32-C3-WROOM-02_vias0.3': _wf.replace('(footprint "ESP32-C3-WROOM-02"', '(footprint "ESP32-C3-WROOM-02_vias0.3"', 1)
              .replace('(drill 0.2)', '(drill 0.3)')}
