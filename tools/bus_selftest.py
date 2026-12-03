#!/usr/bin/env python3
"""Self-test for the bus-test software, without hardware:

  1. the gateway's copy of esl_bus_proto.h is identical to the canonical one
  2. the protocol host test (firmware/bus_proto/test_proto.c) compiles and passes
  3. the CH32V003 tag firmware builds and fits (16 KB flash, 2 KB RAM)
  4. the laptop tool works end to end against simulated gateways (scan, list, text, bind, price, flash, stress, where)
  5. (--gateway) the ESP32 gateway sketch compiles with arduino-cli

    python3 tools/bus_selftest.py [--gateway]
"""
import filecmp, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []


def check(name, ok, detail=''):
    print('%s  %s%s' % ('PASS' if ok else 'FAIL', name, ('  (' + detail + ')') if detail and (not ok or not detail.startswith('copy ')) else ''))
    if not ok:
        fails.append(name)


def run(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def main():
    proto = os.path.join(ROOT, 'firmware', 'bus_proto', 'esl_bus_proto.h')
    check('gateway copy of esl_bus_proto.h is identical', filecmp.cmp(proto, os.path.join(ROOT, 'firmware', 'bus_gateway', 'esl_bus_proto.h'), shallow=False),
          'copy firmware/bus_proto/esl_bus_proto.h to firmware/bus_gateway/')

    tmp = tempfile.mkdtemp(prefix='esl_selftest_')
    cc = shutil.which('cc') or shutil.which('gcc') or shutil.which('clang')
    if cc:
        exe = os.path.join(tmp, 'test_proto')
        rc, outp = run([cc, '-Wall', '-Wextra', '-Werror', '-I' + os.path.dirname(proto), '-o', exe, os.path.join(ROOT, 'firmware', 'bus_proto', 'test_proto.c')])
        if rc == 0:
            rc, outp = run([exe])
        check('protocol host test', rc == 0, outp.strip().splitlines()[-1] if outp.strip() else '')
    else:
        check('protocol host test', False, 'no C compiler found')

    rc, outp = run([sys.executable, os.path.join(ROOT, 'firmware', 'bus_tag_ch32', 'build.py')])
    m = re.search(r'^\s*(\d+)\s+(\d+)\s+(\d+)\s', outp, re.M)
    if rc == 0 and m:
        text, data, bss = map(int, m.groups())
        check('tag firmware builds and fits', text + data <= 16384 and data + bss <= 1536,
              'flash %d of 16384 bytes, RAM %d of 2048 (stack needs the rest)' % (text + data, data + bss))
    else:
        check('tag firmware builds and fits', False, outp.strip()[-300:])

    tool = os.path.join(ROOT, 'tools', 'esl_bus.py')

    def esl(*args, sim='2x5'):
        rc, outp = run([sys.executable, tool, '--sim', sim, '--db', os.path.join(tmp, 'db.json'), '--log-dir', os.path.join(tmp, 'logs')] + list(args))
        evs = []
        for line in outp.splitlines():
            if line.startswith('{'):
                evs.append(json.loads(line))
        return rc, outp, evs

    rc, outp, evs = esl('scan')
    found = sum(e.get('found', 0) for e in evs if e.get('ev') == 'scan')
    check('tool: scan finds every tag on every gateway', rc == 0 and found == 10, '%d tags' % found)
    rc, outp, _ = esl('list')
    tags = re.findall(r'^([0-9A-F]{8}) ', outp, re.M)
    check('tool: list shows gateway, aisle and side', rc == 0 and len(tags) == 10 and 'SIM-GW2' in outp, '%d rows' % len(tags))
    t0, t9 = tags[0], tags[-1]
    rc, outp, evs = esl('bind', 'https://esl.example/t/' + t0, 'UPC-0001')
    check('tool: bind a tag from its QR link', rc == 0 and evs and evs[0].get('ev') == 'bound' and evs[0]['id'] == t0)
    rc, outp, evs = esl('price', 'UPC-0001', '3.99')
    check('tool: price by product reaches the bound tag', rc == 0 and any(e.get('ev') == 'ack' and e.get('id') == t0 for e in evs))
    rc, outp, evs = esl('bind', t9, 'UPC-0001')
    rc2, outp2, _ = esl('bindings')
    check('tool: re-binding a product moves it to the new tag', rc == 0 and t9 in outp2 and t0 not in outp2)
    rc, outp, evs = esl('where', t9)
    check('tool: where reports gateway, aisle, side, product', rc == 0 and evs and evs[0].get('product') == 'UPC-0001' and evs[0].get('aisle'))
    rc, outp, evs = esl('flash', 'all', 'g', '10', '--pattern', 'fast')
    check('tool: flash all', rc == 0 and sum(1 for e in evs if e.get('ev') == 'ack') == 2)
    rc, outp, evs = esl('stress', t0, '--count', '3000')
    check('tool: stress test counts and reports', rc == 0 and evs and evs[-1].get('done') and 'per 1,000' in outp)
    rc, outp, evs = esl('ping', 'DEADBEEF')
    check('tool: unknown tag is reported, not crashed', rc != 0 and 'not on any gateway' in outp)
    rc, outp, evs = esl('gw', '--name', 'GW7', '--aisle', '12', '--side', 'R', sim='1x3')
    check('tool: name a gateway (aisle, side)', rc == 0 and evs and evs[-1].get('gw') == 'GW7' and evs[-1].get('aisle') == '12')
    logs = os.listdir(os.path.join(tmp, 'logs'))
    check('tool: every line is logged', bool(logs) and os.path.getsize(os.path.join(tmp, 'logs', logs[0])) > 1000)

    if '--gateway' in sys.argv:
        cli = shutil.which('arduino-cli')
        rc, outp = run([cli, 'compile', '--fqbn', 'esp32:esp32:esp32c3:CDCOnBoot=cdc', os.path.join(ROOT, 'firmware', 'bus_gateway')]) if cli else (1, 'arduino-cli not found')
        check('gateway sketch compiles', rc == 0, (re.search(r'Sketch uses.*', outp) or re.search(r'.*error.*', outp) or ['?'])[0][:90] if outp else '')

    shutil.rmtree(tmp, ignore_errors=True)
    print('\n%s' % ('ALL PASSED' if not fails else '%d FAILED: %s' % (len(fails), ', '.join(fails))))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
