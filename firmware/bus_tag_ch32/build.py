#!/usr/bin/env python3
"""Build the CH32V003 bus-test tag firmware: build/bus_tag.elf, .bin and .hex.

    python3 firmware/bus_tag_ch32/build.py            (Mac, Linux or Windows)
    python3 firmware/bus_tag_ch32/build.py --type lcd  (report tag type "LCD tag" instead of "dev board")

Compiler: any RISC-V GCC. If none is on PATH, the script uses the one that comes with the Arduino ESP32 core
(packages/esp32/tools/esp-rv32), which every machine that builds our ESP32 sketches already has. The firmware
links with -nostdlib (see rt.c), so the compiler needs no CH32-specific libraries.
"""
import argparse, glob, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROTO = os.path.join(HERE, '..', 'bus_proto')
BUILD = os.path.join(HERE, 'build')
NAMES = ('riscv-none-elf-', 'riscv64-unknown-elf-', 'riscv32-unknown-elf-', 'riscv64-elf-', 'riscv32-esp-elf-')
TYPES = {'devboard': '0x10', 'lcd': '0x11', 'epd': '0x12'}


def find_prefix():
    if os.environ.get('RISCV_PREFIX'):
        return os.environ['RISCV_PREFIX']
    exe = '.exe' if os.name == 'nt' else ''
    for n in NAMES:
        p = shutil.which(n + 'gcc' + exe)
        if p:
            return p[:-len('gcc' + exe)]
    homes = [os.path.expanduser('~/Library/Arduino15'), os.path.expanduser('~/.arduino15'),
             os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Arduino15')]
    for h in homes:
        hits = sorted(glob.glob(os.path.join(h, 'packages', 'esp32', 'tools', 'esp-rv32', '*', 'bin', 'riscv32-esp-elf-gcc' + exe)))
        if hits:
            return hits[-1][:-len('gcc' + exe)]
    sys.exit('No RISC-V GCC found. Install the Arduino ESP32 core (arduino-cli core install esp32:esp32) '
             'or a RISC-V GCC (e.g. xPack riscv-none-elf-gcc), or set RISCV_PREFIX.')


def run(cmd):
    r = subprocess.run(cmd)
    if r.returncode:
        sys.exit(r.returncode)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--type', choices=sorted(TYPES), default='devboard')
    a = ap.parse_args()
    pre = find_prefix()
    os.makedirs(BUILD, exist_ok=True)
    cflags = ['-march=rv32ec_zicsr', '-mabi=ilp32e', '-Os', '-g', '-ffreestanding', '-ffunction-sections', '-fdata-sections',
              '-fno-tree-loop-distribute-patterns', '-Wall', '-Wextra', '-Wno-unused-parameter',
              '-I' + PROTO, '-DTAG_TYPE=' + TYPES[a.type]]
    objs = []
    for src in ('startup.S', 'main.c', 'rt.c'):
        obj = os.path.join(BUILD, os.path.splitext(src)[0] + '.o')
        run([pre + 'gcc'] + cflags + ['-c', os.path.join(HERE, src), '-o', obj])
        objs.append(obj)
    elf = os.path.join(BUILD, 'bus_tag.elf')
    run([pre + 'gcc', '-march=rv32ec_zicsr', '-mabi=ilp32e', '-nostdlib', '-T', os.path.join(HERE, 'ch32v003.ld'),
         '-Wl,--gc-sections', '-Wl,-Map=' + os.path.join(BUILD, 'bus_tag.map')] + objs + ['-o', elf])
    run([pre + 'objcopy', '-O', 'binary', elf, os.path.join(BUILD, 'bus_tag.bin')])
    run([pre + 'objcopy', '-O', 'ihex', elf, os.path.join(BUILD, 'bus_tag.hex')])
    run([pre + 'size', elf])
    print('built %s (type %s) with %sgcc' % (os.path.relpath(elf), a.type, os.path.basename(pre)))


if __name__ == '__main__':
    main()
