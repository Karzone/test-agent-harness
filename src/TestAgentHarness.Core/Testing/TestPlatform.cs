using System.Text.Json;
using System.Text.RegularExpressions;

namespace TestAgentHarness.Testing;

/// <summary>
/// Microsoft.Testing.Platform (MTP): the newer .NET test runner. When a repository
/// opts in (the "test" section of global.json), "dotnet test" no longer accepts the
/// VSTest options "--logger trx" and "--filter" is not understood by every framework,
/// so the harness drives it with MTP's own options instead.
/// </summary>
public sealed partial record TestPlatform(bool XunitV3, bool TrxExtension)
{
    /// <summary>MTP's exit code for "no test ran": the filter matched nothing.</summary>
    public const int ZeroTestsExitCode = 8;

    /// <summary>Null when the repository uses classic VSTest.</summary>
    public static TestPlatform? Detect(string workingDirectory, string testProjectRelativePath)
    {
        if (!OptedIn(workingDirectory)) return null;

        var project = Path.Combine(workingDirectory, testProjectRelativePath);
        if (Directory.Exists(project)) project = Directory.EnumerateFiles(project, "*.csproj").FirstOrDefault() ?? project;
        var text = File.Exists(project) ? File.ReadAllText(project) : "";
        return new TestPlatform(
            XunitV3: Regex.IsMatch(text, @"Include=""xunit\.v3", RegexOptions.IgnoreCase),
            TrxExtension: text.Contains("Microsoft.Testing.Extensions.TrxReport", StringComparison.OrdinalIgnoreCase));
    }

    /// <summary>global.json in the repository root: { "test": { "runner": "Microsoft.Testing.Platform" } }.</summary>
    public static bool OptedIn(string workingDirectory)
    {
        var path = Path.Combine(workingDirectory, "global.json");
        if (!File.Exists(path)) return false;
        try
        {
            using var document = JsonDocument.Parse(File.ReadAllText(path), new JsonDocumentOptions { CommentHandling = JsonCommentHandling.Skip, AllowTrailingCommas = true });
            return document.RootElement.TryGetProperty("test", out var test)
                && test.TryGetProperty("runner", out var runner)
                && runner.GetString()?.Contains("Testing.Platform", StringComparison.OrdinalIgnoreCase) == true;
        }
        catch (JsonException)
        {
            return false;
        }
    }

    public string[] Arguments(string testProjectRelativePath, string filter, string resultsDirectory)
    {
        var arguments = new List<string> { "test", "--project", testProjectRelativePath, "--results-directory", resultsDirectory, "--no-progress" };

        // The TRX extension, when the project references it; xUnit v3 has its own TRX writer otherwise.
        arguments.AddRange(TrxExtension || !XunitV3
            ? ["--report-trx", "--report-trx-filename", "results.trx"]
            : ["--report-xunit-trx", "--report-xunit-trx-filename", "results.trx"]);

        arguments.AddRange(XunitV3 ? XunitFilter(filter) : ["--filter", filter]);
        return [.. arguments];
    }

    /// <summary>
    /// xUnit v3 has no VSTest-style --filter. The filters the harness writes
    /// (FullyQualifiedName~X or =X, joined by |) become --filter-method options with
    /// wildcards; repeated options of one kind are OR'ed, as | was.
    /// </summary>
    public static string[] XunitFilter(string filter)
    {
        var arguments = new List<string>();
        foreach (var part in filter.Split('|', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries))
        {
            var match = FilterTermRegex().Match(part);
            if (!match.Success)
            {
                throw new NotSupportedException($"Cannot translate the filter term \"{part}\" for xUnit v3 on Microsoft.Testing.Platform. Use FullyQualifiedName~Name or FullyQualifiedName=Name, joined by |.");
            }

            var name = match.Groups["name"].Value.TrimEnd('.');
            arguments.Add("--filter-method");
            arguments.Add(match.Groups["op"].Value == "=" ? name : $"*{name}*");
        }
        return [.. arguments];
    }

    [GeneratedRegex(@"^\(?\s*FullyQualifiedName\s*(?<op>~|=)\s*(?<name>[^|()&!]+?)\s*\)?$")]
    private static partial Regex FilterTermRegex();
}
