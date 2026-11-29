using DarkSun.Data.Gff;

namespace DarkSun.Data.Tests;

public sealed class GffBuilderTests
{
    [Fact]
    public void WritesResourcesTheReaderFinds()
    {
        byte[] text = "hello"u8.ToArray(), script = [0x4F, 0x00, 0x73, 0x00];

        byte[] bytes = new GffBuilder()
            .Add("TEXT", 1, text)
            .Add("GPL ", 2, script)
            .Add("TEXT", 3, [0x03])
            .Build();

        GffFile gff = GffFile.FromBytes(bytes);
        Assert.Equal(3, gff.DescribeResources().Count);
        Assert.Equal(text, gff.Read("TEXT", 1).ToArray());
        Assert.Equal(script, gff.Read("GPL ", 2).ToArray());
        Assert.Equal([0x03], gff.Read("TEXT", 3).ToArray());
    }

    [Fact]
    public void WritesAnEmptyGff()
    {
        GffFile gff = GffFile.FromBytes(new GffBuilder().Build());

        Assert.Empty(gff.DescribeResources());
        Assert.False(gff.TryRead("TEXT", 1, out _));
    }

    [Fact]
    public void GroupsOneTagAndKeepsResourceNumbers()
    {
        byte[] bytes = new GffBuilder()
            .Add("ICON", 10, [1])
            .Add("ICON", 20, [2])
            .Build();

        GffFile gff = GffFile.FromBytes(bytes);
        Assert.Equal([10, 20], gff.DescribeResources().Select(r => r.Number));
    }
}
