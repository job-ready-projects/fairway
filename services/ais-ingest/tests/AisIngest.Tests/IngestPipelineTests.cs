using static AisIngest.Tests.Fixtures;

namespace AisIngest.Tests;

public class IngestPipelineTests
{
    private readonly RecordingSink _sink = new();
    private readonly IngestPipeline _pipeline;

    public IngestPipelineTests() => _pipeline = new(new PortCallDetector(PortCatalog.Default), _sink);

    [Fact]
    public async Task Records_finished_port_calls_and_counts_rejects()
    {
        await _pipeline.ProcessAsync(Json(RtmLat, RtmLon, 0.1, "2026-05-01T10:00:00Z", "a"), default);
        await _pipeline.ProcessAsync("garbage", default);
        await _pipeline.ProcessAsync(Json(SeaLat, SeaLon, 11, "2026-05-02T10:00:00Z", "b"), default);

        Assert.Single(_sink.Calls);
        Assert.Equal(3, _pipeline.Stats.Received);
        Assert.Equal(1, _pipeline.Stats.Rejected);
        Assert.Equal(1, _pipeline.Stats.PortCallsRecorded);
    }
}
