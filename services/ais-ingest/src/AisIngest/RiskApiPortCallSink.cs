using System.Globalization;
using System.Net.Http.Json;

namespace AisIngest;

/// <summary>Posts finished port calls to risk-api: POST /vessels/{imo}/port-calls.</summary>
public sealed class RiskApiPortCallSink(HttpClient http) : IPortCallSink
{
    public const string ApiKeyHeader = "X-API-Key";

    /// <summary>Point a client at risk-api. Writes need the API key (risk-api returns 401 without it).</summary>
    public static void Configure(HttpClient client, Uri baseAddress, string? apiKey)
    {
        client.BaseAddress = baseAddress;
        if (!string.IsNullOrEmpty(apiKey))
        {
            client.DefaultRequestHeaders.Add(ApiKeyHeader, apiKey);
        }
    }

    public async Task RecordAsync(PortCall portCall, CancellationToken cancellationToken)
    {
        var body = new
        {
            port = portCall.Locode,
            arrived_on = portCall.ArrivedOn.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture),
            departed_on = portCall.DepartedOn.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture),
        };
        using var response = await http.PostAsJsonAsync(
            new Uri($"vessels/{portCall.Imo}/port-calls", UriKind.Relative), body, cancellationToken);
        response.EnsureSuccessStatusCode();
    }
}
