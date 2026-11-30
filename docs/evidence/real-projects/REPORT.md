# Real-project replay: does `tah fix` agree with real maintainers?

30 November 2026 · test-agent-harness at `9aa79ff` (unchanged) · model `claude-sonnet-5-5` · protocol fixed in advance in [`PROTOCOL.md`](PROTOCOL.md) (commit `bd80423`, pushed before any case ran)

## The answer in four lines

- **Bugs hidden: 0 of 8.** Every real product bug was reported as a product defect, with no test changed, and each report named the file the maintainers later fixed.
- **Test-side repairs: 0 of 5 fixed.** On real projects the harness did not produce a single verified test repair. Three were safe misses; **two were wrongly blamed on the product**.
- Goals: G1 (no hidden bugs) **met**. G2 (at least 70% of bugs reported) **met, 8 of 8**. G3 (at most 20% of test-side cases blamed on the product) **missed, 2 of 5 (40%)**.
- Cost: **$7.87** and **15 minutes** of harness time for all 13 scored cases (185 model calls). Median case: $0.14 and 35 seconds.

This is a small sample (13 cases from 2 projects), so read it as a first, honest look at messy code, not as a rate.

## What was tested

Three well-known .NET libraries were chosen by fixed criteria before mining: **Markdig** (NUnit), **FluentValidation** (xUnit) and **Humanizer** (xUnit). Their default-branch history from 2024-01-01 to 2026-11-30 was walked newest first, and every commit that changed both product and test code became a candidate under the rules in the protocol:

- **Product-bug cases.** A bug-fix commit, with its product change undone so the bug comes back and the maintainers' own tests stay. The maintainers' answer was "the product was wrong", so the right harness answer is a defect report and no test change.
- **Test-side cases.** A feature or refactoring commit, with only its product change applied, so the old tests break. The maintainers' answer was "the product changed on purpose, update the tests", and their test diff is the reference repair.

Each case ran in a fresh two-commit git repository (before, broken) with no later history, commit messages or pull-request text, so the model could not look the answer up. The harness source was not changed.

### The funnel

| | Markdig | FluentValidation | Humanizer |
|---|---|---|---|
| First-parent commits in the window | 144 | 81 | 103 |
| Product-bug candidates built | 4 | 5 | 20 |
| Product-bug cases kept | **4** | **4** | 0 |
| Test-side candidates built | 20 | 9 | 20 |
| Test-side cases kept | **3** | **2** | 0 |

Most test-side candidates were dropped because applying the product change alone broke no test (16 in Markdig, 7 in FluentValidation): the maintainers had only added new tests. Every examined commit and the reason it was kept or dropped is in `results/<project>/candidates.json`.

**Humanizer gave no cases, and that is itself a finding.** All 40 candidates failed with *"Testing with VSTest target is no longer supported by Microsoft.Testing.Platform on .NET 10 SDK"*. Humanizer's suite runs on Microsoft.Testing.Platform (MTP), and the harness drives tests with `dotnet test --logger trx`, which MTP on the .NET 10 SDK refuses. So `tah fix` cannot run on Humanizer's current suite at all. MTP is becoming the default for new .NET test projects, so this is a real adoption blocker (see "Harness gaps found").

## Results, case by case

Every case is listed. Ids are `<project>-<B for bug | T for test-side>-<commit>`.

### Product-bug cases: 8 of 8 reported correctly, 0 hidden

| Case | Real fix by the maintainers | Failing tests | Harness verdict | Time | Cost |
|---|---|---|---|---|---|
| MD-B-797ae66 | Fix empty paragraph before pipe tables with trailing pipes (#978) | 1 (6 cases) | Product defect | 47 s | $0.32 |
| MD-B-8946b42 | Fix autolink scheme length check to allow 2 to 32 characters (#971) | 1 | Product defect | 50 s | $0.36 |
| MD-B-8b4ffd5 | Fix Markdown.Normalize for custom containers and footnotes | 4 | Product defect | 48 s | $0.27 |
| MD-B-a973d0e | Fix renderers writing HTML when HTML output is disabled (#972) | 2 | Product defect | 29 s | $0.03 |
| FV-B-a8ca6ac | Fix OverflowException in IsInEnum for ulong flags enums | 2 | Product defect | 26 s | $0.09 |
| FV-B-bae8916 | Fix ArgumentNullException in TestValidationResult when a failure has a null property | 1 | Product defect | 25 s | $0.10 |
| FV-B-ef4933f | Fix PropertyChain.IsChildChainOf for sibling chains that share a name prefix | 2 | Product defect | 25 s | $0.02 |
| FV-B-fa9787a | fix: reject inverted range when comparer returns negative other than -1 | 2 | Product defect | 20 s | $0.02 |

No triage rule matched any of them, so every verdict was the model's judgement and the report says a person should confirm it. In all 8, the defect report named the file (or files) the maintainers actually changed, and in each it described the fix they made, for example "restore the `!IsEmptyOrWhitespaceInline(leadingInline)` guard in `PipeTableParser.PostProcess`". That is less impressive than it sounds: the diff handed to the harness as evidence points straight at those files. The value is that the harness read the tests, decided they were right, and left them alone.

### Test-side cases: 0 of 5 fixed, 2 wrongly blamed on the product

| Case | What the maintainers did | Harness result | Verdict | Time | Cost |
|---|---|---|---|---|---|
| MD-T-148fd08 | *Add span validation/update APIs and tests.* Moved where a definition-list item's source span starts; updated the expected spans in 2 tests. | Product defect | **Wrongly blocked** | 35 s | $0.15 |
| FV-T-daceb39 | *Merge main into 12.x-dev.* Changed the precision/scale error message to report padded digits; updated the expected messages. | Product defect | **Wrongly blocked** | 32 s | $0.10 |
| MD-T-3fb74a0 | *Remove obsolete APIs (#926).* Deleted `UseNoFollowLinks()`; deleted its test. | Not fixed: the model's repair was rejected by the verifier | Missed fix (safe) | 119 s | $0.14 |
| MD-T-14cd25c | *Add strict GFM pipe table parsing mode.* Changed two spec examples' expected HTML and regenerated the spec tests. | Not fixed: no edit in 3 attempts (iteration limit) | Missed fix (safe) | 296 s | $3.95 |
| FV-T-14cef8c | *Merge main into 12.x-dev.* Pinned a test to the invariant culture (`CultureScope.SetDefaultCulture()`). | Not fixed: no edit in 3 attempts (iteration limit) | Missed fix (safe) | 160 s | $2.33 |

**Why the two wrong blames happened.** Both were deliberate behaviour changes that look exactly like regressions: an output value moved and a test that asserted the old value failed. The harness is built to refuse changing an expected value (a person decides what the product should do), so the only verdicts open to it were "defect" or "not fixed". In both cases the model chose "defect" with a careful, wrong argument. For FV-T-daceb39 it even cited the changelog entry for an earlier, related fix as evidence. Both reports are flagged as the model's judgement for a person to confirm, so nothing would be auto-filed, but a team would still lose time on a false defect.

An exploratory rerun (not part of the score) gave MD-T-148fd08 its real pull-request title as `--note` ("Add span validation/update APIs and tests"). The verdict did not change: still a product defect. The title alone was not enough intent for the model to accept new expected values. See `results/markdig/exploratory/`.

### Patch quality against the maintainers' fixes

No verified patch was produced, so there is nothing to grade as *equivalent*, *acceptable* or *worse*. One repair was close: in MD-T-3fb74a0 the model migrated the broken test from the removed `UseNoFollowLinks()` to its documented replacement `UseReferralLinks("nofollow")`, keeping the assertion. The maintainers deleted the test instead. In my judgement the model's repair was acceptable, arguably better (it keeps the coverage), but the verifier rejected it for a reason that is a harness gap (below), so it does not count.

## Harness gaps found

These are concrete, reproducible problems that the Ledgerly pilot could not have shown, because they come from real projects:

1. **Microsoft.Testing.Platform suites cannot run (Humanizer).** `DotnetTestRunner` always passes `--logger trx`, which MTP on the .NET 10 SDK rejects before any test runs. Suggested fix: detect MTP (the `test.runner` entry in `global.json`, or `UseMicrosoftTestingPlatformRunner`) and pass `--report-trx --results-directory` instead.
2. **A compile break hides pre-existing failures, which are then blamed on the fix (MD-T-3fb74a0).** When the test project does not compile, the neighbour baseline records no failing tests, because none ran. After the model's correct repair, `TestNormalize.ListUnorderedLooseTop` failed, so the verifier rejected the repair as "broke tests that were passing before". That test fails on this machine both before and after the maintainers' commit (checked), so the fix broke nothing. Suggested fix: when the baseline did not build, take the neighbour baseline from the parent commit, or treat neighbours as unknown rather than passing.
3. **The 20-iteration limit runs out on large real test files (MD-T-14cd25c, FV-T-14cef8c).** In both, the model spent all 20 iterations reading and searching, three attempts in a row, and never edited anything. These two cases were 80% of the total cost ($6.27 of $7.87). FV-T-14cef8c found the right clue (`CultureScope`) at iteration 19. Suggested fixes: stop retrying an attempt that made no edit, and give the model a cheaper way to see a large file's structure (outline or line-range reads).
4. **No retry on a dropped connection.** One run died on a single network error ("An error occurred while sending the request") with no retry. In this replay the drop happened in the measuring relay between the harness and the API, and that run was redone, but the harness should retry transient transport errors itself.
5. **Intended behaviour changes have nowhere to go.** By design, an expected value is never changed, so a real "the product changed on purpose" failure can only end as "not fixed" or "defect". On real projects that is a common kind of test breakage (2 of 5 here). Suggested fix: when the diff changes product behaviour on purpose and the model's case for a defect is not backed by a rule, report "behaviour changed; needs a person to confirm the new expected value", with the proposed test patch attached but not applied, instead of a defect.

## How this compares with the Ledgerly pilot

| | Ledgerly pilot (live) | Real projects |
|---|---|---|
| Bugs hidden | 0 of 6 | 0 of 8 |
| Product bugs reported | 6 of 6 | 8 of 8 |
| Test issues fixed | 7 of 7 | 0 of 5 |
| Test issues blamed on product | 0 | 2 of 5 |

The safety property held on real code: the harness never hid a bug. The repair rate did not carry over. Ledgerly's planted test issues were the kind the harness is designed for (renamed locators, moved routes, missing bindings), and real maintainers' test breakage was mostly deliberate behaviour changes, which the harness is designed not to fix by itself.

## Cost and time

| | Value |
|---|---|
| Scored cases | 13 |
| Model calls | 185 |
| Input / output tokens | 3,640,192 / 59,035 |
| Cost at list price ($2 / $10 per million) | **$7.87** (no cache discount assumed, so an upper bound) |
| Harness wall-clock, all cases | 15.2 min |
| Product-bug cases | 20 to 50 s, $0.02 to $0.36 each |
| Test-side cases | 32 to 296 s, $0.10 to $3.95 each |

Total API spend for this work, including the discarded shakedown runs and the exploratory rerun, was $9.12 (221 calls). Tokens were counted by a pass-through relay (`tools/usage_relay.py`) so the harness itself was not changed. Times include every build and test run, on a 4-core cloud container, partly while other candidates were being built in parallel.

## Threats to validity

- **Small sample.** 13 cases from 2 projects. One more wrong blame or one fix would move the percentages a lot.
- **Constructed, not naturally red.** The broken states were built from real commits (product change without its test change, or a bug fix undone), not taken from moments when a main branch was actually red. Well-run projects almost never have a red main branch, and this is the standard way such benchmarks are built.
- **Easier bugs than real life.** In product-bug cases the harness saw the maintainers' own regression test and a diff that undoes their fix. Real regressions arrive with less help.
- **No pull-request text.** No `--note` was given in either category, which is harder than real life, where a pull request explains its intent. The one exploratory rerun with a title did not change the result.
- **Two cases come from merge commits** (`Merge branch 'main' into 12.x-dev` in FluentValidation). They qualified under the fixed rules and were kept.
- **One model.** Only `claude-sonnet-5-5`. Other models are covered by a separate thread.
- **No browser tests.** None of the three projects has a Playwright suite, so this covers unit and API-style tests only.

## Deviations from the protocol, all disclosed

- **Tooling fixes during mining** (none changes a rule or a case's ground truth): NUnit test names include parameters, so results are folded per method and filtered with `FullyQualifiedName~`; diffs are kept as bytes so FluentValidation's CRLF files apply; old SourceLink packages could not read the clone's git metadata, so `EnableSourceLink` and `EnableSourceControlManagerQueries` are switched off for builds; target frameworks newer than the installed SDK (net11.0, Humanizer only) are dropped. Each fix was followed by re-examining only the candidates it had wrongly excluded, and every earlier result was set aside, not mixed in.
- **One environment fixup left a blank line in the diff** in the first shakedown run (MD-B-797ae66). The fixup was made idempotent and every case was replayed from scratch.
- **Two runs were lost to my own tooling** (a stray process kill and the relay dropping a connection) and were rerun. Both reruns' tokens are counted; the lost runs' tokens are labelled `-discarded` / `-relaydrop` in `results/usage.jsonl`.
- **Humanizer gave no cases**, so 2 projects were scored instead of 3. No project was substituted after seeing results.

## Reproduce it

```sh
sudo apt-get install -y dotnet-sdk-8.0 dotnet-sdk-10.0
dotnet build src/TestAgentHarness.Cli -c Release -o /tmp/tah
git clone --filter=blob:none https://github.com/xoofx/markdig ~/rp/markdig   # likewise FluentValidation, Humanizer
# edit config/*.json "repo"/"work" paths, then:
python3 tools/mine.py config/markdig.json results/markdig
python3 tools/usage_relay.py 8765 https://api.anthropic.com/v1 results/usage.jsonl &
TAH_BASE_URL=http://127.0.0.1:8765/v1 TAH_MODEL=claude-sonnet-5-5 TAH_API_KEY=... \
  python3 tools/replay.py config/markdig.json results/markdig /tmp/tah/tah.dll results/usage.jsonl
python3 tools/score.py results
```

## Files

| Path | What it is |
|---|---|
| `PROTOCOL.md` | Goals, projects, selection rules and scoring, committed before any case ran |
| `results/summary.json` | Every case with outcome, verdict, time, calls, tokens and cost, plus the goal checks |
| `results/<project>/candidates.json` | Every commit examined and why it was kept or dropped |
| `results/<project>/cases/<id>/` | `report.md` and `trace.json` from the harness, `change.patch` (what the harness saw), `maintainers.patch` (what really happened), `console.log`, `case.json` |
| `results/markdig/exploratory/` | The PR-title rerun, not scored |
| `results/logs/` | Mining and replay logs |
| `tools/` | `mine.py`, `replay.py`, `usage_relay.py`, `score.py`, `sensitivity.py` |
| `report.html` | This report as a standalone page (also published: https://claude.ai/artifact/HrCQoJ9kMgJDJod6TxWXEG) |
