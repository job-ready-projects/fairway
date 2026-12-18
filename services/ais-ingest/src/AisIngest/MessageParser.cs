using System.Text.Json;
using System.Text.Json.Serialization;

namespace AisIngest;

/// <summary>Turns raw queue payloads into <see cref="AisMessage"/>. Payloads are untrusted.</summary>
public static class MessageParser
{
    private static readonly JsonSerializerOptions Options = new()
    {
        PropertyNamingPolicy = JsonNamingPolicy.CamelCase,
        NumberHandling = JsonNumberHandling.Strict,
    };

    public static bool TryParse(string raw, out AisMessage? message)
    {
        message = null;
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
            || string.IsNullOrWhiteSpace(dto.Mmsi)
            || dto.Imo is null
            || dto.Lat is null
            || dto.Lon is null
            || dto.Sog is null
            || dto.Timestamp is null)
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

    private sealed record RawMessage(
        string? MessageId,
        string? Mmsi,
        int? Imo,
        double? Lat,
        double? Lon,
        double? Sog,
        DateTimeOffset? Timestamp);
}
