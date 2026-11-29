using DarkSun.Data.Gff;
using DarkSun.Game.Scripting;

namespace DarkSun.Game.Tests;

/// <summary>
/// A game folder made only of synthetic GFFs: no commercial files. GPLDATA has
/// a MAS 99 game-start script and GPL 1, both printing a known line; the other
/// files GameInstall requires are valid empty GFFs.
/// </summary>
internal static class FixtureGame
{
    public static string Create()
    {
        string dir = Directory.CreateTempSubdirectory("darksun-fixture-").FullName;
        byte[] gpl = new GffBuilder()
            .Add("MAS ", GplMachine.GameStartFile,
                GplAssembler.Assemble("PRINT_STRING(115, \"Fixture: new game.\")\nEXIT_GPL"))
            .Add("GPL ", 1,
                GplAssembler.Assemble("PRINT_STRING(115, \"Fixture: GPL one.\")\nEXIT_GPL"))
            .Build();
        File.WriteAllBytes(Path.Combine(dir, "GPLDATA.GFF"), gpl);
        File.WriteAllBytes(Path.Combine(dir, "RESOURCE.GFF"), new GffBuilder().Build());
        File.WriteAllBytes(Path.Combine(dir, "SEGOBJEX.GFF"), new GffBuilder().Build());
        return dir;
    }
}
