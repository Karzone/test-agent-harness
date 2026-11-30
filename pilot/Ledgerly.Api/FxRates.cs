using System.Text.Json;

namespace Ledgerly.Api;

/// <summary>
/// Exchange rates come from an external FX provider. In test environments the API
/// talks to the provider's sandbox, whose state is described by env/fx-sandbox.json
/// (owned by the platform team, not by the product or the tests).
/// </summary>
public static class FxRates
{
    private static readonly Dictionary<string, decimal> Rates = new(StringComparer.OrdinalIgnoreCase)
    {
        ["GBP"] = 1.00m,
        ["EUR"] = 1.15m,
        ["USD"] = 1.25m,
    };

    public static bool SandboxAvailable()
    {
        var file = FindSandboxFile();
        if (file is null) return true;
        using var document = JsonDocument.Parse(File.ReadAllText(file));
        return document.RootElement.GetProperty("status").GetString() == "up";
    }

    public static decimal? RateFor(string currency) => Rates.TryGetValue(currency, out var rate) ? rate : null;

    private static string? FindSandboxFile()
    {
        for (var dir = new DirectoryInfo(AppContext.BaseDirectory); dir is not null; dir = dir.Parent)
        {
            var candidate = Path.Combine(dir.FullName, "env", "fx-sandbox.json");
            if (File.Exists(candidate)) return candidate;
        }
        return null;
    }
}
