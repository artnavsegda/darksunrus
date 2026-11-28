#!/usr/bin/env python3
"""Merge slice outputs into strings_all.{csv,tsv,json} and batch_001 csv.

Usage: python3 work/merge.py [--dry-run]
Only rows with a translation get status done/review; the rest stay todo.
"""
import csv, json, os, re, sys, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'work', 'out')
CYR = re.compile(r'[А-Яа-яЁё]')

def load_translations():
    tr = {}
    for name in sorted(os.listdir(OUT)):
        if not (name.startswith('slice_') and name.endswith('.tsv')):
            continue
        with open(os.path.join(OUT, name), encoding='utf-8') as f:
            for line in f:
                line = line.rstrip('\n').rstrip('\r')
                if not line or '\t' not in line:
                    continue
                i, t = line.split('\t', 1)
                if i.strip().isdigit():
                    tr[int(i)] = t
    return tr

TERM_FIX = {
    'Селгор': 'Целгор',
    'Теакетцль': 'Теакуэцль',
    'Тектуктитлай': 'Тектуктитлай',
    'Драдж': 'Драй',
    'Драйдж': 'Драй',
    'Дрэй': 'Драй',
    'АПосс': "А'Посс",
}

def normalize_terms(t):
    for bad, good in TERM_FIX.items():
        t = t.replace(bad, good)
    return t

def harmonize(rows, tr):
    """Make repeated menu options / complete sentences use one translation."""
    groups = collections.defaultdict(list)
    for idx, row in enumerate(rows, 1):
        t = tr.get(idx)
        if not t:
            continue
        src = row['source_text']
        if row['op'] == '':
            groups[('opt', src)].append((idx, t))
        elif row['op'] in ('PRINT_STRING', 'STRING_COPY'):
            stripped = src.strip()
            if len(stripped) >= 12 and stripped[-1] in '.!?':
                groups[('sent', stripped)].append((idx, t))
    changed = 0
    for key, items in groups.items():
        if len(items) < 2:
            continue
        cnt = collections.Counter(t for _, t in items)
        best, n = cnt.most_common(1)[0]
        # only harmonize when there is a clear winner
        if n < 2:
            continue
        for idx, t in items:
            if t != best:
                tr[idx] = best
                changed += 1
    return changed

def status_for(row, t):
    src = row['source_text']
    n = int(row['source_chars'])
    letters = sum(ch.isalpha() for ch in src)
    if not t:
        return 'todo', ''
    if src.strip() in ('END', 'CLOSE', 'nada'):
        return 'skip', 'engine token'
    if letters == 0:
        return ('skip', '') if t == src else ('done', '')
    ratio = len(t) / max(1, n)
    if not CYR.search(t):
        if not t.strip(' .,;:!?—-\'"«»()'):
            return 'done', 'punctuation spacer'
        return 'review', 'no cyrillic'
    note = ''
    if len(t) > n and (len(t) - n >= 3 or ratio > 1.12):
        note = f'overflow +{len(t)-n}'
    elif len(t) < n - 3 and ratio < 0.75:
        note = f'short {len(t)-n}'
    return 'done', note

def main():
    dry = '--dry-run' in sys.argv
    csv_path = os.path.join(ROOT, 'strings_all.csv')
    with open(csv_path, encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    tr = {i: normalize_terms(t) for i, t in load_translations().items()}
    n_harm = harmonize(rows, tr)
    counts = collections.Counter()
    for idx, row in enumerate(rows, 1):
        t = tr.get(idx, '')
        st, note = status_for(row, t)
        row['translation'] = t
        row['status'] = st
        row['notes'] = note
        counts[st] += 1
    if not dry:
        fields = ['kind', 'chunk', 'addr', 'op', 'source_chars', 'source_text', 'translation', 'status', 'notes']
        with open(csv_path, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=fields, lineterminator='\r\n')
            w.writeheader(); w.writerows(rows)
        with open(os.path.join(ROOT, 'strings_all.tsv'), 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=fields, delimiter='\t', lineterminator='\r\n')
            w.writeheader(); w.writerows(rows)
        json_keys = ['kind', 'chunk', 'addr', 'op', 'source_text', 'source_chars', 'translation', 'status', 'notes']
        json_rows = []
        for r in rows:
            item = {}
            for k in json_keys:
                v = r[k]
                item[k] = int(v) if k in ('chunk', 'source_chars') and str(v).lstrip('-').isdigit() else v
            json_rows.append(item)
        with open(os.path.join(ROOT, 'strings_all.json'), 'w', encoding='utf-8') as f:
            json.dump(json_rows, f, ensure_ascii=False, indent=1)
        # batch 1 = first 731 rows
        with open(os.path.join(ROOT, 'batch_001_GPL_001-010.csv'), 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=fields, lineterminator='\r\n')
            w.writeheader(); w.writerows(rows[:731])
    # translation memory: unique source -> most frequent translation
    tm = collections.defaultdict(collections.Counter)
    for idx, row in enumerate(rows, 1):
        if row['translation']:
            tm[row['source_text']][row['translation']] += 1
    with open(os.path.join(ROOT, 'work', 'translation_memory.tsv'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('source_text\ttranslation\tcount\n')
        for s, c in tm.items():
            t, n = c.most_common(1)[0]
            f.write(f'{s}\t{t}\t{n}\n')
    print('rows', len(rows), 'translated', sum(1 for r in rows if r['translation']))
    print('status', dict(counts))
    print('harmonized duplicate lines:', n_harm)
    print('dry-run' if dry else 'written: strings_all.csv/.tsv/.json, batch_001, work/translation_memory.tsv')

if __name__ == '__main__':
    main()
