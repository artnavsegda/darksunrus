# Закрытые рабочие данные

Извлечённый английский текст игры, память переводов, послайсовые worksheets и
эталонные пропатченные GFF/EXE **не входят** в этот публичный репозиторий: они
содержат текст и производные данные, принадлежащие правообладателям.

Они лежат в отдельном приватном репозитории:

```
../darksunprivate/
  translation/   strings_all.*, units.tsv, slices/, out/, translation_memory.tsv
  poc/final/     DSUN.EXE, GPLDATA.GFF, RESOURCE.GFF, CINE.GFF, SEGOBJEX.GFF
  SHA256SUMS
  README.md
```

Публичные инструменты в `localization/tools/` читают эти данные по путям,
которые передаются аргументами или переменными окружения:

- `DARKSUN_ORIG` — чистая установка GOG/retail 1.10;
- `DARKSUN_POC` — пропатченная копия (обычно `darksunprivate/poc/final`);
- `GFF_CAT` — путь к `gff-cat` из OpenDS;
- `OPENDS` / `DARKSUN_DISASM` — дерево OpenDS и дамп `gpl-disasm`.

Никогда не добавляйте `localization/private/` и игровые файлы в публичный git.
