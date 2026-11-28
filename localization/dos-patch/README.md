# DOS-патчер

`RUPATCH.COM` — 16-битная программа реального режима (386+, DOS 5+/FreeDOS).
Запускается в папке игры, рядом с `DSUN.EXE`, и применяет те же изменения,
что Python-патч.

```
RUPATCH
```

Патчер:

- проверяет размеры `DSUN.EXE`, `GPLDATA.GFF`, `RESOURCE.GFF`, `CINE.GFF`,
  `SEGOBJEX.GFF`;
- делает резервные копии `GPL.BAK`, `RES.BAK`, `CINE.BAK`, `SEG.BAK`,
  `DSUN.BAK` (существующий `.BAK` не перезаписывает);
- потоково применяет `GPL.SDF`, `RES.SDF`, `CINE.SDF`, `SEG.SDF` (буфер 8 КБ);
- правит `DSUN.EXE` по `DSUN.EDT`, сверяя исходные байты;
- при повторном запуске на пропатченной игре отказывается по размеру.

Требуется ~1,2 МБ на диске и ~32 КБ conventional memory.

## Сборка

```bash
nasm -f bin RUPATCH.ASM -o RUPATCH.COM
```

`DSUN.EDT` собирается из `localization/patch/data/DSUN.EXE.json`:

```bash
python3 make_edt.py          # -> ./DSUN.EDT
```

Формат `DSUN.EDT`: `EDT1`, `u32 count`, далее записи
`u32 offset, u8 expect_len, expect, u8 replace_len, replace`.

## Тест

```bash
mkdir test && cp DSUN.EXE GPLDATA.GFF RESOURCE.GFF CINE.GFF SEGOBJEX.GFF test/
cp RUPATCH.COM *.SDF DSUN.EDT test/
dosbox-x -c "mount d $(pwd)/test" -c "d:" -c "RUPATCH > RUP.TXT" -c "exit"
```

После прогона SHA-256 пяти файлов должны совпасть с
`localization/patch/manifest.json` (`patched_sha256`). Повторный запуск
должен напечатать `wrong file size.` и не изменить файлы.

Ограничение: проверка версии — по размеру и отпечаткам правок, без CRC32.
Для GOG/retail 1.10 этого достаточно; для другой ревизии с теми же размерами
теоретически возможна неверная правка.
