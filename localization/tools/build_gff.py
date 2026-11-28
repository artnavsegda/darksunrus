#!/usr/bin/env python3
"""Build a patched GPLDATA.GFF from the translation worksheet.

Usage:
  python3 work/build_gff.py --chunks 1 2 3 --out /path/GPLDATA.GFF [--gff original.GFF]

Pipeline per chunk:
  gpl-disasm JSON  ->  replace string literals with encoded Russian  ->
  ru_transform (relocates jumps/menus/local calls)  ->  new chunk bytes.

Cross-chunk `gpl global sub` call sites (in both GPL and MAS chunks) are
retargeted through the old->new offset map of every edited chunk.
"""
import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OPENDS = os.environ.get(
    'OPENDS', '/private/var/folders/cv/ht8zn78x64513cp1txycczb80000gn/T/opencode/repos/opends')
RU_TRANSFORM = os.environ.get(
    'RU_TRANSFORM', os.path.join(OPENDS, 'target', 'release', 'examples', 'ru_transform'))
GFF_CAT = os.environ.get('GFF_CAT', os.path.join(OPENDS, 'target', 'release', 'gff-cat'))
DISASM_DIR = os.environ.get(
    'DARKSUN_DISASM', '/private/var/folders/cv/ht8zn78x64513cp1txycczb80000gn/T/opencode/disasm_all')

# cyrillic_rules.txt: game glyph code -> Cyrillic display character
GLYPH_TO_RU = {
    'A': 'А', 'a': 'а', 'B': 'Б', 'b': 'б', 'C': 'В', 'c': 'в',
    'D': 'Г', 'd': 'г', 'E': 'Д', 'e': 'д', 'F': 'Е', 'f': 'е',
    'G': 'Ё', 'g': 'ё', 'H': 'Ж', 'h': 'ж', 'I': 'З', 'i': 'з',
    'J': 'И', 'j': 'и', 'K': 'Й', 'k': 'й', 'L': 'К', 'l': 'к',
    'M': 'Л', 'm': 'л', 'N': 'М', 'n': 'м', 'O': 'Н', 'o': 'н',
    'P': 'О', 'p': 'о', 'Q': 'П', 'q': 'п', 'R': 'Р', 'r': 'р',
    'S': 'С', 's': 'с', 'T': 'Т', 't': 'т', 'U': 'У', 'u': 'у',
    'V': 'Ф', 'v': 'ф', 'W': 'Х', 'w': 'х', 'X': 'Ц', 'x': 'ц',
    'Y': 'Ч', 'y': 'ч', 'Z': 'Ш', 'z': 'ш', '%': 'Щ', '}': 'щ',
    '[': 'Ъ', '~': 'ъ', ']': 'Ы', '@': 'ы', '^': 'Ь', '"': 'ь',
    '`': 'Э', '+': 'э', '{': 'Ю', '#': 'ю', '|': 'Я', '/': 'я',
}
RU_TO_GLYPH = {v: k for k, v in GLYPH_TO_RU.items()}
UNMAPPED = set()
PUNCT = {
    '—': '-', '–': '-', '―': '-',
    # The game glyph for the Cyrillic soft sign is ASCII '"', so real
    # quote marks must become the apostrophe glyph instead.
    '«': "'", '»': "'", '“': "'", '”': "'", '„': "'", '"': "'",
    '‘': "'", '’': "'", '‚': "'",
    '…': '...', '\u00a0': ' ', '•': '*', '·': '.',
}


def encode_ru(text):
    out = []
    for ch in text:
        if ch in RU_TO_GLYPH:
            out.append(RU_TO_GLYPH[ch])
        elif ch in PUNCT:
            out.append(PUNCT[ch])
        elif ch in '\r\n\t':
            out.append(ch)
        elif ord(ch) < 128:
            out.append(ch)
        else:
            UNMAPPED.add(ch)
            out.append('?')
    return ''.join(out)


def decode_glyphs(text):
    return ''.join(GLYPH_TO_RU.get(ch, ch) for ch in text)


def load_translations(keys):
    """(kind, chunk) -> {source_text: [translations in corpus order]}.

    The worksheet keeps one row per occurrence, in code order for repeated
    strings. A plain text->translation dict would collapse context-dependent
    variants (e.g. 'her' -> 'её'/'свою'), so keep the ordered list.
    """
    path = os.path.join(ROOT, 'strings_all.csv')
    res = {k: {} for k in keys}
    with open(path, encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            key = (row['kind'], int(row['chunk']))
            if key not in res or not row['translation']:
                continue
            res[key].setdefault(row['source_text'], []).append(row['translation'])
    # Strings the extraction skipped (tabs in the TSV source text).
    extra_path = os.path.join(ROOT, 'work', 'extra_strings.json')
    if os.path.exists(extra_path):
        for item in json.load(open(extra_path, encoding='utf-8')):
            key = ('GPL', int(item['chunk']))
            if key in res:
                res[key].setdefault(item['source'], []).append(item['translation'])
    return res


def chunk_json(kind, cid):
    return os.path.join(DISASM_DIR, f'{kind}-{cid}.json')


def build_plan(key, translations):
    data = json.load(open(chunk_json(*key), encoding='utf-8'))
    strings = []
    missing = set()
    used = {}
    for ins in data['instructions']:
        for pi, param in enumerate(ins['params']):
            for ei, expr in enumerate(param):
                if expr.get('kind') != 'immediate_string':
                    continue
                src = expr['value']
                variants = translations.get(src)
                if not variants:
                    missing.add(src)
                    continue
                k = used.get(src, 0)
                tr = variants[k] if k < len(variants) else variants[-1]
                used[src] = k + 1
                enc = encode_ru(tr)
                if enc != src:
                    strings.append({
                        'offset': ins['offset'], 'param': pi, 'expr': ei,
                        'value': enc,
                    })
    return data, strings, missing


def run_transform(key, strings, targets, tmp, tag=''):
    kind, cid = key
    chunk = chunk_json(kind, cid)
    plan = {'strings': strings, 'targets': targets}
    plan_path = os.path.join(tmp, f'plan-{kind}-{cid}{tag}.json')
    out_path = os.path.join(tmp, f'{kind}-{cid}{tag}.bin')
    map_path = os.path.join(tmp, f'map-{kind}-{cid}{tag}.json')
    json.dump(plan, open(plan_path, 'w', encoding='utf-8'), ensure_ascii=False)
    r = subprocess.run([RU_TRANSFORM, chunk, plan_path, out_path, map_path],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f'ru_transform failed on {kind} {cid}:\n{r.stderr}')
    msg = r.stderr.strip().splitlines()[-1] if r.stderr.strip() else ''
    print(f'  {kind} {cid}{tag}: {msg}')
    return out_path, map_path


def all_chunk_keys():
    keys = []
    for name in os.listdir(DISASM_DIR):
        if not name.endswith('.json'):
            continue
        base = name[:-5]
        kind, cid = base.split('-')
        keys.append((kind, int(cid)))
    return sorted(keys)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--chunks', type=int, nargs='+', required=True)
    ap.add_argument('--gff',
                    default=os.environ.get('DARKSUN_GFF',
                                           '/Users/artnavsegda/Downloads/Dark_Sun/GPLDATA.GFF'))
    ap.add_argument('--out', required=True)
    ap.add_argument('--keep', help='keep temp dir with plans/maps')
    args = ap.parse_args()

    edited = {('GPL', c) for c in args.chunks}
    # include MAS chunks that have translations in the worksheet
    mas_keys = {('MAS', 99)}
    tr = load_translations(edited | mas_keys)
    edited |= {k for k, v in tr.items() if v}
    if args.keep:
        os.makedirs(args.keep, exist_ok=True)
        tmp = args.keep
    else:
        tmp = tempfile.mkdtemp(prefix='ru-build-')

    print('Phase A: replace strings')
    plans = {}
    maps = {}
    bins = {}
    for key in sorted(edited):
        kind, cid = key
        data, strings, missing = build_plan(key, tr[key])
        if missing:
            print(f'  {kind} {cid}: {len(missing)} untranslated strings left as-is')
        plans[key] = strings
        out, map_path = run_transform(key, strings, [], tmp)
        bins[key] = out
        maps[key] = json.load(open(map_path))

    offset_maps = {key: {int(a): int(b) for a, b in m} for key, m in maps.items()}

    print('Cross-chunk callers:')
    keys = all_chunk_keys()
    targets = {key: [] for key in keys}
    for key in keys:
        kind, cid = key
        data = json.load(open(chunk_json(kind, cid), encoding='utf-8'))
        for ins in data['instructions']:
            if ins['opcode'] != 0x14:
                continue
            tgt_file = ins['params'][1][0].get('value')
            target_key = ('GPL', tgt_file)
            if ('GPL', tgt_file) not in edited:
                continue
            old = ins['params'][0][0].get('value')
            new = offset_maps[target_key].get(old)
            if new is None:
                print(f'  ! call {kind} {cid}@{ins["offset"]:#x} -> GPL {tgt_file}:{old:#x} not found')
                continue
            if new == old:
                continue
            call_off = ins['offset']
            if key in offset_maps:
                call_off = offset_maps[key].get(call_off, call_off)
            targets[key].append({
                'offset': call_off, 'param': 0, 'expr': 0, 'value': new,
            })
            print(f'  {kind} {cid}:{ins["offset"]:#x} -> GPL {tgt_file}: {old:#x} => {new:#x}')

        # Trigger registration opcodes store a handler offset in the
        # *target* GPL chunk, not the caller's chunk.
        TRIGGERS = {
            0x65: (0, 1), 0x66: (0, 1), 0x6C: (0, 1), 0x6D: (0, 1),
            0x6E: (0, 1), 0x6F: (0, 1), 0x70: (2, 3), 0x1B: (0, 1),
            0x1C: (0, 1),
            0x68: (2, 3), 0x69: (2, 3),
            0x6A: (4, 5), 0x6B: (4, 5),
        }
        for ins in data['instructions']:
            pair = TRIGGERS.get(ins['opcode'])
            if not pair:
                continue
            hp, cp = pair
            try:
                old = ins['params'][hp][0].get('value')
                tgt_file = ins['params'][cp][0].get('value')
            except (IndexError, AttributeError):
                continue
            tm = offset_maps.get(('GPL', tgt_file))
            if not tm:
                continue
            new = tm.get(old)
            if new is None:
                print(f'  ! trigger {kind} {cid}@{ins["offset"]:#x} -> GPL {tgt_file}:{old:#x} not found')
                continue
            if new == old:
                continue
            call_off = ins['offset']
            if key in offset_maps:
                call_off = offset_maps[key].get(call_off, call_off)
            targets[key].append({
                'offset': call_off, 'param': hp, 'expr': 0, 'value': new,
            })
            print(f'  trigger {kind} {cid}:{ins["offset"]:#x} -> GPL {tgt_file}: {old:#x} => {new:#x}')

    print('Phase B: apply cross-chunk targets')
    rebuild = sorted(edited | {k for k, t in targets.items() if t})
    for key in rebuild:
        strings = plans.get(key, [])
        if not strings and not targets[key]:
            continue
        out, _ = run_transform(key, strings, targets[key], tmp, tag='-final')
        bins[key] = out

    print('Writing GFF')
    cur = args.gff
    write_keys = sorted(bins)
    for i, key in enumerate(write_keys):
        kind, cid = key
        out = args.out if i == len(write_keys) - 1 else os.path.join(tmp, f'stage-{i}.GFF')
        r = subprocess.run(
            [GFF_CAT, 'replace', cur, kind, str(cid), bins[key], '-o', out],
            capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit(f'gff-cat failed on {kind} {cid}:\n{r.stderr}')
        cur = out
    if os.path.abspath(cur) != os.path.abspath(args.out):
        shutil.copyfile(cur, args.out)
    if UNMAPPED:
        print('Unmapped characters (kept as-is):', ''.join(sorted(UNMAPPED)))
    print('wrote', args.out)


if __name__ == '__main__':
    main()
