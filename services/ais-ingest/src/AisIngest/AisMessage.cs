namespace AisIngest;

/// <summary>One AIS position report, after parsing and validation.</summary>
public sealed record AisMessage(
    string MessageId,
    string Mmsi,
    int Imo,
    double Latitude,
    double Longitude,
    double SpeedKnots,
    DateTimeOffset Timestamp);

/// <summary>A finished port call: the vessel arrived and has since left.</summary>
public sealed record PortCall(int Imo, string Locode, DateOnly ArrivedOn, DateOnly DepartedOn);
