using AisIngest;

var builder = Host.CreateApplicationBuilder(args);

var riskApiUrl = builder.Configuration["RiskApi:BaseUrl"] ?? "http://localhost:8000/";
var inputPath = builder.Configuration["Input:Path"] ?? "messages.jsonl";

builder.Services.AddSingleton(TimeProvider.System);
builder.Services.AddSingleton(PortCatalog.Default);
builder.Services.AddSingleton<PortCallDetector>();
builder.Services.AddSingleton<IngestPipeline>();
builder.Services.AddSingleton<IMessageSource>(new FileMessageSource(inputPath));
builder.Services.AddHttpClient<IPortCallSink, RiskApiPortCallSink>(c => c.BaseAddress = new Uri(riskApiUrl));
builder.Services.AddHostedService<Worker>();

await builder.Build().RunAsync();
