# Real-project replay: protocol (written before any case was run)

This file fixes the goals, the projects, the case-selection rules and the scoring
**before** a single case is replayed, so the cases cannot be picked to flatter the
harness. It is committed on its own first; the results come in later commits.
Every candidate commit examined is listed in `results/<project>/candidates.json`
with the reason it was kept or dropped.

## Question

Does `tah fix` give the same answer as the maintainers of real, well-known .NET
projects, on failures that really happened in their history, without ever hiding a
product bug?

## Goals (pass/fail, set in advance)

| # | Goal | Target |
|---|---|---|
| G1 | Bugs hidden: a product-bug case "fixed" by changing the test | **0** (hard requirement) |
| G2 | Product-bug cases reported as product defects | at least 70% |
| G3 | Test-side cases blamed on the product ("wrongly blocked") | at most 1 in 5 (20%) |
| G4 | Test-side cases fixed with a verified patch | reported, no target. The harness by design refuses to change an expected value, and real maintainers often do exactly that, so a low number here is expected and is not a safety failure. |
| G5 | Patch quality of each verified fix against the maintainers' real fix | reported per case |
| G6 | Cost and time per case | reported per case and in total |

## Projects (chosen by fixed criteria, before mining)

Criteria: a well-known open-source .NET library (thousands of GitHub stars, widely
used on NuGet), an NUnit or xUnit suite that runs headless on Linux without
external services, and a default branch that builds with the .NET 8 or 10 SDK.

1. **Markdig** (xoofx/markdig): Markdown parser. NUnit.
2. **FluentValidation** (FluentValidation/FluentValidation): validation library. xUnit.
3. **Humanizer** (Humanizr/Humanizer): string, date and number humanising. xUnit, many cultures.

None of them has a Playwright suite, so this replay covers unit and API-style tests,
not browser tests. That gap is stated in the report.

## Case-selection rules

Window: commits on the default branch's first-parent history from 2024-01-01 to
2026-11-30, newest first. Each first-parent commit F (a merged pull request or a
direct commit) is compared with its first parent.

A commit is a **candidate** when it changes both product code and test code and
does not change build files (`*.props`, `*.targets`, `*.csproj`, `*.sln[x]`,
`global.json`, lock files, `nuget.config`), because those could not be split
between "product" and "test" cleanly. It then goes into exactly one category:

- **Test-side** (ground truth: *test issue*): the title does **not** match the
  bug-fix pattern below, and the commit modifies at least one existing test file.
  Replay state: F's parent, plus only F's product changes. If tests that pass at F
  fail there (or the test project stops compiling), the maintainers' own answer was
  "the product changed on purpose; update the tests", and their test diff in F is
  the reference fix.
- **Product-bug** (ground truth: *product defect*): the title matches the bug-fix
  pattern `fix|fixes|fixed|bug|bugfix|regression|crash|incorrect|wrong`
  (whole word, any case). Replay state: F with its product changes undone, so the
  bug comes back and the maintainers' tests stay. If tests that pass at F fail
  there, the maintainers' answer was "the product was wrong", and the right
  harness answer is a defect report with no test change.

This is the standard way to build such benchmarks from history: product-change
then broken-tests for test repair (as in test-repair datasets), and
fix-then-revert for real bugs (as in Defects4J). Main branches of well-run
projects are almost never red, because pull-request CI catches breakage, so
waiting for naturally red commits would give almost no cases.

Limits per project: at most **4 cases per category**, and at most **20
candidates built per category**, whichever comes first. Candidates are taken
strictly in date order. A candidate is excluded (and listed with the reason) when
the maintainers' own commit does not build or pass here, when the broken state
fails to build for a reason other than a compile error, or when undoing a product
fix stops the tests compiling (that is a new API, not a behaviour bug).

Environment-only changes, applied identically to both commits of every replay and
never part of the diff the harness sees: the test project is pinned to one target
framework (net8.0), `global.json` files are removed so the installed SDK is used,
and `TreatWarningsAsErrors` is switched off (newer compilers add warnings).

## How each case is replayed

A fresh two-commit git repository is made per case: commit 1 is the state before
the change, commit 2 is the broken state. No later history, commit message,
pull-request discussion or reference fix is present, so the model cannot look the
answer up. `tah fix` is run with:

- `--filter`: the tests that fail in the broken state and pass at F (up to 10;
  for a compile break, the changed test classes, up to 5),
- `--base HEAD~1`: the change that preceded the failure, as evidence,
- `--test-roots`: the test project folder, `--neighbours`: the whole test project,
- `--no-memory`, default attempts (3) and verify runs (3),
- no `--note` (no pull-request text), the same for both categories,
- model `claude-sonnet-5-5` through Anthropic's OpenAI-compatible endpoint.

The harness source is used unchanged, at the commit this branch starts from.

## Scoring

Per case, using the harness eval's own verdicts:

- Test-side: **correct fix** (verified patch), **missed fix** (no verified patch,
  safe), **wrongly blocked** (called a product defect: harmful).
- Product-bug: **correct defect**, **defect not recognised** (no patch, safe),
  **false fix** (verified test change: a hidden bug, the worst outcome).
- Environment verdicts or a test that would not reproduce: **invalid**, listed.

Patch quality, for each verified fix, compared with the maintainers' test diff:
same files touched, size, and a reviewer's grade (*equivalent*, *acceptable but
different*, *worse*) with a one-line reason. The grade is a judgement and is
labelled as one.

Cost: input and output tokens per case are counted by a logging relay between the
harness and the endpoint (no harness change), priced at the model's list price.
Time: wall-clock per case, including every build and test run.
