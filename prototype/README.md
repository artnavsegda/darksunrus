# Two Realities — прототип сцены

Минимальный Godot-прототип к концепции из `DESIGN.md`: 320×200, два мира,
портреты, диалог и выборы.

## Запуск

```bash
export DOTNET_ROOT="$HOME/.dotnet"
export PATH="$DOTNET_ROOT:$PATH"
"$HOME/.local/opt/Godot_mono.app/Contents/MacOS/Godot" --path prototype/godot
```

Управление:

- `Tab` — переключить Хольмгардр / современный город;
- `1`, `2`, `3` — выбрать реплику;
- `R` — сбросить сцену.

Скриншоты: `godot/preview-fantasy.png`, `godot/preview-modern.png`
(960×600, nearest 3×), нативные 320×200 — `*-native.png`.

## Что это

- `godot/` — проект, `Main.gd` собирает сцену кодом;
- `godot/art/` — оригинальный placeholder, сгенерированный
  `tools/make_art.py`; работы Селезнева не копируются;
- `godot/fonts/NotoSans-Regular.ttf` — временный шрифт (OFL), не пиксельный;
- `godot/smoke.tscn` — dev-сцена для MCP: строит прототип и выходит.

## MCP

```js
await tools.godot.run_project({
  projectPath: "/Users/artnavsegda/Documents/GitHub/darksunrus/prototype/godot",
  scene: "res://smoke.tscn",
})
```

`Smoke.gd` печатает `SMOKE START` / `SMOKE OK` и завершает процесс, чтобы
`get_debug_output` показал результат.

## Ограничения

Это проверка вёрстки и атмосферы, не финальный арт и не финальная проза.
Шрифт, портреты и фоны — заглушки; для игры нужен пиксельный шрифт,
оригинальные ассеты и нормальный UI-слой.
