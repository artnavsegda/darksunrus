# UI languages

The engine's own UI (the parts DSUN.EXE supplied) is keyed by the English
source text in `en.json`. To add a language:

1. Copy `en.json` to `<language>.json` (e.g. `de.json`, `es.json`) and
   translate the values. Keep the keys exactly as they are.
2. Start the game with `DARKSUN_LANG=<language>`; `en` is the fallback.
3. Latin-script languages need no codec: the text is drawn with the game font
   as-is. If the font lacks accents, ship a mod that replaces `FONT/100`.
4. A language whose game font uses remapped glyph codes can provide
   `<language>.codec.json`:

   ```json
   {
     "encode": {"А": "A", "а": "a"},
     "decode": {"A": "А", "a": "а"}
   }
   ```

   `encode` turns the Unicode translation into game-font codes, `decode` does
   the reverse for Godot-native tooltips. Russian has a built-in codec; the
   file is only needed for other glyph mappings.
5. Game data (GFF/EXE translations, scripts, fonts) is a mod, not part of this
   UI table. The engine does not ship copyrighted game text.
