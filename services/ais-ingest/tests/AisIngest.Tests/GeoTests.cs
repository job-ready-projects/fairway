namespace AisIngest.Tests;

public class GeoTests
{
    [Fact]
    public void Distance_to_self_is_zero() =>
        Assert.Equal(0, Geo.DistanceKm(51.9, 4.1, 51.9, 4.1), precision: 9);

    [Fact]
    public void Distance_is_symmetric() =>
        Assert.Equal(
            Geo.DistanceKm(51.9, 4.1, 1.26, 103.84),
            Geo.DistanceKm(1.26, 103.84, 51.9, 4.1),
            precision: 6);

    [Fact]
    public void Port_centre_is_inside_its_own_geofence() =>
        Assert.Equal("SGSIN", PortCatalog.Default.Find(1.2640, 103.8400)?.Locode);

    [Fact]
    public void Open_sea_is_in_no_port() =>
        Assert.Null(PortCatalog.Default.Find(Fixtures.SeaLat, Fixtures.SeaLon));
}
