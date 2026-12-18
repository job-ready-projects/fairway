namespace AisIngest;

public sealed class IngestStats
{
    public int Received { get; internal set; }
    public int Rejected { get; internal set; }
    public int Duplicates { get; internal set; }
    public int PortCallsRecorded { get; internal set; }
    public DateTimeOffset? LastMessageAt { get; internal set; }
}

/// <summary>
/// Parse, detect, record. One instance per worker; not thread-safe.
/// Queues deliver at least once, so a message id seen recently is skipped.
/// </summary>
public sealed class IngestPipeline(PortCallDetector detector, IPortCallSink sink, TimeProvider time)
{
    public const int SeenIdCapacity = 10_000;

    private readonly HashSet<string> _seen = [];
    private readonly Queue<string> _seenOrder = new();

    public IngestStats Stats { get; } = new();

    public async Task ProcessAsync(string raw, CancellationToken cancellationToken)
    {
        Stats.Received++;
        Stats.LastMessageAt = time.GetUtcNow();
        if (!MessageParser.TryParse(raw, out var message) || message is null)
        {
            Stats.Rejected++;
            return;
        }

        if (!Remember(message.MessageId))
        {
            Stats.Duplicates++;
            return;
        }

        var portCall = detector.Process(message);
        if (portCall is not null)
        {
            await sink.RecordAsync(portCall, cancellationToken);
            Stats.PortCallsRecorded++;
        }
    }

    /// <summary>False if the id was already seen. Keeps the most recent <see cref="SeenIdCapacity"/> ids.</summary>
    private bool Remember(string messageId)
    {
        if (!_seen.Add(messageId))
        {
            return false;
        }

        _seenOrder.Enqueue(messageId);
        if (_seenOrder.Count > SeenIdCapacity)
        {
            _seen.Remove(_seenOrder.Dequeue());
        }

        return true;
    }
}
