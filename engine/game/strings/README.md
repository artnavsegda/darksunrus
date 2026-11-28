# UI strings moved

Language modules now live in `../localizations/<language>/`:

```
localizations/
  en/strings.json      fallback, all keys
  ru/strings.json      Russian UI
  de/strings.json      German UI
  de/codec.json        German font codec (umlauts)
```

See [`../localizations/README.md`](../localizations/README.md). The old
`strings/<lang>.json` path is still read as a fallback for existing builds.
