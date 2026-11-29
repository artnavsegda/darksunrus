#!/usr/bin/env python3
"""Install another author's game-text corpus as a yuan-ti localization module.

A corpus module is a folder under the engine's user localizations directory:

    <user>/localizations/<id>/
        locale.json      {"name": ..., "author": ..., "corpus": "GPLDATA.GFF"}
        GPLDATA.GFF      the user's own copy

The engine uses that file for the GPL/MAS scripts (dialogue, menus and the
script logic), while the rest of the game still comes from the install or a
mod. The corpus is never copied into this repository; the player supplies
their own file.

Usage:
  python3 localization/tools/install_corpus.py \
      --gff /path/to/GPLDATA.GFF --id translation \
      --name "Example translation" --author "Translator"

  # choose the destination explicitly
  python3 localization/tools/install_corpus.py ... --dest /path/to/localizations
"""
from __future__ import annotations

import argparse
import json
import platform
import shutil
import sys
from pathlib import Path

PUBLIC = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PUBLIC / 'src'))

from gff import GffFile  # noqa: E402

APP = 'Dark Sun Engine'


def user_localizations() -> Path:
    system = platform.system()
    if system == 'Darwin':
        return Path.home() / 'Library/Application Support/Godot/app_userdata' / APP / 'localizations'
    if system == 'Windows':
        import os
        return Path(os.environ.get('APPDATA', Path.home())) / 'Godot/app_userdata' / APP / 'localizations'
    return Path.home() / '.local/share/godot/app_userdata' / APP / 'localizations'


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--gff', type=Path, required=True, help='the corpus GPLDATA.GFF')
    ap.add_argument('--id', required=True, help='module id, e.g. translation')
    ap.add_argument('--name', required=True, help='name shown in Options')
    ap.add_argument('--author', default='', help='author shown in Options')
    ap.add_argument('--dest', type=Path, help='localizations folder (default: the engine user folder)')
    ap.add_argument('--force', action='store_true', help='replace an existing module')
    args = ap.parse_args()

    source = args.gff.expanduser()
    if not source.is_file():
        raise SystemExit(f'no such file: {source}')
    try:
        gff = GffFile.create(source.read_bytes())
    except Exception as e:
        raise SystemExit(f'{source} is not a readable GFF: {e}')
    counts = {tag: sum(1 for r in gff.describe_resources() if r.tag == tag) for tag in ('GPL ', 'MAS ')}
    if not counts['GPL ']:
        raise SystemExit(f'{source} has no GPL resources; is it GPLDATA.GFF?')

    root = (args.dest.expanduser() if args.dest else user_localizations())
    module = root / args.id
    if module.exists() and not args.force:
        raise SystemExit(f'{module} already exists; pass --force to replace it')
    module.mkdir(parents=True, exist_ok=True)

    shutil.copyfile(source, module / 'GPLDATA.GFF')
    manifest = {
        'id': args.id,
        'name': args.name,
        'author': args.author,
        'codec': 'auto',
        'corpus': 'GPLDATA.GFF',
    }
    (module / 'locale.json').write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    print(f'installed {args.name} ({args.id}) in {module}')
    print(f'  GPL {counts["GPL "]}, MAS {counts["MAS "]}')
    print('Start the game, open Options, choose the corpus under "Text corpus", then restart.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
