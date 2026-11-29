// Usage: DarkSun.Fixture <output-directory>
//
// Writes a synthetic game folder with only our own GFFs:
//   GPLDATA.GFF   MAS 99 ("Fixture: new game.") and GPL 1 ("Fixture: GPL one.")
//   RESOURCE.GFF  empty
//   SEGOBJEX.GFF  empty
//
// Run it through the script engine with:
//   DarkSun.ScriptRun <output-directory>

using DarkSun.Data.Gff;
using DarkSun.Game.Scripting;

if (args.Length != 1)
{
    Console.Error.WriteLine("usage: DarkSun.Fixture <output-directory>");
    return 2;
}

string outDir = Path.GetFullPath(args[0]);
Directory.CreateDirectory(outDir);

byte[] gpl = new GffBuilder()
    .Add("MAS ", GplMachine.GameStartFile,
        GplAssembler.Assemble("PRINT_STRING(115, \"Fixture: new game.\")\nEXIT_GPL"))
    .Add("GPL ", 1,
        GplAssembler.Assemble("PRINT_STRING(115, \"Fixture: GPL one.\")\nEXIT_GPL"))
    .Build();
File.WriteAllBytes(Path.Combine(outDir, "GPLDATA.GFF"), gpl);
File.WriteAllBytes(Path.Combine(outDir, "RESOURCE.GFF"), new GffBuilder().Build());
File.WriteAllBytes(Path.Combine(outDir, "SEGOBJEX.GFF"), new GffBuilder().Build());

Console.WriteLine($"fixture written to {outDir}");
Console.WriteLine($"  GPLDATA.GFF: {gpl.Length} bytes (MAS {GplMachine.GameStartFile}, GPL 1)");
Console.WriteLine("  run it: DarkSun.ScriptRun " + outDir);
return 0;
