# Bundled DOSBox

Each installer carries its platform's **DOSBox Staging 0.83.1**, so a player
does not need a system DOSBox. `install.py` copies `DOSBOX/` to the
destination; the launcher runs it before any system-wide install.

| platform | folder | binary |
|---|---|---|
| Windows x64 | `DOSBOX/` | `dosbox.exe` |
| Linux x86_64 | `DOSBOX/` | `dosbox` |
| macOS universal | `DOSBOX/DOSBox Staging.app` | `Contents/MacOS/dosbox` |

Source: <https://github.com/dosbox-staging/dosbox-staging/tree/v0.83.1>.
License: GNU GPL v2, with `LICENSE`/`LICENSE.txt` and `doc/licenses/` kept in
the folder. The official assets used:

| asset | SHA-256 |
|---|---|
| `dosbox-staging-windows-x64-v0.83.1.zip` | `22026101687c74f6d7b5443a114a3236f419d3651b20d09aec973031e8a1aec0` |
| `dosbox-staging-linux-x86_64-v0.83.1.tar.xz` | `3c7c925e28a5c88ae9f9f1a315ad07d91176b135fbe5f6f240eeee148ed176b0` |
| `dosbox-staging-macOS-v0.83.1.dmg` | `a016f04c25b0c27cc3dfa4165cd7242feb36d647fc9b3e4990ca83257d1012ad` |

`SOURCE.txt` in each folder records the version, source URL and hashes.
`dosbox-staging.conf` sets windowed 1024×768, Sound Blaster Pro II at port
220, IRQ 5, DMA 1, 44.1 kHz. The launcher mounts `GAME/` as `D:` and runs
`DARKSUN.BAT`.

## macOS

The app is copied into `DOSBOX/` and the installer clears quarantine and
applies an ad-hoc signature (`xattr -cr`, `codesign --force --deep --sign -`),
as it already does for the engine. On another Mac the first launch may still
need right-click > Open.

## GPL

DOSBox Staging is GPLv2. Redistributing the binary requires the license and
access to the corresponding source; the bundle keeps both the license files
and the exact source tag. Keep `SOURCE.txt` with any copy of the bundle.
