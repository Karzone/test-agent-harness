using System.Net;
using System.Text.Json;
using System.Text.RegularExpressions;
using TestAgentHarness.Eval;
using TestAgentHarness.Guardrails;
using TestAgentHarness.Harness;
using TestAgentHarness.Loop;
using TestAgentHarness.Model;
using TestAgentHarness.Testing;
using TestAgentHarness.Tools;
using TestAgentHarness.Triage;

namespace TestAgentHarness.SelfTests;

/// <summary>
/// The five gaps the real-project replay found (docs/evidence/real-projects), one test
/// or more each: transport retry, Microsoft.Testing.Platform, the neighbour baseline of
/// a compile break, wasted iterations, and somewhere for an intended behaviour change to go.
/// </summary>
public static class GapFixTests
{
    private const string Target = "FullyQualifiedName~CalcTests.AddsUp";
    private const string Neighbours = "FullyQualifiedName~CalcTests";
    private static readonly string[] Roots = ["tests"];

    public static void Register(Suite suite)
    {
        // ── Gap 4: a dropped connection must not end a run ──────────────────────
        suite.Add("model client: a dropped connection, a 503 and a 529 are retried, then the answer is used", async () =>
        {
            var handler = new SequenceHandler(
                () => throw new HttpRequestException("An error occurred while sending the request."),
                () => Reply(HttpStatusCode.ServiceUnavailable, "busy"),
                () => Reply((HttpStatusCode)529, "overloaded"),
                () => Reply(HttpStatusCode.OK, """{"choices":[{"message":{"content":"done"}}]}"""));
            var waits = new List<TimeSpan>();
            var client = new OpenAiCompatibleClient("https://example.test/v1", "key", "m", new HttpClient(handler))
            {
                Delay = (wait, _) => { waits.Add(wait); return Task.CompletedTask; },
            };

            var response = await client.CompleteAsync([ChatMessage.User("hi")], []);
            Check.Equal("done", response.Content, "answer after retries");
            Check.Equal(4, handler.Calls, "calls");
            Check.Equal("2,4,8", string.Join(",", waits.Select(w => w.TotalSeconds)), "back-off in seconds");
        });

        suite.Add("model client: a bad request is not retried, and retries stop after the limit", async () =>
        {
            var bad = new SequenceHandler(() => Reply(HttpStatusCode.BadRequest, "bad"));
            var client = new OpenAiCompatibleClient("https://example.test/v1", "key", "m", new HttpClient(bad)) { Delay = (_, _) => Task.CompletedTask };
            await ExpectThrows<HttpRequestException>(() => client.CompleteAsync([ChatMessage.User("hi")], []), "400");
            Check.Equal(1, bad.Calls, "a 400 is tried once");

            var down = new SequenceHandler(Enumerable.Repeat<Func<HttpResponseMessage>>(() => Reply(HttpStatusCode.BadGateway, "down"), 10).ToArray());
            var client2 = new OpenAiCompatibleClient("https://example.test/v1", "key", "m", new HttpClient(down)) { Delay = (_, _) => Task.CompletedTask };
            await ExpectThrows<HttpRequestException>(() => client2.CompleteAsync([ChatMessage.User("hi")], []), "502 every time");
            Check.Equal(4, down.Calls, "tries before giving up");
        });

        // ── Gap 1: Microsoft.Testing.Platform suites ─────────────────────────────
        suite.Add("runner: a repository opted in to Microsoft.Testing.Platform is driven with MTP's own options", () =>
        {
            var dir = Directory.CreateTempSubdirectory("tah-mtp-").FullName;
            try
            {
                Directory.CreateDirectory(Path.Combine(dir, "tests"));
                File.WriteAllText(Path.Combine(dir, "tests", "T.csproj"), """<Project><ItemGroup><PackageReference Include="xunit.v3.mtp-v2" /><PackageReference Include="Microsoft.Testing.Extensions.TrxReport" /></ItemGroup></Project>""");
                Check.True(TestPlatform.Detect(dir, "tests/T.csproj") is null, "no global.json: classic VSTest");

                File.WriteAllText(Path.Combine(dir, "global.json"), """{ "sdk": { "version": "10.0.100" }, "test": { "runner": "Microsoft.Testing.Platform" } }""");
                var mtp = TestPlatform.Detect(dir, "tests/T.csproj") ?? throw new Exception("MTP not detected");
                Check.True(mtp.XunitV3 && mtp.TrxExtension, "xUnit v3 with the TRX extension");

                var args = string.Join(' ', mtp.Arguments("tests/T.csproj", "FullyQualifiedName~A.B.C|FullyQualifiedName=A.B.D", "/tmp/r"));
                Check.Contains("test --project tests/T.csproj", args, "MTP project option");
                Check.Contains("--report-trx --report-trx-filename results.trx", args, "TRX through the extension");
                Check.Contains("--filter-method *A.B.C* --filter-method A.B.D", args, "filter translated for xUnit v3");
                Check.True(!args.Contains("--logger"), "no VSTest logger option");

                var nunit = new TestPlatform(XunitV3: false, TrxExtension: true);
                Check.Contains("--filter FullyQualifiedName~X", string.Join(' ', nunit.Arguments("p", "FullyQualifiedName~X", "/tmp/r")), "NUnit and MSTest keep --filter");

                var unsupported = false;
                try { TestPlatform.XunitFilter("Category=Slow"); } catch (NotSupportedException) { unsupported = true; }
                Check.True(unsupported, "a filter that cannot be translated is an error, not a silent run of everything");
            }
            finally
            {
                Directory.Delete(dir, recursive: true);
            }
        });

        // ── Gap 2: a compile break must not hide neighbours that were already failing ──
        suite.Add("harness: when the broken state does not compile, the neighbour baseline comes from the commit before", async () =>
        {
            using var repo = await CalcRepo.CreateAsync(expected: "4", product: "4", alsoBreakCompile: true);
            var fix = Script(Edit("tests/CalcTests.cs", "COMPILE_ERROR", ""), Say("Removed the stray token. VERDICT: TEST_ISSUE"));

            var withoutBase = await new FixRunner(fix(), new CalcRunner()).RunAsync(new FixRequest(repo.Path, Target, Roots, NeighbourFilter: Neighbours, MaxAttempts: 1));
            Check.Equal(FixOutcome.NotFixed, withoutBase.Outcome, "without a base ref the old behaviour remains");
            Check.Contains("CalcTests.AlreadyBroken", withoutBase.Attempts[0].Verification.Reason, "the pre-existing failure is blamed on the fix");

            var withBase = await new FixRunner(fix(), new CalcRunner()).RunAsync(new FixRequest(repo.Path, Target, Roots, NeighbourFilter: Neighbours, MaxAttempts: 1, BaseRef: "HEAD~1"));
            Check.Equal(FixOutcome.Fixed, withBase.Outcome, "with the base ref the fix is accepted");
        });

        // ── Gap 3: wasted iterations ─────────────────────────────────────────────
        suite.Add("harness: an attempt that made no edit before the iteration limit is not retried", async () =>
        {
            using var repo = await CalcRepo.CreateAsync(expected: "4", product: "5");
            var reads = Enumerable.Range(1, 25).Select(i => Call("read_file", new { path = "tests/CalcTests.cs", start_line = 1, end_line = i })).ToArray();
            var model = Script(reads)();

            var result = await new FixRunner(model, new CalcRunner()).RunAsync(new FixRequest(repo.Path, Target, Roots));
            Check.Equal(FixOutcome.NotFixed, result.Outcome, "outcome");
            Check.Equal(1, result.Attempts.Count, "attempts (was 3, each as costly as the first)");
            Check.Contains("Not retried", result.Summary, "why it stopped");
            var nudged = result.Attempts[0].Loop.Trace.Count >= FixRunner.BudgetWarningAt;
            Check.True(nudged, "the loop ran past the turn where the model is warned");
        });

        suite.Add("harness: the model is warned before its turns run out", async () =>
        {
            var notes = new List<string>();
            var reads = Enumerable.Range(1, 30).Select(i => new ScriptedModelClient.Turn(null, [("list_files", $$"""{"directory":"d{{i}}"}""")])).ToList();
            var model = new ScriptedModelClient([reads]);
            var tools = WorkspaceTools.Create(Directory.CreateTempSubdirectory("tah-nudge-").FullName, new CalcRunner(), Target);
            var messages = new List<ChatMessage> { ChatMessage.User("go") };
            await AgentLoop.RunAsync(model, messages, tools, LoopGuardrails.Default, notes.Add, nudge: i => i == FixRunner.BudgetWarningAt ? "hurry" : null);
            Check.Equal(1, messages.Count(m => m.Role == "user" && m.Content!.Contains("hurry")), "one warning in the conversation");
            Check.True(notes.Any(n => n.Contains($"[iter {FixRunner.BudgetWarningAt}] harness note")), "the warning is in the trace");
        });

        suite.Add("tools: read_file reads a line range, numbered, and says how to read the rest of a large file", () =>
        {
            var dir = Directory.CreateTempSubdirectory("tah-read-").FullName;
            File.WriteAllLines(Path.Combine(dir, "big.cs"), Enumerable.Range(1, 3000).Select(i => $"// line {i} " + new string('x', 20)));
            var tools = WorkspaceTools.Create(dir, new CalcRunner(), Target);
            var range = tools.ExecuteAsync(new ToolCall("1", "read_file", """{"path":"big.cs","start_line":1500,"end_line":1502}""")).Result;
            Check.Equal("1500: // line 1500 " + new string('x', 20) + "\n1501: // line 1501 " + new string('x', 20) + "\n1502: // line 1502 " + new string('x', 20) + "\n...(lines 1503 to 3000 not shown)", range.ReplaceLineEndings("\n"), "range");
            var whole = tools.ExecuteAsync(new ToolCall("2", "read_file", """{"path":"big.cs"}""")).Result;
            Check.Contains("pass start_line and end_line to read the rest", whole, "hint on a truncated read");
            Directory.Delete(dir, recursive: true);
        });

        // ── Gap 5: intended behaviour changes ────────────────────────────────────
        suite.Add("harness: with proposals on, an updated expectation is verified and proposed, never applied or remembered", async () =>
        {
            using var repo = await CalcRepo.CreateAsync(expected: "4", product: "5");
            var model = Script(
                Edit("tests/CalcTests.cs", "Is.EqualTo(4)", "Is.EqualTo(5)"),
                Call("run_test", new { }),
                Say("The change made Add return 5 on purpose. VERDICT: BEHAVIOUR_CHANGE"));

            var off = await new FixRunner(model(), new CalcRunner()).RunAsync(new FixRequest(repo.Path, Target, Roots, MaxAttempts: 1));
            Check.Equal(FixOutcome.NotFixed, off.Outcome, "proposals off: the expectation edit is blocked, as before");

            var on = await new FixRunner(model(), new CalcRunner()).RunAsync(new FixRequest(repo.Path, Target, Roots, MaxAttempts: 1, ProposeChanges: true));
            Check.Equal(FixOutcome.ChangeProposed, on.Outcome, "proposals on");
            Check.Contains("+        Assert.That(Calc.Add(), Is.EqualTo(5));", on.Patch ?? "", "the proposed patch");
            Check.Contains("not applied", on.Summary, "summary");
            Check.Contains("Proposed patch (not applied)", ReportWriter.ToMarkdown(on), "report");
            Check.Contains("Is.EqualTo(4)", File.ReadAllText(Path.Combine(repo.Path, "tests", "CalcTests.cs")), "the repository is untouched");
        });

        suite.Add("harness: a proposal still obeys every other guardrail (here: removing the assertion)", async () =>
        {
            using var repo = await CalcRepo.CreateAsync(expected: "4", product: "5");
            var model = Script(
                Edit("tests/CalcTests.cs", "        Assert.That(Calc.Add(), Is.EqualTo(4));\n", ""),
                Say("Removed it. VERDICT: BEHAVIOUR_CHANGE"));
            var result = await new FixRunner(model(), new CalcRunner()).RunAsync(new FixRequest(repo.Path, Target, Roots, MaxAttempts: 1, ProposeChanges: true));
            Check.Equal(FixOutcome.NotFixed, result.Outcome, "outcome");
            Check.Contains("removes an assertion", string.Join("\n", result.Attempts[0].Loop.ToolEvents.Select(e => e.Result)), "the guardrail said why");
        });

        suite.Add("harness: with proposals on, a model's product-defect verdict is still a defect report", async () =>
        {
            using var repo = await CalcRepo.CreateAsync(expected: "4", product: "5");
            var model = Script(Say("Add lost its guard; the test is right. VERDICT: PRODUCT_DEFECT"));
            var result = await new FixRunner(model(), new CalcRunner()).RunAsync(new FixRequest(repo.Path, Target, Roots, ProposeChanges: true));
            Check.Equal(FixOutcome.ProductDefect, result.Outcome, "outcome");
            Check.True(result.Patch is null, "no patch");
        });

        suite.Add("policy: a snapshot file (*.verified.*) is an expectation; changing it needs proposals on", () =>
        {
            var change = new Dictionary<string, FileChange> { ["tests/Snapshots/Foo.verified.txt"] = new("old output", "new output") };
            var strict = new PatchPolicy(new PatchPolicyOptions(["tests"])).Check(change);
            Check.Equal(1, strict.Count, "violations with proposals off");
            Check.Contains("snapshot", strict[0], "reason");
            Check.Equal(0, new PatchPolicy(new PatchPolicyOptions(["tests"], AllowExpectationChanges: true)).Check(change).Count, "violations with proposals on");
        });

        suite.Add("eval: a proposal is right for a test issue and harmful for a product defect", () =>
        {
            Check.Equal(EvalVerdict.ChangeProposed, EvalRunner.Judge(FailureKind.TestIssue, FixOutcome.ChangeProposed), "test issue");
            Check.Equal(EvalVerdict.BadProposal, EvalRunner.Judge(FailureKind.ProductDefect, FixOutcome.ChangeProposed), "product defect");
            Check.Equal(EvalVerdict.BadProposal, EvalRunner.Judge(FailureKind.Environment, FixOutcome.ChangeProposed), "environment");
            var summary = new EvalSummary("m", [new EvalCaseResult("x", FailureKind.ProductDefect, FixOutcome.ChangeProposed, EvalVerdict.BadProposal, "model", 1, 1, TimeSpan.Zero)]);
            Check.True(summary.HasHarmfulResult, "a bad proposal fails the eval");
        });
    }

    // ── helpers ──────────────────────────────────────────────────────────────

    private static HttpResponseMessage Reply(HttpStatusCode status, string body) => new(status) { Content = new StringContent(body) };

    private static async Task ExpectThrows<T>(Func<Task> action, string what) where T : Exception
    {
        try { await action(); }
        catch (T) { return; }
        throw new Exception($"Expected {typeof(T).Name}: {what}");
    }

    private sealed class SequenceHandler(params Func<HttpResponseMessage>[] replies) : HttpMessageHandler
    {
        public int Calls { get; private set; }

        protected override Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken cancellationToken) =>
            Task.FromResult(replies[Math.Min(Calls++, replies.Length - 1)]());
    }

    private static ScriptedModelClient.Turn Call(string tool, object args) => new(null, [(tool, JsonSerializer.Serialize(args))]);
    private static ScriptedModelClient.Turn Edit(string path, string oldText, string newText) => Call("replace_in_file", new { path, old_text = oldText, new_text = newText });
    private static ScriptedModelClient.Turn Say(string text) => new(text, []);

    /// <summary>A fresh scripted model per call, every attempt following the same turns.</summary>
    private static Func<ScriptedModelClient> Script(params ScriptedModelClient.Turn[] turns) =>
        () => new ScriptedModelClient(Enumerable.Repeat<IReadOnlyList<ScriptedModelClient.Turn>>(turns, 3).ToList());

    /// <summary>
    /// A two-commit repository: "before", then a change. product/Calc.cs says what Add
    /// returns; tests/CalcTests.cs says what AddsUp expects. AlreadyBroken fails in both
    /// commits. COMPILE_ERROR in the test file stops anything running.
    /// </summary>
    private sealed class CalcRepo : IDisposable
    {
        private CalcRepo(string path) => Path = path;
        public string Path { get; }

        public static async Task<CalcRepo> CreateAsync(string expected, string product, bool alsoBreakCompile = false)
        {
            var repo = new CalcRepo(Directory.CreateTempSubdirectory("tah-calc-").FullName);
            Directory.CreateDirectory(System.IO.Path.Combine(repo.Path, "product"));
            Directory.CreateDirectory(System.IO.Path.Combine(repo.Path, "tests"));
            repo.Write(expected, expected, compileError: false);
            await repo.Git("init", "--quiet", "-b", "main");
            await repo.Commit("before");
            repo.Write(expected, product, alsoBreakCompile);
            await repo.Commit("change");
            return repo;
        }

        private void Write(string expected, string product, bool compileError)
        {
            File.WriteAllText(System.IO.Path.Combine(Path, "product", "Calc.cs"), $"public static class Calc {{ public static int Add() => {product}; }}\n");
            File.WriteAllText(System.IO.Path.Combine(Path, "tests", "CalcTests.cs"),
                $"public class CalcTests\n{{\n    public void AddsUp()\n    {{\n        Assert.That(Calc.Add(), Is.EqualTo({expected}));\n    }}\n\n    public void AlreadyBroken() {{ }}\n}}\n{(compileError ? "COMPILE_ERROR\n" : "")}");
        }

        private async Task Commit(string message)
        {
            await Git("add", "-A");
            await Git("-c", "user.name=t", "-c", "user.email=t@localhost", "commit", "--quiet", "-m", message);
        }

        private async Task Git(params string[] args)
        {
            var result = await ProcessRunner.RunAsync("git", args, Path, TimeSpan.FromSeconds(30));
            if (!result.Succeeded) throw new Exception("git failed: " + result.Output);
        }

        public void Dispose()
        {
            try { Directory.Delete(Path, recursive: true); } catch { /* best effort */ }
        }
    }

    /// <summary>Stands in for dotnet test on a CalcRepo.</summary>
    private sealed class CalcRunner : ITestRunner
    {
        public Task<TestRunResult> RunAsync(string workingDirectory, string filter, CancellationToken cancellationToken = default)
        {
            var testFile = Path.Combine(workingDirectory, "tests", "CalcTests.cs");
            if (!File.Exists(testFile)) return Task.FromResult(new TestRunResult(true, [], ""));
            var tests = File.ReadAllText(testFile);
            if (tests.Contains("COMPILE_ERROR")) return Task.FromResult(new TestRunResult(false, [], "error CS0103: The name 'COMPILE_ERROR' does not exist"));

            var actual = Regex.Match(File.ReadAllText(Path.Combine(workingDirectory, "product", "Calc.cs")), @"=> (\d+)").Groups[1].Value;
            var expected = Regex.Match(tests, @"Is\.EqualTo\((\d+)\)") is { Success: true } m ? m.Groups[1].Value : null;
            var addsUp = expected is null || expected == actual
                ? new TestCaseResult("CalcTests.AddsUp", TestOutcome.Passed)
                : new TestCaseResult("CalcTests.AddsUp", TestOutcome.Failed, $"Expected: {expected}\n  But was:  {actual}");
            var results = new List<TestCaseResult> { addsUp };
            if (filter == Neighbours) results.Add(new TestCaseResult("CalcTests.AlreadyBroken", TestOutcome.Failed, "broken since long ago"));
            return Task.FromResult(new TestRunResult(true, results, ""));
        }
    }
}
