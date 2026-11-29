#!/usr/bin/env python3
"""Build and maintain the DS2 translation corpus.

The corpus is built from `ds2_strings.py` output, split into context-safe
slices, and merged back from the translators' `id<TAB>translation` files.

    python3 localization/tools/ds2_corpus.py build \
        --extract ../darksunprivate/extract/ds2 \
        --out ../darksunprivate/translation/ds2

    python3 localization/tools/ds2_corpus.py validate --dir ../darksunprivate/translation/ds2
    python3 localization/tools/ds2_corpus.py merge --dir ../darksunprivate/translation/ds2

The data written by `build` is game text: keep it in the private repository.
"""

from __future__ import annotations

import argparse
import collections
import csv
import json
import re
import sys
from pathlib import Path

CYR = re.compile(r"[А-Яа-яЁё]")
FORMAT = re.compile(r"%[-+ 0#]*\d*(?:\.\d+)?(?:l|h)?[A-Za-z]")
FIELDS = ["id", "kind", "ref", "addr", "source_chars", "source_text"]
ALL_FIELDS = [*FIELDS, "translation", "status", "notes"]
SKIP_TOKENS = {"END", "CLOSE", "nada"}


def load(extract: Path, name: str) -> list[dict]:
    path = extract / f"{name}.json"
    if not path.is_file():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def make_rows(extract: Path) -> list[dict]:
    rows: list[dict] = []

    def add(kind: str, source_id: str, ref: str, addr, text: str) -> None:
        text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\n", " ")
        rows.append({"id": source_id, "kind": kind, "ref": ref, "addr": addr,
                     "source_chars": len(text), "source_text": text})

    for d in load(extract, "dialogue"):
        add("dialogue", d["id"], d["script"], d["addr"], d["text"])
    for d in load(extract, "menus"):
        add("menu", d["id"], d["script"], d["addr"], d["text"])
    for d in load(extract, "spin"):
        add("spin_name", f"spin_name:{d['number']}", f"SPIN {d['number']}", d["number"], d["name"])
        add("spin_desc", f"spin_desc:{d['number']}", f"SPIN {d['number']}", d["number"], d["description"])
    for d in load(extract, "text"):
        add("text", f"text:{d['resource']}:{d['line']}", f"TEXT {d['resource']}", d["line"], d["text"])
    for d in load(extract, "names"):
        add(d["kind"], f"name:{d['resource']}:{d['offset']:04X}", f"ALL {d['resource']}", d["offset"], d["text"])
    for d in load(extract, "merr"):
        add("merr", f"merr:{d['number']}", "MERR", d["number"], d["text"])
    for d in load(extract, "regions"):
        add("region", f"region:{d['file']}:{d['number']}", d["file"], d["number"], d["text"])
    for d in load(extract, "ui"):
        add("ui", f"ui:{d['file']}:{d['offset']:05X}", d["file"], d["offset"], d["text"])
    return rows


def group_key(row: dict) -> tuple[str, str]:
    return row["kind"], row["ref"]


def make_slices(rows: list[dict], max_rows: int, max_chars: int) -> list[list[dict]]:
    groups: collections.OrderedDict[tuple[str, str], list[dict]] = collections.OrderedDict()
    for row in rows:
        groups.setdefault(group_key(row), []).append(row)
    slices: list[list[dict]] = []
    current: list[dict] = []
    chars = 0

    def flush() -> None:
        nonlocal current, chars
        if current:
            slices.append(current)
        current, chars = [], 0

    for group in groups.values():
        if len(group) > max_rows or sum(r["source_chars"] for r in group) > max_chars:
            # A single long script: split on run boundaries.
            for row in group:
                if current and (len(current) >= max_rows or chars + row["source_chars"] > max_chars):
                    flush()
                current.append(row)
                chars += row["source_chars"]
            continue
        if current and (len(current) + len(group) > max_rows or chars + sum(r["source_chars"] for r in group) > max_chars):
            flush()
        current.extend(group)
        chars += sum(r["source_chars"] for r in group)
    flush()
    return slices


def write_tsv(path: Path, rows: list[dict], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows({field: row[field] for field in fields} for row in rows)


def write_merged(out: Path, rows: list[dict]) -> None:
    write_tsv(out / "units.tsv", rows, FIELDS)
    write_tsv(out / "strings_all.tsv", rows, ALL_FIELDS)
    with (out / "strings_all.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=ALL_FIELDS, lineterminator="\r\n")
        writer.writeheader()
        writer.writerows(rows)
    with (out / "strings_all.json").open("w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
        f.write("\n")


def cmd_build(args: argparse.Namespace) -> int:
    rows = make_rows(args.extract)
    if not rows:
        raise SystemExit(f"{args.extract}: no ds2_strings.py output")
    ids = [row["id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise SystemExit("duplicate ids in the extracted corpus")
    for row in rows:
        row.update({"translation": "", "status": "todo", "notes": ""})
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    slices = make_slices(rows, args.rows, args.chars)
    (out / "slices").mkdir(exist_ok=True)
    (out / "out").mkdir(exist_ok=True)
    for old in (out / "slices").glob("slice_*.tsv"):
        old.unlink()
    for old in (out / "out").glob("slice_*.tsv"):
        old.unlink()
    manifest = []
    for number, chunk in enumerate(slices, 1):
        name = f"slice_{number:02d}.tsv"
        write_tsv(out / "slices" / name, chunk, FIELDS)
        (out / "out" / name).write_text("", encoding="utf-8")
        manifest.append({"slice": f"slice_{number:02d}", "rows": len(chunk),
                         "chars": sum(r["source_chars"] for r in chunk),
                         "kinds": sorted({r["kind"] for r in chunk}),
                         "first_id": chunk[0]["id"], "last_id": chunk[-1]["id"]})
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_merged(out, rows)
    (out / "translation_memory.tsv").write_text("source_text\ttranslation\tcount\n", encoding="utf-8")
    counts = collections.Counter(r["kind"] for r in rows)
    print(json.dumps({"rows": len(rows), "chars": sum(r["source_chars"] for r in rows),
                      "slices": len(slices), "kinds": dict(sorted(counts.items()))},
                     ensure_ascii=False, indent=2))
    return 0


def read_out(path: Path) -> dict[str, str]:
    translations: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        if "\t" not in line:
            continue
        key, text = line.split("\t", 1)
        translations[key.strip()] = text
    return translations


def status_for(row: dict, text: str) -> tuple[str, str]:
    source = row["source_text"]
    if not text:
        return "todo", ""
    if source.strip() in SKIP_TOKENS:
        return "skip", "engine token"
    if not any(c.isalpha() for c in source):
        return ("done", "punctuation spacer") if text == source else ("done", "")
    notes = []
    if not CYR.search(text) and any(c.isalpha() for c in source):
        notes.append("no cyrillic")
    source_chars = int(row["source_chars"])
    if len(text) > max(1, source_chars) * 1.35:
        notes.append(f"overflow +{len(text) - source_chars}")
    elif len(text) < source_chars * 0.6:
        notes.append(f"short {len(text) - source_chars}")
    if FORMAT.findall(source) != FORMAT.findall(text):
        notes.append("format differs")
    return ("review" if notes else "done"), ", ".join(notes)


def cmd_validate(args: argparse.Namespace) -> int:
    out = args.dir
    units = {r["id"]: r for r in csv.DictReader((out / "units.tsv").open(encoding="utf-8"), delimiter="\t")}
    problems = 0
    lines = []
    for slice_path in sorted((out / "out").glob("slice_*.tsv")):
        translations = read_out(slice_path)
        if len(translations) != sum(1 for line in slice_path.read_text(encoding="utf-8").splitlines() if "\t" in line):
            lines.append(f"{slice_path.name}: duplicate ids")
            problems += 1
        source_ids = {r["id"] for r in csv.DictReader((out / "slices" / slice_path.name).open(encoding="utf-8"), delimiter="\t")}
        missing = source_ids - translations.keys()
        extra = translations.keys() - source_ids
        flagged = 0
        for key, text in translations.items():
            row = units.get(key)
            if row is None:
                continue
            if "\n" in text or "\r" in text:
                lines.append(f"{slice_path.name}: {key}: newline")
                flagged += 1
            lead_source = len(row["source_text"]) - len(row["source_text"].lstrip(" "))
            lead_text = len(text) - len(text.lstrip(" "))
            if lead_source != lead_text:
                lines.append(f"{slice_path.name}: {key}: leading spaces {lead_text} not {lead_source}")
                flagged += 1
            if row["source_text"].endswith(" ") != text.endswith(" "):
                lines.append(f"{slice_path.name}: {key}: trailing space differs")
                flagged += 1
            status, note = status_for(row, text)
            if status == "review":
                flagged += 1
                lines.append(f"{slice_path.name}: {key}: {note}")
        problems += len(missing) + len(extra) + flagged
        lines.append(f"{slice_path.name}: {len(source_ids)} rows, out={len(translations)}, "
                     f"missing={len(missing)}, extra={len(extra)}, flagged={flagged}")
    report = "\n".join(lines) + "\n"
    (out / "validate_all.txt").write_text(report, encoding="utf-8")
    print(report)
    return 1 if problems else 0


def cmd_merge(args: argparse.Namespace) -> int:
    out = args.dir
    units = {r["id"]: r for r in csv.DictReader((out / "units.tsv").open(encoding="utf-8"), delimiter="\t")}
    translations: dict[str, str] = {}
    for slice_path in sorted((out / "out").glob("slice_*.tsv")):
        translations.update(read_out(slice_path))
    rows = []
    memory: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    counts: collections.Counter = collections.Counter()
    flagged = []
    for key, row in units.items():
        text = translations.get(key, "")
        status, note = status_for(row, text)
        counts[status] += 1
        item = dict(row, translation=text, status=status, notes=note)
        rows.append(item)
        if text:
            memory[row["source_text"]][text] += 1
        if status == "review":
            flagged.append((key, note, row["source_text"], text))
    if not args.dry_run:
        write_merged(out, rows)
        with (out / "translation_memory.tsv").open("w", encoding="utf-8", newline="\n") as f:
            f.write("source_text\ttranslation\tcount\n")
            for source, counter in memory.items():
                text, count = counter.most_common(1)[0]
                f.write(f"{source}\t{text}\t{count}\n")
        with (out / "review.tsv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            writer.writerow(["id", "note", "source_text", "translation"])
            writer.writerows(flagged)
    print(json.dumps({"rows": len(rows), "status": dict(sorted(counts.items())),
                      "review": len(flagged), "dry_run": args.dry_run}, ensure_ascii=False, indent=2))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    build = sub.add_parser("build", help="build the corpus and slices from ds2_strings.py output")
    build.add_argument("--extract", type=Path, required=True)
    build.add_argument("--out", type=Path, required=True)
    build.add_argument("--rows", type=int, default=420, help="most rows in a slice")
    build.add_argument("--chars", type=int, default=20000, help="most characters in a slice")
    build.set_defaults(run=cmd_build)

    validate = sub.add_parser("validate", help="check the translators' out/ files")
    validate.add_argument("--dir", type=Path, required=True)
    validate.set_defaults(run=cmd_validate)

    merge = sub.add_parser("merge", help="merge out/ into strings_all.* and the memory")
    merge.add_argument("--dir", type=Path, required=True)
    merge.add_argument("--dry-run", action="store_true")
    merge.set_defaults(run=cmd_merge)

    args = parser.parse_args()
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
