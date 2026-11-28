#!/usr/bin/env python3
"""Post-merge QA: stats, leftovers, suspicious rows, glossary drift."""
import csv, os, re, sys, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CYR = re.compile(r'[А-Яа-яЁё]')
LAT = re.compile(r'[A-Za-z][A-Za-z\'\-]+')

# deliberately kept short fragments
ALLOW = {'T', 'H', 'I', 'W', 'Y', 's', 'c', 'e', 'h', 'l', 'p', 'st', 'nd', 'rd', 'th'}

def main():
    rows = list(csv.DictReader(open(os.path.join(ROOT, 'strings_all.csv'), encoding='utf-8-sig')))
    st = collections.Counter(r['status'] for r in rows)
    print('status:', dict(st))
    print('translated:', sum(1 for r in rows if r['translation']), '/', len(rows))
    latin = collections.Counter()
    no_cyr = []
    ratio_bad = []
    for i, r in enumerate(rows, 1):
        t, s = r['translation'], r['source_text']
        if not t:
            continue
        if sum(ch.isalpha() for ch in s) >= 2 and not CYR.search(t):
            no_cyr.append((i, s, t))
        for w in LAT.findall(t):
            if w not in ALLOW:
                latin[w] += 1
        n = int(r['source_chars'])
        if n >= 8 and (len(t) > n * 1.45 or len(t) < n * 0.4):
            ratio_bad.append((i, n, len(t), s, t))
    print('rows without Cyrillic:', len(no_cyr))
    for x in no_cyr[:10]:
        print('  ', x)
    print('top Latin leftovers:', latin.most_common(20))
    print('length outliers:', len(ratio_bad))
    for x in ratio_bad[:10]:
        print('  ', x)
    # glossary drift checks
    variants = {
        'Драй': ['Драдж', 'Драйдж', 'Дрэй', 'Драи'],
        'Атас': ['Атас', 'Аташ'],
        'Теакуэцль': ['Теакетцль', 'Теакуецль', 'Тиакуэцль'],
        'Тектуктитлай': ['Тектуктитлай', 'Тектуктитлай'],
        'Даголар': ['Даголар', 'Даголлар'],
        'А\'Посс': ['А\'Посс', 'АПосс', 'Апоss'],
    }
    txt = '\n'.join(r['translation'] for r in rows)
    for good, bads in variants.items():
        for b in bads:
            if b == good:
                continue
            c = txt.count(b)
            if c:
                print(f'glossary drift: {good!r} vs {b!r}: {c}')
    # review file
    with open(os.path.join(ROOT, 'work', 'review.tsv'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('id\tchunk\tsource_chars\tsource_text\ttranslation\tstatus\tnotes\n')
        for i, r in enumerate(rows, 1):
            if r['status'] in ('review', 'todo'):
                f.write(f"{i}\t{r['chunk']}\t{r['source_chars']}\t{r['source_text']}\t{r['translation']}\t{r['status']}\t{r['notes']}\n")

if __name__ == '__main__':
    main()
