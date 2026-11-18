import serial, sys, time
port = sys.argv[1] if len(sys.argv) > 1 else '/dev/cu.usbmodem21101'
while True:
    try:
        with serial.Serial(port, 115200, timeout=1) as s:
            buf = b''
            while True:
                buf += s.read(256)
                while b'\n' in buf:
                    line, buf = buf.split(b'\n', 1)
                    print(line.decode(errors='replace').rstrip(), flush=True)
    except Exception as e:
        print(f'[watch] port not available ({e.__class__.__name__}), retrying', flush=True)
        time.sleep(2)
