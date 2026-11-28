# Русская локализация Dark Sun: Shattered Lands

Здесь лежит публичная часть работы: инструменты, патч-данные, установщик,
DOS-патчер и документация. Полный контекст проекта — в [`../MEMO.md`](../MEMO.md).

## Что готово

- Перевод всего извлечённого корпуса: 14 050 строк, 214 GPL-чанков + MAS.
- Патч для GOG/retail **1.10**: `patch/` (`SDF1`-диффы + правки `DSUN.EXE`).
- Установщик с DOSBox- и yuan-ti-версиями: `installer/`.
- DOS-патчер `RUPATCH.COM` для реального DOS: `dos-patch/`.
- Форк yuan-ti с русским интерфейсом — в корне репозитория (`engine/`).

## Структура

```
patch/                 готовый патч
  manifest.json        версии, SHA-256, имена диффов
  data/*.sdf           блочные диффы GFF
  data/DSUN.EXE.json   647 байтовых правок EXE
  apply.py             применение / --unapply / --verify
  simplediff.py        формат SDF1

installer/
  install.py           CLI + Tkinter GUI, собирает GAME/ + YUANTI/
  patch/               копия patch/ для упаковки

dos-patch/
  RUPATCH.ASM          исходник 16-битного патчера
  RUPATCH.COM          собранный патчер
  DSUN.EDT             бинарная таблица правок EXE
  *.SDF                диффы в 8.3-именах
  dist/                zip для DOS

tools/                 сборка GFF, EXE, шрифта, меню, заставок
data/                  только метаданные (slice_manifest, validate_all)
docs/                  отчёты и guide первого прохода
```

Рабочие данные с английским текстом и эталонные пропатченные файлы — в
приватном репозитории, см. [`PRIVATE_DATA.md`](PRIVATE_DATA.md).

## Быстрый старт для игрока

```bash
python3 patch/apply.py "/path/to/Dark Sun"
python3 patch/apply.py "/path/to/Dark Sun" --verify
python3 patch/apply.py "/path/to/Dark Sun" --unapply
```

Или соберите папку с DOSBox- и yuan-ti-версиями:

```bash
python3 installer/install.py --source "/path/to/Dark Sun" --dest ~/Games/DarkSun-RU
```

GUI: `python3 installer/install.py --gui` (на macOS нужен `/usr/bin/python3`:
в Python 3.15 из Homebrew нет Tkinter).

## Быстрый старт для разработчика

Пересобрать патч из чистой игры и пропатченной копии:

```bash
cd tools
DARKSUN_ORIG="/path/to/clean/Dark Sun" \
DARKSUN_POC="/path/to/darksunprivate/poc/final" \
python3 build_patch.py --out ../patch
```

Пересобрать один GFF-чанк:

```bash
python3 tools/build_gff.py --chunks 42 --gff GPLDATA.GFF --out GPLDATA.new.GFF
```

Подробности, адреса, ограничения и история решений — в `MEMO.md`.
