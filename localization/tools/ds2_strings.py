#!/usr/bin/env python3
"""Extract the text of Dark Sun: Wake of the Ravager (DS2) into clean JSON.

DS2 keeps its text in more places than DS1: dialogue is inline in the GPL
bytecode, item and object names are in RESFLOP's TEXT resources, spell and
power text in SPIN, region names in RNME, and the UI in DSUN.EXE (not the
GFF files). This tool writes one JSON file per source plus a summary, with
stable ids so a translation can be diffed against the next run.

    python3 localization/tools/ds2_strings.py <game-dir> --out <dir>

The output contains game text: keep it in the private repository, not here.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from exe_strings import read_codec, strings_of  # noqa: E402
from gff import GffFile  # noqa: E402
import gpl_parser  # noqa: E402


TEXT_TAG = "TEXT"
SPIN_TAG = "SPIN"
MERR_TAG = "MERR"
NAME_RUN = re.compile(rb"[ -~]{2,}\x00")
PRINT = re.compile(r'PRINT_STRING\(\d+, "(.*)"\)$')
ENTRY = re.compile(r'ENTRY\(text="(.*?)", func=')
STRING_COPY = re.compile(r'STRING_COPY\(gstr\[\d+\], "(.*)"\)$')


def read_gff(path: Path) -> GffFile:
    return GffFile.create(path.read_bytes())


def latin(raw: bytes) -> str:
    """Decode a DOS text resource, which uses CRLF and Latin-1."""
    return raw.split(b"\x00")[0].decode("latin-1").replace("\r\n", "\n").replace("\r", "\n")


def lines_of(raw: bytes) -> list[str]:
    text = raw.decode("latin-1").replace("\r\n", "\n").replace("\r", "\n")
    return [line for line in text.split("\n") if line]


def inventory(root: Path) -> dict:
    files = []
    for path in sorted(root.iterdir()):
        if path.is_file():
            files.append({"name": path.name, "size": path.stat().st_size,
                          "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    gffs = {}
    for path in sorted(root.glob("*.GFF")) + sorted(root.glob("*.gff")):
        try:
            gff = read_gff(path)
        except Exception as exc:  # noqa: BLE001 - report the file, don't stop the dump
            gffs[path.name] = {"error": f"{type(exc).__name__}: {exc}"}
            continue
        tags: dict[str, dict] = {}
        for d in gff.describe_resources():
            entry = tags.setdefault(d.tag, {"count": 0, "min": d.number, "max": d.number, "min_size": d.size, "max_size": d.size})
            entry["count"] += 1
            entry["min"] = min(entry["min"], d.number)
            entry["max"] = max(entry["max"], d.number)
            entry["min_size"] = min(entry["min_size"], d.size)
            entry["max_size"] = max(entry["max_size"], d.size)
        gffs[path.name] = tags
    return {"files": files, "gff": gffs}


def text_resource(root: Path) -> list[dict]:
    gff = read_gff(root / "RESFLOP.GFF")
    out = []
    for d in gff.describe_resources():
        if d.tag != TEXT_TAG:
            continue
        for index, text in enumerate(lines_of(gff.get_resource_data(TEXT_TAG, d.number))):
            out.append({"id": f"text:{d.number}:{index}", "resource": d.number, "line": index, "text": text})
    return out


def spin_resource(root: Path) -> list[dict]:
    gff = read_gff(root / "RESFLOP.GFF")
    out = []
    for d in gff.describe_resources():
        if d.tag != SPIN_TAG:
            continue
        text = latin(gff.get_resource_data(SPIN_TAG, d.number)).strip()
        name, _, description = text.partition(":")
        out.append({"id": f"spin:{d.number}", "number": d.number,
                    "name": name.strip(), "description": description.strip(), "text": text})
    return out


def merr_resource(root: Path) -> list[dict]:
    gff = read_gff(root / "RESFLOP.GFF")
    return [{"id": f"merr:{d.number}", "number": d.number,
             "text": " ".join(lines_of(gff.get_resource_data(MERR_TAG, d.number))).strip()}
            for d in gff.describe_resources() if d.tag == MERR_TAG]


def region_names(root: Path) -> list[dict]:
    out = []
    for path in sorted(root.glob("RGN*.GFF")):
        gff = read_gff(path)
        for d in gff.describe_resources():
            if d.tag == "RNME":
                out.append({"id": f"{path.stem}:{d.number}", "file": path.name,
                            "number": d.number, "text": latin(gff.get_resource_data("RNME", d.number)).strip()})
    return out


def object_names(root: Path) -> list[dict]:
    """The ALL tables in OBJEX hold NUL-terminated names (creatures, characters)."""
    gff = read_gff(root / "OBJEX.GFF")
    out = []
    # ALL 2 is the creature table, ALL 5 the character table; ALL 1, 3 and 4
    # are animation and other binary tables whose byte runs are not names.
    kinds = {2: "creature", 5: "character"}
    for d in gff.describe_resources():
        if d.tag != "ALL " or d.number not in kinds:
            continue
        raw = gff.get_resource_data("ALL ", d.number)
        for match in NAME_RUN.finditer(raw):
            text = match.group()[:-1].decode("latin-1").strip()
            if len(text) >= 2 and sum(c.isalpha() for c in text) >= 2:
                out.append({"id": f"all:{d.number}:{match.start():04X}", "resource": d.number,
                            "kind": kinds[d.number], "offset": match.start(), "text": text})
    return out


def script_text(root: Path) -> tuple[list[dict], list[dict]]:
    """Dialogue runs and menu entries from every GPL/MAS script."""
    gff = read_gff(root / "GPLDATA.GFF")
    field_types = gpl_parser.field_types_from(gff) if hasattr(gpl_parser, "field_types_from") else b""
    dialogue: list[dict] = []
    menus: list[dict] = []
    for d in gff.describe_resources():
        if d.tag not in ("GPL ", "MAS "):
            continue
        tag = d.tag.strip()
        lines = gpl_parser.disassemble_gpl(gff.get_resource_data(d.tag, d.number), field_types)
        run: list[tuple[int, str]] = []
        menu_index = 0

        def flush() -> None:
            if not run:
                return
            start = run[0][0]
            text = "".join(part for _, part in run)
            dialogue.append({"id": f"{tag}:{d.number}:{start:04X}", "script": f"{tag} {d.number}",
                             "addr": start, "text": text,
                             "fragments": [{"addr": addr, "text": part} for addr, part in run]})
            run.clear()

        for line in lines:
            text = line["line"]
            if PRINT.match(text):
                run.append((line["addr"], PRINT.match(text).group(1)))
                continue
            flush()
            match = ENTRY.search(text)
            if match:
                # ENTRY lines carry no address of their own; their order is the identity.
                menus.append({"id": f"menu:{tag}:{d.number}:{menu_index:04d}", "script": f"{tag} {d.number}",
                              "addr": line["addr"], "text": match.group(1)})
                menu_index += 1
            match = STRING_COPY.match(text)
            if match:
                menus.append({"id": f"string:{tag}:{d.number}:{line['addr']:04X}", "script": f"{tag} {d.number}",
                              "addr": line["addr"], "text": match.group(1), "kind": "string_copy"})
        flush()
    return dialogue, menus


def exe_text(root: Path, ui_range: tuple[int, int] | None) -> tuple[list[dict], list[dict]]:
    """The game's UI strings, and the character-transfer utility's separately."""
    ui: list[dict] = []
    chartran: list[dict] = []
    path = root / "dsun.exe"
    if path.is_file():
        found = strings_of(path.read_bytes(), 3, "cp437", letters=True, ascii_only=True, letter_count=2)
        if ui_range is not None:
            found = [s for s in found if ui_range[0] <= s["offset"] <= ui_range[1]]
        ui = [{"id": f"dsun.exe:{s['offset']:05X}", "file": "dsun.exe",
               "offset": s["offset"], "text": s["text"]} for s in found]
    for name in ("CHARTRAN.EXE", "chartran.exe"):
        path = root / name
        if not path.is_file():
            continue
        found = strings_of(path.read_bytes(), 4, "cp437", letters=True, ascii_only=True, letter_count=3)
        chartran = [{"id": f"{name}:{s['offset']:05X}", "file": name,
                     "offset": s["offset"], "text": s["text"]} for s in found]
        break
    return ui, chartran


def summary(**parts: list[dict]) -> dict:
    result = {}
    for name, values in parts.items():
        result[name] = {"count": len(values), "chars": sum(len(v.get("text", "")) for v in values),
                        "unique": len({v.get("text", "") for v in values})}
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("game", type=Path, help="DS2 game folder (GOG, floppy, or an installed copy)")
    parser.add_argument("--out", type=Path, required=True, help="output folder for the JSON files")
    parser.add_argument("--ui-range", default="0x4CD00:0x4F850",
                        help="DSUN.EXE byte range holding the UI strings (default 0x4CD00:0x4F850; 'none' for all)")
    args = parser.parse_args()
    root = args.game
    if not (root / "GPLDATA.GFF").is_file():
        raise SystemExit(f"{root}: no GPLDATA.GFF")
    out = args.out
    out.mkdir(parents=True, exist_ok=True)

    ui_range = None
    if args.ui_range.lower() != "none":
        low, _, high = args.ui_range.partition(":")
        ui_range = (int(low, 0), int(high, 0) if high else int(low, 0))

    inv = inventory(root)
    text = text_resource(root)
    spin = spin_resource(root)
    merr = merr_resource(root)
    regions = region_names(root)
    names = object_names(root)
    dialogue, menus = script_text(root)
    ui, chartran = exe_text(root, ui_range)

    data = {"inventory": inv, "text": text, "spin": spin, "merr": merr, "regions": regions,
            "names": names, "dialogue": dialogue, "menus": menus, "ui": ui, "chartran": chartran,
            "summary": summary(text=text, spin=spin, merr=merr, regions=regions, names=names,
                               dialogue=dialogue, menus=menus, ui=ui, chartran=chartran)}
    for name, values in [("inventory", inv), ("text", text), ("spin", spin), ("merr", merr),
                         ("regions", regions), ("names", names), ("dialogue", dialogue),
                         ("menus", menus), ("ui", ui), ("chartran", chartran)]:
        (out / f"{name}.json").write_text(json.dumps(values, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "summary.json").write_text(json.dumps(data["summary"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(data["summary"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
