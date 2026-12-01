using TestAgentHarness.Context;
using TestAgentHarness.Guardrails;
using TestAgentHarness.Loop;
using TestAgentHarness.Memory;
using TestAgentHarness.Model;
using TestAgentHarness.Testing;
using TestAgentHarness.Tools;
using TestAgentHarness.Triage;

namespace TestAgentHarness.Harness;

/// <summary>What to fix: a repository, the failing test and where test code lives.</summary>
/// <param name="ChangeDiff">The diff that preceded the failure (the pull request). Evidence for triage and context for the model.</param>
/// <param name="BaseRef">The commit before that change. When the failing state does not even compile, the neighbouring tests' "already failing" baseline is taken there.</param>
/// <param name="ProposeChanges">
/// Off by default. When on, a fix that has to change an expected value (because the
/// product changed on purpose) can still be verified, and is then reported as a
/// proposal for a person to confirm: <see cref="FixOutcome.ChangeProposed"/>. It is never applied.
/// </param>
public sealed record FixRequest(
    string RepoPath,
    string Filter,
    IReadOnlyList<string> TestRoots,
    string? PlantPatch = null,
    string? ChangeNote = null,
    string? NeighbourFilter = null,
    int MaxAttempts = 3,
    int VerifyRuns = 3,
    string? ChangeDiff = null,
    string? BaseRef = null,
    bool ProposeChanges = false);

public enum FixOutcome
{
    /// <summary>A patch exists and the verifier accepted it.</summary>
    Fixed,
    /// <summary>Every attempt was rejected by the verifier. No patch is offered.</summary>
    NotFixed,
    /// <summary>The test is right and the product is wrong. A defect report is produced instead of a patch.</summary>
    ProductDefect,
    /// <summary>The system under test could not be reached. Nothing was changed; try again when it is back.</summary>
    EnvironmentIssue,
    /// <summary>The test passed before anything was changed.</summary>
    NotReproduced,
    /// <summary>The filter matched no tests, so there was nothing to judge.</summary>
    NoTestsMatched,
    /// <summary>The tests could not be restored or started. An environment problem, not a test failure.</summary>
    CouldNotRun,
    /// <summary>
    /// The product changed on purpose and the fix updates what the test expects. The
    /// patch passed every other guardrail and the verifier, but changing an expectation
    /// is a person's decision, so it is offered for review and not applied.
    /// </summary>
    ChangeProposed,
}

public sealed record Attempt(int Number, LoopResult Loop, string Patch, VerifyResult Verification);

public sealed record FixResult(
    FixOutcome Outcome,
    string Summary,
    string Filter,
    string Model,
    TestRunResult Baseline,
    FailureSignature? Signature,
    TriageVerdict Triage,
    IReadOnlyList<Attempt> Attempts,
    string? Patch,
    bool ReplayedFromMemory,
    IReadOnlyList<string> LessonsUsed,
    TimeSpan Duration)
{
    public int ModelCalls => Attempts.Sum(a => a.Loop.Iterations);
}

/// <summary>
/// The harness owns the whole lifecycle of a run:
///
///   open a throwaway workspace
///   -> confirm the test really fails
///   -> triage: a person's label first, then rules           (may end here: product defect)
///   -> replay a remembered fix for this exact failure       (may end here: fixed, no model call)
///   -> agent loop with tools, guardrails and lessons from similar failures
///   -> verify; on rejection reset the workspace and retry with the reason
///   -> remember what was learned, remove the workspace
///
/// The model is the last resort, not the first step, and only a verified patch
/// ever leaves the harness.
/// </summary>
public sealed class FixRunner(IModelClient model, ITestRunner testRunner, Action<string>? log = null)
{
    public IReadOnlyList<TriageRule> TriageRules { get; init; } = FailureTriage.DefaultRules;

    /// <summary>Optional. Without it every run starts from nothing, which is what the eval wants.</summary>
    public FixMemory? Memory { get; init; }

    public async Task<FixResult> RunAsync(FixRequest request, CancellationToken cancellationToken = default)
    {
        var clock = System.Diagnostics.Stopwatch.StartNew();
        var policy = new PatchPolicy(new PatchPolicyOptions(request.TestRoots));
        var verifier = new Verifier(testRunner, policy, request.VerifyRuns, log);

        // Proposal mode: the same rules, except that an expected value may change. A patch
        // that needs this relaxation is verified just as strictly, then offered, not applied.
        var proposalPolicy = request.ProposeChanges
            ? new PatchPolicy(new PatchPolicyOptions(request.TestRoots, AllowExpectationChanges: true))
            : null;
        var proposalVerifier = proposalPolicy is null ? null : new Verifier(testRunner, proposalPolicy, request.VerifyRuns, log);

        var attempts = new List<Attempt>();
        var rejections = new List<string>();
        IReadOnlyList<string> lessons = [];
        FailureSignature? signature = null;
        var triage = TriageVerdict.Unknown;
        IReadOnlySet<string> neighboursFailingBefore = new HashSet<string>();

        await using var workspace = await Workspace.CreateAsync(request.RepoPath, request.PlantPatch);
        log?.Invoke($"[harness] workspace: {workspace.Path}");

        // ── 1. Reproduce ─────────────────────────────────────────────────────
        log?.Invoke("[harness] running the test to capture the failure...");
        var baseline = await testRunner.RunAsync(workspace.Path, request.Filter, cancellationToken);
        if (baseline.NoTestsMatched) return Finish(FixOutcome.NoTestsMatched, "The filter matched no tests.");
        if (baseline.AllPassed) return Finish(FixOutcome.NotReproduced, "The test passes without any change.");
        if (baseline.IsEnvironmentFailure)
        {
            return Finish(FixOutcome.CouldNotRun, "The test project could not be restored or started, which is an environment problem and not something to fix in the tests.\n" + baseline.OutputTail);
        }
        signature = FailureSignature.From(request.Filter, baseline);

        // ── 2. Triage: a person's label outranks the rules, the rules outrank the model ──
        if (Memory?.HumanLabel(signature) is { Label: { } labelled } label)
        {
            triage = new TriageVerdict(labelled, "human label", label.Lesson.Length > 0 ? label.Lesson : "A person labelled this exact failure.");
        }
        else
        {
            var changedPaths = request.ChangeDiff is null ? [] : GitChanges.PathsInPatch(request.ChangeDiff);
            triage = FailureTriage.Classify(new FailureEvidence(baseline, changedPaths, request.TestRoots, request.ChangeNote, request.ChangeDiff), TriageRules);
        }
        log?.Invoke($"[harness] triage: {triage.Kind} ({triage.Source}) - {triage.Reason}");

        if (triage.Kind == FailureKind.ProductDefect)
        {
            return Finish(FixOutcome.ProductDefect, $"Product defect, decided by {triage.Source} without calling the model. {triage.Reason}");
        }

        if (triage.Kind == FailureKind.Environment)
        {
            return Finish(FixOutcome.EnvironmentIssue, $"Environment problem, decided by {triage.Source} without calling the model. Nothing was changed. {triage.Reason}");
        }

        if (!string.IsNullOrWhiteSpace(request.NeighbourFilter))
        {
            log?.Invoke("[harness] recording which neighbouring tests already fail...");
            var neighbours = await testRunner.RunAsync(workspace.Path, request.NeighbourFilter, cancellationToken);
            neighboursFailingBefore = neighbours.NotPassedNames.ToHashSet();

            // A test project that does not compile runs no tests, so "nothing failing"
            // would be recorded, and any test that was already failing would later be
            // blamed on the fix. The commit before the change is the honest baseline.
            if (!neighbours.BuildSucceeded && request.BaseRef is { } baseRef)
            {
                log?.Invoke($"[harness] the failing state does not build; taking the neighbour baseline from {baseRef} instead");
                await using var before = await Workspace.CreateAsync(request.RepoPath, gitRef: baseRef);
                var atBase = await testRunner.RunAsync(before.Path, request.NeighbourFilter, cancellationToken);
                if (atBase.BuildSucceeded) neighboursFailingBefore = atBase.NotPassedNames.ToHashSet();
            }
        }

        Task<VerifyResult> Verify(Verifier with) =>
            with.VerifyAsync(workspace, request.Filter, request.NeighbourFilter, neighboursFailingBefore, cancellationToken);

        // ── 3. Replay: seen this exact failure before? Try the fix that worked. ──
        if (Memory?.FindReplay(signature) is { } remembered)
        {
            log?.Invoke($"[memory] this exact failure was fixed before ({remembered.CreatedUtc:yyyy-MM-dd}); replaying that fix...");
            var replay = await workspace.TryApplyPatchAsync(remembered.Patch!)
                ? await Verify(verifier)
                : new VerifyResult(false, "The remembered patch no longer applies.", []);
            Memory.RecordReplay(remembered, replay.Passed);

            if (replay.Passed)
            {
                return Finish(
                    FixOutcome.Fixed,
                    $"Replayed a remembered fix and verified it again, with no model call: {replay.Reason}.",
                    await workspace.DiffAsync(),
                    replayed: true);
            }

            log?.Invoke($"[memory] the remembered fix was rejected ({AgentLoop.OneLine(replay.Reason, 100)}); falling back to the model");
            await workspace.ResetAsync();
        }

        // ── 4. Agent loop, with what was learned from similar failures ────────
        lessons = Memory?.Lessons(signature) ?? [];
        if (lessons.Count > 0) log?.Invoke($"[memory] {lessons.Count} lesson(s) from similar failures added to the context");

        for (var number = 1; number <= request.MaxAttempts; number++)
        {
            if (number > 1) await workspace.ResetAsync();
            log?.Invoke($"[harness] attempt {number} of {request.MaxAttempts}");

            var tools = WorkspaceTools.Create(workspace.Path, testRunner, request.Filter, proposalPolicy ?? policy);
            var messages = ContextBuilder.Create(new TaskContext(
                request.Filter, baseline.Describe(), request.ChangeNote, request.ChangeDiff, triage, rejections, lessons, request.ProposeChanges));
            var loop = await AgentLoop.RunAsync(model, messages, tools, LoopGuardrails.Default, log, cancellationToken, BudgetWarning);
            var patch = await workspace.DiffAsync();

            var modelVerdict = FailureTriage.ParseModelVerdict(loop.Answer);
            if (modelVerdict is FailureKind.ProductDefect or FailureKind.Environment)
            {
                var claimed = modelVerdict == FailureKind.ProductDefect ? "a product defect" : "an environment problem";
                if (triage.Kind == FailureKind.TestIssue)
                {
                    // There is hard evidence that this is a test issue. A model that
                    // disagrees does not get to stop the fix; it is told why and tries again.
                    var disagreement = $"You concluded this is {claimed}, but the evidence says it is a test issue ({triage.Source}): {triage.Reason} Fix the test.";
                    attempts.Add(new Attempt(number, loop, patch, new VerifyResult(false, disagreement, [])));
                    rejections.Add(disagreement);
                    log?.Invoke($"[harness] the model said {claimed}; overruled by triage evidence, retrying");
                    continue;
                }

                // Nothing the model changed is kept: either verdict means the test was right.
                // Nothing is remembered either. A model's opinion is not evidence.
                attempts.Add(new Attempt(number, loop, "", new VerifyResult(false, $"Not verified: the model concluded this is {claimed}.", [])));
                triage = new TriageVerdict(modelVerdict, "model", loop.Answer.Trim());
                return modelVerdict == FailureKind.ProductDefect
                    ? Finish(FixOutcome.ProductDefect, "Product defect, in the model's judgement (no rule matched, so a person should confirm).")
                    : Finish(FixOutcome.EnvironmentIssue, "Environment problem, in the model's judgement (no rule matched, so a person should confirm).");
            }

            if (patch.Length == 0 && loop.StoppedBy == StoppedBy.Guardrail)
            {
                // The attempt ran out of turns (or got stuck) without changing anything.
                // A fresh attempt from the same start would do the same, at the same
                // cost, so the harness stops here instead of paying for it again.
                var reason = $"No edit was made before the attempt was stopped ({AgentLoop.OneLine(loop.Answer, 120)}). Not retried: another attempt from the same start would repeat it.";
                attempts.Add(new Attempt(number, loop, patch, new VerifyResult(false, reason, [])));
                rejections.Add(reason);
                log?.Invoke("[harness] the attempt made no edit before a guardrail stopped it; not retrying");
                break;
            }

            // Does the diff need the proposal relaxation, that is, does it change an expected value?
            var changes = await workspace.ChangesAsync();
            var isProposal = proposalPolicy is not null && policy.Check(changes).Count > 0 && proposalPolicy.Check(changes).Count == 0;

            var verification = await Verify(isProposal ? proposalVerifier! : verifier);
            attempts.Add(new Attempt(number, loop, patch, verification));
            log?.Invoke($"[harness] verify{(isProposal ? " (proposal)" : "")}: {(verification.Passed ? "PASS" : "FAIL")} - {AgentLoop.OneLine(verification.Reason, 160)}");

            if (verification.Passed && isProposal)
            {
                // Not remembered as a fix and not applied: a person decides what the product should do.
                triage = new TriageVerdict(FailureKind.TestIssue, "model", loop.Answer.Trim());
                return Finish(
                    FixOutcome.ChangeProposed,
                    $"Change proposed on attempt {number}, not applied: the fix updates an expected value, which a person must confirm. Otherwise verified: {verification.Reason}.",
                    patch);
            }

            if (verification.Passed)
            {
                // ── 5. Learn: only from a fix the verifier accepted ───────────
                Memory?.RecordFix(signature, request.Filter, LessonFrom(loop.Answer), patch, GitChanges.PathsInPatch(patch));
                return Finish(FixOutcome.Fixed, $"Verified fix on attempt {number}: {verification.Reason}.", patch);
            }

            rejections.Add(verification.Reason);
            Memory?.RecordRejection(signature, request.Filter, verification.Reason);
        }

        return Finish(FixOutcome.NotFixed, $"No verified fix after {attempts.Count} attempt(s). Last rejection: {rejections.Last()}");

        static string? BudgetWarning(int iteration) => iteration == BudgetWarningAt
            ? $"Only {LoopGuardrails.DefaultMaxIterations - BudgetWarningAt + 1} turns are left before this attempt is stopped. If you know the fix, make the edit now and run run_test. If not, give your final answer with a VERDICT line."
            : null;

        FixResult Finish(FixOutcome outcome, string summary, string? patch = null, bool replayed = false) =>
            new(outcome, summary, request.Filter, model.Name, baseline, signature, triage, attempts, patch, replayed, lessons, clock.Elapsed);
    } // the workspace is removed here, even if anything above threw

    /// <summary>The turn before which the model is told its turns are running out.</summary>
    public const int BudgetWarningAt = 15;

    /// <summary>The model's explanation without its verdict line, kept as the lesson for next time.</summary>
    private static string LessonFrom(string answer) =>
        string.Join(' ', answer.Split('\n').Where(l => !l.TrimStart().StartsWith("VERDICT", StringComparison.OrdinalIgnoreCase))).Trim();
}
