using System.Runtime.CompilerServices;

namespace AisIngest;

/// <summary>Reads one JSON payload per line. For local runs and demos.</summary>
public sealed class FileMessageSource(string path) : IMessageSource
{
    public async IAsyncEnumerable<string> ReadAllAsync([EnumeratorCancellation] CancellationToken cancellationToken)
    {
        using var reader = new StreamReader(path);
        while (await reader.ReadLineAsync(cancellationToken) is { } line)
        {
            if (!string.IsNullOrWhiteSpace(line))
            {
                yield return line;
            }
        }
    }
}
