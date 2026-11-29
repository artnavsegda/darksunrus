# Dark Sun: Wake of the Ravager (DS2): formats and text

Preliminary analysis of the floppy release (September 1994) for a possible
translation and port. The container is the same GFF as DS1; the resources
inside differ enough that DS1 tools need a DS2 pass.

## GFF files

| file | size | resources | tags |
|---|---:|---:|---|
| `GPLDATA.GFF` | 2.1 MB | 533 | `GPL `, `MAS `, `PORT`, `GPLI`, `GFFI` |
| `RESFLOP.GFF` | 5.0 MB | 1 891 | `TEXT`, `SPIN`, `MERR`, `WIND`, `BUTN`, `FONT`, `ICON`, `BMP `, `CBMP`, `ADV `, `GSEQ`, `FSEQ`, … |
| `OBJEX.GFF` | 6.5 MB | 10 532 | `OJFF`, `RDFF`, `BMP `, `CBMP`, `SCMD`, `ALL `, `FNFO` |
| `RGNxxx.GFF` | 34–120 KB each | — | `RNME`, `MAP `, `ETAB`, `TILE`, `PAL `, `GMAP` |
| `CHARSAVE.GFF` | 3.8 KB | 32 | `CHAR`, `PSIN`, `PSST`, `SPST` |
| `DARKSAVE.GFF`, `DARKRUN.GFF` | 991 B | 1 | `ETME` |

`RGN0FF.GFF` is a special region; the others have three-digit numbers
(`RGN001`–`RGN045` in the floppy set).

## Where the text is

### Dialogue: inline in GPL bytecode

This is the biggest difference from DS1. DS2's `GPL`/`MAS` scripts embed the
spoken text in the bytecode:

```asm
PRINT_STRING(115, "Thank you! Oh, thank you! Now I can spend my last days in ")
PRINT_STRING(115, "peace. I never thought I'd return to my tribe. I was sure ")
```

Long passages are split into consecutive `PRINT_STRING` calls; joining the
calls of one run gives the paragraph. Menu choices are `ENTRY(text="…")`
records, and a few engine strings are set with `STRING_COPY(gstr[n], "…")`.

The disassembler needs no `TEXT` lookup for these: `gpl_parser` decodes the
literals directly. DS2 has no `GPLX` field-type table (DS1's), so operand
types fall back to the disassembler's defaults; the opcodes and strings decode,
but a few non-string operands may need checking.

### Names and short text: `TEXT` in `RESFLOP.GFF`

61 `TEXT` resources, 315 lines in total: character names (`TEXT 0`–`32`),
other names (`100`–`118`, `200`–`207`) and a 255-line table (`TEXT 1000`) of
object/item names. Lines are CRLF-separated Latin-1, not NUL-terminated like
DS1's `TEXT`.

### Spells and powers: `SPIN`

269 resources, each `NAME: description`, same shape as DS1's `SPIN`. This
includes psionic disciplines and their descriptions.

### Creature and character names: `ALL` in `OBJEX.GFF`

`ALL 2` (creature table) and `ALL 5` (character table) hold NUL-terminated
names. `ALL 1`, `ALL 3` and `ALL 4` are animation/other binary tables, not
names.

### Region names: `RNME`

One NUL-terminated name per region file (`forest`, `Tyr`, `UnderTyr`, …).

### UI: `DSUN.EXE`

The engine's own labels live in `dsun.exe`, roughly `0x4CD00`–`0x4F850`
(`GAME MENU`, `VIEW INVENTORY`, `PSIONIC POINTS: CURRENT/MAX`, the class and
race names, the about box, …). The scan is heuristic and includes a few code
fragments; they are filtered when the UI is translated.

`CHARTRAN.EXE` (the DS1 → DS2 character transfer utility) has almost no text
of its own.

## Extract

`localization/tools/ds2_strings.py` writes one JSON file per source:

```bash
python3 localization/tools/ds2_strings.py <game-dir> --out <dir>
```

For the floppy release:

| source | entries | characters |
|---|---:|---:|
| dialogue (`PRINT_STRING` runs) | 9 726 | 692 610 |
| menus (`ENTRY` + `STRING_COPY`) | 3 974 | 125 082 |
| `SPIN` | 269 | 28 832 |
| `UI` (`dsun.exe`) | 442 | 5 637 |
| `TEXT` | 315 | 2 358 |
| `ALL` names | 436 | 3 508 |
| `MERR` | 31 | 966 |
| region names | 20 | 170 |

About 858 000 characters. The output contains game text: it belongs in the
private repository (`extract/ds2/`), not here.

## Open questions

- **Item names.** `TEXT 1000` has 255 lines, but RDFF item headers carry
  indexes up to 1316 and `ITEMS.BIN` has 234 pairs. Which one selects the name
  is not confirmed; until then, item names can only be translated in place
  once the mapping is known.
- **Dynamic menu entries.** `ENTRY(text=<name>)` entries take their text from
  a script variable and were skipped by the extractor.
- **UI heuristic.** The `dsun.exe` range includes most labels but is not a
  structured table; a real UI pass should build one from the code's string
  table or the `WIND`/`BUTN` resources.
- **No field types.** DS2 dropped `GPLX`; operand types are inferred. A
  hand-checked type table would make script editing safer.

## Port notes

The Python viewer already reads DS2 GFFs, images and regions. The C# engine is
DS1-only at the moment: `GameInstall` expects `SEGOBJEX.GFF`, `Session` opens
it directly, and the region code expects DS1's `RMAP`. A DS2 port needs at
least:

- `OBJEX.GFF` instead of `SEGOBJEX.GFF`;
- `RESFLOP.GFF` for fonts, icons and `SPIN`/`TEXT`;
- `MAP ` instead of `RMAP`, and `RGNxxx` numbering;
- DS2 `CHARSAVE`/`DARKSAVE` layouts;
- FLIC cinematics and `MUSIC/` XMIDI.
