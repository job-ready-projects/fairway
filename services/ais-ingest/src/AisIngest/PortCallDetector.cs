namespace AisIngest;

/// <summary>
/// Turns a stream of position reports into finished port calls.
/// A vessel arrives when it is inside a port geofence and slower than <see cref="MooredSpeedKnots"/>.
/// It departs when a report places it outside that geofence.
/// </summary>
public sealed class PortCallDetector(PortCatalog catalog)
{
    public const double MooredSpeedKnots = 1.0;

    private readonly Dictionary<int, VesselState> _vessels = [];

    public PortCall? Process(AisMessage message)
    {
        var state = _vessels.TryGetValue(message.Imo, out var existing) ? existing : new VesselState();
        var port = catalog.Find(message.Latitude, message.Longitude);
        var day = DateOnly.FromDateTime(message.Timestamp.UtcDateTime);
        PortCall? finished = null;

        if (state.CurrentPort is not null && port?.Locode != state.CurrentPort)
        {
            finished = new PortCall(message.Imo, state.CurrentPort, state.ArrivedOn, day);
            state = state with { CurrentPort = null, LastPort = state.CurrentPort };
        }

        if (state.CurrentPort is null
            && port is not null
            && port.Locode != state.LastPort
            && message.SpeedKnots < MooredSpeedKnots)
        {
            state = state with { CurrentPort = port.Locode, ArrivedOn = day };
        }

        _vessels[message.Imo] = state;
        return finished;
    }

    private sealed record VesselState(string? CurrentPort = null, DateOnly ArrivedOn = default, string? LastPort = null);
}
