using System;
using System.Text;
using System.Text.Json;
using System.Text.Json.Serialization;
using Godot;

namespace DarkSun.Engine;

/// <summary>
/// The engine's own UI strings (the parts the original EXE supplied), in the
/// language chosen by <c>DARKSUN_LANG</c>. English is the fallback.
///
/// A language may provide a <c>res://strings/&lt;lang&gt;.codec.json</c> with
/// <c>encode</c> and <c>decode</c> character maps when the game font uses
/// repurposed glyph codes (as the Russian FONT 100 does). Latin-script
/// languages need no codec: their text is drawn unchanged.
/// </summary>
public static class Locale
{
    public static readonly string Language =
        (System.Environment.GetEnvironmentVariable("DARKSUN_LANG") ?? "ru").ToLowerInvariant();

    private static readonly IFontCodec Codec = CreateCodec(Language);

    private static readonly Dictionary<string, string> Strings = Load();

    /// <summary>The translated string for <paramref name="key"/>, encoded for the game font.</summary>
    public static string Get(string key) =>
        Strings.TryGetValue(key, out string? text) ? Codec.Encode(text) : key;

    /// <summary>
    /// An engine UI phrase translated by its English text; a phrase the table
    /// does not know (a character's name, say) is left exactly as it came.
    /// </summary>
    public static string Tr(string english) =>
        Strings.TryGetValue(english, out string? text) ? Codec.Encode(text) : english;

    /// <summary>A translated format string, encoded for the game font.</summary>
    public static string TrFormat(string english, params string[] args) =>
        Codec.Encode(string.Format(Strings.TryGetValue(english, out string? text) ? text : english, args));

    /// <summary>The plain translated text, for Godot's own widgets (tooltips) that do not use the game font.</summary>
    public static string Plain(string english) => Strings.TryGetValue(english, out string? text) ? text : english;

    /// <summary>Format a plain translated phrase for a Godot-native widget.</summary>
    public static string Format(string english, params string[] args) => string.Format(Plain(english), args);

    /// <summary>Wrap long native-tooltip text to a readable width (Godot does not wrap TooltipText).</summary>
    public static string Wrap(string text, int width = 60)
    {
        var result = new StringBuilder();
        string[] paragraphs = text.Replace("\r\n", "\n").Split('\n');
        for (int p = 0; p < paragraphs.Length; p++)
        {
            int line = 0;
            foreach (string word in paragraphs[p].Split(' ', StringSplitOptions.RemoveEmptyEntries))
            {
                if (line == 0)
                {
                    result.Append(word);
                    line = word.Length;
                }
                else if (line + 1 + word.Length > width)
                {
                    result.Append('\n').Append(word);
                    line = word.Length;
                }
                else
                {
                    result.Append(' ').Append(word);
                    line += 1 + word.Length;
                }
            }
            if (p + 1 < paragraphs.Length)
            {
                result.Append('\n');
            }
        }
        return result.ToString().TrimEnd('\n');
    }

    /// <summary>Turn game-font text (as SPIN and GPL data store it) back into readable Unicode.</summary>
    public static string Decode(string text) => Codec.Decode(text);

    /// <summary>Upper-case for the current language; encoded game-font text must not be ASCII-uppercased.</summary>
    public static string Upper(string text) => Codec.IsIdentity ? text.ToUpperInvariant() : text;

    private static IFontCodec CreateCodec(string language)
    {
        string path = $"res://strings/{language}.codec.json";
        if (Godot.FileAccess.FileExists(path))
        {
            try
            {
                using var file = Godot.FileAccess.Open(path, Godot.FileAccess.ModeFlags.Read);
                var data = JsonSerializer.Deserialize<CodecFile>(file.GetAsText());
                if (data is not null)
                {
                    return new TableCodec(data.Encode ?? [], data.Decode ?? []);
                }
            }
            catch (Exception e)
            {
                GD.PushWarning($"Locale codec {path}: {e.Message}");
            }
        }
        return language == "ru" ? new RussianCodec() : new IdentityCodec();
    }

    private static Dictionary<string, string> Load()
    {
        foreach (string language in new[] { Language, "en" })
        {
            string path = $"res://strings/{language}.json";
            if (!Godot.FileAccess.FileExists(path))
            {
                continue;
            }
            try
            {
                using var file = Godot.FileAccess.Open(path, Godot.FileAccess.ModeFlags.Read);
                return JsonSerializer.Deserialize<Dictionary<string, string>>(file.GetAsText()) ?? [];
            }
            catch (Exception e)
            {
                GD.PushWarning($"Locale {path}: {e.Message}");
            }
        }
        return [];
    }

    private sealed class CodecFile
    {
        [JsonPropertyName("encode")]
        public Dictionary<string, string>? Encode { get; set; }

        [JsonPropertyName("decode")]
        public Dictionary<string, string>? Decode { get; set; }
    }

    private interface IFontCodec
    {
        bool IsIdentity { get; }
        string Encode(string text);
        string Decode(string text);
    }

    private sealed class IdentityCodec : IFontCodec
    {
        public bool IsIdentity => true;
        public string Encode(string text) => text;
        public string Decode(string text) => text;
    }

    private sealed class TableCodec(Dictionary<string, string> encode, Dictionary<string, string> decode) : IFontCodec
    {
        private readonly Dictionary<char, char> _encode = ToChars(encode);
        private readonly Dictionary<char, char> _decode = ToChars(decode);

        public bool IsIdentity => false;

        public string Encode(string text) => Map(text, _encode);

        public string Decode(string text) => Map(text, _decode);

        private static Dictionary<char, char> ToChars(Dictionary<string, string> source)
        {
            var map = new Dictionary<char, char>();
            foreach ((string from, string to) in source)
            {
                if (from.Length == 1 && to.Length == 1)
                {
                    map[from[0]] = to[0];
                }
            }
            return map;
        }

        private static string Map(string text, Dictionary<char, char> map)
        {
            var builder = new StringBuilder(text.Length);
            foreach (char c in text)
            {
                builder.Append(map.TryGetValue(c, out char mapped) ? mapped : c);
            }
            return builder.ToString();
        }
    }

    /// <summary>The built-in 7-bit table of the Russian FONT 100.</summary>
    private sealed class RussianCodec : IFontCodec
    {
        private static readonly Dictionary<char, char> RuToGlyph = BuildRuToGlyph();
        private static readonly Dictionary<char, char> GlyphToRu = BuildGlyphToRu();

        public bool IsIdentity => false;

        public string Encode(string text)
        {
            var builder = new StringBuilder(text.Length);
            foreach (char c in text)
            {
                builder.Append(RuToGlyph.TryGetValue(c, out char glyph) ? glyph : c);
            }
            return builder.ToString();
        }

        public string Decode(string text)
        {
            var builder = new StringBuilder(text.Length);
            foreach (char c in text)
            {
                builder.Append(GlyphToRu.TryGetValue(c, out char ru) ? ru : c);
            }
            return builder.ToString();
        }

        private static Dictionary<char, char> BuildGlyphToRu()
        {
            const string glyphs =
                "AАaаBБbбCВcвDГdгEДeдFЕfеGЁgёHЖhжIЗiзJИjиKЙkйLКlкMЛmлNМnмOНoнPОpоQПqпRРrрSСsсTТtтUУuуVФvфWХwхXЦxцYЧyчZШzш%Щ}щ[Ъ~ъ]Ы@ы^Ь\"ь`Э+э{Ю#ю|Я/я";
            var map = new Dictionary<char, char>();
            for (int i = 0; i + 1 < glyphs.Length; i += 2)
            {
                map[glyphs[i]] = glyphs[i + 1];
            }
            return map;
        }

        private static Dictionary<char, char> BuildRuToGlyph()
        {
            const string glyphs =
                "AАaаBБbбCВcвDГdгEДeдFЕfеGЁgёHЖhжIЗiзJИjиKЙkйLКlкMЛmлNМnмOНoнPОpоQПqпRРrрSСsсTТtтUУuуVФvфWХwхXЦxцYЧyчZШzш%Щ}щ[Ъ~ъ]Ы@ы^Ь\"ь`Э+э{Ю#ю|Я/я";
            var map = new Dictionary<char, char>();
            for (int i = 0; i + 1 < glyphs.Length; i += 2)
            {
                map[glyphs[i + 1]] = glyphs[i];
            }
            return map;
        }
    }
}
