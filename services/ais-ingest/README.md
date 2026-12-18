# ais-ingest

.NET 8 worker. Reads AIS position reports, works out port calls (arrival and
departure) from port geofences, and posts each finished port call to risk-api
(`POST /vessels/{imo}/port-calls`).

```
IMessageSource -> MessageParser -> PortCallDetector -> IPortCallSink
 (file / queue)    (untrusted JSON)  (per-vessel state)  (risk-api over HTTP)
```

- A vessel **arrives** when a report puts it inside a port geofence at under 1 knot.
- It **departs** when a later report puts it outside that geofence.

Message format (one JSON object per line or queue message):

```json
{"messageId":"m1","mmsi":"244123456","imo":9074729,"lat":51.949,"lon":4.142,"sog":0.2,"timestamp":"2026-05-01T10:00:00Z"}
```

```bash
dotnet test
dotnet run --project src/AisIngest -- --Input:Path=messages.jsonl \
  --RiskApi:BaseUrl=http://localhost:8000/ --RiskApi:ApiKey=<same as FAIRWAY_API_KEY>
```

Port positions in `PortCatalog` are illustrative.
