using DarkSun.Data;
using DarkSun.Data.Gff;
using DarkSun.Game.Rules;
using DarkSun.Game.Scripting;

namespace DarkSun.Game.Tests;

public sealed class FixtureGameTests : IDisposable
{
    private readonly string _dir = FixtureGame.Create();

    public void Dispose() => Directory.Delete(_dir, recursive: true);

    [Fact]
    public void OpensAsAGameInstallWithoutCommercialFiles()
    {
        var install = GameInstall.TryOpen(_dir, out string? error);

        Assert.NotNull(install);
        Assert.Null(error);
        Assert.Equal(Path.Combine(_dir, "GPLDATA.GFF"), install.FindFile("GPLDATA.GFF"));
    }

    [Fact]
    public void RunsTheSyntheticGameStartAndGplScript()
    {
        GffFile gpl = GffFile.Open(Path.Combine(_dir, "GPLDATA.GFF"));
        var host = new DialogueGplHost();
        var machine = new GplMachine(new GffScripts(gpl), host, [], new BorlandRandom(1));

        GplRunResult newGame = machine.NewGame();
        Assert.True(newGame.Ok);
        Assert.Contains("Fixture: new game.", host.Dialogue.Text.Select(t => t.Text));

        host.Dialogue.Clear();
        GplRunResult script = machine.Run(new GplEntry(1, 0));
        Assert.True(script.Ok);
        Assert.Contains("Fixture: GPL one.", host.Dialogue.Text.Select(t => t.Text));
    }
}
