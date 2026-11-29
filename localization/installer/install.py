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

ROOT = Path(os.environ.get('DARKSUN_INSTALLER_ROOT', Path(__file__).resolve().parent))
PATCH = ROOT / 'patch'
ENGINE = ROOT / 'engine'
DOSBOX = ROOT / 'DOSBOX'
SOUND_SB = ROOT / 'SOUND-SB.CFG'
SOUND_MIDI = ROOT / 'SOUND-MIDI.CFG'
SOUND_FONT = ROOT / 'soundfonts' / 'TimGM6mb.sf2'
sys.path.insert(0, str(PATCH))
from simplediff import apply_patch  # noqa: E402

MANIFEST = json.loads((PATCH / 'manifest.json').read_text(encoding='utf-8'))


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
        # A downloaded/copied bundle carries quarantine and a stale ad-hoc
        # signature; clear both so LaunchServices can start it.
        subprocess.run(['xattr', '-cr', str(app)], check=False)
        subprocess.run(['codesign', '--force', '--deep', '--sign', '-', str(app)], check=False)


def write_launchers(out, dosbox=True, yuant=True):
    system = sys.platform
    if yuant and (ENGINE / 'Dark Sun Engine.app').is_dir():
        p = out / 'Запустить Dark Sun (yuan-ti).command'
        p.write_text('#!/bin/zsh\ncd "$(dirname "$0")"\nexec "$PWD/YUANTI/Dark Sun Engine.app/Contents/MacOS/Dark Sun Engine"\n', encoding='utf-8')
        p.chmod(0o755)
    elif yuant and (ENGINE / 'DarkSunEngine.exe').is_file():
        p = out / 'Запустить Dark Sun (yuan-ti).bat'
        p.write_text('@echo off\r\ncd /d "%~dp0"\r\nstart "" "YUANTI\\DarkSunEngine.exe"\r\n', encoding='utf-8')
    elif yuant:
        p = out / 'Запустить Dark Sun (yuan-ti).sh'
        p.write_text('#!/bin/sh\ncd "$(dirname "$0")"\nexec "YUANTI/DarkSunEngine.x86_64"\n', encoding='utf-8')
        p.chmod(0o755)

    if not dosbox:
        return
    if system == 'darwin':
        p = out / 'Запустить Dark Sun (DOSBox).command'
        p.write_text('''#!/bin/zsh
cd "$(dirname "$0")"
GAME="$PWD/GAME"
cp "GAME/SOUND-SB.CFG" "GAME/SOUND.CFG"
if [ -x "$PWD/DOSBOX/DOSBox Staging.app/Contents/MacOS/dosbox" ]; then
  exec "$PWD/DOSBOX/DOSBox Staging.app/Contents/MacOS/dosbox" -conf "$PWD/DOSBOX/dosbox-staging.conf" -c "mount c \\"$GAME\\"" -c "c:" -c "darksun.bat"
elif [ -x "$PWD/DOSBOX/dosbox-x" ]; then
  exec "$PWD/DOSBOX/dosbox-x" -conf "$PWD/DOSBOX/dosbox-x.conf" -c "mount c \\"$GAME\\"" -c "c:" -c "darksun.bat"
elif [ -x "/Applications/dosbox-x.app/Contents/MacOS/dosbox-x" ]; then
  exec "/Applications/dosbox-x.app/Contents/MacOS/dosbox-x" -c "mount c \\"$GAME\\"" -c "c:" -c "darksun.bat"
elif command -v dosbox-x >/dev/null 2>&1; then
  exec dosbox-x -c "mount c \\"$GAME\\"" -c "c:" -c "darksun.bat"
elif command -v dosbox >/dev/null 2>&1; then
  exec dosbox -c "mount c \\"$GAME\\"" -c "c:" -c "darksun.bat"
else
  echo "Установите DOSBox-X: https://dosbox-x.com/"
  read -r "?Нажмите Enter..."
fi
''', encoding='utf-8')
        p.chmod(0o755)
    elif system.startswith('win'):
        p = out / 'Запустить Dark Sun (DOSBox).bat'
        p.write_text('''@echo off
cd /d "%~dp0"
set GAME=%CD%\\GAME
copy /Y "%~dp0GAME\\SOUND-SB.CFG" "%~dp0GAME\\SOUND.CFG" >nul
if exist "%~dp0DOSBOX\\dosbox.exe" (
  start "" "%~dp0DOSBOX\\dosbox.exe" -conf "%~dp0DOSBOX\\dosbox-staging.conf" -c "mount c \\"%GAME%\\"" -c "c:" -c "darksun.bat"
  exit /b
)
if exist "%~dp0DOSBOX\\dosbox-x.exe" (
  start "" "%~dp0DOSBOX\\dosbox-x.exe" -conf "%~dp0DOSBOX\\dosbox-x.conf" -c "mount c \\"%GAME%\\"" -c "c:" -c "darksun.bat"
  exit /b
)
where dosbox-x >nul 2>nul && (start "" dosbox-x -c "mount c \\"%GAME%\\"" -c "c:" -c "darksun.bat" & exit /b)
where dosbox >nul 2>nul && (start "" dosbox -c "mount c \\"%GAME%\\"" -c "c:" -c "darksun.bat" & exit /b)
echo Установите DOSBox-X: https://dosbox-x.com/
pause
''', encoding='utf-8')
    else:
        p = out / 'Запустить Dark Sun (DOSBox).sh'
        p.write_text('''#!/bin/sh
cd "$(dirname "$0")"
GAME="$PWD/GAME"
cp "GAME/SOUND-SB.CFG" "GAME/SOUND.CFG"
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
    if system == 'darwin':
        p = out / 'Запустить Dark Sun (DOSBox, MIDI).command'
        p.write_text('''#!/bin/zsh
cd "$(dirname "$0")"
cp "GAME/SOUND-MIDI.CFG" "GAME/SOUND.CFG"
if [ -x "$PWD/DOSBOX/DOSBox Staging.app/Contents/MacOS/dosbox" ]; then
  exec "$PWD/DOSBOX/DOSBox Staging.app/Contents/MacOS/dosbox" -conf "$PWD/DOSBOX/dosbox-midi.conf" -c "mount c \\"$PWD/GAME\\"" -c "c:" -c "darksun.bat"
fi
echo "В комплекте нет DOSBox Staging для MIDI."
read -r "?Нажмите Enter..."
''', encoding='utf-8')
        p.chmod(0o755)
    elif system.startswith('win'):
        p = out / 'Запустить Dark Sun (DOSBox, MIDI).bat'
        p.write_text('''@echo off
cd /d "%~dp0"
copy /Y "%~dp0GAME\\\\SOUND-MIDI.CFG" "%~dp0GAME\\\\SOUND.CFG" >nul
if exist "%~dp0DOSBOX\\\\dosbox.exe" (
  start "" "%~dp0DOSBOX\\\\dosbox.exe" -conf "%~dp0DOSBOX\\\\dosbox-midi.conf" -c "mount c \\"%~dp0GAME\\"" -c "c:" -c "darksun.bat"
  exit /b
)
echo В комплекте нет DOSBox Staging для MIDI.
pause
''', encoding='utf-8')
    else:
        p = out / 'Запустить Dark Sun (DOSBox, MIDI).sh'
        p.write_text('''#!/bin/sh
cd "$(dirname "$0")"
cp "GAME/SOUND-MIDI.CFG" "GAME/SOUND.CFG"
if [ -x "$PWD/DOSBOX/dosbox" ]; then
  exec "$PWD/DOSBOX/dosbox" -conf "$PWD/DOSBOX/dosbox-midi.conf" -c "mount c \\"$PWD/GAME\\"" -c "c:" -c "darksun.bat"
fi
echo "В комплекте нет DOSBox Staging для MIDI."
''', encoding='utf-8')
        p.chmod(0o755)


def install(source, dest, dosbox=True, yuant=True, log=print):
    src = Path(source).expanduser()
    out = Path(dest).expanduser()
    if not src.is_dir():
        raise RuntimeError('Папка игры не найдена.')
    # Inno Setup writes its uninstaller and this log before running the helper;
    # those are not "existing files" for the purpose of a fresh install.
    def inno_file(path):
        return path.name.startswith('unins') or path.name == 'install.log'

    if out.exists() and any(item for item in out.iterdir() if not inno_file(item)):
        raise RuntimeError('Папка назначения не пуста.')
    log('Проверяю файлы игры…')
    verify_source(src)
    game = out / 'GAME'
    log('Копирую игру…')
    copy_game(src, game)
    log('Применяю перевод…')
    patch_game(game)
    configure_sound(game)
    if yuant:
        log('Копирую yuan-ti…')
        copy_engine(out / 'YUANTI')
    if dosbox and copy_dosbox(out / 'DOSBOX'):
        log('Копирую DOSBox…')
        copy_adv_drivers(out / 'DOSBOX', game)
        if SOUND_FONT.is_file():
            fonts = out / 'DOSBOX' / 'soundfonts'
            fonts.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SOUND_FONT, fonts / SOUND_FONT.name)
        configure_dosbox(out / 'DOSBOX')
    log('Создаю ярлыки…')
    write_launchers(out, dosbox, yuant)
    dosbox_note = ('В комплекте свой DOSBox.\n' if (out / 'DOSBOX').is_dir()
                   else 'Нужен установленный DOSBox-X или DOSBox.\n')
    (out / 'README-RU.txt').write_text(
        'Dark Sun: Shattered Lands — русская версия\n\n'
        'GAME/    — пропатченные файлы DOS-версии (DOSBox и реальный DOS)\n'
        'YUANTI/  — движок yuan-ti с русским интерфейсом\n\n'
        'Запуск DOSBox: ярлык "Запустить Dark Sun (DOSBox)".\n'
        + dosbox_note
        + 'Запуск yuan-ti: ярлык "Запустить Dark Sun (yuan-ti)".\n\n'
        'Звук в DOSBox: Sound Blaster Pro II, порт 220, IRQ 5, DMA 1.\n',
        encoding='utf-8')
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


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--source')
    ap.add_argument('--dest')
    ap.add_argument('--no-dosbox', action='store_true')
    ap.add_argument('--no-yuanti', action='store_true')
    ap.add_argument('--gui', action='store_true')
    ap.add_argument('--log', help='write the install log to this file')
    a = ap.parse_args()
    if a.gui or not (a.source and a.dest):
        gui()
    else:
        logger = print
        handle = None
        if a.log:
            handle = open(a.log, 'w', encoding='utf-8')
            def logger(message):
                print(message)
                handle.write(message + '\n')
                handle.flush()
        try:
            install(a.source, a.dest, not a.no_dosbox, not a.no_yuanti, log=logger)
        except Exception as exc:
            logger('ОШИБКА: ' + str(exc))
            raise SystemExit(1)
        finally:
            if handle is not None:
                handle.close()
