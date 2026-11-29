#!/usr/bin/env python3
"""Extract the NUL-terminated text strings of a DOS Dark Sun executable.

The original game keeps its UI text in DSUN.EXE as CP437 bytes. This tool
writes every run that could be text to JSON with its file offset, so a
translation table can be checked against the executable it came from:

    uv run python3 localization/tools/exe_strings.py DSUN.EXE -o dump.json
    uv run python3 localization/tools/exe_strings.py DSUN.EXE --contains SPEICHER
    uv run python3 localization/tools/exe_strings.py DSUN.EXE --range 0x48b00:0x4c000
    uv run python3 localization/tools/exe_strings.py DSUN.EXE --decode engine/game/localizations/de/codec.json

The executable itself, and a dump made from it, are game data: keep them in
the private repository, not here. The tool is the only part that is public.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

# A run of bytes that CP437 draws as glyphs, ended by a NUL. Control bytes
# (0x00-0x1F, 0x7F) end a string; everything else is a printable code.
RUN = re.compile(rb"[\x20-\x7e\x80-\xff]{2,}\x00")
ASCII_RUN = re.compile(rb"[\x20-\x7e]{2,}\x00")


def read_codec(path: Path) -> dict[str, str]:
    """A language codec's decode map (game-font glyph -> Unicode)."""
    data = json.loads(path.read_text(encoding="utf-8"))
    decode = data.get("decode")
    if not isinstance(decode, dict):
        raise SystemExit(f"{path}: no decode map")
    return {str(k): str(v) for k, v in decode.items() if len(str(k)) == 1 and len(str(v)) == 1}


def decode_text(text: str, codec: dict[str, str]) -> str:
    return "".join(codec.get(c, c) for c in text)


def strings_of(data: bytes, minimum: int, encoding: str, letters: bool, ascii_only: bool = False,
               letter_count: int = 1) -> list[dict]:
    found: list[dict] = []
    pattern = ASCII_RUN if ascii_only else RUN
    for match in pattern.finditer(data):
        raw = match.group()[:-1]
        if len(raw) < minimum:
            continue
        text = raw.decode(encoding, "replace").strip()
        if len(text) < minimum:
            continue
        if letters and sum(c.isalpha() for c in text) < max(1, letter_count):
            continue
        found.append({
            "offset": match.start(),
            "offset_hex": f"0x{match.start():05X}",
            "length": len(raw),
            "text": text,
        })
    return found


def in_range(offset: int, span: tuple[int, int] | None) -> bool:
    return span is None or span[0] <= offset <= span[1]


def parse_range(text: str) -> tuple[int, int]:
    start, _, end = text.partition(":")
    low = int(start, 0)
    return low, int(end, 0) if end else low


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("exe", type=Path, help="DSUN.EXE (any language)")
    parser.add_argument("-o", "--out", type=Path, help="write JSON here instead of stdout")
    parser.add_argument("--min", type=int, default=3, help="shortest string (default 3)")
    parser.add_argument("--max", type=int, default=0, help="longest string (0: no limit)")
    parser.add_argument("--encoding", default="cp437", help="byte encoding (default cp437, the DOS code page)")
    parser.add_argument("--range", type=parse_range, help="only offsets START:END, e.g. 0x48b00:0x4c000")
    parser.add_argument("--contains", help="only strings containing this text (case-insensitive)")
    parser.add_argument("--all", action="store_true", help="keep runs without letters (box drawing, symbols)")
    parser.add_argument("--ascii", action="store_true", help="only ASCII bytes (an English executable; skips code and glyphs)")
    parser.add_argument("--letters", type=int, default=1, metavar="N", help="at least N letters in a string (default 1)")
    parser.add_argument("--decode", type=Path, metavar="CODEC",
                        help="apply a language codec.json decode map (a font that stores umlauts or Cyrillic as ASCII)")
    args = parser.parse_args()

    if not args.exe.is_file():
        raise SystemExit(f"no such file: {args.exe}")
    data = args.exe.read_bytes()
    codec = read_codec(args.decode) if args.decode else {}
    found = strings_of(data, args.min, args.encoding, letters=not args.all, ascii_only=args.ascii, letter_count=args.letters)
    if codec:
        for item in found:
            item["text"] = decode_text(item["text"], codec)
    if args.range:
        found = [s for s in found if in_range(s["offset"], args.range)]
    if args.max:
        found = [s for s in found if s["length"] <= args.max]
    if args.contains:
        wanted = args.contains.casefold()
        found = [s for s in found if wanted in s["text"].casefold()]

    dump = {
        "source": args.exe.name,
        "sha256": hashlib.sha256(data).hexdigest(),
        "size": len(data),
        "encoding": args.encoding,
        "decoded_with": str(args.decode) if args.decode else None,
        "count": len(found),
        "strings": found,
    }
    text = json.dumps(dump, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"{len(found)} strings -> {args.out}", file=sys.stderr)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
