using System;
using System.Text;
using System.Text.Json;
using Godot;

namespace DarkSun.Engine;

/// <summary>
/// The engine's own UI strings (the parts the original EXE supplied), in the
/// language chosen by <c>DARKSUN_LANG</c>. English is the fallback.
///
/// The game font is indexed by DOS code-page glyph codes. Russian is written
/// as normal Cyrillic in the JSON and transliterated here with the same
/// glyph table the GPL translation uses, so the engine can draw it with the
/// game's FONT 100 (whose Latin codes were repurposed for Cyrillic).
/// </summary>
public static class Locale
{
    public static readonly string Language =
        (System.Environment.GetEnvironmentVariable("DARKSUN_LANG") ?? "ru").ToLowerInvariant();

    private static readonly Dictionary<char, char> RuToGlyph = BuildRuToGlyph();

    private static readonly Dictionary<char, char> GlyphToRu = BuildGlyphToRu();

    private static readonly Dictionary<string, string> Strings = Load();

    /// <summary>The translated string for <paramref name="key"/>, encoded for the game font.</summary>
    public static string Get(string key) =>
        Strings.TryGetValue(key, out string? text) ? Encode(text) : key;

    /// <summary>
    /// An engine UI phrase translated by its English text; a phrase the table
    /// does not know (a character's name, say) is left exactly as it came.
    /// </summary>
    public static string Tr(string english)
    {
        if (Strings.TryGetValue(english, out string? text))
        {
            return Encode(text);
        }
        if (Language != "ru")
        {
            return english;
        }

        // Dynamic status lines the original builds from a name or a state word.
        const string isLeader = " IS LEADER";
        if (english.EndsWith(isLeader, StringComparison.Ordinal))
        {
            return english[..^isLeader.Length] + " — " + Encode("ЛИДЕР");
        }
        const string make = "MAKE ";
        const string leader = " LEADER";
        if (english.StartsWith(make, StringComparison.Ordinal) && english.EndsWith(leader, StringComparison.Ordinal))
        {
            return Encode("СДЕЛАТЬ ") + english[make.Length..^leader.Length] + Encode(" ЛИДЕРОМ");
        }
        const string computer = "COMPUTER CONTROL IS ";
        if (english.StartsWith(computer, StringComparison.Ordinal))
        {
            string state = english[computer.Length..];
            string word = state switch
            {
                "ON" => "ВКЛ",
                "OFF" => "ВЫКЛ",
                "LOCKED" => "ЗАБЛОКИРОВАНО",
                _ => state,
            };
            return Encode("УПРАВЛЕНИЕ ") + (word == state ? state : Encode(word));
        }
        foreach ((string prefix, string russian) in new[]
        {
            ("HIT POINTS: ", "ЖИЗНИ: "),
            ("PSIONIC POINTS: ", "ПСИ: "),
            ("CURRENT STATUS: ", "СОСТОЯНИЕ: "),
        })
        {
            if (english.StartsWith(prefix, StringComparison.Ordinal))
            {
                return Encode(russian) + english[prefix.Length..];
            }
        }
        const string onDisk = " IS ON DISK";
        if (english.EndsWith(onDisk, StringComparison.Ordinal))
        {
            return english[..^onDisk.Length] + Encode(" НА ДИСКЕ");
        }

        return english;
    }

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

    /// <summary>Turn a game-font glyph string (as SPIN and GPL text are stored) back into readable Cyrillic.</summary>
    public static string Decode(string text)
    {
        if (Language != "ru")
        {
            return text;
        }
        var builder = new StringBuilder(text.Length);
        foreach (char c in text)
        {
            builder.Append(GlyphToRu.TryGetValue(c, out char ru) ? ru : c);
        }
        return builder.ToString();
    }

    /// <summary>Upper-case for the current language; Russian is already cased and must not be ASCII-uppercased.</summary>
    public static string Upper(string text) => Language == "ru" ? text : text.ToUpperInvariant();

    private static string Encode(string text)
    {
        if (Language != "ru")
        {
            return text;
        }
        var builder = new StringBuilder(text.Length);
        foreach (char c in text)
        {
            builder.Append(RuToGlyph.TryGetValue(c, out char glyph) ? glyph : c);
        }
        return builder.ToString();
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
        // Same glyph-to-Cyrillic table as tools/font-extract/data/cyrillic_rules.txt.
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
