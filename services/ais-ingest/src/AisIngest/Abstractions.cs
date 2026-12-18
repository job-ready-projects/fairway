namespace AisIngest;

/// <summary>Where raw AIS payloads come from (a queue in production, a file locally).</summary>
public interface IMessageSource
{
    IAsyncEnumerable<string> ReadAllAsync(CancellationToken cancellationToken);
}

/// <summary>Where finished port calls go.</summary>
public interface IPortCallSink
{
    Task RecordAsync(PortCall portCall, CancellationToken cancellationToken);
}
