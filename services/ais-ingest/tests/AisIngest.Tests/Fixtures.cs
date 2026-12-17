using System.Globalization;

namespace AisIngest.Tests;

internal static class Fixtures
{
    public const int Imo = 9074729;

    // Rotterdam (NLRTM) centre and a point well out at sea.
    public const double RtmLat = 51.9490, RtmLon = 4.1420;
    public const double SeaLat = 52.3000, SeaLon = 3.5000;

    private static int _next;

    public static AisMessage Msg(double lat, double lon, double sog, string when, int imo = Imo) =>
        new(
            $"m{Interlocked.Increment(ref _next)}",
            "244123456",
            imo,
            lat,
            lon,
            sog,
            DateTimeOffset.Parse(when, CultureInfo.InvariantCulture));

    public static string Json(double lat, double lon, double sog, string when, string id = "m1", int imo = Imo) =>
        string.Create(
            CultureInfo.InvariantCulture,
            $$"""{"messageId":"{{id}}","mmsi":"244123456","imo":{{imo}},"lat":{{lat}},"lon":{{lon}},"sog":{{sog}},"timestamp":"{{when}}"}""");
}

internal sealed class RecordingSink : IPortCallSink
{
    public List<PortCall> Calls { get; } = [];

    public Task RecordAsync(PortCall portCall, CancellationToken cancellationToken)
    {
        Calls.Add(portCall);
        return Task.CompletedTask;
    }
}
