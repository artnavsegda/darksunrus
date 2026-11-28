#!/usr/bin/env python3
"""Collect missing / badly flagged rows into small retry slices.

Usage: python3 work/make_retry.py [--all-flags]
Writes work/retry/retry_XX.tsv and prints a summary.
"""
import csv, os, re, sys, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'work', 'out')
CYR = re.compile(r'[А-Яа-яЁё]')
ALLOW = {'T', 'H', 'I', 'W', 'Y', 's', 'c', 'e', 'h', 'l', 'p', 'st', 'nd', 'rd', 'th'}

def main():
    rows = list(csv.DictReader(open(os.path.join(ROOT, 'strings_all.csv'), encoding='utf-8-sig')))
    tr = {}
    for name in sorted(os.listdir(OUT)):
        if not name.endswith('.tsv'):
            continue
        for line in open(os.path.join(OUT, name), encoding='utf-8'):
            line = line.rstrip('\n').rstrip('\r')
            if line and '\t' in line:
                i, t = line.split('\t', 1)
                if i.strip().isdigit():
                    tr[int(i)] = t
    bad = []
    for idx, r in enumerate(rows, 1):
        t = tr.get(idx, '')
        src = r['source_text']
        letters = sum(ch.isalpha() for ch in src)
        reasons = []
        if not t:
            reasons.append('missing')
        elif src.strip() in ('END', 'CLOSE', 'nada'):
            pass
        elif not any(ch.isalpha() for ch in src):
            pass
        else:
            if letters >= 2 and not CYR.search(t):
                reasons.append('no-cyrillic')
            if len(t) - len(t.lstrip(' ')) != len(src) - len(src.lstrip(' ')):
                reasons.append('lead-space')
            if src.endswith(' ') != t.endswith(' '):
                reasons.append('trail-space')
            for w in re.findall(r"[A-Za-z][A-Za-z'\-]*", t):
                if w not in ALLOW:
                    reasons.append('latin')
                    break
            if letters >= 3 and t.strip() == src.strip():
                reasons.append('untranslated')
        if reasons:
            bad.append((idx, r, t, ','.join(reasons)))
    os.makedirs(os.path.join(ROOT, 'work', 'retry'), exist_ok=True)
    # clear old retry files
    for f in os.listdir(os.path.join(ROOT, 'work', 'retry')):
        if f.startswith('retry_') and f.endswith('.tsv'):
            os.remove(os.path.join(ROOT, 'work', 'retry', f))
    batches = [bad[i:i + 120] for i in range(0, len(bad), 120)]
    for n, b in enumerate(batches, 1):
        with open(os.path.join(ROOT, 'work', 'retry', f'retry_{n:02d}.tsv'), 'w', encoding='utf-8', newline='\n') as f:
            f.write('id\tchunk\top\tsource_chars\tsource_text\treason\n')
            for idx, r, t, reason in b:
                f.write(f"{idx}\t{r['chunk']}\t{r['op']}\t{r['source_chars']}\t{r['source_text']}\t{reason}\n")
    print('rows needing retry:', len(bad), '->', len(batches), 'files')
    print('reasons:', collections.Counter(x[3].split(',')[0] for x in bad))

if __name__ == '__main__':
    main()
