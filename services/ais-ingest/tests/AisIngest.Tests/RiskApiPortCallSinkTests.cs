namespace AisIngest.Tests;

public class RiskApiPortCallSinkTests
{
    [Fact]
    public async Task Posts_the_port_call_to_risk_api()
    {
        var handler = new CapturingHandler();
        using var http = new HttpClient(handler) { BaseAddress = new Uri("http://risk-api/") };
        var sink = new RiskApiPortCallSink(http);

        await sink.RecordAsync(new PortCall(9074729, "NLRTM", new DateOnly(2026, 5, 1), new DateOnly(2026, 5, 3)), default);

        Assert.Equal(HttpMethod.Post, handler.Method);
        Assert.Equal("http://risk-api/vessels/9074729/port-calls", handler.Uri?.ToString());
        Assert.Equal("""{"port":"NLRTM","arrived_on":"2026-05-01","departed_on":"2026-05-03"}""", handler.Body);
    }

    private sealed class CapturingHandler : HttpMessageHandler
    {
        public HttpMethod? Method { get; private set; }
        public Uri? Uri { get; private set; }
        public string? Body { get; private set; }

        protected override async Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken cancellationToken)
        {
            Method = request.Method;
            Uri = request.RequestUri;
            Body = request.Content is null ? null : await request.Content.ReadAsStringAsync(cancellationToken);
            return new HttpResponseMessage(System.Net.HttpStatusCode.Created);
        }
    }
}
