#!/usr/bin/env python3
"""Dark Sun: Shattered Lands — Russian installer.

Takes a retail/GOG 1.10 folder and writes a ready-to-play folder with:
  GAME/     patched DOS files (DOSBox and real DOS)
  YUANTI/   the Russian yuan-ti engine (bundled)
  launchers for DOSBox and yuan-ti
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import threading
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

ROOT = Path(os.environ.get('DARKSUN_INSTALLER_ROOT', Path(__file__).resolve().parent))
PATCH = ROOT / 'patch'
ENGINE = ROOT / 'engine'
DOSBOX = ROOT / 'DOSBOX'
SOUND_SB = ROOT / 'SOUND-SB.CFG'
SOUND_MIDI = ROOT / 'SOUND-MIDI.CFG'
SOUND_FONT_NAME = 'TimGM6mb.sf2'
SOUND_FONT = next(
    (p for p in (ROOT / 'soundfonts' / SOUND_FONT_NAME, DOSBOX / 'soundfonts' / SOUND_FONT_NAME) if p.is_file()),
    ROOT / 'soundfonts' / SOUND_FONT_NAME)
sys.path.insert(0, str(PATCH))
from simplediff import apply_patch  # noqa: E402

MANIFEST = json.loads((PATCH / 'manifest.json').read_text(encoding='utf-8'))
GAME_RU = 'GAME'
GAME_EN = 'GAME-EN'


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def verify_source(src):
    for name, entry in MANIFEST['files'].items():
        p = src / name
        if not p.is_file():
            raise RuntimeError(f'Нет файла {name} — это не установка Dark Sun 1.10.')
        got = sha(p)
        if got != entry['sha256']:
            raise RuntimeError(f'{name}: не та версия/повреждён файл.\nОжидался {entry["sha256"]}\nПолучен  {got}')


def copy_game(src, dst):
    skip_dirs = {'DOSBOX', 'dosbox', '__redist', 'cloud_saves'}
    skip_names = {'goglog.ini', 'unins000.exe', 'unins000.dat', 'unins000.ini', '.DS_Store'}
    dst.mkdir(parents=True, exist_ok=True)
    for item in src.iterdir():
        if item.name in skip_names or item.name in skip_dirs:
            continue
        target = dst / item.name
        if item.is_dir():
            shutil.copytree(item, target, dirs_exist_ok=True)
        elif item.suffix.lower() != '.pdf':
            shutil.copyfile(item, target)


def patch_game(game):
    for name, entry in MANIFEST['files'].items():
        target = game / name
        if name == 'DSUN.EXE':
            data = bytearray(target.read_bytes())
            edits = json.loads((PATCH / 'data' / entry['edits']).read_text())
            for off, expect_hex, replace_hex in edits:
                expect = bytes.fromhex(expect_hex)
                replace = bytes.fromhex(replace_hex)
                if data[off:off + len(expect)] != expect:
                    raise RuntimeError(f'{name}: не совпал отпечаток на {off:#x}')
                data[off:off + len(replace)] = replace
            target.write_bytes(data)
        else:
            diff = (PATCH / 'data' / entry['patch']).read_bytes()
            target.write_bytes(apply_patch(target.read_bytes(), diff))
        if sha(target) != entry['patched_sha256']:
            raise RuntimeError(f'{name}: после патча хеш не совпал')
        print(f'  {name}: ok')


def copy_dosbox(dst):
    """A preconfigured DOSBox next to install.py (optional), for a turnkey bundle."""
    if not DOSBOX.is_dir():
        return False
    dst.mkdir(parents=True, exist_ok=True)
    shutil.copytree(DOSBOX, dst, dirs_exist_ok=True)
    if sys.platform == 'darwin':
        for app in dst.glob('*.app'):
            subprocess.run(['xattr', '-cr', str(app)], check=False)
            subprocess.run(['codesign', '--force', '--deep', '--sign', '-', str(app)], check=False)
    return True


def copy_adv_drivers(dosbox, game):
    """The game's SOUND.CFG loads *.ADV from its current directory."""
    if not dosbox.is_dir():
        return
    for adv in dosbox.iterdir():
        if adv.is_file() and adv.suffix.lower() == '.adv':
            shutil.copyfile(adv, game / adv.name)


def configure_sound(game):
    """The default is Sound Blaster Pro 2 FM (AdLib); MIDI is a second shortcut."""
    if SOUND_SB.is_file():
        shutil.copyfile(SOUND_SB, game / 'SOUND.CFG')
        shutil.copyfile(SOUND_SB, game / 'SOUND-SB.CFG')
    if SOUND_MIDI.is_file():
        shutil.copyfile(SOUND_MIDI, game / 'SOUND-MIDI.CFG')
    if SOUND_FONT.is_file():
        # yuan-ti looks for a .sf2 in the game folder.
        shutil.copyfile(SOUND_FONT, game / SOUND_FONT.name)


def write_language_config(out, language='ru'):
    """The one switch for both versions: edit language.cfg, not a second icon."""
    (out / 'language.cfg').write_text(
        '; Язык игры: ru — русский (по умолчанию), en — английский.\n'
        '; Можно менять здесь или в настройках движка (Options → Language).\n'
        f'language={language}\n',
        encoding='utf-8')


ICONS = ROOT / 'icons'


def shell_language_body(data='"$PWD"', config='"$PWD/language.cfg"', root=None):
    """Chooses GAME/GAME-EN and exports DARKSUN_* for the engine."""
    prefix = f'cd {root}\n' if root else ''
    return (
        prefix
        + f'DS_LANG=$(sed -n \'s/^[[:space:]]*language[[:space:]]*=[[:space:]]*//p\' {config} 2>/dev/null | tr -d \'\\r\' | head -1)\n'
        'if [ "$DS_LANG" = "en" ]; then\n'
        f'  GAME={data}/GAME-EN\n'
        'else\n'
        f'  GAME={data}/GAME\n'
        'fi\n'
        'export DARKSUN_LANG="$DS_LANG"\n'
        'export DARKSUN_DIR="$GAME"\n'
        f'if [ -f {data}/TimGM6mb.sf2 ]; then\n'
        f'  export DARKSUN_SOUNDFONT={data}/TimGM6mb.sf2\n'
        'fi\n')


def shell_language_prelude(shell='#!/bin/sh'):
    return shell + '\n' + shell_language_body(root='"$(dirname "$0")"')


WINDOWS_LANGUAGE_PRELUDE = r'''@echo off
cd /d "%~dp0"
set "DS_LANG=ru"
for /f "usebackq tokens=1,* delims==" %%A in ("%~dp0language.cfg") do if /i "%%A"=="language" set "DS_LANG=%%B"
set "DS_LANG=%DS_LANG: =%"
if /i not "%DS_LANG%"=="en" set "DS_LANG=ru"
if /i "%DS_LANG%"=="en" (set "GAME=%~dp0GAME-EN") else (set "GAME=%~dp0GAME")
set "DARKSUN_LANG=%DS_LANG%"
set "DARKSUN_DIR=%GAME%"
if exist "%GAME%\TimGM6mb.sf2" set "DARKSUN_SOUNDFONT=%GAME%\TimGM6mb.sf2"
'''


def make_macos_app(out, name, script, icon, bundle_id, resources=None):
    """A Finder app bundle, so the shortcut has an icon, not a script's page."""
    app = out / name
    macos = app / 'Contents' / 'MacOS'
    res = app / 'Contents' / 'Resources'
    macos.mkdir(parents=True, exist_ok=True)
    res.mkdir(parents=True, exist_ok=True)
    launcher = macos / 'launcher'
    launcher.write_text(script, encoding='utf-8')
    launcher.chmod(0o755)
    icon_path = ICONS / icon
    if not icon_path.is_file():
        icon_path = ICONS / 'DarkSunRU.icns'
    if icon_path.is_file():
        shutil.copyfile(icon_path, res / 'icon.icns')
    for filename, text in (resources or {}).items():
        (res / filename).write_text(text, encoding='utf-8')
    display = name.removesuffix('.app')
    (app / 'Contents' / 'Info.plist').write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" '
        '"http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n'
        '<plist version="1.0">\n<dict>\n'
        f'  <key>CFBundleName</key><string>{display}</string>\n'
        f'  <key>CFBundleDisplayName</key><string>{display}</string>\n'
        f'  <key>CFBundleIdentifier</key><string>{bundle_id}</string>\n'
        '  <key>CFBundleVersion</key><string>0.99.1</string>\n'
        '  <key>CFBundleShortVersionString</key><string>0.99.1</string>\n'
        '  <key>CFBundlePackageType</key><string>APPL</string>\n'
        '  <key>CFBundleExecutable</key><string>launcher</string>\n'
        '  <key>CFBundleIconFile</key><string>icon.icns</string>\n'
        '  <key>NSHighResolutionCapable</key><true/>\n'
        '  <key>LSMinimumSystemVersion</key><string>10.13</string>\n'
        '</dict>\n</plist>\n', encoding='utf-8')
    subprocess.run(['xattr', '-cr', str(app)], check=False)
    subprocess.run(['codesign', '--force', '--deep', '--sign', '-', str(app)], check=False)
    return app


def configure_dosbox(dosbox):
    """DOSBox needs the absolute path to the bundled SF2, not a relative one."""
    config = dosbox / 'dosbox-midi.conf'
    font = dosbox / 'soundfonts' / 'TimGM6mb.sf2'
    if config.is_file() and font.is_file():
        text = config.read_text(encoding='utf-8')
        text = text.replace('soundfont = soundfonts/TimGM6mb.sf2', f'soundfont = {font.as_posix()}')
        config.write_text(text, encoding='utf-8')


def copy_engine(dst):
    if not ENGINE.is_dir():
        raise RuntimeError('В комплекте нет папки engine/ для этой платформы.')
    dst.mkdir(parents=True, exist_ok=True)
    for item in ENGINE.iterdir():
        target = dst / item.name
        if item.is_dir():
            shutil.copytree(item, target, dirs_exist_ok=True)
        else:
            shutil.copyfile(item, target)
    app = dst / 'Dark Sun Engine.app'
    if sys.platform == 'darwin' and app.is_dir():
        # The engine is reached through the outer game .app; give it the same
        # icon so a restart from inside the game never shows Godot's default.
        icon = ICONS / 'DarkSunYuanTi.icns'
        if icon.is_file():
            resources = app / 'Contents' / 'Resources'
            resources.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(icon, resources / 'icon.icns')
        # A downloaded/copied bundle carries quarantine and a stale ad-hoc
        # signature; clear both so LaunchServices can start it.
        subprocess.run(['xattr', '-cr', str(app)], check=False)
        subprocess.run(['codesign', '--force', '--deep', '--sign', '-', str(app)], check=False)


def windows_script(text):
    return text.replace('\r\n', '\n').replace('\r', '\n').replace('\n', '\r\n')


DOSBOX_PROFILE_APPLESCRIPT = '''set choice to choose from list {"AdLib / PCM", "SoundFont / PCM"} with title "Dark Sun: Shattered Lands" with prompt "Какой звук в DOSBox?" default items {"AdLib / PCM"} OK button name "Запустить" cancel button name "Отмена"
if choice is false then
    return "cancel"
end if
return item 1 of choice
'''


def write_launchers(out, dosbox=True, yuant=True):
    system = sys.platform
    if yuant and system == 'darwin' and (ENGINE / 'Dark Sun Engine.app').is_dir():
        script = ('#!/bin/zsh\n'
                  'APP="$(cd "$(dirname "$0")/../.." && pwd)"\n'
                  'RES="$APP/Contents/Resources"\n'
                  + shell_language_body(data='"$RES"', config='"$RES/language.cfg"', root='"$RES"')
                  + 'if [ -n "$DARKSUN_DRY_RUN" ]; then echo "GAME=$GAME LANG=$DARKSUN_LANG"; exit 0; fi\n'
                  + 'exec "$RES/YUANTI/Dark Sun Engine.app/Contents/MacOS/Dark Sun Engine"\n')
        make_macos_app(out, 'Dark Sun (yuan-ti).app', script,
                       'DarkSunYuanTi.icns', 'org.darksun.ru.yuanti')
    elif yuant and (ENGINE / 'DarkSunEngine.exe').is_file():
        # The Windows shortcut goes straight to DarkSunEngine.exe: no console.
        pass
    elif yuant:
        p = out / 'Запустить Dark Sun (yuan-ti).sh'
        p.write_text(shell_language_prelude()
                     + 'exec "YUANTI/DarkSunEngine.x86_64"\n', encoding='utf-8')
        p.chmod(0o755)

    if not dosbox:
        return
    if system == 'darwin':
        script = ('#!/bin/zsh\n'
                  'APP="$(cd "$(dirname "$0")/../.." && pwd)"\n'
                  'RES="$APP/Contents/Resources"\n'
                  'BASE="$(cd "$APP/.." && pwd)"\n'
                  'YUANTI_CFG="$BASE/Dark Sun (yuan-ti).app/Contents/Resources/language.cfg"\n'
                  'CFG="$RES/language.cfg"\n'
                  'if [ -f "$YUANTI_CFG" ]; then CFG="$YUANTI_CFG"; fi\n'
                  + shell_language_body(data='"$RES"', config='"$CFG"', root='"$RES"')
                  + 'PROFILE="${DARKSUN_DOSBOX_PROFILE:-$(osascript "$RES/profile.applescript")}"\n'
                  'case "$PROFILE" in\n'
                  '  "AdLib / PCM")\n'
                  '    cp "$GAME/SOUND-SB.CFG" "$GAME/SOUND.CFG"\n'
                  '    CONF="$RES/DOSBOX/dosbox-staging.conf"\n'
                  '    ;;\n'
                  '  "SoundFont / PCM")\n'
                  '    cp "$GAME/SOUND-MIDI.CFG" "$GAME/SOUND.CFG"\n'
                  '    CONF="$RES/DOSBOX/dosbox-midi.conf"\n'
                  '    ;;\n'
                  '  *)\n'
                  '    exit 0\n'
                  '    ;;\n'
                  'esac\n'
                  'if [ -n "$DARKSUN_DRY_RUN" ]; then echo "GAME=$GAME LANG=$DARKSUN_LANG CONF=$CONF"; exit 0; fi\n'
                  'if [ -x "$RES/DOSBOX/DOSBox Staging.app/Contents/MacOS/dosbox" ]; then\n'
                  '  exec "$RES/DOSBOX/DOSBox Staging.app/Contents/MacOS/dosbox" -conf "$CONF" -c "mount c \\"$GAME\\"" -c "c:" -c "darksun.bat"\n'
                  'fi\n'
                  'osascript -e \'display alert "Dark Sun" message "В комплекте нет DOSBox Staging."\'\n')
        make_macos_app(out, 'Dark Sun (DOSBox).app', script,
                       'DarkSunDOSBox.icns', 'org.darksun.ru.dosbox',
                       {'profile.applescript': DOSBOX_PROFILE_APPLESCRIPT})
        return
    if system.startswith('win'):
        p = out / 'Запустить Dark Sun (DOSBox).bat'
        p.write_bytes(windows_script(WINDOWS_LANGUAGE_PRELUDE + '''copy /Y "%GAME%\\SOUND-SB.CFG" "%GAME%\\SOUND.CFG" >nul
if exist "%~dp0DOSBOX\\dosbox.exe" (
  start "" "%~dp0DOSBOX\\dosbox.exe" -conf "%~dp0DOSBOX\\dosbox-staging.conf" -c "mount c %GAME%" -c "c:" -c "darksun.bat"
  exit /b
)
if exist "%~dp0DOSBOX\\dosbox-x.exe" (
  start "" "%~dp0DOSBOX\\dosbox-x.exe" -conf "%~dp0DOSBOX\\dosbox-x.conf" -c "mount c %GAME%" -c "c:" -c "darksun.bat"
  exit /b
)
where dosbox-x >nul 2>nul && (start "" dosbox-x -c "mount c %GAME%" -c "c:" -c "darksun.bat" & exit /b)
where dosbox >nul 2>nul && (start "" dosbox -c "mount c %GAME%" -c "c:" -c "darksun.bat" & exit /b)
echo Установите DOSBox-X: https://dosbox-x.com/
pause
''').encode('utf-8'))
    else:
        p = out / 'Запустить Dark Sun (DOSBox).sh'
        p.write_text(shell_language_prelude() + '''cp "$GAME/SOUND-SB.CFG" "$GAME/SOUND.CFG"
if [ -x "$PWD/DOSBOX/dosbox" ]; then
  exec "$PWD/DOSBOX/dosbox" -conf "$PWD/DOSBOX/dosbox-staging.conf" -c "mount c \\"$GAME\\"" -c "c:" -c "darksun.bat"
elif [ -x "$PWD/DOSBOX/dosbox-x" ]; then
  exec "$PWD/DOSBOX/dosbox-x" -conf "$PWD/DOSBOX/dosbox-x.conf" -c "mount c \\"$GAME\\"" -c "c:" -c "darksun.bat"
elif command -v dosbox-staging >/dev/null 2>&1; then
  exec dosbox-staging -c "mount c \\"$GAME\\"" -c "c:" -c "darksun.bat"
elif command -v dosbox-x >/dev/null 2>&1; then
  exec dosbox-x -c "mount c \\"$GAME\\"" -c "c:" -c "darksun.bat"
elif command -v dosbox >/dev/null 2>&1; then
  exec dosbox -c "mount c \\"$GAME\\"" -c "c:" -c "darksun.bat"
else
  echo "Установите DOSBox-X"
fi
''', encoding='utf-8')
        p.chmod(0o755)
    write_midi_launcher(out, system)


def write_midi_launcher(out, system):
    if system.startswith('win'):
        p = out / 'Запустить Dark Sun (DOSBox, MIDI).bat'
        p.write_bytes(windows_script(WINDOWS_LANGUAGE_PRELUDE + '''copy /Y "%GAME%\\SOUND-MIDI.CFG" "%GAME%\\SOUND.CFG" >nul
if exist "%~dp0DOSBOX\\dosbox.exe" (
  start "" "%~dp0DOSBOX\\dosbox.exe" -conf "%~dp0DOSBOX\\dosbox-midi.conf" -c "mount c %GAME%" -c "c:" -c "darksun.bat"
  exit /b
)
echo В комплекте нет DOSBox Staging для MIDI.
pause
''').encode('utf-8'))
    else:
        p = out / 'Запустить Dark Sun (DOSBox, MIDI).sh'
        p.write_text(shell_language_prelude() + '''cp "$GAME/SOUND-MIDI.CFG" "$GAME/SOUND.CFG"
if [ -x "$PWD/DOSBOX/dosbox" ]; then
  exec "$PWD/DOSBOX/dosbox" -conf "$PWD/DOSBOX/dosbox-midi.conf" -c "mount c \\"$GAME\\"" -c "c:" -c "darksun.bat"
fi
echo "В комплекте нет DOSBox Staging для MIDI."
''', encoding='utf-8')
        p.chmod(0o755)


def install(source, dest, dosbox=True, yuant=True, launchers=True, log=print):
    src = Path(source).expanduser()
    out = Path(dest).expanduser()
    if not src.is_dir():
        raise RuntimeError('Папка игры не найдена.')
    # Inno Setup writes its uninstaller and this log before running the helper;
    # those are not "existing files" for the purpose of a fresh install.
    def inno_file(path):
        return path.name.startswith('unins') or path.name == 'install.log'

    if out.exists():
        if not out.is_dir():
            raise RuntimeError('Путь назначения не папка.')
        if sys.platform == 'darwin':
            # /Applications already has other apps: only our two bundles matter.
            conflicts = [name for name in ('Dark Sun (yuan-ti).app', 'Dark Sun (DOSBox).app')
                         if (out / name).exists()]
            if conflicts:
                raise RuntimeError('Уже установлено: ' + ', '.join(conflicts))
        elif any(item for item in out.iterdir() if not inno_file(item)):
            raise RuntimeError('Папка назначения не пуста.')
    else:
        out.mkdir(parents=True, exist_ok=True)
    log('Проверяю файлы игры…')
    verify_source(src)
    mac = sys.platform == 'darwin'
    if mac:
        # The apps hold the game themselves; the folder shows two icons and a readme.
        log('Создаю приложения…')
        write_launchers(out, dosbox, yuant)
        targets = []
        if yuant:
            targets.append(out / 'Dark Sun (yuan-ti).app' / 'Contents' / 'Resources')
        if dosbox:
            targets.append(out / 'Dark Sun (DOSBox).app' / 'Contents' / 'Resources')
        if not targets:
            raise RuntimeError('Выберите хотя бы один вариант запуска.')
        game = targets[0] / GAME_RU
        game_en = targets[0] / GAME_EN
    else:
        targets = []
        game = out / GAME_RU
        game_en = out / GAME_EN

    log('Копирую игру…')
    copy_game(src, game)
    log('Копирую английскую версию…')
    copy_game(src, game_en)
    log('Применяю перевод…')
    patch_game(game)
    configure_sound(game)
    configure_sound(game_en)

    if mac:
        for res in targets[1:]:
            log('Копирую игру в приложение…')
            shutil.copytree(game, res / GAME_RU, dirs_exist_ok=True)
            shutil.copytree(game_en, res / GAME_EN, dirs_exist_ok=True)

    if yuant:
        log('Копирую yuan-ti…')
        engine_root = (out / 'Dark Sun (yuan-ti).app' / 'Contents' / 'Resources' / 'YUANTI'
                       if mac else out / 'YUANTI')
        copy_engine(engine_root)

    dosbox_root = (out / 'Dark Sun (DOSBox).app' / 'Contents' / 'Resources' / 'DOSBOX'
                   if mac else out / 'DOSBOX')
    if dosbox and copy_dosbox(dosbox_root):
        log('Копирую DOSBox…')
        for res in (targets if mac else [out]):
            copy_adv_drivers(dosbox_root, res / GAME_RU)
            copy_adv_drivers(dosbox_root, res / GAME_EN)
        if SOUND_FONT.is_file():
            fonts = dosbox_root / 'soundfonts'
            fonts.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SOUND_FONT, fonts / SOUND_FONT.name)
        configure_dosbox(dosbox_root)

    if mac:
        for res in targets:
            write_language_config(res)
        # The apps were signed before their resources were copied in; sign again.
        for res in targets:
            app = res.parent.parent
            subprocess.run(['xattr', '-cr', str(app)], check=False)
            subprocess.run(['codesign', '--force', '--deep', '--sign', '-', str(app)], check=False)
    else:
        write_language_config(out)
        if launchers:
            log('Создаю ярлыки…')
            write_launchers(out, dosbox, yuant)
    dosbox_installed = dosbox and dosbox_root.is_dir()
    dosbox_note = ('В комплекте свой DOSBox.\n' if dosbox_installed
                   else 'Нужен установленный DOSBox-X или DOSBox.\n')
    if mac:
        layout = ('Внутри приложений:\n'
                  '  Dark Sun (yuan-ti).app — игра целиком: GAME, GAME-EN и движок yuan-ti\n'
                  '  Dark Sun (DOSBox).app — игра и DOSBox\n\n'
                  'language.cfg лежит внутри приложения; DOSBox читает выбор языка\n'
                  'из приложения yuan-ti.\n\n')
        run_dosbox = ('Запуск DOSBox: приложение "Dark Sun (DOSBox)" — оно спросит,\n'
                      'какой звук использовать: AdLib/PCM или SoundFont/PCM.\n')
        run_yuanti = 'Запуск yuan-ti: приложение "Dark Sun (yuan-ti)".\n'
    else:
        layout = ('GAME/     — пропатченные русские файлы DOS-версии\n'
                  'GAME-EN/  — исходная английская версия (устанавливается сразу)\n'
                  'YUANTI/   — движок yuan-ti\n'
                  'language.cfg — язык игры: ru (русский) или en (английский)\n\n')
        run_dosbox = 'Запуск DOSBox: ярлык "Запустить Dark Sun (DOSBox)".\n'
        run_yuanti = 'Запуск yuan-ti: ярлык "Запустить Dark Sun (yuan-ti)".\n'
    readme = (
        'Dark Sun: Shattered Lands — русская версия\n\n'
        + layout
        + 'Смена языка: Options → Language в движке (игра перезапустится)\n'
        'или language.cfg: language=ru / language=en. Сохранения общие.\n\n'
        + (run_dosbox + dosbox_note if dosbox else '')
        + (run_yuanti if yuant else '')
        + '\nЗвук в DOSBox: Sound Blaster Pro II, порт 220, IRQ 5, DMA 1.\n')
    if mac:
        for res in targets:
            (res / 'README-RU.txt').write_text(readme, encoding='utf-8')
    else:
        (out / 'README-RU.txt').write_text(readme, encoding='utf-8')
    log('Готово: ' + str(out))


def gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    root = tk.Tk()
    root.title('Dark Sun: Shattered Lands — русский установщик')
    root.geometry('640x360')
    src = tk.StringVar()
    dst = tk.StringVar()
    dos = tk.BooleanVar(value=True)
    ynt = tk.BooleanVar(value=True)
    log = tk.Text(root, height=10, state='disabled')

    def browse_src():
        p = filedialog.askdirectory(title='Папка Dark Sun (GOG/retail)')
        if p:
            src.set(p)

    def browse_dst():
        p = filedialog.askdirectory(title='Куда установить')
        if p:
            dst.set(str(Path(p) / 'DarkSun-RU'))

    def say(text):
        log.configure(state='normal')
        log.insert('end', text + '\n')
        log.see('end')
        log.configure(state='disabled')

    def run():
        try:
            install(src.get(), dst.get(), dos.get(), ynt.get(), say)
            messagebox.showinfo('Готово', 'Установка завершена.')
        except Exception as e:
            say('ОШИБКА: ' + str(e))
            messagebox.showerror('Ошибка', str(e))

    ttk.Label(root, text='Папка игры (GOG/retail):').pack(anchor='w', padx=8, pady=(8, 0))
    f1 = ttk.Frame(root); f1.pack(fill='x', padx=8)
    ttk.Entry(f1, textvariable=src).pack(side='left', fill='x', expand=True)
    ttk.Button(f1, text='…', command=browse_src).pack(side='left')
    ttk.Label(root, text='Куда установить:').pack(anchor='w', padx=8, pady=(8, 0))
    f2 = ttk.Frame(root); f2.pack(fill='x', padx=8)
    ttk.Entry(f2, textvariable=dst).pack(side='left', fill='x', expand=True)
    ttk.Button(f2, text='…', command=browse_dst).pack(side='left')
    ttk.Checkbutton(root, text='DOSBox-версия (GAME + ярлык)', variable=dos).pack(anchor='w', padx=8, pady=(8, 0))
    ttk.Checkbutton(root, text='yuan-ti (движок + ярлык)', variable=ynt).pack(anchor='w', padx=8)
    ttk.Button(root, text='Установить', command=run).pack(pady=8)
    log.pack(fill='both', expand=True, padx=8, pady=(0, 8))
    root.mainloop()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--source')
    ap.add_argument('--dest')
    ap.add_argument('--no-dosbox', action='store_true')
    ap.add_argument('--no-yuanti', action='store_true')
    ap.add_argument('--no-launchers', action='store_true')
    ap.add_argument('--gui', action='store_true')
    ap.add_argument('--log', help='write the install log to this file')
    a = ap.parse_args(argv)
    if a.gui or not (a.source and a.dest):
        gui()
    else:
        logger = print
        handle = None
        if a.log:
            handle = open(a.log, 'w', encoding='utf-8')
            def logger(message):
                handle.write(message + '\n')
                handle.flush()
                try:
                    print(message)
                except Exception:
                    pass
        try:
            install(a.source, a.dest, not a.no_dosbox, not a.no_yuanti, not a.no_launchers, log=logger)
        except Exception as exc:
            logger('ОШИБКА: ' + str(exc))
            raise SystemExit(1)
        finally:
            if handle is not None:
                handle.close()


if __name__ == '__main__':
    main()
