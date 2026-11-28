# Translation pipeline

> **Historical layout.** These instructions were written for the original
> `DarkSun_RU_translation/work/` folder. The working data (`strings_all.csv`,
> `units.tsv`, `slices/`, `out/`, `translation_memory.tsv`) now lives in the
> private repository, see [`../PRIVATE_DATA.md`](../PRIVATE_DATA.md). The
> scripts themselves are in [`../tools/`](../tools/).

Source of truth: `../strings_all.csv` (14 050 rows). Never hand-edit the merged files;
edit the slice outputs in `out/` and re-run `merge.py`.

## Files

- `TRANSLATION_GUIDE.md` — rules, glossary, reference translations. Read this before translating.
- `units.tsv` — flat list of all rows (`id`, `kind`, `chunk`, `addr`, `op`, `source_chars`, `source_text`).
- `slices/slice_XX.tsv` — 33 work slices, split on chunk boundaries so dialogue context is never cut.
- `out/slice_XX.tsv` — translations, strict `id<TAB>translation`, no header.
- `validate.py` — coverage/format/space/Latin/length checks for one or all slices.
- `merge.py` — writes `strings_all.csv`, `strings_all.tsv`, `strings_all.json`,
  `batch_001_GPL_001-010.csv`, and `translation_memory.tsv`.
- `qa.py` — post-merge stats, leftover Latin, glossary drift, writes `review.tsv`.
- `original/` — untouched copies of the four delivered files.
- `translation_memory.tsv` — unique source strings with the chosen Russian variant (for reuse).

## Status values

- `done` — translated, length within ~35 % of the source.
- `review` — translated but needs a look: overflow (`overflow +N`), unusually short
  (`short -N`), no Cyrillic, or a formatting problem.
- `skip` — punctuation/space/single-letter rows that stay as-is.
- `todo` — not translated yet.

## Commands

```bash
python3 work/validate.py              # all slices
python3 work/validate.py slice_07     # one slice
python3 work/merge.py --dry-run       # stats without touching the delivered files
python3 work/merge.py                 # write merged files
python3 work/qa.py                    # post-merge report + work/review.tsv
```

## Known limitations of the first pass

- Many rows are **fragments** of a sentence (sometimes split mid-word). The translation
  keeps the fragment boundaries and the exact leading/trailing spaces, so the game can
  concatenate rows at runtime. A few splits are inherently awkward in Russian because
  the language does not have the same word order/possessive suffixes.
- `source_chars` is not forced. Natural Russian is preferred; longer rows are flagged
  `review` and are meant to be relocated with `gpl-asm`.
- Names follow the glossary, but declension of a name inserted by the engine
  (e.g. `T` + `'s house`) cannot always be reproduced; such rows are marked in notes
  or kept as short fragments.
- The pass is machine-produced and needs a human literary edit before release.
