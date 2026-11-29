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

Готовые архивы: macOS 130 МБ, Windows 75 МБ, Linux 66 МБ. В них нет игровых
файлов — только движок, патч и установщик. Отдельный
`darksun-ru-installer-windows-dosbox.zip` (~85 МБ) добавляет настроенный
DOSBox-X; см. [`DOSBOX.md`](DOSBOX.md).

## macOS

Скачанный `.app` несёт quarantine и старую ad-hoc подпись. `install.py`
выполняет `xattr -cr` и `codesign --force --deep --sign -` для копии в
`YUANTI/`. Если запускаете движок вручную из архива, сделайте то же самое.

## DOSBox

Ярлыки монтируют `GAME/` как `D:`: DOSBox-X по умолчанию занимает `C:` под
`~/dos/C`. Звук: Sound Blaster Pro II, порт 220, IRQ 5, DMA 1.

Если рядом с `install.py` лежит папка `DOSBOX/`, установщик копирует её и
ярлык запускает вложенный DOSBox-X, не требуя системного. Такой вариант —
отдельный Windows-zip; лицензия и версия описаны в [`DOSBOX.md`](DOSBOX.md).
