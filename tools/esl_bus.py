#!/usr/bin/env python3
"""esl_bus: laptop tool for the ESL bus test (POC P1, P3, P6, P7).

Talks to one or more bus_gateway boards (firmware/bus_gateway) over USB. Each gateway serves one rail and knows
its aisle and side, so the tool always knows where a tag is. Every line sent and received is logged.

    python3 tools/esl_bus.py ports                       list USB serial ports
    python3 tools/esl_bus.py gw --name GW1 --aisle 5 --side L   (with one --port) name a gateway
    python3 tools/esl_bus.py scan                        find every tag (all gateways)
    python3 tools/esl_bus.py list                        tags, gateway, aisle, side, bound product
    python3 tools/esl_bus.py watch --seconds 60          live events: hot plug, lost tags
    python3 tools/esl_bus.py ping 1A2B3C4D               (also: tinfo, gettext)
    python3 tools/esl_bus.py text 1A2B3C4D '$3.99'
    python3 tools/esl_bus.py flash 1A2B3C4D g 30 --pattern fast     (or "all"; colours r g b y c m w off)
    python3 tools/esl_bus.py stress 1A2B3C4D --count 10000 --len 8  (test 1: bus reliability)
    python3 tools/esl_bus.py baud 38400
    python3 tools/esl_bus.py bind <tag id or QR link> <product code>    (test 27: QR bind)
    python3 tools/esl_bus.py price <product code> 3.99   set the price "by product"
    python3 tools/esl_bus.py where <tag id or QR link>
    python3 tools/esl_bus.py qr                          the QR link for every tag, to print stickers

Options: --port (repeat for several gateways; default: every Espressif USB device), --sim 2x5 (no hardware:
2 simulated gateways with 5 tags each), --db (bindings file, default esl_bus_db.json), --log-dir (default logs).
Needs pyserial (pip install pyserial) unless --sim is used.
"""
import argparse, datetime, json, os, random, re, sys, time

QR_BASE = 'https://esl.example/t/'


# ====================================================================== logging
class Log:
    def __init__(self, folder):
        os.makedirs(folder, exist_ok=True)
        self.path = os.path.join(folder, 'esl_bus_%s.log' % datetime.date.today().isoformat())
        self.f = open(self.path, 'a', encoding='utf-8')

    def write(self, port, direction, text):
        self.f.write('%s %s %s %s\n' % (datetime.datetime.now().isoformat(timespec='milliseconds'), port, direction, text))
        self.f.flush()


# ====================================================================== gateways
class Gateway:
    """A real gateway on a USB serial port. Commands are lines; answers are JSON objects, one per line."""

    def __init__(self, port, log):
        import serial
        self.port, self.log = port, log
        self.ser = serial.Serial(port, 115200, timeout=0.05)
        time.sleep(0.3)
        self.ser.reset_input_buffer()
        evs = self.cmd('info', lambda e: e.get('ev') == 'gw', 3)
        self.info = next((e for e in reversed(evs) if e.get('ev') == 'gw'), {'gw': port})

    def send(self, line):
        self.log.write(self.port, '>', line)
        self.ser.write((line + '\n').encode())

    def events(self, timeout):
        """Yield JSON events until timeout seconds pass with nothing new (or the caller stops)."""
        end = time.time() + timeout
        buf = b''
        while time.time() < end:
            chunk = self.ser.read(256)
            if not chunk:
                continue
            buf += chunk
            while b'\n' in buf:
                raw, buf = buf.split(b'\n', 1)
                text = raw.decode(errors='replace').strip()
                if not text:
                    continue
                self.log.write(self.port, '<', text)
                try:
                    ev = json.loads(text)
                except ValueError:
                    continue
                end = max(end, time.time() + 0.5)
                yield ev

    def cmd(self, line, done, timeout=5.0):
        """Send a command; collect events until done(event) is true or the timeout passes."""
        self.send(line)
        got = []
        for ev in self.events(timeout):
            got.append(ev)
            if done(ev):
                break
        return got


class SimGateway:
    """A fake gateway with fake tags, answering exactly like firmware/bus_gateway (for testing without hardware)."""

    def __init__(self, n, tags, log):
        self.port = 'sim%d' % n
        self.log = log
        self.name = 'SIM-GW%d' % n
        self.aisle, self.side, self.baud = str(n), 'L', 19200
        self.tags = {t: {'text': '', 'up': 0} for t in tags}
        self.known = list(self.tags)          # the real gateway scans at power-up, so its tags are already known
        self.pending = []
        self.info = {'ev': 'gw', 'gw': self.name, 'aisle': self.aisle, 'side': self.side}

    def _out(self, ev):
        self.log.write(self.port, '<', json.dumps(ev))
        self.pending.append(ev)

    def send(self, line):
        self.log.write(self.port, '>', line)
        w = line.split()
        c, args = (w[0], w[1:]) if w else ('', [])
        gw = {'ev': 'gw', 'gw': self.name, 'aisle': self.aisle, 'side': self.side, 'baud': self.baud, 'tags': len(self.known)}
        tid = args[0].upper() if args else ''
        here = tid in self.tags
        if c == 'info':
            self._out(gw)
        elif c == 'set' and len(args) >= 2:
            setattr(self, {'name': 'name', 'aisle': 'aisle', 'side': 'side'}[args[0]], ' '.join(args[1:]))
            self.info = {'ev': 'gw', 'gw': self.name, 'aisle': self.aisle, 'side': self.side}
            self._out(dict(gw, gw=self.name, aisle=self.aisle, side=self.side))
        elif c == 'scan':
            self.known = list(self.tags)
            for t in self.known:
                self._out({'ev': 'tag', 'gw': self.name, 'id': t, 'new': True})
            self._out({'ev': 'scan', 'gw': self.name, 'found': len(self.known), 'tags': len(self.known), 'rounds': 2, 'collisions': 0, 'ms': 180})
        elif c == 'list':
            self._out({'ev': 'list', 'gw': self.name, 'aisle': self.aisle, 'side': self.side, 'tags': self.known})
        elif c in ('ping', 'tinfo', 'text', 'gettext', 'flash') and not here and tid != 'ALL':
            self._out({'ev': 'timeout', 'cmd': c, 'id': tid})
        elif c == 'ping':
            self._out({'ev': 'pong', 'id': tid, 'uptime': 42, 'ok': 10, 'bad': 0, 'registered': 1})
        elif c == 'tinfo':
            self._out({'ev': 'tinfo', 'id': tid, 'uid': tid * 3, 'fw': 1, 'type': 16})
        elif c == 'text':
            for t in (self.tags if tid == 'ALL' else [tid]):
                self.tags[t]['text'] = ' '.join(args[1:])[:24]
            self._out({'ev': 'ack', 'cmd': 'text', 'id': tid if tid != 'ALL' else 'FFFFFFFF'})
        elif c == 'gettext':
            self._out({'ev': 'text', 'id': tid, 'text': self.tags[tid]['text']})
        elif c == 'flash':
            self._out({'ev': 'ack', 'cmd': 'flash', 'id': tid if tid != 'ALL' else 'FFFFFFFF'})
        elif c == 'stress':
            n = int(args[1]) if len(args) > 1 else 10000
            for i in list(range(1000, n, 1000)) + [n]:
                self._out({'ev': 'stress', 'id': tid, 'sent': i, 'ok': i if here else 0, 'timeout': 0 if here else i, 'mismatch': 0,
                           'badcrc': 0, 'baud': self.baud, 'len': 8, 'ms': i * 16, **({'done': True} if i == n else {})})
        elif c == 'baud':
            self.baud = int(args[0])
            self._out(dict(gw, baud=self.baud))
        else:
            self._out({'ev': 'error', 'msg': 'unknown or incomplete command: ' + c})

    def events(self, timeout):
        while self.pending:
            yield self.pending.pop(0)

    def cmd(self, line, done, timeout=5.0):
        self.send(line)
        got = []
        for ev in self.events(timeout):
            got.append(ev)
            if done(ev):
                break
        return got


def open_gateways(a, log):
    if a.sim:
        m = re.match(r'(\d+)x(\d+)$', a.sim)
        if not m:
            sys.exit('--sim needs the form GATEWAYSxTAGS, e.g. 2x5')
        rng = random.Random(7)
        return [SimGateway(g + 1, ['%08X' % rng.getrandbits(32) for _ in range(int(m.group(2)))], log) for g in range(int(m.group(1)))]
    try:
        from serial.tools import list_ports
    except ImportError:
        sys.exit('pyserial is missing: pip install pyserial (or use --sim 2x5 to try the tool without hardware)')
    ports = a.port or [p.device for p in list_ports.comports() if p.vid == 0x303A]
    if not ports:
        sys.exit('No gateway found. Plug one in, or give --port, or use --sim 2x5.')
    return [Gateway(p, log) for p in ports]


# ====================================================================== bindings (tag <-> product)
def load_db(path):
    if os.path.exists(path):
        return json.load(open(path))
    return {'bindings': {}, 'prices': {}}


def save_db(path, db):
    json.dump(db, open(path, 'w'), indent=2, sort_keys=True)


def tag_id(s):
    """A tag id from '1A2B3C4D' or from its QR link."""
    m = re.search(r'([0-9A-Fa-f]{8})/?$', s.strip())
    if not m:
        sys.exit('not a tag id or QR link: ' + s)
    return m.group(1).upper()


def locate(gws):
    """{tag id: gateway} from every gateway's tag list."""
    where = {}
    for g in gws:
        for ev in g.cmd('list', lambda e: e.get('ev') == 'list', 3):
            if ev.get('ev') == 'list':
                g.info.update(aisle=ev.get('aisle'), side=ev.get('side'), gw=ev.get('gw'))
                for t in ev['tags']:
                    where[t.upper()] = g
    return where


def on_tag(gws, tid):
    where = locate(gws)
    if tid not in where:
        sys.exit('tag %s is not on any gateway (run scan, or check it is on a rail)' % tid)
    return where[tid]


def show(ev):
    print(json.dumps(ev))


# ====================================================================== commands
def main(argv=None):
    ap = argparse.ArgumentParser(description='ESL bus laptop tool', formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument('--port', action='append', help='gateway serial port (repeat for several)')
    ap.add_argument('--sim', help='simulate GATEWAYSxTAGS, e.g. 2x5')
    ap.add_argument('--db', default='esl_bus_db.json')
    ap.add_argument('--log-dir', default='logs')
    sp = ap.add_subparsers(dest='cmd', required=True)
    sp.add_parser('ports')
    g = sp.add_parser('gw'); g.add_argument('--name'); g.add_argument('--aisle'); g.add_argument('--side')
    sp.add_parser('scan'); sp.add_parser('list'); sp.add_parser('bindings'); sp.add_parser('qr')
    w = sp.add_parser('watch'); w.add_argument('--seconds', type=float, default=30)
    for c in ('ping', 'tinfo', 'gettext', 'where', 'unbind'):
        sp.add_parser(c).add_argument('tag')
    t = sp.add_parser('text'); t.add_argument('tag'); t.add_argument('words', nargs='+')
    f = sp.add_parser('flash'); f.add_argument('tag'); f.add_argument('colour'); f.add_argument('seconds', type=int)
    f.add_argument('--pattern', choices=['steady', 'slow', 'fast'], default='slow'); f.add_argument('--level', type=int, default=2)
    s = sp.add_parser('stress'); s.add_argument('tag'); s.add_argument('--count', type=int, default=10000); s.add_argument('--len', type=int, default=8)
    b = sp.add_parser('baud'); b.add_argument('rate', type=int, choices=[9600, 19200, 38400])
    bd = sp.add_parser('bind'); bd.add_argument('tag'); bd.add_argument('product')
    pr = sp.add_parser('price'); pr.add_argument('product'); pr.add_argument('price')
    a = ap.parse_args(argv)

    if a.cmd == 'ports':
        from serial.tools import list_ports
        for p in list_ports.comports():
            print('%-24s %s%s' % (p.device, p.description, '   <- Espressif (gateway?)' if p.vid == 0x303A else ''))
        return 0

    log = Log(a.log_dir)
    db = load_db(a.db)
    if a.cmd in ('bindings', 'unbind'):
        if a.cmd == 'unbind':
            db['bindings'].pop(tag_id(a.tag), None); save_db(a.db, db)
        for t, p in sorted(db['bindings'].items()):
            print('%s  %s' % (t, p))
        return 0
    gws = open_gateways(a, log)

    if a.cmd == 'gw':
        if len(gws) != 1:
            sys.exit('give exactly one --port to name a gateway')
        for k in ('name', 'aisle', 'side'):
            if getattr(a, k):
                gws[0].cmd('set %s %s' % (k, getattr(a, k)), lambda e: e.get('ev') == 'gw', 3)
        for ev in gws[0].cmd('info', lambda e: e.get('ev') == 'gw', 3):
            show(ev)
    elif a.cmd == 'scan':
        for g in gws:
            for ev in g.cmd('scan', lambda e: e.get('ev') == 'scan', 60):
                show(ev)
    elif a.cmd in ('list', 'qr'):
        where = locate(gws)
        if a.cmd == 'qr':
            for t in sorted(where):
                print(QR_BASE + t)
            return 0
        print('%-9s %-10s %-6s %-5s %s' % ('TAG', 'GATEWAY', 'AISLE', 'SIDE', 'PRODUCT'))
        for t, g in sorted(where.items()):
            print('%-9s %-10s %-6s %-5s %s' % (t, g.info.get('gw'), g.info.get('aisle'), g.info.get('side'), db['bindings'].get(t, '')))
        print('%d tags on %d gateways' % (len(where), len(gws)))
    elif a.cmd == 'watch':
        print('watching for %g s (hot plug: new tags appear within a few seconds)...' % a.seconds)
        end = time.time() + a.seconds
        while time.time() < end:
            for g in gws:
                for ev in g.events(0.2):
                    show(ev)
            if a.sim:
                break
    elif a.cmd == 'where':
        tid = tag_id(a.tag)
        g = on_tag(gws, tid)
        show({'ev': 'where', 'id': tid, 'gw': g.info.get('gw'), 'aisle': g.info.get('aisle'), 'side': g.info.get('side'),
              'product': db['bindings'].get(tid)})
    elif a.cmd in ('ping', 'tinfo', 'gettext'):
        tid = tag_id(a.tag)
        for ev in on_tag(gws, tid).cmd('%s %s' % (a.cmd, tid), lambda e: e.get('ev') != 'tag', 3):
            show(ev)
    elif a.cmd == 'text':
        tid = tag_id(a.tag)
        for ev in on_tag(gws, tid).cmd('text %s %s' % (tid, ' '.join(a.words)), lambda e: e.get('ev') in ('ack', 'timeout'), 3):
            show(ev)
    elif a.cmd == 'flash':
        targets = gws if a.tag.lower() == 'all' else [on_tag(gws, tag_id(a.tag))]
        for g in targets:
            line = 'flash %s %s %d %s %d' % ('all' if a.tag.lower() == 'all' else tag_id(a.tag), a.colour, a.seconds, a.pattern, a.level)
            for ev in g.cmd(line, lambda e: e.get('ev') in ('ack', 'timeout', 'error'), 3):
                show(ev)
    elif a.cmd == 'stress':
        tid = tag_id(a.tag)
        last = None
        for ev in on_tag(gws, tid).cmd('stress %s %d %d' % (tid, a.count, a.len), lambda e: e.get('done') or e.get('stopped'), a.count * 0.1 + 30):
            show(ev)
            last = ev
        if last and last.get('sent'):
            fail = last['sent'] - last['ok']
            print('result: %d of %d failed (%.3f per 1,000) at %s baud; pass mark is under 1 per 1,000'
                  % (fail, last['sent'], 1000.0 * fail / last['sent'], last.get('baud')))
    elif a.cmd == 'baud':
        for g in gws:
            for ev in g.cmd('baud %d' % a.rate, lambda e: e.get('ev') == 'gw', 3):
                show(ev)
    elif a.cmd == 'bind':
        tid = tag_id(a.tag)
        g = on_tag(gws, tid)
        for old, prod in list(db['bindings'].items()):
            if prod == a.product and old != tid:
                del db['bindings'][old]                       # a product sits on one tag; re-binding moves it (test 30)
        db['bindings'][tid] = a.product
        save_db(a.db, db)
        show({'ev': 'bound', 'id': tid, 'product': a.product, 'gw': g.info.get('gw'), 'aisle': g.info.get('aisle'), 'side': g.info.get('side')})
        if a.product in db['prices']:
            g.cmd('text %s %s' % (tid, db['prices'][a.product]), lambda e: e.get('ev') in ('ack', 'timeout'), 3)
    elif a.cmd == 'price':
        tags = [t for t, p in db['bindings'].items() if p == a.product]
        if not tags:
            sys.exit('product %s is not bound to a tag (use bind first)' % a.product)
        db['prices'][a.product] = a.price
        save_db(a.db, db)
        for tid in tags:
            for ev in on_tag(gws, tid).cmd('text %s %s' % (tid, a.price), lambda e: e.get('ev') in ('ack', 'timeout'), 3):
                show(dict(ev, product=a.product))
    print('log: ' + log.path, file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())
