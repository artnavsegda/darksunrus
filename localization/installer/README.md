# Установщик

`install.py` берёт чистую GOG/retail 1.10, проверяет SHA-256 пяти файлов,
копирует игру, применяет `patch/`, добавляет собранный движок yuan-ti и
создаёт ярлыки.

```bash
python3 install.py --source "/path/to/Dark Sun" --dest ~/Games/DarkSun-RU
python3 install.py --gui
```

Флаги: `--no-dosbox`, `--no-yuanti`.

GUI требует Tkinter. На macOS в Python 3.15 из Homebrew его нет; используйте
`/usr/bin/python3` (3.9.6) или `Install.command`.

На Windows `Install.bat` запускает графический установщик на PowerShell
WinForms и вложенный `PYTHON/python.exe`; системный Python и `py` не нужны.

## Как собрать дистрибутив

1. Соберите движок (см. `../../engine/README.md`):

   ```bash
   make engine-export       # build/{linux,windows,macos}/
   ```

2. Разложите пакет под нужную платформу:

   ```
   dist/darksun-ru-installer-<platform>/
     install.py
     install.sh | Install.command | Install.bat
     README-INSTALL.txt
     patch/                 (= localization/patch/, без __pycache__)
     engine/                (содержимое build/<platform>/)
   ```

   macOS: распакуйте `build/macos/DarkSunEngine.zip`, положите
   `Dark Sun Engine.app` в `engine/`.

3. Соберите zip:

   ```bash
   cd dist && zip -qr darksun-ru-installer-macos.zip darksun-ru-installer-macos
   ```

Каждый архив несёт свой **DOSBox Staging 0.83.1**, поэтому отдельная
установка DOSBox не нужна; см. [`DOSBOX.md`](DOSBOX.md). В архивах нет
игровых файлов — только движок, патч, установщик и DOSBox.

Версия: **0.99** (`VERSION.txt`); исправленный Windows GUI — 0.99.1.
Размеры: macOS ~205 МБ, Windows ~96 МБ, Linux ~101 МБ.

## macOS

Скачанный `.app` несёт quarantine и старую ad-hoc подпись. `install.py`
выполняет `xattr -cr` и `codesign --force --deep --sign -` для копии в
`YUANTI/`. Если запускаете движок вручную из архива, сделайте то же самое.

## Windows: нативный установщик

`windows.nsi` — сценарий **NSIS**. Он даёт обычный мастер `.exe`: выбор
папки игры и назначения, галочки DOSBox/yuan-ti, ярлыки, uninstall. Python и
`py` на машине игрока не нужны: рядом кладётся `PYTHON/` (CPython
embeddable), а `install.py` запускается из мастера.

Сборка:

```bash
# payload: install.py, PYTHON/, patch/, engine/, DOSBOX/, SOUND-SB.CFG,
# SOUND-MIDI.CFG, VERSION.txt; icons/ — рядом со сценарием.
makensis windows.nsi
# -> output/DarkSunRU-Setup-<version>.exe
```

Ярлыки ведут прямо на `YUANTI\DarkSunEngine.exe` и `DOSBOX\dosbox.exe`;
`.bat`-обёрток нет. DOSBox монтирует `GAME` как `C:` через `mount c .` из
рабочего каталога ярлыка, поэтому пробелы в пути не мешают. Uninstall
удаляет игру, движок, DOSBox, иконки, конфиг и ярлыки.

В Windows-релизе 0.99.1 этот setup проверен под CrossOver: патч применяется,
хеши пяти файлов совпадают с `manifest.json`, вложенный DOSBox запускается.

## DOSBox

Ярлыки монтируют `GAME/` как `C:` (`mount c .` из рабочего каталога).
Звук: Sound Blaster Pro II/SB16, порт 220, IRQ 5, DMA 1.

Установщик копирует папку `DOSBOX/` рядом с собой; ярлык запускает
вложенный DOSBox Staging, не требуя системного. Лицензия и версия описаны в
[`DOSBOX.md`](DOSBOX.md).
