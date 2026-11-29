# Инструменты

Скрипты первого прохода. Часть путей задаётся переменными окружения, чтобы не
зависеть от старого временного дерева:

| Переменная | Что означает |
|---|---|
| `DARKSUN_ORIG` | чистая установка GOG/retail 1.10 |
| `DARKSUN_POC` | пропатченная копия (обычно `darksunprivate/poc/final`) |
| `DARKSUN_GFF` | исходный `GPLDATA.GFF` для `build_gff.py` |
| `OPENDS` | дерево OpenDS (по умолчанию старый temp-путь) |
| `RU_TRANSFORM` | собранный `ru_transform` |
| `GFF_CAT` | собранный `gff-cat` |
| `DARKSUN_DISASM` | каталог с `GPL-*.json` / `MAS-*.json` |

## Локализация движка

- `install_corpus.py` — устанавливает чужой `GPLDATA.GFF` как модуль
  локализации yuan-ti в `user://localizations/<id>/` (автор, название,
  выбор в Options › Text corpus). Сам корпус в репозиторий не попадает.

## Сборка и патчи

- `build_gff.py` — собирает `GPLDATA.GFF` из worksheet: кодирует русский,
  переписывает строки, запускает `ru_transform` для релокации прыжков/меню и
  перенаправляет межчанковые вызовы.
- `build_patch.py` — сравнивает чистую и пропатченную копии, пишет
  `SDF1`-диффы и `DSUN.EXE.json`.
- `simplediff.py` — формат `SDF1` (copy/add), чистый Python.
- `exe_ui.py` — правит UI-строки `DSUN.EXE` на месте.
- `exe_strings.py` — извлекает NUL-terminated строки из `DSUN.EXE` с файловыми
  смещениями; `--decode <codec.json>` применяет кодек языка (немецкие умлауты).
  Дампы игровых строк лежат в приватном репозитории, `extract/`.
- `ds2_strings.py` — разбирает `Dark Sun: Wake of the Ravager`: диалоги из
  `GPL`/`MAS`, `TEXT`/`SPIN`/`MERR`, имена `ALL`, регионы `RNME` и UI
  `dsun.exe`; пишет JSON по источникам. Корпус DS2 — в приватном
  `extract/ds2/`, разбор форматов — `docs/ds2-analysis.md`.
- `ds2_corpus.py` — собирает из `extract/ds2/` корпус перевода (`units.tsv`,
  `strings_all.*`, слайсы по контексту), проверяет переводы и сливает их
  обратно; рабочие данные — в приватном `translation/ds2/`.
- `ru_transform.rs` — исходник Rust-хелпера для `build_gff.py`: заменяет
  строки в дизассемблированном чанке и пересчитывает абсолютные ссылки
  (собирается в дереве OpenDS).
- `spell_names.py` — таблица имён заклинаний в `DSUN.EXE`.
- `item_names.py` — `NAME 1` в `GPLDATA.GFF`.
- `name_pools.py` — пулы имён `TEXT` в `RESOURCE.GFF`.
- `make_font.py` — `FONT 100` из BDF.
- `menu_bitmaps.py`, `pack_menu_icons.py` — генерация и упаковка
  `ICON 2048–2051`.
- `cine_intro.py`, `cine_order.py` — пергаментные заставки `CINE.GFF`
  (`BMA 8/9`).
- `cine_title_draft.py` — черновой русский титульный экран интро
  (замена `DARK SUN`/`SHATTERED LANDS`/подзаголовка/`ALL RIGHTS RESERVED`); финальный
  арт предполагается дорисовывать вручную.
- `cine_ssi_draft.py` — черновая SSI-заставка: `presents` → `представляет`.
- `cine_adnd_draft.py` — черновой AD&D-экран: `Официальный` / `КОМПЬЮТЕРНЫЙ ПРОДУКТ` и перевод мелкого legal-блока.
- `cine_prophecy_draft.py` — пророчество из финальной заставки.
- `cine_credits_draft.py` — черновые русские заголовки на семи пергаментных страницах финальных титров; имена остаются латиницей.
- `cine_victory_draft.py` — финальный текст «Ты поднимаешь Погибель Драконов…».
- `bake_cine.py` — зашивает готовые карточки в `CINE.GFF` (BMP 1/2/3, 10/11, 14–20) с нужными палитрами.

## Worksheet

- `merge.py` — собирает `strings_all.*` и `translation_memory.tsv`.
- `validate.py` — покрытие, формат, пробелы, латиница, длина.
- `qa.py` — пост-отчёт и `review.tsv`.
- `make_retry.py`, `spin_translate.py`, `verify_output.py`, `tmp_b27.py` —
  вспомогательные прогоны/повторы.

## Внешние зависимости

- Python 3.9+; для шрифта/меню — `Pillow`, `numpy`.
- OpenDS: `gff-cat`, `gpl-disasm`, `gpl-asm`; `ru_transform.rs` кладётся в
  `tools/gpl-asm/examples/` и собирается `cargo build --release`.
- NASM для `RUPATCH.COM`.
- Godot 4.7.2 .NET + .NET 10 для движка.

Рабочие данные (`strings_all.csv`, `slices/`, `out/`, `translation_memory.tsv`)
лежат в приватном репозитории, см. [`../PRIVATE_DATA.md`](../PRIVATE_DATA.md).
