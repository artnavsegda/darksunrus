#!/usr/bin/env python3
"""Dark Sun: Shattered Lands — Russian localization patch.

Applies block diffs for the GFF data and in-place edits for DSUN.EXE to a
retail/GOG 1.10 install. Originals are backed up in darksun-ru-backup/.

Usage:
  python3 apply.py "/path/to/GOG Games/Dark Sun"
  python3 apply.py "/path/to/GOG Games/Dark Sun" --unapply
  python3 apply.py "/path/to/GOG Games/Dark Sun" --verify
"""
import argparse
import hashlib
import json
import shutil
from pathlib import Path

from simplediff import apply_patch

ROOT = Path(__file__).resolve().parent
MANIFEST = json.loads((ROOT / 'manifest.json').read_text(encoding='utf-8'))
BACKUP = 'darksun-ru-backup'
JOURNAL = 'darksun-ru-applied.json'


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def apply_exe(target, entry):
    data = bytearray(target.read_bytes())
    edits = json.loads((ROOT / 'data' / entry['edits']).read_text())
    for off, expect_hex, replace_hex in edits:
        expect = bytes.fromhex(expect_hex)
        replace = bytes.fromhex(replace_hex)
        if data[off:off + len(expect)] != expect:
            raise SystemExit(f'{target.name}: fingerprint mismatch at {off:#x}')
        data[off:off + len(replace)] = replace
    target.write_bytes(data)


def verify_install(install):
    for name, entry in MANIFEST['files'].items():
        p = install / name
        if not p.is_file():
            raise SystemExit(f'missing {name}')
        got = sha(p)
        if got != entry['sha256']:
            if got == entry['patched_sha256']:
                raise SystemExit(f'{name}: already patched')
            raise SystemExit(f'{name}: wrong or damaged file\n  expected {entry["sha256"]}\n  got      {got}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('install')
    ap.add_argument('--unapply', action='store_true')
    ap.add_argument('--verify', action='store_true')
    args = ap.parse_args()
    install = Path(args.install)
    if not install.is_dir():
        raise SystemExit(f'not a directory: {install}')
    journal = install / JOURNAL
    backup = install / BACKUP

    if args.unapply:
        if not journal.is_file():
            raise SystemExit('no patch journal: nothing to unapply')
        for name in MANIFEST['files']:
            src = backup / name
            if src.is_file():
                shutil.copyfile(src, install / name)
        shutil.rmtree(backup, ignore_errors=True)
        journal.unlink()
        print('restored the original files')
        return

    if args.verify:
        for name, entry in MANIFEST['files'].items():
            got = sha(install / name)
            state = 'patched' if got == entry['patched_sha256'] else 'original' if got == entry['sha256'] else 'unknown'
            print(f'{name}: {state}')
        return

    if journal.is_file():
        raise SystemExit('already applied (or an interrupted apply); run --unapply first')
    verify_install(install)

    backup.mkdir(exist_ok=True)
    for name in MANIFEST['files']:
        shutil.copyfile(install / name, backup / name)

    for name, entry in MANIFEST['files'].items():
        target = install / name
        if name == 'DSUN.EXE':
            apply_exe(target, entry)
        else:
            patch = (ROOT / 'data' / entry['patch']).read_bytes()
            target.write_bytes(apply_patch(target.read_bytes(), patch))
        got = sha(target)
        if got != entry['patched_sha256']:
            raise SystemExit(f'{name}: patched hash differs (expected {entry["patched_sha256"]}, got {got})')
        print(f'{name}: ok')

    journal.write_text(json.dumps({'applied': list(MANIFEST['files'])}, indent=2))
    print('Russian localization applied. Run apply.py --unapply to revert.')


if __name__ == '__main__':
    main()
