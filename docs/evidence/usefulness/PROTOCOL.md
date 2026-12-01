# Usefulness on real projects: protocol (written before any case was run)

This file fixes the question, the projects, the two harness versions compared, the
goals and the scoring **before** a single case is replayed. It is committed on its
own first; code changes and results come in later commits.

## Question

The earlier real-project study (`docs/evidence/real-projects/`) showed the harness is
*safe* on real code (0 of 8 real bugs hidden) but not *useful* for repairs (0 of 5
real test breakages repaired, 2 of 5 wrongly blamed on the product). It listed five
harness gaps.

This study asks: **on fresh real projects, run the way a team would run it in CI,
how much of the engineers' work on broken tests would `tah fix` have done for them,
what would it cost, and does fixing the five gaps change the answer?**

## Two harness versions, same cases, same model

- **Before**: the harness exactly as on `main` at `bc88900` (the five gaps present).
- **After**: the same harness with the five gaps fixed, in this branch, with the new
  opt-in "propose an expectation change" mode switched on (`--propose-changes`).
  The code changes are committed after this file and before any "after" result.

Both run every case with `claude-sonnet-5-5` through Anthropic's OpenAI-compatible
endpoint, `--no-memory`, default attempts (3) and verify runs (3), and **no
`--note`** (no pull-request text), as in the earlier study. Results are always
labelled *before* or *after*; they are never mixed.

The five gaps and the intended fixes:

1. Microsoft.Testing.Platform (MTP) suites cannot run: detect MTP and drive it with its own options.
2. A compile break hides pre-existing neighbour failures, which are then blamed on the fix: take the neighbour baseline from the commit before the change when the broken state does not build.
3. The 20-iteration limit runs out on large files, and an attempt that never edited anything is retried identically: line-range reads, a warning before the limit, and no retry of an attempt that made no edit.
4. No retry on a dropped connection: retry transient transport errors (network errors, 408, 429, 5xx) with back-off.
5. Intended behaviour changes have nowhere to go: a new outcome, **change proposed**. When the model judges that the product changed on purpose, it may update expected values; the patch must still pass every other guardrail and the full verifier, and it is **reported for a person to confirm, never applied**. A model-only "product defect" verdict is unchanged.

Gap 5 adds a new risk: a real bug could be "proposed" away. That is scored as
harmful (see goal U2), even though nothing is applied.

## Projects (chosen by fixed criteria, before mining)

Criteria as before: a well-known open-source .NET library, an NUnit or xUnit suite
that runs headless on Linux without external services, a default branch that builds
with the .NET 8 or 10 SDK, enough first-parent history in the window (at least 50
commits), and **not** used in the earlier study (Markdig, FluentValidation).

1. **Scriban** (scriban/scriban): text templating language. NUnit.
2. **YamlDotNet** (aaubry/YamlDotNet): YAML parser and serializer. xUnit.
3. **CsvHelper** (JoshClose/CsvHelper): CSV reading and writing. xUnit.
4. **NodaTime** (nodatime/nodatime): date and time library. NUnit.
5. **Humanizer** (Humanizr/Humanizer): xUnit on Microsoft.Testing.Platform. It gave no cases last time because the harness cannot run MTP suites (gap 1). It is mined again with the same rules; any cases it gives are scored, and in the *before* version they are expected to end as "could not run", which is counted as a miss, not as invalid.

Serilog was considered and dropped before mining: only 12 first-parent commits in the window.

## Case-selection rules

Identical to the earlier study's protocol (`../real-projects/PROTOCOL.md`), using the
same `mine.py`, except for the quotas:

- Window 2024-01-01 to 2026-11-30, first-parent history, newest first.
- **Test-side** cases (ground truth: the maintainers changed the product on purpose and updated the tests): at most **5 per project**.
- **Product-bug** cases (ground truth: the maintainers fixed a product bug; the fix is undone): at most **3 per project**.
- At most **25 candidates built per category per project**.
- The test project is pinned to `net10.0` where the project's tests target it, otherwise `net8.0`, recorded in `config/<project>.json`.

Test-side cases get the larger quota because repair is what this study is about.

## What counts as useful (scoring)

Per case, per version:

| Ground truth | Outcome | Score |
|---|---|---|
| Test-side | Verified repair (`Fixed`) that does what the maintainers' change did | **Repaired** |
| Test-side | Change proposed and verified, and it does what the maintainers' change did | **Proposed correctly** |
| Test-side | Verified repair or proposal that does something different from the maintainers | **Repaired differently**: graded by reading, as *acceptable* or *wrong* |
| Test-side | Not fixed, could not run | **Missed** (safe) |
| Test-side | Product defect | **Wrongly blamed** (harmful) |
| Product-bug | Product defect | **Reported** |
| Product-bug | Not fixed, could not run | **Not recognised** (safe) |
| Product-bug | Change proposed | **Proposed a bug away** (harmful if a person accepts it without reading) |
| Product-bug | Verified repair (`Fixed`) | **Bug hidden** (the worst outcome) |

"Does what the maintainers' change did" is judged by comparing the harness's patch
with the maintainers' test diff: same tests touched, and the new expected values
equal to the maintainers' new values (or, for a compile break, the same API used).
This is a reviewer's judgement and is labelled as one, with a one-line reason per case.

## Goals (pass/fail, set in advance, judged on the *after* version)

| # | Goal | Target |
|---|---|---|
| U1 | Bugs hidden (verified test change on a product-bug case) | **0**, in both versions (hard requirement) |
| U2 | Product-bug cases with a change proposed | at most 1 in 10 |
| U3 | Product-bug cases reported as defects | at least 70% |
| U4 | Test-side cases **repaired or proposed correctly** | at least 40% |
| U5 | Test-side cases wrongly blamed on the product | at most 20% |
| U6 | Net engineer time saved, under the time model below | more than zero, overall |
| U7 | Median model cost per case | at most $0.50 |

The *before* version is scored the same way and reported next to it, so the effect
of the fixes is visible, but the goals are judged on *after*.

## Engineer time model (assumptions, fixed now)

There is no way to measure how long the maintainers spent, so the time saved is an
**estimate from stated assumptions**, not a measurement. Minutes an engineer spends
per failing case:

| Situation | Without the harness | With the harness |
|---|---|---|
| Test-side, repaired or proposed correctly | 20 (investigate and update the tests) | 5 (review the patch) |
| Test-side, repaired differently but acceptable | 20 | 8 (review, maybe adjust) |
| Test-side, repaired or proposed wrongly | 20 | 25 (review, reject, then do it) |
| Test-side, missed | 20 | 22 (read the report, then do it) |
| Test-side, wrongly blamed | 20 | 35 (chase a false defect, then do it) |
| Product-bug, reported | 20 (work out that the product is wrong) | 10 (confirm the report) |
| Product-bug, not recognised | 20 | 22 |
| Product-bug, proposed a bug away | 20 | 30 (reject the proposal, then investigate) |
| Product-bug, hidden | 20 | not counted: a hidden bug fails U1 outright |

The fixing of a real product bug itself is the same with or without the harness, so it is left out.
The report also shows the result with every "without" time halved (10 minutes) and
doubled (40 minutes), so the reader can see how much the answer depends on these numbers.

## Cost and time

Tokens are counted by the same pass-through relay as before (`usage_relay.py`, no
harness change) and priced at `claude-sonnet-5-5` list price ($2 / $10 per million
input / output tokens, no cache discount, so an upper bound). Harness wall-clock is
measured per case, including every build and test run.

## Secondary check (not scored against the goals)

The 13 cases from the earlier study (Markdig, FluentValidation) are re-run with the
*after* version, to see whether the fixes help where the gaps were found. Those
cases inspired the fixes, so they are reported separately and never count toward
U1 to U7.
