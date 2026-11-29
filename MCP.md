# Запуск отладочной версии yuan-ti с Godot-MCP

В проект встроен **Godot-MCP** Ивана Мурзака: аддон
`engine/game/addons/godot_mcp` + сервер `gamedev-mcp-server`. Он даёт
RQL-запросы к сцене, `csharp-exec`, `game-run` и скриншоты редактора/камер.

## 0. OpenCode Code Mode — как вызывать MCP

В OpenCode эти инструменты доступны **только внутри `execute`**, не как
обычные tool-calls:

```js
// проверить, видит ли MCP запущенный Godot
await tools.godot.get_debug_output()

// запустить проект через MCP (projectPath — абсолютный)
await tools.godot.run_project({ projectPath: "/Users/artnavsegda/Documents/GitHub/darksunrus/engine/game" })

// найти остальные MCP-инструменты
await search({ query: "godot screenshot scene" })
```

Важно:

- CLI-запуск `Godot --path engine/game` **не регистрируется** в MCP;
  `tools.godot.get_debug_output()` на нём отвечает
  «No active Godot process».
- Для MCP-дебага используйте `tools.godot.run_project` или редактор,
  запущенный с `GODOT_MCP_START_SERVER=1` (см. §2).
- `run_project` не передаёт `--load=auto` и переменные окружения. Игру
  движок найдёт через стартовый экран, `DARKSUN_DIR`/`[game] directory`
  или симлинк `dark_sun/`; сейв загружается вручную из меню.
- Для интерактивного запуска с сейвом удобнее CLI
  (`-- --load=auto`), но его логи доступны только в терминале/`screencapture`,
  не через MCP.

Текущий MCP URL: `http://localhost:26316/mcp` (порт зависит от пути проекта).

## 1. Окружение

```bash
export DOTNET_ROOT="$HOME/.dotnet"
export PATH="$DOTNET_ROOT:$PATH"
export DARKSUN_DIR="/Users/artnavsegda/dosbox/DarkSunRU_poc"   # или чистая игра
export GODOT_MCP_CONNECTION_MODE=Custom
export GODOT_MCP_START_SERVER=1
```

`DARKSUN_DIR` — папка с `GPLDATA.GFF` и остальными файлами. Для проверки
перевода берите пропатченный POC; для сравнения с оригиналом — чистую
GOG-установку.

## 2. Запуск

Для скриншотов нужен **не headless** редактор (нужен GPU):

```bash
"/Users/artnavsegda/.local/opt/Godot_mono.app/Contents/MacOS/Godot" \
  --editor --path engine/game
```

Для `game-run`, логов и `rql-*` достаточно headless:

```bash
"/Users/artnavsegda/.local/opt/Godot_mono.app/Contents/MacOS/Godot" \
  --headless --editor --path engine/game
```

При старте аддон:

- читает `project.godot` (`editor_plugins` уже включает `godot_mcp`);
- поднимает `gamedev-mcp-server` на порту, производном от пути проекта;
- пишет `.ai-game-dev/session.json` (gitignored);
- подключается к серверу по WebSocket `/hub/mcp-server`.

Текущий проект: `pin=ace01919`, порт **26316**, MCP URL
`http://localhost:26316/mcp`.

## 3. Подключение OpenCode

В `~/.config/opencode/opencode.jsonc`:

```jsonc
"ai-game-developer": {
  "type": "remote",
  "url": "http://localhost:26316/mcp",
  "codemode": true
}
```

Порт меняется, если изменить путь проекта или `portOverride` в
`.ai-game-dev/project.json`. Актуальный порт виден в логе Godot:

```
[Godot-MCP] local server default port -> ProjectIdentity-derived host http://localhost:26316.
```

После изменения конфига перезапустите OpenCode (или дождитесь
переподключения MCP).

## 4. Что доступно

| Инструмент | Назначение |
|---|---|
| `rql-query` | читать сцену, ноды, свойства, `console`, `gameLog`, `editor`, `project` |
| `rql-mutate` | менять сцену/ресурсы/настройки, `editor | call SaveScene()` |
| `csharp-exec` | выполнить C# в редакторе (доступ к `EditorInterface`, сцене) |
| `game-run` | запустить игру **headless** на N секунд, вернуть логи/ошибки |
| `screenshot-viewport` | PNG 2D/3D-вьюпорта редактора |
| `screenshot-camera` | PNG с `Camera2D`/`Camera3D` в открытой сцене |
| `screenshot-isolated` | рендер отдельной `Node3D` |
| `script-*` | читать/создавать/менять/собирать C#-скрипты |

Примеры:

```
rql-query: nodes | select $ref name class path
rql-query: editor | select isPlaying editedScene selection
rql-query: console | where logType == "Error" | sort sequence desc | first 10
rql-mutate: editor | call SaveScene()
```

## 5. Скриншоты игры

MCP-скриншоты снимают **редактор/камеру открытой сцены**, а не отдельное
окно запущенной игры. Для кадров из самой игры используйте встроенный флаг
движка:

```bash
cd /Users/artnavsegda/Documents/GitHub/darksunrus
make engine-run ARGS="--new-game --region=42 --screenshot=/tmp/darksun.png --screenshot-after=6"
```

Или напрямую:

```bash
"$GODOT" --path engine/game -- \
  --new-game --region=42 --screenshot=/tmp/darksun.png --screenshot-after=6
```

Флаг `--screenshot` есть у `RegionView` и `RetroScreen`; после сохранения
игра завершается. Для интерактивной отладки запускайте без `--screenshot` и
снимайте окно системы (`screencapture`/REA).

## 6. Состояние игры

- `game-run` возвращает stdout/stderr и ошибки за N секунд — удобно для
  воспроизведения падений.
- `rql-query gameLog` показывает, что игра напечатала при запуске из
  редактора.
- Для точечных проверок есть `--check-*` (см. `engine/README.md`):
  `--check-arena`, `--check-region`, `--check-save`, `--check-combat` и т.д.
- Полноценного live-дампа состояния (партия, регион, флаги) через MCP пока
  нет: для этого нужен runtime-мост внутри игры. Если он понадобится —
  добавляется как autoload + HTTP/stdio endpoint.

## 7. Если не работает

- `server rejected authorization token` — конфиг указывает на старый сервер
  или неверный порт. Остановите старый `gamedev-mcp-server`, запустите
  редактор с `GODOT_MCP_START_SERVER=1`.
- `screenshot ... empty image` — Godot запущен с `--headless`. Для
  скриншотов нужен обычный запуск с GPU.
- Порт занят — убейте старый процесс:
  `lsof -nP -iTCP:26316 -sTCP:LISTEN`.
- Аддон не загрузился — проверьте `engine/game/project.godot`:
  `enabled=PackedStringArray("res://addons/godot_mcp/plugin.cfg")`, и
  пересоберите `dotnet build engine/DarkSun.sln`.
