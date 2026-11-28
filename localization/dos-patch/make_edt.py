#!/usr/bin/env python3
"""Convert localization/patch/data/DSUN.EXE.json to the DOS patcher's DSUN.EDT.

Usage:
  python3 make_edt.py [DSUN.EXE.json] [-o DSUN.EDT]
"""
import argparse
import json
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('edits', nargs='?',
                    default=str(HERE.parent / 'patch' / 'data' / 'DSUN.EXE.json'))
    ap.add_argument('-o', '--out', default=str(HERE / 'DSUN.EDT'))
    args = ap.parse_args()

    edits = json.loads(Path(args.edits).read_text())
    out = bytearray(b'EDT1' + struct.pack('<I', len(edits)))
    for off, expect_hex, replace_hex in edits:
        expect = bytes.fromhex(expect_hex)
        replace = bytes.fromhex(replace_hex)
        if not 0 < len(expect) < 256 or not 0 < len(replace) < 256:
            raise SystemExit(f'edit at {off:#x} is too long for EDT')
        out += struct.pack('<I', off) + bytes([len(expect)]) + expect
        out += bytes([len(replace)]) + replace
    Path(args.out).write_bytes(out)
    print(f'{len(edits)} edits, {len(out)} bytes -> {args.out}')


if __name__ == '__main__':
    main()
