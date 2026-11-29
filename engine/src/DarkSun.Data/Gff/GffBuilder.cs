using System.Buffers.Binary;
using System.Text;

namespace DarkSun.Data.Gff;

/// <summary>
/// Builds a minimal GFF from resources, for tests and fixtures. Layout:
/// a 16-byte header (the index offset at +12), the resource bytes, then the
/// index block (8 skipped bytes, uint16 tag count, per tag its 4-byte name,
/// a uint32 entry count and 12-byte number/offset/size entries).
/// </summary>
public sealed class GffBuilder
{
    private readonly List<(string Tag, int Number, byte[] Data)> _resources = [];

    public GffBuilder Add(string tag, int number, ReadOnlySpan<byte> data)
    {
        string name = tag.PadRight(4)[..4];
        if (name.Any(c => c > 0x7F))
        {
            throw new ArgumentException($"tag must be ASCII: {tag}", nameof(tag));
        }
        if (number < 0)
        {
            throw new ArgumentOutOfRangeException(nameof(number));
        }
        _resources.Add((name, number, data.ToArray()));
        return this;
    }

    public byte[] Build()
    {
        using var stream = new MemoryStream();
        stream.Write(new byte[16]);
        var entries = new List<(string Tag, int Number, int Offset, int Size)>();
        foreach (var (tag, number, data) in _resources)
        {
            entries.Add((tag, number, checked((int)stream.Position), data.Length));
            stream.Write(data);
        }

        var groups = entries.GroupBy(e => e.Tag, StringComparer.Ordinal).ToList();
        int index = checked((int)stream.Position);
        stream.Write(new byte[8]);
        WriteUInt16(stream, checked((ushort)groups.Count));
        foreach (var group in groups)
        {
            stream.Write(Encoding.ASCII.GetBytes(group.Key));
            WriteUInt32(stream, checked((uint)group.Count()));
            foreach (var (_, number, offset, size) in group)
            {
                WriteUInt32(stream, checked((uint)number));
                WriteUInt32(stream, checked((uint)offset));
                WriteUInt32(stream, checked((uint)size));
            }
        }

        byte[] bytes = stream.ToArray();
        BinaryPrimitives.WriteUInt32LittleEndian(bytes.AsSpan(12), checked((uint)index));
        return bytes;
    }

    private static void WriteUInt16(Stream stream, ushort value)
    {
        Span<byte> bytes = stackalloc byte[2];
        BinaryPrimitives.WriteUInt16LittleEndian(bytes, value);
        stream.Write(bytes);
    }

    private static void WriteUInt32(Stream stream, uint value)
    {
        Span<byte> bytes = stackalloc byte[4];
        BinaryPrimitives.WriteUInt32LittleEndian(bytes, value);
        stream.Write(bytes);
    }
}
