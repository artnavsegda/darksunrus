#!/usr/bin/env python3
"""Final integrity check of the delivered files."""
import csv, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def main():
    ok = True
    with open(os.path.join(ROOT, 'strings_all.csv'), encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    print('CSV rows:', len(rows))
    if len(rows) != 14050:
        print('  ERROR: expected 14050'); ok = False
    raw = open(os.path.join(ROOT, 'strings_all.csv'), 'rb').read(3)
    print('CSV BOM:', raw == b'\xef\xbb\xbf')
    if raw != b'\xef\xbb\xbf':
        ok = False
    crlf = open(os.path.join(ROOT, 'strings_all.csv'), 'rb').read().count(b'\r\n')
    print('CSV CRLF lines:', crlf)
    translated = sum(1 for r in rows if r['translation'])
    print('translated:', translated, '/', len(rows))
    for st in ('done', 'review', 'skip', 'todo'):
        print(f'  {st}:', sum(1 for r in rows if r['status'] == st))
    # TSV equivalence
    with open(os.path.join(ROOT, 'strings_all.tsv'), encoding='utf-8-sig', newline='') as f:
        tsv = list(csv.DictReader(f, delimiter='\t'))
    print('TSV rows:', len(tsv), 'match:', len(tsv) == len(rows) and all(a == b for a, b in zip(rows, tsv)))
    if len(tsv) != len(rows):
        ok = False
    # JSON
    with open(os.path.join(ROOT, 'strings_all.json'), encoding='utf-8') as f:
        js = json.load(f)
    print('JSON rows:', len(js), 'match:', len(js) == len(rows))
    if len(js) != len(rows):
        ok = False
    if js:
        print('JSON first:', js[0])
        keys = list(js[0].keys())
        if keys != ['kind', 'chunk', 'addr', 'op', 'source_text', 'source_chars', 'translation', 'status', 'notes']:
            print('  ERROR: key order/structure changed:', keys); ok = False
        if not isinstance(js[0]['chunk'], int) or not isinstance(js[0]['source_chars'], int):
            print('  ERROR: chunk/source_chars not int'); ok = False
    # batch
    with open(os.path.join(ROOT, 'batch_001_GPL_001-010.csv'), encoding='utf-8-sig', newline='') as f:
        b = list(csv.DictReader(f))
    print('batch_001 rows:', len(b), 'match:', len(b) == 731)
    if len(b) != 731:
        ok = False
    # empty / whitespace-only source rows should stay untranslated
    weird = [(i, r['source_text'], r['translation']) for i, r in enumerate(rows, 1)
             if not r['source_text'].strip() and r['translation'] not in ('', r['source_text'])]
    print('whitespace-only rows translated:', len(weird))
    print('\nRESULT:', 'OK' if ok else 'PROBLEMS')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
