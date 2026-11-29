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
Размеры: macOS 168 МБ, Windows 121 МБ, Linux 100 МБ.

## macOS

Скачанный `.app` несёт quarantine и старую ad-hoc подпись. `install.py`
выполняет `xattr -cr` и `codesign --force --deep --sign -` для копии в
`YUANTI/`. Если запускаете движок вручную из архива, сделайте то же самое.

## Windows: нативный установщик

`windows.iss` — сценарий **Inno Setup 7**. Он даёт обычный мастер `.exe`:
выбор папки игры и назначения, галочки DOSBox/yuan-ti, ярлыки, uninstall.
Python и `py` на машине игрока не нужны: рядом кладётся `PYTHON/` (CPython
embeddable), а `install.py` запускается из мастера.

Сборка (Windows или Wine/CrossOver):

```bash
# разложить payload: install.py, PYTHON/, patch/, engine/, DOSBOX/, VERSION.txt
iscc /Qp windows.iss
# -> output\DarkSunRU-Setup-<version>.exe
```

В Windows-релизе 0.99.1 этот setup проверен под CrossOver: патч применяется,
хеши пяти файлов совпадают с `manifest.json`, вложенный DOSBox запускается.

## DOSBox

Ярлыки монтируют `GAME/` как `D:`: DOSBox-X по умолчанию занимает `C:` под
`~/dos/C`. Звук: Sound Blaster Pro II, порт 220, IRQ 5, DMA 1.

Установщик копирует папку `DOSBOX/` рядом с собой; ярлык запускает
вложенный DOSBox Staging, не требуя системного. Лицензия и версия описаны в
[`DOSBOX.md`](DOSBOX.md).
