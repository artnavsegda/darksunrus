# MEMO — Dark Sun: Shattered Lands, русская локализация

Дата снимка: **29 ноября 2026**. Репозиторий: `artnavsegda/darksunrus`.
Этот файл — полный контекст для продолжения работы без предыдущей переписки.
Сначала прочитайте разделы 1–4, затем нужный рабочий раздел.

## 0. Текущее состояние (29 ноября 2026)

- **1.0 выпущен:** https://github.com/artnavsegda/darksunrus/releases/tag/v1.0
  - Windows: NSIS `DarkSunRU-Setup-1.0.exe`, три ярлыка прямо на exe, без `.bat`;
  - macOS: `DarkSun-RU-1.0-macos.dmg`, два self-contained `.app` в `/Applications`;
  - Linux: `DarkSun-RU-1.0-x86_64.AppImage`;
  - DOS-патчер: `darksun-ru-dos-patch-1.0.zip`;
  - SHA-256 — в `SHA256SUMS-1.0.txt` релиза.
- **1.0.1 кандидаты:** `QuestionWindow` не переводил заголовок и пункты меню,
  поэтому `DROP`/`DUAL` рисовались через русский кодек как «ГРНО/ГУАК».
  Исправлено в исходниках: `Locale.Tr` для title/choices + переводы `EDIT`,
  `EDIT NAME`, `PRE-MADE PARTY`. Сборку 1.0.1 запускать только после
  окончания сбора кандидатов.
- **i18n/Unicode (29 ноября):** движок получил альтернативные корпуса
  локализации (`user://localizations/<id>/` + `GPLDATA.GFF`, автор/название,
  `Options › Text corpus`, `DARKSUN_CORPUS`/`--corpus`), Unicode-шрифт
  Noto Sans (OFL) и fallback к игровому `FONT 100`. GPL raw-строки читаются
  как CP866 с поворотом влево на 2 (`ROL2`). Upstream PR #165 обновлён
  коммитом `238f277`; фикстуры upstream пока не отправлялись.
- **STORM TEAM (29 ноября):** разобран DOS-перевод STORM TEAM. Извлечены
  ассеты и полный корпус GPL/MAS (14 050 строк, 13 313 уникальных),
  проверены ROL2+CP866, пара `ACF 8`+`BMA 8`, правки EXE. Всё это в
  `darksunprivate`; в публичный патч/релиз не входит. Подробности — §3a, §12.
- **Тестовые фикстуры (29 ноября):** `GffBuilder`, синтетический
  `GPLDATA/RESOURCE/SEGOBJEX`, тесты `FixtureGameTests`, CLI
  `DarkSun.Fixture` + `DarkSun.ScriptRun` без коммерческих файлов.
  `make engine-test`: 100 + 463.
- **Внешние проекты:** OpenDS, DarkSunRE/DarkSunTools, darksun-recompiled,
  Obsidian Edition — обзор и выводы в §3a.
- **Windows installer:** `localization/installer/windows.nsi` (NSIS). Inno
  Setup удалён. Ярлыки ведут прямо на `YUANTI\DarkSunEngine.exe` и
  `DOSBOX\dosbox.exe`; DOSBox монтирует `GAME` как `C:` через `mount c .`.
- **macOS DMG:** собирается `dmgbuild`, фон-инструкция, одна иконка
  установщика; `Applications`-симлинк и README не кладутся.
- **MCP:** подробности и точные вызовы — в [`MCP.md`](MCP.md). Главное:
  CLI-запуск `Godot --path engine/game` не виден MCP
  (`get_debug_output` → «No active Godot process»); для MCP использовать
  `tools.godot.run_project` или `--editor` с `GODOT_MCP_START_SERVER=1`.
- **Пауза (29 ноября 2026):** активная работа приостановлена. Релиз 1.0
  остаётся как есть; 1.0.1 не собирается; upstream PR #165 ждёт ревью;
  корпуса и фикстуры обкатаны локально; STORM TEAM — только приватно.
  При возврате смотреть §18 и §19.
- **Правило памяти:** после каждого релиза, крупного фикса или блокера
  обновлять `MEMO.md` и `MCP.md` и коммитить их. Не держать состояние
  только в переписке — контекст теряется.

---

## 1. Что это за проект

Перевод **Dark Sun: Shattered Lands** (SSI, 1993) на русский и сборка
готовых к запуску версий из чистой retail/GOG-установки **1.10**:

- **DOSBox / реальный DOS** — пропатченная оригинальная игра;
- **yuan-ti** — форк открытого движка с русским интерфейсом;
- **установщик** для macOS, Windows и Linux;
- **DOS-патчер** `RUPATCH.COM` для применения перевода в реальном DOS.

Игра и её файлы не распространяются. Патч содержит только изменения
(диффы и таблицу байтовых правок), не полные ресурсы.

Репозиторий вырос из форка **yuan-ti** (движок Dark Sun на Godot/C#).
История yuan-ti сохранена в `main`; поверх неё добавлены перевод, патч,
установщик, DOS-патчер и документация.

## 2. Где что лежит

### Публичный репозиторий

```
/Users/artnavsegda/Documents/GitHub/darksunrus
```

- `engine/` — форк yuan-ti с `Locale`, русским UI и портативным поиском `GAME/`;
- `localization/tools/` — сборка GFF, EXE, шрифта, меню, заставок;
- `localization/patch/` — готовый патч (`SDF1` + `DSUN.EXE.json`);
- `localization/installer/` — установщик и скрипты упаковки;
- `localization/dos-patch/` — `RUPATCH.ASM`, `RUPATCH.COM`, `DSUN.EDT`;
- `localization/docs/` — guide первого прохода и исторические отчёты;
- `localization/PRIVATE_DATA.md` — где лежат закрытые данные;
- `MEMO.md` — этот файл.

### Приватный репозиторий

```
/Users/artnavsegda/Documents/GitHub/darksunprivate
```

Содержит то, что нельзя публиковать:

- `translation/` — `strings_all.*`, `units.tsv`, `slices/`, `out/`,
  `translation_memory.tsv`, отчёты QA, `extra_strings.json`;
- `poc/final/` — эталонные пропатченные `DSUN.EXE`, `GPLDATA.GFF`,
  `RESOURCE.GFF`, `CINE.GFF`, `SEGOBJEX.GFF`;
- `poc/history/` — промежуточные `GPLDATA.final3/final4`,
  `CINE.before_intro`, `RESOURCE.before_menu`, `DSUN.EXE.before_spelllabels`;
- `extract/other-ds1/` — разбор DOS-перевода STORM TEAM: EXE/GFF-строки,
  `assets/` (CINE/BMA/UI/ICON/FONT/raw), `gpl/` (14 050 строк),
  `screens/`, `extract.py`, `assets.py`, `make_mod.py`, `install`-скрипты;
- `poc/final` сейчас содержит гибрид с ассетами STORM TEAM (CINE/UI/ICON) —
  это **локальный WIP**, публичный патч откатан к 1.0;
- `SHA256SUMS`, `README.md`.

Приватный репозиторий — источник истины для пересборки патча. Публичный
репозиторий не должен содержать извлечённый английский текст и производные
игровые файлы.

### Архивные рабочие каталоги (могут быть удалены)

- `/Users/artnavsegda/Downloads/DarkSun_RU_translation/` — исходная папка
  первого прохода, `work/`, `ship/`, готовые zip;
- `/Users/artnavsegda/dosbox/DarkSunRU_poc/` — POC со всеми промежуточными
  `.bak` и тестовыми файлами;
- `.../Documents/Default Project/yuan-ti-ru/` — рабочая копия движка до переноса;
- `.../Documents/Default Project/yuan-ti-ru-release/` — release-копия и
  собранные движки.

Каноническими считаются `darksunrus` (код/патч) и `darksunprivate` (данные).

## 3. Текущий статус

### Готово

- Перевод всех 14 050 извлечённых строк GPL/MAS.
- `GPLDATA.GFF`: перевод, релокация длинных строк, межчанковые вызовы,
  исправление арены (`GPLDATA_final4`).
- `DSUN.EXE`: UI, классы, статусы, Alignment, имена заклинаний, 34 пси-силы,
  пси-дисциплины, инвентарь, сохранения, настройки.
- `RESOURCE.GFF`: пулы имён, `FONT 100`, иконки главного меню `ICON 2048–2051`.
- `CINE.GFF`: обе пергаментные заставки (`BMA 8`, `BMA 9`), титульный экран
  (`BMP 1–3`), пророчество и финальные титры (`BMP 10–11, 14–20`).
- `SEGOBJEX.GFF`: шаблоны быстрого отряда.
- Патч-пакет: `SDF1` + правки EXE, проверка хешей, `--unapply`/`--verify`.
- Установщик CLI/GUI, ярлыки DOSBox/yuan-ti, очистка quarantine на macOS.
- Три zip-архива установщика: macOS 128 МБ, Windows 74 МБ, Linux 64 МБ.
- DOS-патчер `RUPATCH.COM`, проверен в DOSBox-X.
- yuan-ti: модули локализации `localizations/<lang>/`, портативный `GAME/`,
  экспорт под macOS/Windows/Linux.
- yuan-ti i18n: альтернативные корпуса (`user://localizations`), `GPLDATA`
  из корпуса, `Options › Text corpus`, `install_corpus.py`;
  Unicode-диалоги (Noto Sans, OFL), fallback к `FONT 100`; raw GPL ROL2+CP866.
- Тестовые фикстуры: `GffBuilder`, `FixtureGame`, `DarkSun.Fixture`,
  `DarkSun.ScriptRun` без коммерческих файлов; тесты 100 + 463.
- Разбор STORM TEAM: ассеты, BMA/ACF, полный GPL-корпус, EXE-патчи — в
  приватном `extract/other-ds1/`.
- Обзор внешних проектов (§3a): OpenDS, DarkSunRE, darksun-recompiled.

### В работе / не закрыто

- Прогон установщиков на чистых Windows и Linux (пользователь тестирует).
- Литературная вычитка перевода: первый проход машинный.
- Остаточная латиница в некоторых служебных строках EXE.
- Проверка поведения DOS-патчера на FreeDOS/реальном железе (в DOSBox-X ок).
- Ревью upstream PR #165 (языковые модули + Unicode fallback).
- Локальная обкатка корпусов/фикстур; решить, нужен ли minigame fixture
  с картой/UI для Godot-проверок.
- Редакторы: карт/диалогов/скриптов общей GUI-среды пока нет; см. §3a.
- STORM TEAM: согласовать использование и кредит; публично ассеты/текст не
  выкладывать.

### Заблокировано

- Нет.

## 3a. Внешние проекты и редакторы (29 ноября 2026)

### OpenDS — `VirInvictus/opends`

MIT-набор инструментов и документации по DS1/DS2. На момент обзора — 19
утилит: `gff-edit`/`gff-cat` (чтение-запись GFF), `gpl-disasm`/`gpl-asm`
(дизассемблер/реассемблер, 600/600 чанков round-trip), `dialog-extract`
(диалоги в JSON/HTML), `gpl-text` (правка строк на месте), `font-extract`,
`image-extract`, `region-render`, `audio-extract`, `xmi2mid`, `atlas`,
`save-inspect`, `verify-install`, `repro`, `opcode-fuzz`, `ovr-map`,
`ovr-carve`, `exe-patch`. Есть спецификация GPL VM и каталоги игровых
данных. GUI-редакторов нет: это CLI/библиотеки. Полезен как эталон форматов,
GPL и как источник патчей/инструментов.

### DarkSunRE / DarkSunTools — `TimQuester/DarkSunTools`

WPF-редактор ресурсов для Windows x64 (self-contained), версия 1.13.0,
70 тестов; репозиторий создан 26 октября 2026. Умеет `WIND`/`BUTN`,
импорт PNG для `ICON/BMP/TILE/WALL/PORT/CBMP` с изменением размеров и
прозрачностью, авто-импорт `TAG-N.png`/кадров/`.txt`/`.json`, редактор
`FONT`/глифов, `NAME`/`TEXT`, GPL-документы, проекты и генерацию GFF.
Это самый близкий к GUI-«конструктору» проект, но в нём нет редактора карт
(тайлы/стены/объекты/триггеры), графа диалогов и полноценной GPL-IDE.

### darksun-recompiled — `daaki85/darksun-recompiled`

Статическая рекомпиляция `DSUN.EXE` в C с запуском на маленькой эмуляции PC
(не DOSBox и не переписывание). Репозиторий создан **16 октября 2026**,
последний push — 29 ноября 2026, ~5 звёзд, релизов нет, прототип. Уже играет
интро и начало DS1/DS2, включая Obsidian Edition; сохранения сверяются с
DOSBox. Игровые данные в репозиторий не входят.

Польза для нас: **behavioral oracle** (GPL VM, тайминги, UI, баги), возможный
нативный тестбенч локализации, читаемый C как дополнительная проекция
оригинала. Не зависимость и не редактор: проект молодой, может заглохнуть,
а сгенерированный из игры код — производная, его нельзя тащить в MIT-код.

### Obsidian Edition — `daaki85/darksun-obsidian-edition`

GPLv3-мод и Loader для оригинальной игры: правила, киты, заклинания,
предметы, боевой лог. Не редактор; полезен как источник проверенных
поведенческих фактов и баг-каталога.

### Прочие

- `dsoageofheroes` (`libgff`, `soloscuro`, `libsoloscuro`) — глубокая
  реверс-инженерия GFF/GPL; наши парсеры во многом оттуда.
- `JohnGlassmyer/dsun_music` — извлечение музыки/картинок/данных, GFF writer
  policy и PLAN/PLNR.
- `boazy/ds-editor` — только редактор сохранений.
- DarkSunOnline/Greg Kennedy — протокол DSO, не редактор.
- Исторические попытки движка (Dark Sun World, soloscuro, Beamdog-порт)
  перечислены в README OpenDS.

### Редакторы: что реально закрыто

| Область | Что есть | Чего нет |
|---|---|---|
| Карты | `region-render` (PNG/GIF), рендер yuan-ti | визуального редактора тайлов/стен/объектов/триггеров |
| Диалоги | `dialog-extract`, `gpl-text`, корпусный модуль | графа реплик/условий и редактора веток |
| Скрипты | `gpl-disasm`/`gpl-asm`, `GplAssembler`, отладчик yuan-ti | GUI-IDE с проектом, сборкой и отладкой |
| Ресурсы/UI | DarkSunRE: WIND/BUTN, картинки, шрифты, NAME/TEXT | кроссплатформенности и полного покрытия |

Общая «Dark Sun Construction Set» остаётся свободной нишей, но строится не с
нуля: DarkSunRE — ресурсы/UI, OpenDS — форматы/GPL/карты, yuan-ti — рантайм,
отладка и рендер.

## 4. Быстрые команды

### Применить патч к установке

```bash
cd localization/patch
python3 apply.py "/path/to/Dark Sun"
python3 apply.py "/path/to/Dark Sun" --verify
python3 apply.py "/path/to/Dark Sun" --unapply
```

Windows: `py apply.py "C:\GOG Games\Dark Sun"`.

### Собрать готовую папку

```bash
python3 localization/installer/install.py \
  --source "/path/to/Dark Sun" \
  --dest ~/Games/DarkSun-RU
```

GUI: `python3 localization/installer/install.py --gui`.
На macOS использовать `/usr/bin/python3` (3.9.6), если в Homebrew Python 3.15
нет Tkinter.

### Пересобрать патч

```bash
cd localization/tools
DARKSUN_ORIG="/path/to/clean/Dark Sun" \
DARKSUN_POC="/Users/artnavsegda/Documents/GitHub/darksunprivate/poc/final" \
python3 build_patch.py --out ../patch
```

### Собрать DOS-патчер

```bash
cd localization/dos-patch
python3 make_edt.py
nasm -f bin RUPATCH.ASM -o RUPATCH.COM
```

### Собрать движок

```bash
cd engine
make engine-build
make engine-export
```

Нужны Godot **4.7.2 .NET** и **.NET 10**. Шаблоны экспорта — в
`~/Library/Application Support/Godot/export_templates`.

### Прогнать синтетическую фикстуру

```bash
dotnet run --project engine/tools/DarkSun.Fixture -- /tmp/darksun-fixture
dotnet run --project engine/tools/DarkSun.ScriptRun -- /tmp/darksun-fixture -v
```

`GPLDATA.GFF` — 111 байт, `RESOURCE/SEGOBJEX` — по 26; 0 ошибок. Без
коммерческих файлов.

### Установить альтернативный корпус

```bash
python3 localization/tools/install_corpus.py \
  --gff /path/to/GPLDATA.GFF --id translation \
  --name "Example translation" --author "Translator"
```

Затем Options › Text corpus → выбрать и перезапустить; либо
`DARKSUN_CORPUS=translation` / `--corpus=translation`.

### Запустить отладку с Godot-MCP

```bash
export DOTNET_ROOT="$HOME/.dotnet"
export PATH="$DOTNET_ROOT:$PATH"
export DARKSUN_DIR="/Users/artnavsegda/dosbox/DarkSunRU_poc"
export GODOT_MCP_CONNECTION_MODE=Custom
export GODOT_MCP_START_SERVER=1
"$HOME/.local/opt/Godot_mono.app/Contents/MacOS/Godot" \
  --editor --path engine/game
```

Аддон `engine/game/addons/godot_mcp` поднимает `gamedev-mcp-server` на
порту, производном от пути проекта (сейчас **26316**), и пишет
`.ai-game-dev/session.json`. MCP URL: `http://localhost:26316/mcp`.
Подробности и инструменты — в [`MCP.md`](MCP.md).

## 5. Лицензии и игровые данные

- Код yuan-ti и наши скрипты — MIT (см. `LICENSE`).
- `engine/game/fonts/NotoSans-Regular.ttf` — Noto Sans, SIL OFL 1.1
  (`engine/game/fonts/OFL.txt`). Шрифт используется как Unicode fallback.
- OpenDS — MIT; DarkSunRE/DarkSunTools — см. его LICENSE; darksun-recompiled
  не публикует игровые данные, но сгенерированный код — производная игры.
- Игра, тексты, графика, звук принадлежат правообладателям.
- Ассеты и тексты STORM TEAM — чужая работа. Они лежат только в приватном
  репозитории; публично не распространять без разрешения. Автор указан на
  титульном экране: `ПЕРЕВОД: STORM TEAM`.
- Патч не содержит полных игровых файлов; он применяется только к
  собственной копии игрока.
- Приватный репозиторий содержит производные данные и извлечённый текст —
  **не публиковать, не выкладывать в релизы**.
- Не добавляйте `localization/private/` и `*.GFF`/`DSUN.EXE` в публичный git.
  В `.gitignore` уже есть `localization/private/`, `*.uid`, `build/`.

## 6. Исходная версия и хеши

База: **GOG/retail Dark Sun: Shattered Lands 1.10**.

| Файл | Размер | Чистый SHA-256 |
|---|---:|---|
| `DSUN.EXE` | 611 408 | `7bbd84f105b1ebe538a4abdfccdb2bacbf5b4fa763b45fa3a84499780f1d8c96` |
| `GPLDATA.GFF` | 1 383 098 | `405fdadcf703b9ac15d05735e0a74cb41419e9178c6aced9f02538314dd6eb04` |
| `RESOURCE.GFF` | 3 422 240 | `85d0afe53d40f6f1fa0285041531aeee153f170088826a87d1d3b976b5716179` |
| `CINE.GFF` | 3 088 376 | `353162f7ca6ff390300243eb8efbc04f72302c7b0765a28b3b704627464a9c97` |
| `SEGOBJEX.GFF` | 5 067 133 | `8e9fd18debaa6389621dc72586c63465b88f40234637fd461a3ac84f911397ce` |

Пропатченные хеши — в `localization/patch/manifest.json`:

| Файл | Пропатченный SHA-256 |
|---|---|
| `DSUN.EXE` | `2350729dad99d77fe68ee647db25ae7488bc10df1d6f4c30a6a236bb7764bd10` |
| `GPLDATA.GFF` | `9c33e5e68d8efd9319d503592507a92efee4a57b5d6ca428875f86e2671d60d2` |
| `RESOURCE.GFF` | `ba716c0c75c616efd797b1e6fe12980161369e37638e30666ded193103c305a9` |
| `CINE.GFF` | `93dc608c8acfe9a06c8b580c1f6b0a26146b38f8cd501a07cad0054855fe1bc4` |
| `SEGOBJEX.GFF` | `ac488601946f658514c40dba8a0b24930a5962f9178b7b2191703b9ca164ce1b` |

`DSUN.EXE` **всегда** остаётся 611 408 байт: только правки на месте, без
добавления кода и без перемещения строк.

## 7. Общая схема

```
GOG 1.10
  │
  ├─ GPLDATA.GFF ── GPL/MAS-скрипты, NAME 1, арена, релокация
  ├─ RESOURCE.GFF ─ TEXT-пулы, FONT 100, ICON 2048–2051
  ├─ CINE.GFF ───── BMA 8/9, пергаментные заставки
  ├─ SEGOBJEX.GFF ─ premade-отряд
  └─ DSUN.EXE ───── UI/таблицы, 7-битная кириллица, in-place
        │
        ▼
   патч: SDF1-диффы + DSUN.EXE.json (647 правок)
        │
        ├─ apply.py ─────────────► DOSBox / реальный DOS
        ├─ RUPATCH.COM ──────────► реальный DOS
        └─ install.py + engine/ ─► GAME/ + YUANTI/ + ярлыки
```

## 8. Перевод

### Корпус

- 14 050 строк, 214 GPL-чанков + MAS-меню.
- 13 942 `done`, 108 `skip` (пунктуация/пробелы/служебные `END`, `CLOSE`,
  `nada`), 0 `review`, 0 `todo`.
- 584 844 русских символов против 620 539 английских.
- 13 335 уникальных исходных строк.
- 33 слайса, нарезаны по границам чанков, чтобы не рвать диалог.

Рабочие файлы — в `darksunprivate/translation/`:

- `strings_all.csv/tsv/json` — полный корпус;
- `units.tsv` — плоский список;
- `slices/slice_XX.tsv` — входные слайсы;
- `out/slice_XX.tsv` — переводы (строго `id<TAB>текст`);
- `translation_memory.tsv` — уникальные пары;
- `overflow.tsv` — 546 строк с отклонением длины;
- `report.tsv`, `review.tsv`, `validate_all.txt` — QA.

### Кодировка

Игра хранит текст в 7-битных упакованных строках. Русский отображается
через `FONT 100`, у которого латинские коды перекодированы в кириллицу.
Таблица глифов продублирована в:

- `localization/tools/exe_ui.py` (`GLYPH_TO_RU`);
- `localization/tools/build_gff.py` (`GLYPH_TO_RU` / `RU_TO_GLYPH`);
- `engine/game/scripts/Locale.cs` (`glyphs`);
- `localization/docs/ru_transform.rs` (для GPL).

Соответствие (глиф → буква):

```
A А  a а  B Б  b б  C В  c в  D Г  d г  E Д  e д  F Е  f е
G Ё  g ё  H Ж  h ж  I З  i з  J И  j и  K Й  k к  L К  l к
M Л  m л  N М  n м  O О  o о  P П  p п  Q П  q п  R Р  r р
S С  s с  T Т  t т  U У  u у  V Ф  v ф  W Х  w х  X Ц  x ц
Y Ч  y ч  Z Ш  z ш  % Щ  } щ  [ Ъ  ~ ъ  ] Ы  @ ы  ^ Ь  " ь
` Э  + э  { Ю  # ю  | Я  / я
```

Пунктуация: `—`/`–` → `-`, `…` → `...`, кавычки → апостроф-глиф `'`,
неразрывный пробел → обычный. Латинские цифры и `%s`/`%d` остаются как есть.

### Длина и релокация

- Короткие строки, влезающие в исходный слот, правятся на месте.
- Длинные строки выносятся в новые блоки; `ru_transform.rs` пересобирает
  чанк, пересчитывает прыжки, меню и локальные вызовы.
- Межчанковые вызовы `gpl global sub` перенаправляются по карте старых и
  новых смещений всех изменённых чанков.
- Несколько строк намеренно оставлены с ведущими/хвостовыми пробелами:
  игра склеивает фрагменты дословно.

### Арена и `final4`

- Арена — стартовая зона (регион 42). В оригинале есть мягкий затык;
  перевод и пересборка чанков могли его усилить.
- `GPLDATA_final4` — последняя пересборка, в которой исправлены
  межчанковые вызовы и полный цикл арены.
- Проверка: полный цикл арены проходит, `arena: OK`.
- Трасса региона 42: 92 команды, 0 ошибок, совпадает с оригиналом.

### EXE

`DSUN.EXE` правится только на месте, с проверкой «что было». Основные зоны:

- UI-строки и меню — `localization/tools/exe_ui.py`;
- таблица классов около `0x49c00`:
  - ` MAGE` → ` NAD` (МАГ),
  - `CLERIC` → `HRFX` (ЖРЕЦ),
  - `PSlONlC` → `QSJPOJL` (ПСИОНИК);
  - строки упакованы с NUL-разделителями, поэтому замена дополняется
    NUL-байтами и сохраняет offsets;
- статусы (`Okay`, `Stunned`, `Out Cold`, `Dying`, `Dead`, `Animated`,
  `Petrified`, `Gone`) и Alignment — та же упакованная таблица;
- имена заклинаний — `spell_names.py` (точная длина, пробелы-заполнители);
- 34 пси-силы — пул около `0x4aeae` (`DETONATE` → `ВЗРЫВ`, `DISINTEGRATE`
  → `РАСПАД` и т.д.), имена сохранены по длине, таблица указателей около
  `0x44f90` не менялась;
- пси-дисциплины: `Kinetics` → `Кинетика`, `Metabolic` → `Метабол.`,
  `Telepath` → `Телепат`, `Psi-port` → `Пси-порт`;
- `COMPUTER CONTROL IS ` (`0x4a434`) — базовая строка, к ней движок
  приклеивает суффиксы; поэтому возможны `УПРАВЛЕНИЕ ЗАБЛОК` и
  `УПРАВЛЕНИЕ ВЫК` вместо полных форм.

Все 647 правок зафиксированы в `localization/patch/data/DSUN.EXE.json`
как `[offset, expected_hex, replacement_hex]`. Это авторитетный источник:
если нужно изменить EXE, правьте копию и пересоберите патч, а не пытайтесь
восстановить всю историю правок по скриптам.

### Шрифт и меню

- `FONT 100` заменён на шрифт с кириллицей; латинские коды отображают
  русские буквы. Инструмент — `make_font.py` (BDF → GFF `FONT 100`).
- Иконки главного меню `ICON 2048–2051` упакованы в `RESOURCE.GFF`
  (`menu_bitmaps.py`, `pack_menu_icons.py`). Арт черновой (Times Bold),
  при желании заменяется без изменения логики.

### Заставки

- `CINE.GFF`, `BMA 8` и `BMA 9` — две пергаментные вступительные сцены.
- Инструменты: `cine_intro.py`, `cine_order.py`.
- Бэкапы оригинала: `CINE.orig.bak`, `CINE.before_intro.bak` в POC.

### Имена и отряд

- `GPLDATA.GFF` `NAME 1` — имена предметов (`item_names.py`).
- `RESOURCE.GFF` `TEXT` 0–32 (мужские), 100–118 (женские), 200–207
  (три-крин) — пулы имён (`name_pools.py`).
- `SEGOBJEX.GFF` — шаблоны premade-отряда.
- `engine/game/party/premade.json` хранит имена в глифовой кодировке:
  `Baral` → Барак, `Sfrjm` → Серил, `Eurdao` → Дурган,
  `L'tjlla` → К'тикка.

## 9. Патч

### Формат `SDF1`

```
'SDF1' + u32 old_len + u32 new_len + ops
  'A' + u32 n + n literal bytes          — вставить новые байты
  'C' + u32 offset + u32 n               — скопировать n байт из оригинала
```

Реализация — `localization/tools/simplediff.py` (и копия в `patch/`).
Патч не требует `gff-cat`; применяется чистым Python.

### Манифест

`localization/patch/manifest.json` содержит:

- базовую версию (`GOG 1.10`);
- SHA-256 чистого и пропатченного файла;
- имя диффа или таблицы правок.

`apply.py`:

- проверяет хеши исходников;
- делает бэкап в `darksun-ru-backup/`;
- пишет журнал `darksun-ru-applied.json`;
- `--verify` показывает `original`/`patched`/`unknown`;
- `--unapply` восстанавливает файлы и удаляет журнал;
- повторное применение без `--unapply` запрещено.

### Пересборка

`build_patch.py` сравнивает `DARKSUN_ORIG` и `DARKSUN_POC`:

- для четырёх GFF — `make_patch` (блочный дифф);
- для `DSUN.EXE` — поиск непрерывных отличий, запись таблицы;
- проверяет, что длина EXE не изменилась;
- копирует `simplediff.py` в патч.

## 10. DOS-патчер

`localization/dos-patch/`:

- `RUPATCH.ASM` — исходник, NASM, `cpu 386`, `org 100h`;
- `RUPATCH.COM` — ~10,4 КБ, real mode, без расширителя;
- `DSUN.EDT` — таблица правок EXE;
- `*.SDF` — диффы в 8.3-именах (`GPL.SDF`, `RES.SDF`, `CINE.SDF`, `SEG.SDF`);
- `dist/darksun-ru-dos-patch.zip` — готовый пакет для DOS.

Алгоритм:

1. Открыть `GPL.SDF`, проверить `SDF1` и старый размер.
2. Проверить размер целевого GFF.
3. Сделать `*.BAK`, если его ещё нет.
4. Потоково применить операции `A`/`C` через временный `*.NEW`, затем
   переименовать.
5. Для `DSUN.EXE` — открыть `DSUN.EDT`, для каждой записи сверить
   ожидаемые байты и записать замену.
6. При несовпадении — сообщить и не портить файл.

Требования: 386+, DOS 5+/FreeDOS, ~32 КБ conventional memory, ~1,2 МБ диска.
Проверено в DOSBox-X: все пять хешей совпали, повторный запуск выдал
`wrong file size.` и файлы не изменил. Ограничение: проверка версии по
размеру и отпечаткам, без CRC32.

`DSUN.EDT`:

```
'EDT1' + u32 count
  u32 offset, u8 expect_len, expect, u8 replace_len, replace
```

Сборка: `python3 make_edt.py`.

## 11. Установщик

> **С 1.0** Windows собирается **NSIS** (`windows.nsi`), Inno Setup удалён:
> ярлыки ведут прямо на exe, `.bat` нет. macOS — `dmgbuild` (фон-инструкция,
> одна иконка, без `Applications`/README). Старое описание Inno ниже
> оставлено исторически.

`localization/installer/install.py`:

- проверяет SHA-256 пяти файлов;
- копирует игру, исключая `DOSBOX/`, `__redist/`, `cloud_saves/`,
  `unins*`, `goglog.ini`, `.pdf`;
- применяет патч;
- если рядом с `install.py` есть `DOSBOX/`, копирует его в результат (`--no-dosbox` отключает);
- копирует `engine/` в `YUANTI/`;
- создаёт ярлыки:
  - macOS: `Запустить Dark Sun (DOSBox).command`,
    `Запустить Dark Sun (yuan-ti).command`;
  - Windows: `.bat`;
  - Linux: `.sh`;
- macOS: `xattr -cr` и `codesign --force --deep --sign -` для `.app`;
- пишет `README-RU.txt`.

Структура результата:

```
DarkSun-RU/
  GAME/       пропатченная DOS-версия
  YUANTI/     движок с русским UI
  ярлыки
  README-RU.txt
```

В 1.0 ярлыки монтируют `GAME/` как `C:`: Windows NSIS — DOSBox `-c "mount c ."` из рабочего каталога ярлыка; macOS/Linux — прямо на `GAME`. Звук: **Sound Blaster Pro II/SB16, порт 220, IRQ 5, DMA 1**. IRQ 7 конфликтует с LPT и оставляет цифровые эффекты без звука.

Готовые архивы:

```
~/Downloads/DarkSun_RU_translation/ship/dist/
  DarkSunRU-Setup-1.0.exe
  DarkSun-RU-1.0-macos.dmg
  DarkSun-RU-1.0-x86_64.AppImage
  darksun-ru-dos-patch-1.0.zip
  SHA256SUMS-1.0.txt
```

В архивах нет игровых файлов. Каждый несёт DOSBox Staging 0.83.1 под свою
платформу (SB Pro II, порт 220, IRQ 5, DMA 1); лицензия и версия —
`localization/installer/DOSBOX.md`, версия сборки — `localization/installer/VERSION.txt`.
Инструкция по упаковке — `localization/installer/README.md`.

## 12. yuan-ti

Форк основан на yuan-ti, коммит `f61c5bd` (merge PR #162, quick-cast bar).
Godot **4.7.2 .NET**, **.NET 10**.

Что изменено:

- `engine/game/scripts/Locale.cs` + `Localizations.cs` — модули языка:
  - язык из `DARKSUN_LANG`, сохранённого `[ui] language` или модуля с
    `"default": true` (в этой сборке — `ru`); fallback `en` по каждому ключу;
  - `Get(key)` / `Tr(english)` / `TrFormat` / `Plain` / `Format` / `Decode` /
    `Upper(text)`;
  - кодек — данные: `localizations/<lang>/codec.json` с `encode`/`decode`
    (русский — глифы `FONT 100`, немецкий — умлауты). Латинские языки кодека
    не требуют.
- `engine/game/localizations/<lang>/` — `locale.json` (id, name, codec,
  default) и `strings.json`. Сейчас: `en` (полный fallback), `ru`, `de`.
  Добавить язык = папка, а не правка движка.
- `engine/tools/localize.py` — создать язык из `en`, список непереведённых
  ключей, батчи для перевода, слияние ответов, проверка ключей и
  плейсхолдеров.
- `localization/tools/exe_strings.py` — извлекает строки из `DSUN.EXE` с
  offset; `--decode` применяет кодек языка. Немецкий дамп (10 130 строк,
  SHA-256 `efbda1a6…`) — в приватном `extract/de/DSUN.EXE.strings.json`.
- Headless-проверки адаптированы под локализованные данные: сравнение через
  `Locale.Decode`/`Locale.Plain`, поиск объявлений арены по состоянию, а не по
  английскому тексту, имена заклинаний в модах — по наличию, шрифт — по
  разобранным глифам, а не по исходным байтам/метрикам.
- Матрица: на `ru` и `de` проходят все быстрые проверки. В немецком `RGN2A`
  скрипт региона при входе снимает `Blocked` с клетки `(31,21)`
  (`REQUEST(10, gname[7], 31, 21)` при `gflag[20] == 0`); это законное
  поведение, не потеря состояния. `--check-memory` теперь отличает такое
  разблокирование (только `Blocked`, повторяется при повторном входе) от
  реальной потери флагов и печатает его как примечание.
- `--check-defiling/storm/effect-spells` долгие и на английской версии тоже
  (не регрессия локализации).
- Игровые GFF/EXE-переводы остаются модом, а не частью движка.
- Апстрим-ветка `localization-modules` от `f61c5bd` (только generic-слой и
  `en`, без переводов) отправлена как PR #165:
  https://github.com/CalvinRodo/yuan-ti/pull/165
- UI-экраны используют `Locale.Tr(...)`: меню, настройки, сохранения,
  персонаж, инвентарь, диалоги, боевой лог, mods.
- `engine/game/party/premade.json` — имена premade-отряда в глифовой
  кодировке (см. §8).
- `Main.cs` — `PortableDirectory()`: ищет `GAME/`, `game/` или `dark_sun/`
  рядом с исполняемым файлом (до 6 уровней вверх), чтобы движок из `YUANTI/`
  находил `GAME/`.
- `CinematicPlayer.cs` — правки под русские заставки/шрифт.
- `premade.json`, `project.godot`, `.csproj` — сопутствующие правки.

### Альтернативные корпуса, Unicode и фикстуры

- Модуль локализации может нести целый корпус: `user://localizations/<id>/`
  с `locale.json` (`name`, `author`, `corpus`, опционально `font`) и
  `GPLDATA.GFF`. Движок берёт его для GPL/MAS (диалоги, меню, логика), а
  `RESOURCE.GFF`, карты и звук — из установки/модов. Выбор: Options ›
  **Text corpus**, `DARKSUN_CORPUS` или `--corpus`; сохраняется в
  `[ui] corpus`.
- `localization/tools/install_corpus.py` кладёт собственный `GPLDATA.GFF`
  игрока в такой модуль. В публичном репозитории нет ни корпуса, ни ассетов.
- GPL raw-строки (kind 2): CP866, каждый байт повёрнут влево на 2, конец —
  декодированный `0x03`. `GplDecoder`/`CodePage866` это читают,
  `GplMachine.TextTransform` отдаёт Unicode в корпусном режиме.
- `UnicodeFonts` (+ `engine/game/fonts/NotoSans-Regular.ttf`, OFL) рисует
  корпусные диалоги 8 px; игровой `FONT 100` получает Noto как fallback для
  глифов вне его 256 знаков. Codec для нового языка не обязателен.
- `GffBuilder` (Data) пишет минимальный GFF; тесты `GffBuilderTests`,
  `FixtureGame`/`FixtureGameTests` гоняют MAS 99 и GPL 1 без коммерческих
  файлов. CLI `DarkSun.Fixture` + `DarkSun.ScriptRun` дают ручной прогон:
  `GPLDATA.GFF` 111 байт, `RESOURCE/SEGOBJEX` по 26 байт, 0 errors.
- Upstream PR #165 («UI language modules», `CalvinRodo/yuan-ti`): ветка
  `localization-modules` от `f61c5bd`, коммиты `cdab9e9` (модули языка) и
  `238f277` (Noto Sans + fallback). В PR только generic-слой; ни перевода,
  ни корпуса STORM TEAM, ни наших GFF там нет. Worktree:
  `/Users/artnavsegda/Documents/GitHub/yuan-ti-upstream`.
- Публичный патч 1.0 остаётся без гибридных ассетов STORM TEAM; гибрид —
  только в `darksunprivate/poc/final`.

### STORM TEAM: что найдено (приватно)

- DOS-перевод: CP866, резидентные `RUSFONT.COM`/`RUSKEY.COM`; автор указан
  на титуле (`ПЕРЕВОД: STORM TEAM`). Не модульный: `DSUN.EXE` и GFF
  перепакованы, ресурсы не совместимы с нашим патчем файл-в-файл.
- `CINE.GFF`: `BMP 1–3, 10–11, 14–20` и `BMA 9` — drop-in по кадрам;
  `BMA 8` — 43 кадра против наших 74, но формат тот же. Работает только в
  паре с их `ACF 8`: таблица чанков `43/59930 + 42/12241`; без неё движок
  режет BMA неправильно (`image data is truncated`). Полное интро: 84,5 с,
  1122 кадра, 0 ошибок.
- `RESOURCE.GFF`: 38 текстовых `ICON`-плашек, 5 BMP, `FONT 100` CP866;
  9 пиктограмм 16×16 отличаются случайно, их не берём. Наши `ICON 2048–2051`
  оставлены.
- GPL/MAS: kind 2 (`STR_RAW`), CP866, каждый байт ROL2; конец — decoded
  `0x03`. Извлечено **14 050** строк, **13 313** уникальных (как наш корпус).
  `gpl_parser`/C# `GplDecoder` исправлены; полный дамп — в
  `extract/other-ds1/gpl/`.
- `DSUN.EXE`: in-place, 8 384 изменённых байта, 4 034-байтный пул строк в
  нулевом кейве `0x51E1C`, правки указателей и `movzx` для CP866; не новый
  движок и не отдельный загрузчик.
- Всё это не публикуется: только `darksunprivate`, до разрешения авторов.

Сборка:

```bash
cd engine
make engine-build
make engine-export
```

Экспорт идёт в `build/<platform>/`. Проверенные сборки:

- macOS: `Dark Sun Engine.app` (arm64, ad-hoc подпись);
- Windows: `DarkSunEngine.exe` + `.pck` + `data_DarkSunEngine_windows_x86_64/`;
- Linux: `DarkSunEngine.x86_64` + `.pck` + `data_DarkSunEngine_linuxbsd_x86_64/`.

`export_presets.cfg` включает `*.json`, поэтому `localizations/*/strings.json` попадают
в `.pck`. Если добавляете новые JSON, проверьте `include_filter`.

## 13. Тестирование

### Пройдено

- `apply.py` на чистой GOG 1.10: хеши после патча совпадают, `--unapply`
  возвращает оригинал.
- `RUPATCH.COM` в DOSBox-X: пять файлов совпали с эталоном; повторный
  запуск отказался, файлы не изменились.
- Арена: полный цикл, `arena: OK`.
- Регион 42: 92 команды, 0 ошибок, совпадение с оригиналом.
- macOS: установщик создаёт `GAME/`/`YUANTI/`, ярлыки запускаются,
  quarantine снимается.
- yuan-ti: сборки macOS/Windows/Linux экспортированы, портативный `GAME/`
  находится.
- `make engine-test`: **100** Data + **463** Game, включая `GffBuilder` и
  `FixtureGame` (MAS 99/GPL 1 без коммерческих файлов).
- `DarkSun.Fixture` + `DarkSun.ScriptRun`: 1 run, 2 instructions, 0 errors.
- Корпус STORM TEAM: полное интро с `ACF 8`+`BMA 8` — 84,5 с, 1122 кадра,
  0 ошибок; диалоги в Unicode-шрифте и с нашим шрифтом.
- Upstream PR #165: языковые модули + Noto fallback; греческая строка в
  английских настройках рисуется fallback'ом.

### Не пройдено / требует внимания

- Чистые Windows и Linux: установщик и ярлыки (пользователь тестирует).
- FreeDOS/реальный DOS: только DOSBox-X.
- Долгий прогон сюжета после `final4`: пройдены арена и регион 42,
  полный сюжет не отыгран.
- Литературная вычитка: не делалась.
- Остаточная латиница в EXE: `Error 111865`, `UNKNOWN`,
  `NO MISSILE WEAP` и подобные служебные строки.
- `COMPUTER CONTROL IS ` + суффикс даёт сокращённые формы.

## 14. Известные проблемы и решения

### «После патча игра не запускается»

1. Проверьте, что это GOG/retail 1.10: `apply.py --verify` скажет
   `original`/`patched`/`unknown`.
2. Убедитесь, что `DSUN.EXE` ровно 611 408 байт.
3. Не запускайте игру из папки с русскими путями в старом DOSBox —
   используйте ярлык установщика.
4. DOSBox-X: `GAME/` монтируется как `D:`, не `C:`.

### «Нет цифровых звуков»

IRQ 7 конфликтует с LPT. Выставьте Sound Blaster Pro II, порт 220,
**IRQ 5**, DMA 1.

### «Кракозябры в DOS»

Проверьте, что применён именно патч, а не только скопирован `FONT 100`.
Шрифт и текст должны быть из одного пакета.

### «Патч не применяется: already applied»

Есть журнал `darksun-ru-applied.json`. Сначала `--unapply`, затем
применяйте снова. Не удаляйте журнал вручную, если нужен откат.

### «RUPATCH: wrong file size»

Файл уже пропатчен или это другая версия. Патчер не трогает файлы при
несовпадении размера. Восстановите из `*.BAK` или чистой установки.

### «Не собирается yuan-ti»

Проверьте Godot 4.7.2 **.NET** (не обычный), .NET 10 SDK, шаблоны экспорта
4.7.2. `make engine-build` должен пройти до экспорта.

## 15. Окружение и версии

- macOS (Apple Silicon), zsh.
- Python: системный `/usr/bin/python3` 3.9.6 (Tkinter), Homebrew Python 3.15
  без Tkinter.
- Godot 4.7.2 .NET; .NET 10 SDK.
- Godot-MCP (Ivan Murzak) 0.43.0 + `gamedev-mcp-server` 9.6.4.0:
  `engine/game/addons/godot_mcp`, плагин включён в `project.godot`.
- NASM 3.02 (Homebrew).
- DOSBox-X (`/Applications/dosbox-x.app`).
- OpenDS: `https://github.com/VirInvictus/opends`, коммит `4425eb5`;
  `ru_transform.rs` лежит в `tools/gpl-asm/examples/`, собирается
  `cargo build --release`.
- Дамп дизассемблера: `gpl-disasm GPLDATA.GFF --all -o disasm_all --json`.

## 16. Карта файлов

### `localization/tools/`

| Файл | Назначение |
|---|---|
| `build_gff.py` | сборка GPLDATA из worksheet, релокация, межчанковые вызовы |
| `build_patch.py` | SDF-диффы + `DSUN.EXE.json` |
| `simplediff.py` | формат `SDF1` |
| `exe_ui.py` | UI-строки `DSUN.EXE` |
| `spell_names.py` | таблица имён заклинаний |
| `item_names.py` | `NAME 1` |
| `name_pools.py` | `TEXT`-пулы имён |
| `make_font.py` | `FONT 100` из BDF |
| `menu_bitmaps.py` | генерация иконок меню |
| `pack_menu_icons.py` | упаковка `ICON 2048–2051` |
| `cine_intro.py` | перевод пергаментных заставок |
| `cine_order.py` | порядок/сборка CINE |
| `merge.py` | сборка `strings_all.*` |
| `validate.py` | проверки слайсов |
| `qa.py` | пост-QA |
| `make_retry.py` | повторные прогоны |
| `spin_translate.py` | перевод заклинаний/псионики |
| `verify_output.py` | сверка вывода |
| `tmp_b27.py` | вспомогательный прогон |

### i18n, Unicode и фикстуры

| Путь | Назначение |
|---|---|
| `engine/game/scripts/Localizations.cs` | модули языка и корпуса, `user://localizations`, author/corpus/font |
| `engine/game/scripts/UnicodeFonts.cs` | Unicode-шрифт для корпусных диалогов, Noto по умолчанию |
| `engine/game/fonts/NotoSans-Regular.ttf` + `OFL.txt` | базовый Unicode fallback, SIL OFL |
| `engine/src/DarkSun.Game/Scripting/GplDecoder.cs` | raw-строки: ROL2 + CP866 |
| `engine/src/DarkSun.Data/Text/CodePage866.cs` | CP866 → Unicode |
| `engine/src/DarkSun.Data/Gff/GffBuilder.cs` | синтетический GFF для тестов/фикстур |
| `engine/tools/DarkSun.Fixture/` | генератор `GPLDATA/RESOURCE/SEGOBJEX` без игры |
| `engine/tests/.../FixtureGame*.cs` | тесты фикстуры и прогона MAS/GPL |
| `localization/tools/install_corpus.py` | установка чужого `GPLDATA.GFF` в `user://localizations/<id>/` |
| `darksunprivate/extract/other-ds1/` | STORM TEAM: ассеты, корпус GPL, скриншоты, скрипты |

### `localization/patch/`

| Файл | Назначение |
|---|---|
| `manifest.json` | версия, хеши, имена диффов |
| `data/*.sdf` | диффы GFF |
| `data/DSUN.EXE.json` | 647 правок EXE |
| `apply.py` | применение/откат/проверка |
| `simplediff.py` | применение `SDF1` |

### `localization/dos-patch/`

| Файл | Назначение |
|---|---|
| `RUPATCH.ASM` | исходник DOS-патчера |
| `RUPATCH.COM` | собранный патчер |
| `DSUN.EDT` | таблица правок для DOS |
| `*.SDF` | диффы 8.3 |
| `make_edt.py` | `DSUN.EXE.json` → `DSUN.EDT` |
| `dist/` | zip и README для DOS |

## 17. Журнал решений

- **Патч только изменениями.** Полные GFF/EXE не распространяются.
- **`SDF1`, а не `gff-cat`.** Применение не требует внешних бинарников;
  `gff-cat` нужен только для сборки GFF.
- **EXE in-place.** `DSUN.EXE` не растёт; все строки проверяются по
  исходным байтам.
- **Кириллица через `FONT 100`.** Латинские коды перекодированы; это
  позволяет сохранить движок и формат строк.
- **Релокация длинных строк.** `ru_transform.rs` пересобирает чанк и
  пересчитывает прыжки/меню/локальные вызовы; межчанковые вызовы
  перенаправляются отдельно.
- **`GPLDATA_final4`.** Последняя пересборка с исправлением арены и
  межчанковых вызовов; после неё восстановлен `NAME 1`.
- **Звук: IRQ 5.** IRQ 7 конфликтует с LPT.
- **DOSBox-X: `D:`.** `C:` по умолчанию занят `~/dos/C`.
- **macOS: снимать quarantine и переподписывать.** Иначе Gatekeeper
  блокирует скачанный `.app`.
- **Корпус — данные игрока.** Модуль локализации ссылается на собственный
  `GPLDATA.GFF`; движок не поставляет чужие тексты/ассеты.
- **GPL raw = ROL2 + CP866.** Kind 2 читается поворотом байта влево на 2 и
  CP866; ассемблер пока умеет только 7-битные packed-строки.
- **BMA 8 = пара с ACF 8.** Таблица чанков в ACF задаёт нарезку BMA;
  подмена только BMA ломает срезы. Пара 43+42 кадра работает.
- **Unicode-шрифт + fallback.** Noto Sans (OFL) для корпусов и как fallback
  к `FONT 100`; codec остаётся только для аутентичного легаси-рендера.
- **Фикстуры локально.** `GffBuilder`/`DarkSun.Fixture` уже покрывают
  GPL/MAS-тесты; upstream PR для них не отправляли — сначала обкатка.
- **darksun-recompiled — oracle, не зависимость.** Он полезен для сверки
  поведения, но проект молодой, а его C — производная игры.
- **Редакторы — свободная ниша.** Карт/диалогов/скриптов общей GUI-среды
  нет; DarkSunRE закрывает ресурсы/UI, OpenDS — форматы/GPL.
- **STORM TEAM — приватно.** Ассеты/текст не публиковать без разрешения;
  кредит `ПЕРЕВОД: STORM TEAM`; гибридный патч не в релизе.
- **Приватные данные отдельно.** Извлечённый текст и производные файлы
  не должны попасть в публичный репозиторий.

## 18. Что делать дальше

1. Прогнать установщики на чистых Windows/Linux; проверить ярлыки,
   `GAME/`, `YUANTI/`, звук.
2. Проверить macOS `Install.command` после скачивания zip (quarantine,
   подпись, запуск движка двойным кликом).
3. По результатам тестов исправить `install.py`/ярлыки.
4. Дождаться ревью upstream PR #165; не смешивать с ним корпуса, фикстуры
   и Dark Sun-перевод.
5. Обкатать корпуса/фикстуры локально; решить, нужен ли `minigame` fixture
   с картой/UI для Godot-проверок.
6. Решить, делать ли прототип редактора (карты/диалоги/скрипты) на
   GffBuilder/OpenDS/DarkSunRE; это отдельный проект, не 1.0.1.
7. STORM TEAM: согласовать использование и кредит; до разрешения ассеты и
   текст не публиковать, гибридный патч не выпускать.
8. Литературная вычитка: начать с `overflow.tsv`, `report.tsv`, затем
   плотные диалоги; правки — в `out/slice_XX.tsv`, затем `merge.py`,
   `build_gff.py`, `build_patch.py`, обновить патч.
9. Почистить остаточную латиницу в EXE, где хватает места; после правок
   пересобрать `DSUN.EXE.json` и `DSUN.EDT`.
10. При желании — CRC32 в DOS-патчер и обновление релизных zip.

## 19. Если что-то потерялось

- Пропатченные эталоны → `darksunprivate/poc/final/`.
- Перевод и память → `darksunprivate/translation/`.
- Готовый патч → `localization/patch/`.
- Промежуточные `.bak` → `darksunprivate/poc/history/` (и архивная копия
  в `~/dosbox/DarkSunRU_poc/`).
- Исходные zip → `~/Downloads/DarkSun_RU_translation/ship/dist/`.
- Движок → `engine/`; старые сборки → `yuan-ti-ru-release/build/`.
- STORM TEAM (ассеты, GPL-корпус, скриншоты, скрипты) →
  `darksunprivate/extract/other-ds1/`.
- Upstream PR #165 → worktree `/Users/artnavsegda/Documents/GitHub/yuan-ti-upstream`,
  ветка `localization-modules`; не путать с `darksunrus`.
- Внешние проекты → `VirInvictus/opends`, `TimQuester/DarkSunTools`
  (DarkSunRE), `daaki85/darksun-recompiled`, `daaki85/darksun-obsidian-edition`.

Если приватный репозиторий недоступен, патч всё равно можно применять:
`localization/patch/` самодостаточен. Для пересборки нужны чистая игра и
пропатченная копия; без `poc/final` восстановить её из одних скриптов
нельзя — часть правок EXE делалась вручную.

## 20. DS2: preliminary

- Разбор форматов: `docs/ds2-analysis.md` (публично).
- Извлечение: `localization/tools/ds2_strings.py`; корпус — в приватном
  `extract/ds2/` (floppy-версия, сентябрь 1994).
- Корпус перевода: приватный `translation/ds2/` — 15 482 строки, 858 509
  символов, 54 слайса; перевод не начат, `out/slice_XX.tsv` пустые.
- Пайплайн: `localization/tools/ds2_corpus.py` (`build`, `validate`, `merge`);
  правила — `translation/ds2/TRANSLATION_GUIDE.md`, термины —
  `translation/ds2/glossary.tsv`.
- DS2 в C#-движке пока не запускается: нужны `OBJEX.GFF`, `RESFLOP.GFF`,
  `MAP `, DS2-сейвы и флики. Python-тулкит читает GFF/регионы/картинки
  частично.
- Открытые вопросы: сопоставление имён предметов (`TEXT 1000` ↔ RDFF ↔
  `ITEMS.BIN`), динамические `ENTRY(text=<name>)`, эвристический диапазон UI
  в `dsun.exe`, отсутствие `GPLX`.

