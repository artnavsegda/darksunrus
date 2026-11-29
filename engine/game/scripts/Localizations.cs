using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.Json;
using System.Text.Json.Serialization;
using Godot;

namespace DarkSun.Engine;

/// <summary>
/// One localization module, as its <c>locale.json</c> describes it. A module
/// with a <see cref="Corpus"/> carries a whole game-text source (another
/// author's <c>GPLDATA.GFF</c>), not just the engine's UI strings.
/// </summary>
public sealed record LocalizationModule(
    string Id,
    string Name,
    string Codec,
    bool Default,
    string Author = "",
    string Corpus = "",
    string Directory = "",
    string Font = "")
{
    public bool HasCorpus => !string.IsNullOrWhiteSpace(Corpus);

    /// <summary>The module's game-text source, or "".</summary>
    public string CorpusPath => HasCorpus && Directory.Length > 0 ? $"{Directory}/{Corpus}" : "";

    /// <summary>The module's own Unicode font (for dialogue), or "".</summary>
    public string FontPath => Font.Length > 0 && Directory.Length > 0 ? $"{Directory}/{Font}" : "";

    /// <summary>"Name — Author" for a corpus module, else its name.</summary>
    public string Label => Author.Length > 0 && !string.Equals(Author, Name, StringComparison.OrdinalIgnoreCase)
        ? $"{Name} — {Author}"
        : Name;
}

/// <summary>
/// The localization modules under <c>res://localizations/&lt;id&gt;/</c> and
/// <c>user://localizations/&lt;id&gt;/</c>. Each has a <c>locale.json</c>
/// manifest and may have a <c>strings.json</c> table and/or a game-text
/// corpus; English is the fallback. A new language or translation is a
/// folder, not an engine change.
/// </summary>
public static class Localizations
{
    public const string Root = "res://localizations";

    /// <summary>Where locally installed modules (another author's corpus) live.</summary>
    public const string UserRoot = "user://localizations";

    public const string CorpusVariable = "DARKSUN_CORPUS";

    private static List<LocalizationModule>? _all;

    /// <summary>Every installed module, by display name.</summary>
    public static IReadOnlyList<LocalizationModule> All => _all ??= Scan();

    public static LocalizationModule? Get(string id) =>
        All.FirstOrDefault(m => string.Equals(m.Id, id, StringComparison.OrdinalIgnoreCase));

    public static bool Has(string id) => Get(id) is not null;

    /// <summary>
    /// The languages the game's text exists in (English and Russian: <c>GAME-EN</c> and
    /// <c>GAME</c>). Other UI modules, such as German, are not offered: choosing one
    /// would leave the game's own text in another language.
    /// </summary>
    public static bool IsSelectable(string id) => Has(id) && id is "en" or "ru";

    /// <summary>The module marked <c>"default": true</c>, else English, else the first one.</summary>
    public static string DefaultId =>
        All.FirstOrDefault(m => m.Default)?.Id
        ?? (Has("en") ? "en" : All.Count > 0 ? All[0].Id : "en");

    /// <summary>The name to show for a module (its own name, never translated).</summary>
    public static string NameOf(string id) => Get(id)?.Name ?? id;

    /// <summary>Modules that carry a game-text corpus, by label.</summary>
    public static IReadOnlyList<LocalizationModule> CorpusModules =>
        [.. All.Where(m => m.HasCorpus).OrderBy(m => m.Label, StringComparer.OrdinalIgnoreCase)];

    /// <summary>The chosen corpus id: <c>--corpus=</c>, <c>DARKSUN_CORPUS</c>, then the saved choice.</summary>
    public static string CorpusId
    {
        get
        {
            string? asked = OS.GetCmdlineUserArgs()
                    .FirstOrDefault(a => a.StartsWith("--corpus=", StringComparison.Ordinal))?
                    ["--corpus=".Length..]
                ?? System.Environment.GetEnvironmentVariable(CorpusVariable);
            if (!string.IsNullOrWhiteSpace(asked) && Get(asked) is { HasCorpus: true })
            {
                return asked;
            }
            try
            {
                string saved = Settings.Corpus;
                if (!string.IsNullOrWhiteSpace(saved) && Get(saved) is { HasCorpus: true })
                {
                    return saved;
                }
            }
            catch (Exception)
            {
                // No settings yet: no corpus.
            }
            return "";
        }
    }

    /// <summary>The module whose game text is used, or null for the install's own.</summary>
    public static LocalizationModule? ActiveCorpus
    {
        get
        {
            string id = CorpusId;
            return id.Length > 0 && Get(id) is { HasCorpus: true } module ? module : null;
        }
    }

    /// <summary>The game-text file of <see cref="ActiveCorpus"/>, or null.</summary>
    public static string? ActiveCorpusPath => ActiveCorpus?.CorpusPath;

    /// <summary>The next selectable module id when stepping through the list; <paramref name="current"/> may be empty (auto).</summary>
    public static string Next(string current, int step)
    {
        List<LocalizationModule> selectable = All.Where(m => IsSelectable(m.Id)).ToList();
        if (selectable.Count == 0)
        {
            return current;
        }
        string id = selectable.Any(m => m.Id == current) ? current
            : selectable.Any(m => m.Id == DefaultId) ? DefaultId
            : selectable[0].Id;
        int index = selectable.FindIndex(m => m.Id == id);
        index = (index + step + selectable.Count) % selectable.Count;
        return selectable[index].Id;
    }

    private static List<LocalizationModule> Scan()
    {
        var found = new List<LocalizationModule>();
        foreach (string root in new[] { Root, UserRoot })
        {
            using DirAccess? dir = DirAccess.Open(root);
            if (dir is null)
            {
                continue;
            }
            foreach (string id in dir.GetDirectories())
            {
                string moduleDir = $"{root}/{id}";
                string path = $"{moduleDir}/locale.json";
                if (!Godot.FileAccess.FileExists(path))
                {
                    continue;
                }
                try
                {
                    using var file = Godot.FileAccess.Open(path, Godot.FileAccess.ModeFlags.Read);
                    Manifest? data = JsonSerializer.Deserialize<Manifest>(file.GetAsText());
                    if (data is null)
                    {
                        continue;
                    }
                    var module = new LocalizationModule(
                        string.IsNullOrWhiteSpace(data.Id) ? id : data.Id!,
                        string.IsNullOrWhiteSpace(data.Name) ? id : data.Name!,
                        data.Codec ?? "auto",
                        data.Default,
                        data.Author ?? "",
                        data.Corpus ?? "",
                        moduleDir,
                        data.Font ?? "");
                    found.RemoveAll(m => string.Equals(m.Id, module.Id, StringComparison.OrdinalIgnoreCase));
                    found.Add(module);
                }
                catch (Exception e)
                {
                    GD.PushWarning($"Localization {path}: {e.Message}");
                }
            }
        }
        return [.. found.OrderBy(m => m.Name, StringComparer.OrdinalIgnoreCase)];
    }

    private sealed class Manifest
    {
        [JsonPropertyName("id")]
        public string? Id { get; set; }

        [JsonPropertyName("name")]
        public string? Name { get; set; }

        [JsonPropertyName("codec")]
        public string? Codec { get; set; }

        [JsonPropertyName("default")]
        public bool Default { get; set; }

        [JsonPropertyName("author")]
        public string? Author { get; set; }

        [JsonPropertyName("corpus")]
        public string? Corpus { get; set; }

        [JsonPropertyName("font")]
        public string? Font { get; set; }
    }
}
