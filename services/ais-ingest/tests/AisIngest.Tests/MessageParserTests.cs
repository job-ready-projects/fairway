using static AisIngest.Tests.Fixtures;

namespace AisIngest.Tests;

public class MessageParserTests
{
    [Fact]
    public void Parses_a_valid_position_report()
    {
        var ok = MessageParser.TryParse(Json(RtmLat, RtmLon, 0.2, "2026-05-01T10:00:00Z"), out var msg);

        Assert.True(ok);
        Assert.NotNull(msg);
        Assert.Equal(Imo, msg.Imo);
        Assert.Equal(0.2, msg.SpeedKnots);
        Assert.Equal(new DateTimeOffset(2026, 5, 1, 10, 0, 0, TimeSpan.Zero), msg.Timestamp);
    }

    [Theory]
    [InlineData("not json")]
    [InlineData("{}")]
    [InlineData("""{"messageId":"m1","mmsi":"244123456","lat":51.9,"lon":4.1,"sog":0.1,"timestamp":"2026-05-01T10:00:00Z"}""")]
    [InlineData("""{"messageId":"m1","mmsi":"244123456","imo":"9074729","lat":51.9,"lon":4.1,"sog":0.1,"timestamp":"2026-05-01T10:00:00Z"}""")]
    public void Rejects_malformed_or_incomplete_payloads(string raw)
    {
        Assert.False(MessageParser.TryParse(raw, out var msg));
        Assert.Null(msg);
    }
}
