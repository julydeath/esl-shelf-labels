# Generates docs/rack-architecture.svg and docs/label-and-box.svg
# Usage (from the repo root):  python3 docs/generate/make_architecture.py docs
import sys
d = sys.argv[1]
F = 'font-family="Helvetica,Arial,sans-serif"'
BLUE, GREEN, RED, GREY, INK = '#1f5fbf', '#2f7d32', '#c62828', '#8a8a84', '#111'

# ---------- rack-architecture.svg ----------
W, H = 1200, 820
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" {F}>', f'<rect width="{W}" height="{H}" fill="#fff"/>']
a = s.append
a('<text x="600" y="34" text-anchor="middle" font-size="22" font-weight="700" fill="#111">One rack: 1 main box + about 100 labels on one RS-485 cable per side</text>')
a('<text x="600" y="58" text-anchor="middle" font-size="14" fill="#555">Rack: 30 ft long, 5 floors, shopping from both sides, 10 labels per floor per side = 100 labels</text>')
# phone + wifi
a(f'<rect x="40" y="90" width="150" height="60" rx="10" fill="#f3f3f0" stroke="{GREY}"/><text x="115" y="117" text-anchor="middle" font-size="15" font-weight="700">Phone / PC</text><text x="115" y="137" text-anchor="middle" font-size="12" fill="#555">web page</text>')
a(f'<line x1="190" y1="120" x2="300" y2="120" stroke="{BLUE}" stroke-width="3" stroke-dasharray="7 5"/><text x="245" y="110" text-anchor="middle" font-size="12" fill="{BLUE}">shop Wi-Fi</text>')
# main box
a(f'<rect x="300" y="80" width="300" height="130" rx="12" fill="#eef3fb" stroke="{BLUE}" stroke-width="2"/>')
a('<text x="450" y="104" text-anchor="middle" font-size="16" font-weight="700">MAIN BOX (1 per rack)</text>')
for k,t in enumerate(['ESP32 (Wi-Fi + web page)','RS-485 chip x 2 (one per side)','Power supply: mains to 12 V','120 Ω terminator per cable']):
    a(f'<text x="318" y="{130+k*20}" font-size="13">• {t}</text>')
a(f'<text x="660" y="105" font-size="13" fill="{RED}">mains 230 V in</text><line x1="600" y1="100" x2="655" y2="100" stroke="{RED}" stroke-width="3"/>')
# two cables
def side(y0, label, startnum, from_right=False):
    a(f'<text x="{600}" y="{y0-12}" text-anchor="middle" font-size="15" font-weight="700" fill="#111">{label}</text>')
    for fl in range(5):
        y = y0 + fl*48
        a(f'<text x="40" y="{y+20}" font-size="12" fill="#555">Floor {fl+1}</text>')
        xs = [120 + i*100 for i in range(10)]
        ltr = (fl % 2 == 0) != from_right
        order = xs if ltr else xs[::-1]
        for i,x in enumerate(order):
            n = startnum + fl*10 + i
            a(f'<rect x="{x}" y="{y}" width="64" height="30" rx="5" fill="#fafaf8" stroke="{GREEN}" stroke-width="1.5"/><text x="{x+32}" y="{y+20}" text-anchor="middle" font-size="12" font-weight="600">L{n:03d}</text>')
        for i in range(9):
            x1 = order[i] + (64 if ltr else 0); x2 = order[i+1] + (0 if ltr else 64)
            a(f'<line x1="{x1}" y1="{y+15}" x2="{x2}" y2="{y+15}" stroke="{INK}" stroke-width="2.5"/>')
        if fl < 4:
            xe = order[-1] + (64 if ltr else 0)
            xt = xe + (14 if ltr else -14)
            a(f'<path d="M{xe} {y+15} H{xt} V{y+63} H{xe}" fill="none" stroke="{INK}" stroke-width="2.5"/>')
        else:
            xe = order[-1] + (64 if ltr else 0)
            xr = xe + 8 if ltr else xe - 42
            a(f'<rect x="{xr}" y="{y+6}" width="34" height="18" rx="3" fill="#fff3e0" stroke="#e65100"/><text x="{xr+17}" y="{y+19}" text-anchor="middle" font-size="10" fill="#e65100">120Ω</text>')
    return y0
yA = 270
side(yA, 'Side A: cable 1 (50 labels)', 1)
a(f'<path d="M420 210 V236 H100 V{yA+15} H120" fill="none" stroke="{INK}" stroke-width="2.5"/>')
yB = 545
side(yB, 'Side B: cable 2 (50 labels)', 51, True)
a(f'<path d="M480 210 V226 H1150 V{yB+15} H1084" fill="none" stroke="{INK}" stroke-width="2.5"/>')
a(f'<text x="600" y="{H-14}" text-anchor="middle" font-size="13" fill="#555">Cable = 4 wires (A, B, +12 V, GND), e.g. a network cable. Label to label like a chain ("daisy chain"). About 50 m per side; RS-485 allows 1,200 m.</text>')
a('</svg>')
open(f'{d}/rack-architecture.svg','w').write('\n'.join(s))

# ---------- label-and-box.svg ----------
W, H = 1200, 640
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" {F}>', f'<rect width="{W}" height="{H}" fill="#fff"/>']
a = s.append
a('<text x="600" y="34" text-anchor="middle" font-size="22" font-weight="700" fill="#111">What goes inside: the main box (1 per rack) and each label (your PCB)</text>')
def blk(x,y,w,h,title,sub,col,fill='#fff'):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{col}" stroke-width="2"/>')
    a(f'<text x="{x+w/2}" y="{y+h/2-2}" text-anchor="middle" font-size="14" font-weight="700">{title}</text>')
    if sub: a(f'<text x="{x+w/2}" y="{y+h/2+16}" text-anchor="middle" font-size="11" fill="#555">{sub}</text>')
def arrow(x1,y1,x2,y2,col=INK,lab=None,w=2.5):
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="{w}"/>')
    if lab: a(f'<text x="{(x1+x2)/2}" y="{(y1+y2)/2-6}" text-anchor="middle" font-size="11" fill="{col}">{lab}</text>')
# main box
a(f'<rect x="30" y="70" width="400" height="520" rx="14" fill="#eef3fb" stroke="{BLUE}" stroke-width="2"/>')
a('<text x="230" y="98" text-anchor="middle" font-size="17" font-weight="700">MAIN BOX</text>')
blk(70,120,320,64,'Power supply','mains 230 V → 12 V, about 3 A',RED)
blk(70,220,320,64,'ESP32 (gateway)','Wi-Fi, web page, sends price messages',BLUE)
blk(70,320,150,64,'RS-485 chip','cable 1 (side A)',GREEN)
blk(240,320,150,64,'RS-485 chip','cable 2 (side B)',GREEN)
blk(70,420,150,48,'120 Ω terminator','',GREY)
blk(240,420,150,48,'120 Ω terminator','',GREY)
blk(70,500,320,56,'2 cable sockets (e.g. RJ45)','A, B, +12 V, GND',GREY)
arrow(230,184,230,220,RED,'5 V / 3.3 V')
arrow(150,284,150,320); arrow(310,284,310,320)
arrow(145,384,145,420); arrow(315,384,315,420)
# cable
a(f'<line x1="430" y1="528" x2="560" y2="528" stroke="{INK}" stroke-width="4"/><text x="495" y="518" text-anchor="middle" font-size="12">cable</text>')
# label PCB
a(f'<rect x="560" y="70" width="610" height="520" rx="14" fill="#f2f8f1" stroke="{GREEN}" stroke-width="2"/>')
a('<text x="865" y="98" text-anchor="middle" font-size="17" font-weight="700">EACH LABEL (your own PCB, about 100 per rack)</text>')
blk(585,480,160,76,'Cable IN socket','A, B, +12 V, GND',GREY)
blk(995,480,160,76,'Cable OUT socket','to the next label',GREY)
arrow(745,518,995,518,INK,'passes straight through',3)
blk(585,370,160,72,'Protection','fuse + surge diodes',RED)
blk(790,370,160,72,'Regulator','12 V → 3.3 V',RED)
blk(585,250,160,72,'RS-485 chip','3.3 V, "1/8 load"',GREEN)
blk(790,250,160,72,'Brain (MCU)','CH32V203 (20 KB RAM)',BLUE)
blk(995,250,160,72,'Programming pins','for WCH-LinkE',GREY)
blk(790,130,160,72,'E-paper driver','coil, transistor, diodes',BLUE)
blk(995,120,160,92,'E-paper panel','2.9" / 2.13"','#111','#ecebe4')
blk(585,130,160,72,'ID','switch or chip serial no.',GREY)
arrow(665,480,665,442,RED); arrow(745,406,790,406,RED); arrow(870,370,870,322,RED,'3.3 V')
arrow(665,370,665,322,GREEN,'A / B'); arrow(745,286,790,286,GREEN,'UART')
arrow(950,286,995,286,GREY); arrow(870,250,870,202,BLUE,'SPI'); arrow(950,166,995,166,BLUE,'ribbon')
arrow(745,166,790,166,GREY)
a('</svg>')
open(f'{d}/label-and-box.svg','w').write('\n'.join(s))
