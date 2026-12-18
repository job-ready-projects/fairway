using System.Diagnostics.CodeAnalysis;
using System.Text;
using System.Text.Json;
using System.Text.Json.Serialization;

namespace AisIngest;

/// <summary>Turns raw queue payloads into <see cref="AisMessage"/>. Payloads are untrusted.</summary>
public static class MessageParser
{
    /// <summary>A position report is a few hundred bytes; anything far larger is not one.</summary>
    public const int MaxMessageBytes = 4096;

    private static readonly JsonSerializerOptions Options = new()
    {
        PropertyNamingPolicy = JsonNamingPolicy.CamelCase,
        NumberHandling = JsonNumberHandling.Strict,
    };

    public static bool TryParse(string raw, out AisMessage? message)
    {
        message = null;
        if (Encoding.UTF8.GetByteCount(raw) > MaxMessageBytes)
        {
            return false;
        }

        RawMessage? dto;
        try
        {
            dto = JsonSerializer.Deserialize<RawMessage>(raw, Options);
        }
        catch (JsonException)
        {
            return false;
        }

        if (dto is null
            || string.IsNullOrWhiteSpace(dto.MessageId)
            || !IsMmsi(dto.Mmsi)
            || dto.Imo is null
            || dto.Lat is null
            || dto.Lon is null
            || dto.Sog is null
            || dto.Timestamp is null
            || !IsUsablePosition(dto.Lat.Value, dto.Lon.Value))
        {
            return false;
        }

        message = new AisMessage(
            dto.MessageId,
            dto.Mmsi,
            dto.Imo.Value,
            dto.Lat.Value,
            dto.Lon.Value,
            dto.Sog.Value,
            dto.Timestamp.Value);
        return true;
    }

    /// <summary>An MMSI is exactly nine ASCII digits.</summary>
    private static bool IsMmsi([NotNullWhen(true)] string? value) =>
        value is { Length: 9 } && value.All(char.IsAsciiDigit);

    /// <summary>
    /// AIS sends latitude 91 and longitude 181 for "position not available".
    /// Those, and anything else outside the valid range, carry no position.
    /// </summary>
    private static bool IsUsablePosition(double lat, double lon) =>
        lat is >= -90 and <= 90 && lon is >= -180 and <= 180;

    private sealed record RawMessage(
        string? MessageId,
        string? Mmsi,
        int? Imo,
        double? Lat,
        double? Lon,
        double? Sog,
        DateTimeOffset? Timestamp);
}
