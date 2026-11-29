# Bundled DOSBox (optional)

An installer package may carry a `DOSBOX/` folder next to `install.py`. The
installer copies it to the destination and the DOSBox launcher uses it before
any system-wide DOSBox.

The Windows "with DOSBox" bundle uses **DOSBox-X 2026.10.01**, the official
Windows x64 portable SDL2 build:

- source: <https://github.com/joncampbell123/dosbox-x/tree/dosbox-x-v2026.10.01>
- license: GNU GPL v2, see the copy of `COPYING` in the folder;
- original portable zip SHA-256:
  `3c50915e63aefe35777d65ebb4391a06b4a2c2342e4c75cbee6bbda4c6916e33`.

The folder keeps only what the game needs: `dosbox-x.exe`, `inpoutx64.dll`,
`COPYING`, `README.txt`, `SOURCE.txt` and a small `dosbox-x.conf`
(Sound Blaster Pro II, port 220, IRQ 5, DMA 1). The launcher mounts `GAME/` as
`D:` and runs `DARKSUN.BAT`.

## Why it is a separate zip

The plain installer stays ~75 MB and does not redistribute a third-party
binary. The full Windows zip is ~85 MB and is the turnkey option for testing
on a clean Windows machine. macOS is not bundled: a downloaded DOSBox-X `.app`
inherits quarantine and its own signature, and the engine already needs an
ad-hoc signature pass; users there install DOSBox-X themselves (the launcher
checks `/Applications/dosbox-x.app`). Linux users install `dosbox-x` or
`dosbox` from their distribution.

To rebuild the full bundle, drop the extracted portable build into
`DOSBOX/` and keep `SOURCE.txt` with the version and hash.

## GPL

DOSBox-X is GPLv2. A redistributed binary must be accompanied by the license
and access to the corresponding source; `SOURCE.txt` points at the exact tag
and the zip carries `COPYING`. If the bundle is published, keep that notice
and the source link with it.
