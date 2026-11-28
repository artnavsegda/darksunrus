#!/usr/bin/env python3
"""Validate translation slice outputs.

Usage: python3 work/validate.py [slice_01 ...]
Reads work/slices/slice_XX.tsv (expected) and work/out/slice_XX.tsv (actual).
Writes a summary to stdout and work/report.tsv.
"""
import csv, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLICES = os.path.join(ROOT, 'work', 'slices')
OUT = os.path.join(ROOT, 'work', 'out')
REPORT = os.path.join(ROOT, 'work', 'report.tsv')

CYR = re.compile(r'[А-Яа-яЁё]')
LAT = re.compile(r'[A-Za-z]')
# Latin fragments that are deliberately kept (word-splitting / name templates)
ALLOW_LATIN = {'T', 'H', 'I', 'W', 'Y', 's', 'c', 'e', 'h', 'l', 'p', 'st', 'nd', 'rd', 'th'}

def read_expected(sid):
    rows = []
    with open(os.path.join(SLICES, sid + '.tsv'), encoding='utf-8') as f:
        r = csv.DictReader(f, delimiter='\t')
        for row in r:
            rows.append(row)
    return rows

def read_actual(sid):
    path = os.path.join(OUT, sid + '.tsv')
    if not os.path.exists(path):
        return None, []
    got = {}
    problems = []
    with open(path, encoding='utf-8') as f:
        for ln, line in enumerate(f, 1):
            line = line.rstrip('\n').rstrip('\r')
            if not line.strip():
                continue
            if '\t' not in line:
                problems.append((ln, 'no-tab', line[:80]))
                continue
            i, t = line.split('\t', 1)
            i = i.strip()
            if not i.isdigit():
                problems.append((ln, 'bad-id', line[:80]))
                continue
            if i in got:
                problems.append((ln, 'dup-id', i))
            got[i] = t
    return got, problems

def check(row, t):
    flags = []
    src = row['source_text']
    n = int(row['source_chars'])
    if not t:
        return ['empty']
    if '\t' in t or '\n' in t or '\r' in t:
        flags.append('tab-or-newline')
    if len(t) - len(t.lstrip(' ')) != len(src) - len(src.lstrip(' ')):
        flags.append('lead-space')
    if bool(src.endswith(' ')) != bool(t.endswith(' ')):
        flags.append('trail-space')
    letters = sum(ch.isalpha() for ch in src)
    if letters >= 2 and not CYR.search(t):
        flags.append('no-cyrillic')
    if letters >= 3 and LAT.search(t):
        # allow the deliberately kept single-letter fragments only
        words = re.findall(r"[A-Za-z][A-Za-z'\-]*", t)
        bad = [w for w in words if w not in ALLOW_LATIN]
        if bad:
            flags.append('latin:' + ','.join(sorted(set(bad))[:4]))
    if letters >= 3 and t.strip() == src.strip():
        flags.append('untranslated')
    if letters >= 3:
        ratio = len(t) / max(1, n)
        if ratio > 2.0:
            flags.append(f'long:{ratio:.2f}')
        elif ratio < 0.4:
            flags.append(f'short:{ratio:.2f}')
    return flags

def main():
    sids = sys.argv[1:]
    if not sids:
        sids = sorted(x[:-4] for x in os.listdir(SLICES) if x.endswith('.tsv'))
    allflags = []
    totals = {'rows': 0, 'ok': 0, 'missing': 0, 'flagged': 0}
    for sid in sids:
        exp = read_expected(sid)
        got, probs = read_actual(sid)
        if got is None:
            print(f'{sid}: MISSING output ({len(exp)} rows)')
            totals['missing'] += len(exp)
            totals['rows'] += len(exp)
            continue
        missing = [r['id'] for r in exp if r['id'] not in got]
        extra = [i for i in got if i not in {r['id'] for r in exp}]
        bad = 0
        for r in exp:
            i = r['id']
            t = got.get(i, '')
            if i not in got:
                continue
            fl = check(r, t)
            if fl:
                bad += 1
                allflags.append((sid, i, r['chunk'], r['op'], r['source_chars'], r['source_text'], t, ','.join(fl)))
        totals['rows'] += len(exp)
        totals['missing'] += len(missing)
        totals['flagged'] += bad
        totals['ok'] += len(exp) - len(missing) - bad
        print(f'{sid}: {len(exp)} rows, out={len(got)}, missing={len(missing)}, flagged={bad}'
              + (f', extra={len(extra)}' if extra else '')
              + (f', parse-problems={len(probs)}' if probs else ''))
        for p in probs[:5]:
            print('   parse:', p)
        if missing[:8]:
            print('   missing ids:', ', '.join(missing[:8]) + (' ...' if len(missing) > 8 else ''))
    with open(REPORT, 'w', encoding='utf-8', newline='\n') as f:
        f.write('slice\tid\tchunk\top\tsource_chars\tsource_text\ttranslation\tflags\n')
        for row in allflags:
            f.write('\t'.join(str(x).replace('\t', ' ') for x in row) + '\n')
    print('\nTOTAL:', totals)
    print('report:', REPORT)

if __name__ == '__main__':
    main()
