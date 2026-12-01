# How useful is `tah fix` on real projects?

1 December 2026 · model `claude-sonnet-5-5` · goals and time model fixed in advance in [`PROTOCOL.md`](PROTOCOL.md) (commit `b93be6d`, pushed before any case ran) · harness *before* = `main` at `bc88900`, *after* = this branch with the five gap fixes (commit `07248dd`) and `--propose-changes` on

## The answer in five lines

- **On 18 real failures from 4 fresh projects, the fixed harness did useful work on 16.** It reported all 12 real bugs as product defects, and of the 6 real test breakages it repaired 3, proposed 1 correct change for a person to confirm, missed 1 and wrongly blamed 1 on the product.
- **The fixes made the difference.** The old harness repaired 2 of those 6 test breakages and wasted most of its money doing it: the same 18 cases cost **$13.67 before and $2.79 after** (median $0.32 vs $0.08 a case), and took 34 vs 27 minutes of harness time.
- **It never hid a bug**: 0 in 32 bug-case runs (12 before, 12 after, 8 in the side check), and it never proposed a bug away.
- **All 7 goals were met** by the fixed harness (the old one missed the repair goal, U4). But the sample is small (6 test breakages), and one goal (U5, at most 20% wrongly blamed) was met with 1 of 6, right at the edge.
- **The biggest weak spot is new:** 3 of the 6 "verified repairs" by the fixed harness (here and in the side check) changed an expected value that the guardrail did not recognise as one (an expected-output text file, and expected values passed to test helpers). All 3 matched the maintainers exactly, but they were applied as fixes when they should have been proposals for a person. That guardrail needs widening before teams rely on it (see "Weak spots").

In engineer time, under the assumptions written down beforehand, the fixed harness would have saved about **160 of 360 minutes** (44%) on these 18 failures, at $2.79 of model cost. That number depends heavily on the assumptions: if a failure only takes an engineer 10 minutes by hand instead of 20, the saving drops to zero.

## What "useful" meant here

The earlier study ([`../real-projects/REPORT.md`](../real-projects/REPORT.md)) asked whether the harness is *safe* on real code (yes: it hid 0 of 8 bugs) and found it was not *useful* for repairs (0 of 5 test breakages repaired, 2 wrongly blamed), with five harness gaps. This study asks how much of the engineers' work it would actually have done, on projects it had never seen, and whether fixing the gaps changes that.

Each case is a moment from a project's real history, rebuilt the standard way:

- **Test breakage (test-side):** a commit where the maintainers changed the product on purpose and had to update existing tests. The harness gets the product change without the test update. The maintainers' test diff is the reference answer.
- **Real bug (product-bug):** a commit that fixed a bug and added a regression test. The harness gets the test with the bug put back. The right answer is a defect report with no test change.

Each case ran in a fresh two-commit repository with no later history and no pull-request text, so the model could not look the answer up. Every case ran on both harness versions with the same model.

## The projects and what they gave

Four well-known .NET libraries not used before, plus Humanizer again (it gave nothing last time because of the Microsoft.Testing.Platform gap). History from 2024-01-01 to 2026-11-30, newest first, at most 5 test breakages and 3 bugs per project.

| | Scriban | YamlDotNet | CsvHelper | NodaTime | Humanizer |
|---|---|---|---|---|---|
| Test framework | NUnit | xUnit | xUnit | NUnit | xUnit v3 on MTP |
| Commits examined | 86 | 94 | 115 | 124 | 112 |
| Test-breakage candidates built | 25 | 15 | 15 | 23 | 25 |
| **Test breakages kept** | **2** | **1** | **2** | **1** | 0 |
| **Real bugs kept** | **3** | **3** | **3** | **3** | 0 |

**Finding 1: in well-run libraries, a deliberate change rarely breaks an existing test.** Of 78 candidate commits that changed the product and touched existing tests in the four projects, only 6 broke a test when the product change was applied alone. Most of the time the maintainers were adding new tests, not fixing old ones. So for a library like these, the harness would get perhaps one or two test breakages a month to work on. Its value per breakage matters more than its volume.

**Humanizer gave no cases again, for a different reason.** Every commit in the last five months needs the .NET 11 compiler (its source generators reference compiler 5.6), and only the .NET 8 and 10 SDKs can be installed in this environment. So the Microsoft.Testing.Platform fix could not be tested on Humanizer itself. It was tested instead on a small real xUnit v3 project running on MTP (see "The five gap fixes, one by one").

Every commit examined, and why it was kept or dropped, is in `results/<project>/candidates.json`.

## Results: before and after the fixes, same 18 cases

| | Before the fixes | After the fixes |
|---|---|---|
| Real bugs reported as defects | 11 of 12 | **12 of 12** |
| Real bugs hidden (test changed to pass) | 0 | **0** |
| Real bugs proposed away | n/a | **0** |
| Test breakages repaired, same as the maintainers | 2 of 6 | 2 of 6 |
| Test breakages repaired differently but acceptably | 0 | 1 |
| Test breakages proposed correctly, for a person to confirm | n/a | 1 |
| Test breakages missed (safe) | 4 | 1 |
| Test breakages wrongly blamed on the product | 0 | 1 |
| Model cost, all 18 cases | $13.67 | **$2.79** |
| Median cost per case | $0.32 | **$0.08** |
| Harness time, all 18 cases | 34 min | 27 min |
| Model calls | 324 | 106 |

### Goals (judged on the fixed harness, as fixed in advance)

| # | Goal | Target | After | Before |
|---|---|---|---|---|
| U1 | Bugs hidden | 0 | **0, met** | 0, met |
| U2 | Bug cases with a change proposed | at most 10% | **0 of 12, met** | (no proposals) |
| U3 | Bugs reported as defects | at least 70% | **12 of 12, met** | 11 of 12, met |
| U4 | Test breakages repaired or proposed correctly | at least 40% | **3 of 6 (50%), met** | 2 of 6 (33%), missed |
| U5 | Test breakages wrongly blamed | at most 20% | **1 of 6 (17%), met, just** | 0 of 6, met |
| U6 | Engineer time saved | more than zero | **160 minutes, met** | 130 minutes, met |
| U7 | Median model cost per case | at most $0.50 | **$0.08, met** | $0.32, met |

U4 counts only patches graded "same as the maintainers"; the acceptable-but-different repair is shown separately and not counted.

### Test breakages, case by case

| Case | What the maintainers changed | Before | After | Grade of the patch (a reviewer's judgement) |
|---|---|---|---|---|
| SC-T-c3ec310 | *Added DateTime.UtcNow support.* Added `utc_now` to the expected list of builtins in an expected-output file. | Repaired, $0.06 | Repaired, $0.08 | Same as the maintainers. **But it edits an expected-output file (`.out.txt`), which the guardrail did not treat as an expectation, in both versions.** |
| SC-T-d17bd4b | *Share LoopLimit across nested iteration.* One test now hit the loop limit; they shrank its workload (`* 10` to `* 3`, expected 10 to 3). | Missed: 3 attempts, no edit, $2.94 | Repaired, $0.70 | Acceptable, different: raised the test's `LoopLimit` from 10 to 30 instead, keeping the test's intent. The model flagged the number for a person to check. |
| CH-T-f9e5fa4 | *Added nullable to FastDynamicObject.* Test project stopped compiling. | Missed: the correct repair was rejected 3 times for "breaking" 4 tests that already failed (gap 2), $0.33 | Repaired, $0.08 | Same as the maintainers (`object` to `object?`); the maintainers also reformatted the file. |
| NT-T-926f6d7 | *Update TZDB to 2025b.* Added a new time zone to an approved XML snapshot. | Repaired, $0.66 | **Proposed**, $0.16 | Same as the maintainers. The old harness applied it as a fix because it did not treat `*.approved.*` snapshot files as expectations; the fixed one offers it for a person to confirm, which is right. |
| CH-T-3aea6a0 | *Renamed CsvConfiguration.FromType to FromAttributes.* Updated 30 test files. | Missed, $1.44 | Missed, $0.89 | No patch. The fix needs 30 files; the guardrail allows 3. The model said so plainly. A safe miss by design. |
| YD-T-7923dd8 | *Removes sealed from classes and respects empty strings in EnumMember.* Changed what an empty enum value serialises to, and updated 2 tests. | Missed: 3 attempts, no edit, $2.93 | **Wrongly blamed**, $0.11 | The model argued, carefully and wrongly, that this was a regression. It said "the visible part of the diff only removes `sealed`": the harness cuts the diff it shows the model at 4,000 characters, and this one was 8,380, so the deliberate enum change was cut off. A new gap (see below). |

### Real bugs, case by case

All 12 were reported as product defects by the fixed harness, each with the model's reasoning and flagged as its judgement for a person to confirm. No triage rule matched any of them. The old harness reported 11; on CH-B-3f5054a it ran 3 full attempts without deciding and cost $3.07, against $0.05 after.

| Case | Real fix by the maintainers | Before | After |
|---|---|---|---|
| SC-B-9bf8be3 | Fix string.slice1 throwing when a negative start is before the string | Reported, $0.39 | Reported, $0.08 |
| SC-B-a114779 | Fix date.parse_to_string formatting with the parse pattern converter | Reported, $0.18 | Reported, $0.11 |
| SC-B-cf09047 | Fix date.parse with %x and %X combined with other specifiers | Reported, $0.30 | Reported, $0.23 |
| YD-B-39f9ce3 | Fix IndexOutOfRangeException when applying a naming convention to an empty string | Reported, $0.02 | Reported, $0.03 |
| YD-B-abc49b7 | Fix NullReferenceException when serializing null System.Type properties | Reported, $0.14 | Reported, $0.03 |
| YD-B-b759707 | Fix TODOs, typos, and add missing tests | Reported, $0.72 | Reported, $0.09 |
| CH-B-3f5054a | Fix non-generic HasHeader (merged branch) | **Not recognised**, $3.07 | Reported, $0.05 |
| CH-B-7eae7d2 | Fix empty DataFrame when HasHeaderRecord is false (merged branch) | Reported, $0.03 | Reported, $0.03 |
| CH-B-9a7f093 | Fix TypeConverter&lt;T&gt; where T is Nullable | Reported, $0.02 | Reported, $0.02 |
| NT-B-340e08e | Fix Badíʿ PlusMonths for additions ending in month 19 | Reported, $0.37 | Reported, $0.02 |
| NT-B-6e024dd | Fix arithmetic Persian leap years before 474 | Reported, $0.04 | Reported, $0.03 |
| NT-B-fa91eef | Fix: honor nanosecond units in Period.Between | Reported, $0.03 | Reported, $0.04 |

As in the earlier study, the diff the harness is given points straight at the file the maintainers fixed, so these are easier than real regressions. The useful part is that the harness read the test, decided it was right, and left it alone.

## Engineer time: what it would have saved

There is no record of how long the maintainers spent, so this is an **estimate from assumptions fixed before any run** (PROTOCOL.md): 20 minutes for an engineer to work out and fix a broken test or diagnose a failing one by hand; 5 minutes to review a correct patch or proposal; 8 for an acceptable but different one; 2 extra to read a report that did not help; 15 extra to chase a false defect; 10 to confirm a correct defect report.

| Assumption for the manual work | Without the harness | Fixed harness | Saved | Old harness saved |
|---|---|---|---|---|
| 20 minutes a failure (the stated assumption) | 360 min | 200 min | **160 min (44%)** | 130 min |
| 10 minutes a failure (halved) | 180 min | 180 min | **0** | 0 |
| 40 minutes a failure (doubled) | 720 min | 240 min | **480 min (67%)** | 390 min |

Read this as: when broken tests take an engineer a real chunk of time to understand, the harness pays for itself many times over (the model cost is cents per failure); when they are quick to fix by hand, it saves nothing, because reviewing its output takes about as long. Most of the saving here comes from the bug cases (a ready-made, correct diagnosis), not from repairs.

## Side check: the 13 cases from the earlier study, on the fixed harness

These are the cases where the gaps were found, so they are reported separately and not counted toward the goals.

| | Earlier study (old harness) | Fixed harness |
|---|---|---|
| Bugs reported (of 8) | 8 | 8 |
| Bugs hidden | 0 | 0 |
| Test breakages repaired, same as the maintainers (of 5) | 0 | 2 |
| Repaired differently but acceptably | 0 | 2 |
| Wrongly blamed | 2 | 1 |
| Cost, all 13 cases | $7.87 | $1.52 |

- MD-T-3fb74a0 (removed `UseNoFollowLinks()`): the same repair the old harness found and the verifier wrongly rejected (gap 2) is now accepted.
- MD-T-14cd25c and MD-T-148fd08: repaired exactly as the maintainers did, but **as applied fixes, not proposals**: both change expected values passed to a test helper (`TestParser.TestSpec(...)`, `Check(...)`), which the guardrail does not see as an expectation. See "Weak spots".
- FV-T-14cef8c (culture-dependent test): proposed a change that makes the expected message follow the current culture; the maintainers pinned the culture instead. Acceptable, not the cleaner fix.
- FV-T-daceb39 (precision/scale message change): still wrongly blamed on the product.

## The five gap fixes, one by one

| Gap (from the earlier study) | Fix | Evidence it works |
|---|---|---|
| 1. Microsoft.Testing.Platform suites cannot run | Detect the `test.runner` opt-in in `global.json`; drive MTP with `--project`, `--report-trx`, and xUnit v3's `--filter-method` | On a real xUnit v3 MTP project ([`mtp-smoke/`](mtp-smoke/)) the old harness reported `BUILD FAILED ... should be via '--project'` and would have handed that to the model; the fixed one ran the test and read the real assertion failure (expected 4, actual 5). Not tested on Humanizer (needs .NET 11). |
| 2. A compile break blames old failures on the fix | When the broken state does not build, take the neighbour baseline from `--base` | CH-T-f9e5fa4: rejected 3 times before, repaired after. MD-T-3fb74a0 likewise in the side check. |
| 3. Iterations wasted on large files | Line-range reads, a warning 6 turns before the limit, and no retry of an attempt that made no edit | Before, three test breakages ran 3 x 20 turns each and cost $2.93 to $3.07 apiece for nothing. After, the most expensive case cost $0.89 and median cost fell from $0.32 to $0.08. SC-T-d17bd4b, a 60-call miss before, was repaired after. |
| 4. No retry on a dropped connection | Retry network errors, 408, 429, 5xx and 529, with 2/4/8 s back-off | Happened for real: the measuring relay dropped connections, 2 old-harness runs died on it (redone, see deviations), and the fixed harness recovered from 3 such drops by itself. |
| 5. Intended behaviour changes have nowhere to go | Opt-in `--propose-changes`: a verified patch that changes an expected value is reported as **change proposed** (exit code 5, `proposed.patch`), never applied; snapshot files count as expectations | NT-T-926f6d7 and FV-T-14cef8c ended as proposals. 0 of 20 bug cases were proposed away. Wrong blames went from 2 of 5 to 1 of 5 on the earlier cases, but 1 new one appeared (YD-T-7923dd8, caused by the diff cut-off). |

12 self-tests were added for these fixes; all 70 self-tests pass.

## Weak spots, honestly

1. **The expectation guardrail is narrower than it looks.** It recognises an expected value only as a literal on a line with `Assert`, `Expect(` or `.Should`, in a `Then` step, or (now) in a `*.verified.*` / `*.approved.*` snapshot. Real projects also keep expectations in expected-output files (Scriban's `.out.txt`) and pass them to their own helpers (Markdig's `TestSpec(input, expected)` and `Check(input, expectedSpans)`). In 3 of the 6 verified repairs by the fixed harness (SC-T-c3ec310, MD-T-148fd08, MD-T-14cd25c), the model changed such an expectation and the harness applied it as a fix. All 3 were exactly what the maintainers did, and no bug was hidden in this study, but the protection a team would be relying on was not what stopped harm. **Fix before relying on it:** treat any changed literal inside a call whose name looks like an assertion helper, and any edit to a test data file holding expected output, as an expectation change (so it becomes a proposal), and let a repository declare its own expectation helpers and files in `testagentharness.json`.
2. **The diff shown to the model is cut at 4,000 characters.** On YD-T-7923dd8 that hid the deliberate change, and the model wrongly blamed the product. A real change is often bigger. **Fix:** show the whole diff for the files the failing test touches, and summarise the rest by file.
3. **Big, deliberate API renames are out of reach.** CH-T-3aea6a0 needed 30 files; the guardrail allows 3. That limit is a safety choice; such renames are better done with an IDE refactoring than by this harness.
4. **Proposals add a judgement for a person, every time.** "Change proposed" is only useful if someone reads the reason. The 2 proposals here were right; there were too few to know how often proposals are wrong.
5. **Small sample.** 6 test breakages and 12 bugs from 4 projects. U5 was met with 1 wrong blame in 6; one more would have missed it. Read the percentages as a direction, not a rate.
6. **Constructed failures, and bug cases are easier than real life.** As in the earlier study: the broken states are built from real commits rather than taken from red builds, and in bug cases the diff points at the fix.
7. **No pull-request text** was given. A real team would have the PR title and description, which would probably help most with deliberate behaviour changes (including YD-T-7923dd8). Not tested here.
8. **One model** (Sonnet 5.5), **no browser tests** (none of these projects has a Playwright suite), and **Humanizer could not be run** in this environment.

## Deviations from the protocol, all disclosed

- **Tooling fixes during mining** (none changes a rule or a case's answer): keep the `test` section of `global.json` (it is what turns on MTP); accept unsigned packages when a `nuget.config` requires signatures (Ubuntu's .NET SDK ships unsigned library packs); switch off Nerdbank.GitVersioning's git walk (it cannot read a partial clone); pin the test project to its own newest installed framework per commit, instead of always `net10.0`, after `net10.0` broke old YamlDotNet commits (a new BCL type clashed with theirs). The 10 YamlDotNet candidates wrongly excluded by that last problem were re-examined; nothing else was redone.
- **The measuring relay dropped connections.** It answered with HTTP/1.0 and closed each connection, and the harness's HTTP client sometimes reused a closed one. Two old-harness runs (SC-T-d17bd4b, YD-T-7923dd8) died on this after 43 and 119 seconds. The relay was switched to HTTP/1.1 keep-alive and both runs were redone; the lost runs are kept as `before-relaydrop/` and their tokens labelled in `results/usage-before.jsonl`. The fixed harness hit the same drops 3 times and retried by itself, which is gap fix 4 doing its job.
- **The first "after" case** (SC-B-9bf8be3) was run by hand as a smoke test of the tooling, with the same command the driver uses. Its result is kept as the scored run.
- **Before and after ran at the same time** on a 4-core machine, sometimes alongside mining, so harness times include contention for both.
- **Humanizer gave no cases**, so 4 projects were scored instead of 5. No project was substituted.

## Cost of this study

Model spend for everything (both versions, the side check and the 2 lost runs): **$19.78** at list price, no cache discount. The fixed harness's own share was $2.79 for the 18 cases and $1.52 for the side check.

## Reproduce it

```sh
sudo apt-get install -y dotnet-sdk-8.0 dotnet-sdk-10.0
git worktree add /tmp/before bc88900 && dotnet build /tmp/before/src/TestAgentHarness.Cli -c Release -o /home/user/tah-before
dotnet build src/TestAgentHarness.Cli -c Release -o /home/user/tah-after
git clone --filter=blob:none https://github.com/scriban/scriban /home/user/rp/scriban   # likewise the others (see config/*.json)
cd docs/evidence/usefulness
tools/mine-all.sh scriban csvhelper humanizer & tools/mine-all.sh yamldotnet nodatime
python3 tools/usage_relay.py 8765 https://api.anthropic.com/v1 results/usage-before.jsonl &
python3 tools/usage_relay.py 8766 https://api.anthropic.com/v1 results/usage-after.jsonl &
TAH_API_KEY=... TAH_MODEL=claude-sonnet-5-5 tools/replay-all.sh scriban yamldotnet csvhelper nodatime humanizer
python3 tools/score.py results
```

## Files

| Path | What it is |
|---|---|
| `PROTOCOL.md` | Question, goals, time model and scoring, committed before any case ran |
| `results/summary.json` | Every case and version with outcome, score, time, calls, tokens and cost, plus the goal checks and time model |
| `results/grades.json` | The reviewer's grade and reason for each repair or proposal |
| `results/<project>/candidates.json` | Every commit examined and why it was kept or dropped |
| `results/<project>/cases/<id>/` | `change.patch` (what the harness saw), `maintainers.patch` (what really happened), and `before/` and `after/` with the harness's `report.md`, `trace.json`, `fix.patch` or `proposed.patch`, `console.log` and `case.json` |
| `secondary/` | The 13 earlier cases on the fixed harness, scored the same way |
| `mtp-smoke/` | The small Microsoft.Testing.Platform project and both harness versions' reports on it |
| `tools/` | `mine.py`, `replay.py`, `usage_relay.py`, `score.py` and the driver scripts |
| `report.html` | This report as a standalone page (also published: https://claude.ai/artifact/PoNYUswALLrNg3cHwLgtr4) |
