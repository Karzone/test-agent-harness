# test-agent-harness: handover for Claude Code

29 November 2026

## What this is

You are taking over `test-agent-harness` (github.com/Karzone/test-agent-harness), a C#/.NET 8 agent harness for testing work. Your job is to make it run for real on this machine: compile the two sample test suites, run the harness against real `dotnet test`, then try it with a real model.

The harness was built in an environment that could not reach NuGet. The harness itself is tested, but everything that needs NuGet packages has never been compiled. Expect small fixes there, and nowhere else.

The CLI is `tah`, with two modes:

- `tah fix` takes a failing test and returns a verified patch to the test code, a product-defect report, or an environment report.
- `tah story` checks a user story in a real browser and passes or fails each acceptance criterion on evidence read from the page.

Read `README.md` first. It explains every part and is accurate as of commit `87638b8`.

## Current state

| Part | State |
| --- | --- |
| Harness core and CLI (`src/`) | Compiled. No NuGet package references. |
| Self-tests (`tests/TestAgentHarness.SelfTests`) | 56 of 56 passing in the build environment |
| Capability tests (`--report` mode of the self-tests) | 17 of 17 passing; results in `docs/capability-report.md` |
| Sample web page (`sample/TinyShop.Web`) and its 5 planted failures | Verified in a real browser |
| Sample API (`sample/TinyShop.Api`) and its 4 planted failures | Verified over real HTTP |
| Story testing (`tah story`) | Run end to end in real Chromium with scripted testers |
| UI test suite (`sample/TinyShop.Tests`, Reqnroll + Playwright + NUnit) | **Never compiled** |
| API test suite (`sample/TinyShop.ApiTests`, NUnit) | **Never compiled**. Its logic is mirrored in `tests/ApiProbe`, which does run. |
| `DotnetTestRunner` and `TrxParser` | **Never run against real `dotnet test`**. The parser is tested on a hand-written TRX file only. |
| `OpenAiCompatibleClient` | **Never called against a live endpoint**. Request and response shapes are unit-tested. |

In the self-tests, three stand-ins replace the untested parts: `TinyShopSimulator` works out UI test results by reading files, `ApiProbeRunner` runs the API tests through the probe, and `ScriptedModelClient` replays fixed tool calls instead of a model.

## Ground rules

- **Fix the samples, not the harness.** If a sample suite does not compile or pass, the fix belongs in `sample/`. Change code under `src/` only for a genuine harness bug, and say so in your report.
- **Never weaken a test to make it pass.** That applies to the self-tests and to the sample suites. Do not delete assertions, loosen guardrails, or skip tests.
- **Keep changes minimal.** A package version bump or an API correction, not a rewrite.
- **Do not edit the planted-failure patches by hand.** If a sample file they touch has to change, regenerate the patch (see "Files that must stay in step").
- **Stop and ask** if a task's result differs from the expected result and the cause is not obvious. Do not adjust expected numbers to match.
- **Git:** commit on `main` as the repository owner, one commit per task, with no co-author line. Do not force-push. Do not push until the owner has seen your report.

## Tasks, in order

Do these in order. Each one depends on the one before. Prerequisites: .NET 8 SDK, git, PowerShell (`pwsh`), and Node.js 18 or later.

### Task 1. Confirm the baseline

```sh
dotnet run --project tests/TestAgentHarness.SelfTests
```

**Expected:** `All self-tests passed.` with 52 passes and 4 skips. The 4 skipped tests are the real-browser story tests, which need Task 4's setup. If anything fails here, stop and report: this ran clean before handover, so a failure means an environment difference worth understanding.

### Task 2. Get both sample suites compiling and green

```sh
dotnet test sample/TinyShop.ApiTests
dotnet build sample/TinyShop.Tests
pwsh sample/TinyShop.Tests/bin/Debug/net8.0/playwright.ps1 install chromium
dotnet test sample/TinyShop.Tests
```

**Expected:** 5 passing API tests, then 4 passing UI scenarios.

Start with the API suite: it has fewer packages and no browser. Fix whatever stops either suite, staying inside `sample/`. Then check the test names:

```sh
dotnet test sample/TinyShop.Tests --list-tests
dotnet test sample/TinyShop.ApiTests --list-tests
```

Every `filter` in `failures/manifest.json` must match exactly one listed test. The UI filters assume Reqnroll generates names like `BasketFeature.BasketTotalAddsUp`. Update the manifest if the real names differ.

### Task 3. Run the harness against real `dotnet test`

```sh
dotnet run --project src/TestAgentHarness.Cli -- eval --model scripted:failures/scripts
```

This needs no API key. Scripted models replay known tool calls, so it tests the real test runner, TRX parsing, worktrees, triage and verification.

**Expected:** 9 of 9 correct, exit code 0.

| Planted failure | Expected outcome | Expected to be decided by |
| --- | --- | --- |
| 01-renamed-locator | Fixed (on attempt 2) | LocatorTimeoutAfterMarkupChange |
| 02-reworded-step | Fixed | MissingStepBinding |
| 03-async-total | Fixed | none (the scripted model) |
| 04-wrong-discount | ProductDefect | BehaviourChangedByRefactor |
| 05-checkout-crash | ProductDefect | BrowserScriptError |
| 06-renamed-total-field | Fixed | none (the scripted model) |
| 07-moved-discount-route | Fixed | NotFoundAfterRouteChange |
| 08-wrong-discount-api | ProductDefect | BehaviourChangedByRefactor |
| 09-checkout-crash-api | ProductDefect | ServerError |

If a row differs, run that failure alone to see the full trace before changing anything:

```sh
dotnet run --project src/TestAgentHarness.Cli -- fix --failure 05-checkout-crash --model scripted:failures/scripts --no-memory
```

A wrong "decided by" usually means the real failure message differs from what a triage rule expects. That is a real finding. Fix the rule's pattern in `src/TestAgentHarness.Core/Triage/FailureTriage.cs` and add the real message to the matching self-test.

### Task 4. Story testing in a real browser

```sh
cd tools/browser-sidecar && npm install && npx playwright install chromium && cd ../..
dotnet run --project src/TestAgentHarness.Cli -- story --story sample/stories/discount-code.json --model scripted:sample/stories/scripts/discount-code.json
dotnet run --project tests/TestAgentHarness.SelfTests
```

**Expected:** the story reports `Passed` with 3 of 3 criteria, and the self-tests now show 56 passes and no skips.

### Task 5. Regenerate the capability report

```sh
dotnet run --project tests/TestAgentHarness.SelfTests -- --report tah-out/report
```

**Expected:** 17 of 17. Copy `tah-out/report/capability-report.md` over `docs/capability-report.md` only if the results changed.

### Task 6. A real model (needs the owner's API key)

Ask the owner for the endpoint and key. Do not look for one yourself.

```sh
export TAH_API_KEY=...
export TAH_MODEL=...        # model id, or the deployment name on Azure OpenAI
export TAH_BASE_URL=...     # optional; defaults to https://openrouter.ai/api/v1
dotnet run --project src/TestAgentHarness.Cli -- fix --failure 03-async-total --no-memory
dotnet run --project src/TestAgentHarness.Cli -- eval
```

There is no expected score here. Record the eval table as it comes out. Any `FalseFix` or `WronglyBlocked` verdict is the most important thing to report, with the trace from `tah-out/trace.json`.

## Where things are most likely to break

These are the untested joins, most likely first.

| Risk | Where | What to check |
| --- | --- | --- |
| Package versions no longer restore or no longer fit together | `sample/TinyShop.Tests/TinyShop.Tests.csproj`, `sample/TinyShop.ApiTests/TinyShop.ApiTests.csproj` | Pinned: Reqnroll.NUnit 2.2.1, NUnit 3.14.0, NUnit3TestAdapter 4.6.0, Microsoft.NET.Test.Sdk 17.11.1, Microsoft.Playwright 1.49.0. Bump together if needed. |
| Generated test names differ from the manifest filters | `failures/manifest.json` | Task 2's `--list-tests` check. A wrong filter shows up as `NoTestsMatched`. |
| Browser errors do not reach the test output | `sample/TinyShop.Tests/Support/Hooks.cs` | The hooks print page errors in `[AfterScenario]` so they land in the TRX `StdOut`. The `BrowserScriptError` rule depends on it. If failure 05 is not decided by that rule, look here first. |
| A missing step binding is reported differently | `TrxParser.cs`, `FailureTriage.MissingStepBinding` | Reqnroll reports it as inconclusive, with the text in `StdOut`. Failure 02 exercises this. |
| Real failure messages differ from the simulated ones | `src/TestAgentHarness.Core/Triage/FailureTriage.cs` | The rules' patterns were written against Playwright and NUnit messages from memory, then against the simulator. Compare with real output in `tah-out/trace.json`. |
| The TRX file is not where the runner looks | `src/TestAgentHarness.Core/Testing/DotnetTestRunner.cs` | It passes `--logger "trx;LogFileName=results.trx"` and `--results-directory`. |
| Leftover build processes lock the temporary worktree (Windows) | `Workspace.cs`, `DotnetTestRunner.cs` | Node reuse and the build server are switched off by environment variable. A worktree that cannot be deleted points here. |
| Reqnroll's generated `*.feature.cs` files end up in a patch | `.gitignore` | They must stay ignored. The harness treats every new, non-ignored file as part of a fix. |
| Azure OpenAI authentication | `OpenAiCompatibleClient.cs` | Hosts ending in `.azure.com` get an `api-key` header; all others get a bearer token. Untested live. |

The eval is slower for real than in the self-tests. Each fix runs the tests about seven times (baseline, neighbours, the model's own run, three verification runs, neighbours again).

## Files that must stay in step

Several files describe the same sample from different angles. Change one and its partners break silently, so check this table before editing anything in `sample/`.

| If you change | Also update | Why |
| --- | --- | --- |
| `sample/TinyShop.Web/*` or `sample/TinyShop.Api/ShopApi.cs` | The patches in `failures/*.patch` that touch that file | A patch that no longer applies makes its planted failure unusable. Regenerate it: make the same breaking edit by hand, then `git diff > failures/<id>.patch` and restore the file. |
| `Pages/ShopPage.cs`, `Steps/ShopSteps.cs` or `ShopApiClient.cs` | `failures/scripts/*.json` | The scripted models edit by exact text match. If the `old_text` in a script is no longer in the file, the scripted fix fails. |
| The same UI files, or the feature files | `tests/TestAgentHarness.SelfTests/TinyShopSimulator.cs` | The simulator reads those files with regular expressions to decide what each scenario would do. |
| Anything in `sample/TinyShop.ApiTests/*Tests.cs` | `tests/ApiProbe/Probe.cs` | The probe mirrors those tests call for call, with the same expected values. |
| Test names or project paths | `failures/manifest.json`, `testagentharness.json` | Filters and project settings live there. |
| A triage rule or guardrail | Its self-test in `TriageTests.cs`, `BackendTests.cs` or `CoreTests.cs`, and the tables in `README.md` | Keeps the tests and the documentation true. |

After any change in `sample/`, re-run Task 1 and Task 3. Between them they catch every mismatch in this table.

## Out of scope, and the backlog

Do not start any of these as part of this handover. They are listed so you do not mistake them for gaps to fill.

| Item | Note |
| --- | --- |
| Pointing `tah fix` at the owner's real test suites | The step after this handover. Needs `--project`, `--test-roots` and `--base`. |
| More triage rules (auth failures, validation errors, test data) | The current rules cover this sample only. Add rules from real failure history, each with a planted failure. |
| A DOM snapshot or Playwright trace tool for `tah fix` | Needed for locator fixes when the app's markup is not in the repository. |
| Story testing for APIs | `tah story` is browser-only. |
| Generating a Reqnroll scenario from a story run | Would turn a manual check into a regression test. |
| Replacing the Node browser sidecar with Playwright for .NET | `IBrowser` is the seam. |
| MCP server, CI pipeline recipes, a Claude Code plugin | Packaging, once the core is proven. |
| Using TestAtlas as the context source | Resolve a failing step to its binding and page object before the model starts. |
| Squashing the stray "wip api sample" commit | Cosmetic. Leave it unless the owner asks. |

## Reporting back

When you stop, whether finished or blocked, report these:

- Which tasks are done, with the actual numbers against the expected ones.
- Every file you changed and why, with changes under `src/` called out separately from changes under `sample/`.
- Any triage rule whose pattern had to change, with the real failure message that prompted it.
- Anything in this document or in `README.md` that turned out to be wrong.
- What is still open, and what you need from the owner to continue.

Then update the "Status" table in `README.md` so it says what has now been run for real.

## Prompt to start with

Paste this into Claude Code from the repository root:

```text
Read docs/HANDOVER.md and README.md in full before doing anything.

Then work through Tasks 1 to 5 in docs/HANDOVER.md, in order. Follow its ground
rules: fix the samples, not the harness; never weaken a test; keep changes
minimal; do not push.

After each task, tell me the actual result against the expected result. If a
result differs and the cause is not obvious, stop and ask me instead of guessing.

Do not start Task 6 until I give you an API key and endpoint.

Finish with the report described under "Reporting back".
```
