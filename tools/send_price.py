#!/usr/bin/env python3
"""Send a message to a shelf label over the USB-RS485 converter.

Usage:
  .venv/bin/python send_price.py 01 12.49
  .venv/bin/python send_price.py 01 SALE
  .venv/bin/python send_price.py 01 CLR
Optional: --port /dev/cu.usbserial-XXXX (auto-detected if omitted)
"""
import argparse, sys, time
import serial
from serial.tools import list_ports

def find_converter():
    skip = ("Bluetooth", "debug-console", "Soundbar", "usbmodem")  # usbmodem = the ESP32 itself
    ports = [p.device for p in list_ports.comports()
             if p.device.startswith("/dev/cu.") and not any(s in p.device for s in skip)]
    if len(ports) == 1:
        return ports[0]
    sys.exit(f"Could not pick the converter automatically. Found: {ports or 'nothing'}. Use --port.")

ap = argparse.ArgumentParser()
ap.add_argument("label_id")
ap.add_argument("value")
ap.add_argument("--port")
args = ap.parse_args()

port = args.port or find_converter()
msg = f"{args.label_id} {args.value}\n"
with serial.Serial(port, 9600, timeout=1) as s:
    time.sleep(0.1)
    s.reset_input_buffer()
    s.write(msg.encode())
    s.flush()
    reply = s.readline().decode(errors="replace").strip()
print(f"sent  -> {msg.strip()}   (via {port})")
print(f"reply <- {reply or '(no reply)'}")
