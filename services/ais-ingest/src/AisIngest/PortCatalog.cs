namespace AisIngest;

public sealed record Port(string Locode, double Latitude, double Longitude);

/// <summary>Port geofences: a vessel within <see cref="RadiusKm"/> of a port's centre is in port.</summary>
public sealed class PortCatalog(IReadOnlyList<Port> ports)
{
    public const double RadiusKm = 5.0;

    /// <summary>Illustrative reference data, not survey-grade positions.</summary>
    public static PortCatalog Default { get; } = new(
    [
        new Port("NLRTM", 51.9490, 4.1420),  // Rotterdam, Maasvlakte
        new Port("NLVLA", 51.9000, 4.3400),  // Vlaardingen
        new Port("NLSCI", 51.9100, 4.4000),  // Schiedam
        new Port("BEANR", 51.2700, 4.3300),  // Antwerp
        new Port("SGSIN", 1.2640, 103.8400),  // Singapore
        new Port("IRBND", 27.1430, 56.2120),  // Bandar Abbas
        new Port("SYLTK", 35.5200, 35.7700),  // Latakia
    ]);

    public IReadOnlyList<Port> Ports { get; } = ports;

    /// <summary>The port whose geofence contains the point, if any.</summary>
    public Port? Find(double latitude, double longitude)
    {
        foreach (var port in Ports)
        {
            if (Geo.DistanceKm(latitude, longitude, port.Latitude, port.Longitude) <= RadiusKm)
            {
                return port;
            }
        }

        return null;
    }
}
