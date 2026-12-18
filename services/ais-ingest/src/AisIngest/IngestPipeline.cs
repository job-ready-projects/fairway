namespace AisIngest;

public sealed class IngestStats
{
    public int Received { get; internal set; }
    public int Rejected { get; internal set; }
    public int PortCallsRecorded { get; internal set; }
    public DateTimeOffset? LastMessageAt { get; internal set; }
}

/// <summary>Parse, detect, record. One instance per worker; not thread-safe.</summary>
public sealed class IngestPipeline(PortCallDetector detector, IPortCallSink sink)
{
    public IngestStats Stats { get; } = new();

    public async Task ProcessAsync(string raw, CancellationToken cancellationToken)
    {
        Stats.Received++;
        Stats.LastMessageAt = DateTimeOffset.UtcNow;
        if (!MessageParser.TryParse(raw, out var message) || message is null)
        {
            Stats.Rejected++;
            return;
        }

        var portCall = detector.Process(message);
        if (portCall is not null)
        {
            await sink.RecordAsync(portCall, cancellationToken);
            Stats.PortCallsRecorded++;
        }
    }
}
