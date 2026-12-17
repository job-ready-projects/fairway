namespace AisIngest;

public sealed partial class Worker(IMessageSource source, IngestPipeline pipeline, ILogger<Worker> logger)
    : BackgroundService
{
    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        await foreach (var raw in source.ReadAllAsync(stoppingToken))
        {
            await pipeline.ProcessAsync(raw, stoppingToken);
        }

        LogFinished(logger, pipeline.Stats.Received, pipeline.Stats.Rejected, pipeline.Stats.PortCallsRecorded);
    }

    [LoggerMessage(Level = LogLevel.Information, Message = "Source drained: {Received} received, {Rejected} rejected, {PortCalls} port calls recorded")]
    private static partial void LogFinished(ILogger logger, int received, int rejected, int portCalls);
}
