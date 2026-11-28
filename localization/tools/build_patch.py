#!/usr/bin/env python3
"""Build the shippable Russian patch: block diffs for the GFFs and in-place
edits for DSUN.EXE. Only changes are shipped; full game files never are.

Usage:
  DARKSUN_ORIG="/path/to/Dark Sun" \
  DARKSUN_POC="/path/to/patched copy" \
  python3 build_patch.py

  python3 build_patch.py --orig ORIG --poc POC --out localization/patch

`ORIG` is a clean GOG/retail 1.10 install; `POC` is the same install after
the translation was applied. `DSUN.EXE` must have exactly the same length in
both trees: the EXE is patched in place, never relocated.
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

from simplediff import make_patch

HERE = Path(__file__).resolve().parent
DEFAULT_OUT = HERE.parent / 'patch'
FALLBACK_ORIG = Path('/Users/artnavsegda/Downloads/Dark_Sun')
FALLBACK_POC = Path('/Users/artnavsegda/dosbox/DarkSunRU_poc')
GFFS = ['GPLDATA.GFF', 'RESOURCE.GFF', 'CINE.GFF', 'SEGOBJEX.GFF']


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def pick(cli_value, env_name, fallback):
    if cli_value:
        return Path(cli_value).expanduser()
    if os.environ.get(env_name):
        return Path(os.environ[env_name]).expanduser()
    return fallback


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--orig', help='clean GOG/retail 1.10 folder (env DARKSUN_ORIG)')
    ap.add_argument('--poc', help='patched copy of the same folder (env DARKSUN_POC)')
    ap.add_argument('--out', help='patch folder to write (default: localization/patch)')
    args = ap.parse_args()

    orig = pick(args.orig, 'DARKSUN_ORIG', FALLBACK_ORIG)
    poc = pick(args.poc, 'DARKSUN_POC', FALLBACK_POC)
    out = Path(args.out).expanduser() if args.out else DEFAULT_OUT

    for folder, label in ((orig, 'original'), (poc, 'patched')):
        if not (folder / 'DSUN.EXE').is_file():
            raise SystemExit(f'{label} folder has no DSUN.EXE: {folder}')
    if sha(orig / 'DSUN.EXE') == sha(poc / 'DSUN.EXE'):
        raise SystemExit('DSUN.EXE is identical in both folders; nothing to build')

    data = out / 'data'
    if data.exists():
        shutil.rmtree(data)
    data.mkdir(parents=True)
    manifest = {'game': 'ds1', 'base': 'GOG 1.10', 'name': 'Dark Sun RU', 'files': {}}

    for name in GFFS:
        o, p = orig / name, poc / name
        patch = make_patch(o.read_bytes(), p.read_bytes())
        (data / f'{name}.sdf').write_bytes(patch)
        manifest['files'][name] = {
            'sha256': sha(o),
            'patched_sha256': sha(p),
            'patch': f'{name}.sdf',
        }
        print(name, 'patch', len(patch), 'bytes')

    o = (orig / 'DSUN.EXE').read_bytes()
    p = (poc / 'DSUN.EXE').read_bytes()
    if len(o) != len(p):
        raise SystemExit(f'DSUN.EXE grew from {len(o)} to {len(p)} bytes; in-place edits only')
    edits = []
    i = 0
    while i < len(o):
        if o[i] == p[i]:
            i += 1
            continue
        j = i
        while j < len(o) and o[j] != p[j]:
            j += 1
        edits.append([i, o[i:j].hex(), p[i:j].hex()])
        i = j
    (data / 'DSUN.EXE.json').write_text(
        json.dumps(edits, separators=(',', ':')), encoding='utf-8')
    manifest['files']['DSUN.EXE'] = {
        'sha256': sha(orig / 'DSUN.EXE'),
        'patched_sha256': sha(poc / 'DSUN.EXE'),
        'edits': 'DSUN.EXE.json',
    }
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    shutil.copyfile(HERE / 'simplediff.py', out / 'simplediff.py')
    print('EXE edits', len(edits))
    print('written to', out)


if __name__ == '__main__':
    main()
