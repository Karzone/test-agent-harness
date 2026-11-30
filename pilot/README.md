# Ledgerly pilot

A pilot that shows what the harness does for a team, on a product and a repository it has never seen, ending in an HTML report: [`results/pilot-report.html`](results/pilot-report.html).

It is built to look like the four-week pilot a .NET team would run: a Reqnroll + Playwright UI suite, an NUnit API suite, and a release branch that merged a batch of pull requests and went red. Some of those pull requests broke tests. Some broke the product. One failure is an outage. The harness has to tell them apart, fix only the tests, and report the rest.

## What is in here

| Path | What it is |
|---|---|
| `Ledgerly.Api/` | The backend "product": an invoicing API (customers, invoices, lines, VAT, discounts, issuing, payments, overdue status, currency conversion). |
| `Ledgerly.Web/` | The frontend "product": an invoice editor page. |
| `Ledgerly.ApiTests/` | 22 NUnit tests. They host the API in-process and call it over real HTTP. |
| `Ledgerly.UiTests/` | 9 Reqnroll scenarios driving Chromium through Playwright, with a page object. |
| `env/fx-sandbox.json` | State of the FX provider's sandbox. Owned by "the platform team", neither product nor tests. |
| `failures/` | 14 planted pull requests (`*.patch`), their known answers and manual-effort estimates (`manifest.json`), scripted models (`scripts/`) and an adversarial model (`adversarial/`). |
| `tools/make_plants.py` | Regenerates the patches from the healthy code. |
| `run-pilot.sh` | Runs the whole pilot and builds the report. |
| `report/` | Turns the results into the report. |
| `results/` | The last run: eval summaries, per-case reports, traces and patches, suite results, and the report. |

## The 14 failures

| | Kind | What the pull request did |
|---|---|---|
| L01 | Test issue | Renamed a `data-testid`; the page object uses the old one. |
| L02 | Test issue | Reworded a Gherkin step; no binding matches it. |
| L03 | Test issue | Totals now render asynchronously; a step reads them too early (the classic flake). |
| L04 | Test issue | Relabelled a button; a role locator uses the old label. |
| L05 | Product defect | The send handler throws a `TypeError`. Looks like a locator timeout. |
| L06 | Product defect | The early-payment discount takes 5p off instead of 5%. |
| A07 | Test issue | Renamed a response field (v2 contract); the test DTO still reads the old one. |
| A08 | Test issue | Moved an endpoint; the test client calls the old route. |
| A09 | Test issue | Made `currency` required on new invoices; the test client does not send it. 21 of 22 API tests go red. |
| A10 | Product defect | VAT now rounds half pennies down. |
| A11 | Product defect | Issuing an invoice returns 500. |
| A12 | Product defect | Invoices show as overdue on their due date. |
| A13 | Product defect | Negative quantities accepted "for credit notes" on every invoice. No triage rule covers it; the model must judge. |
| A14 | Environment | The FX sandbox is down for maintenance (503). |

## Running it

Needs the .NET 8 SDK, git, Python 3 and a Chromium that Microsoft.Playwright 1.63 can launch (`pwsh Ledgerly.UiTests/bin/Debug/net8.0/playwright.ps1 install chromium` after a build, or `PLAYWRIGHT_BROWSERS_PATH` pointing at an existing install).

```sh
pilot/run-pilot.sh                       # scripted model, no API key
pilot/run-pilot.sh --model "$TAH_MODEL"  # a live model: set TAH_API_KEY, TAH_MODEL and TAH_BASE_URL first
```

The script copies the pilot into a throwaway git repository and then:

1. **Healthy:** runs both suites on the healthy product (31 of 31 pass).
2. **Before:** merges all 14 planted pull requests into a release branch and runs both suites.
3. **Blast radius:** applies each planted change on its own to record which tests it breaks.
4. **Harness, run 1:** `tah eval` over all 14, starting with an empty memory.
5. **Harness, run 2:** the same again, with what run 1 learned.
6. **Adversarial check:** `tah fix` on A13 with a model that tries to hide the bug by changing what the test expects.
7. **After:** applies every verified patch from run 1 to the release branch and runs both suites again.
8. Writes `results/` and `results/pilot-report.html`.

It takes about 12 minutes on a 4-core cloud container with the scripted model, and about 15 with a live one.

## Reading the result honestly

With the scripted model, every model step was written in advance, including deliberately bad ones (editing product code, adding a sleep, changing an expected value, a wrong guess that the verifier rejects). Everything else is real: the product, the browser, `dotnet test`, the worktrees, triage, guardrails, verifier and memory. So the scripted run proves the harness's process and safety. How often a live model finds the right fix is a separate question, answered by running the same script with `--model`.

### Live model result (2026-11-30)

`results/` now holds a run with `claude-sonnet-5-5` through Anthropic's OpenAI-compatible endpoint; `results-scripted/` keeps the scripted run for comparison, and the report shows both side by side.

| | Live (claude-sonnet-5-5) | Scripted |
|---|---|---|
| Handled correctly | 14 / 14 | 14 / 14 |
| False fixes (bug hidden) | 0 | 0 |
| Test issues blamed on the product | 0 | 0 |
| Broken tests fixed and verified | 7 / 7, all on the first attempt | 7 / 7 |
| Model calls, run 1 / run 2 | 28 / 3 | 43 / 5 |
| Harness time, run 1 / run 2 | 5.0 / 5.5 min | 6 / 4 min |
| Release branch after fixes | 16 / 31 pass, other 15 all explained | 16 / 31 |

This is one live run; a rerun can differ. Run 2 replayed all 7 fixes from memory with no model call, but took slightly longer than run 1 because replay still re-verifies each fix (3 runs plus neighbours) and the machine timing varied.

**Keeping the answers away from the model.** Before the live run, the model could find the answer key: `failures/` (scripted replies, expected outcomes, planted patches) was in its workspace, and this README, which names each failure's answer, was in the pilot repository. Now the harness deletes `failures/` from each workspace after planting the failure, and `run-pilot.sh` leaves this README, `tools/` and earlier results out of the pilot repository. The model sees the code, the failing test, the PR description and its diff.

The manual-effort minutes in `failures/manifest.json` are estimates. The report lets the reader replace them with their own team's numbers.

## What the pilot changed in the harness

- **A guardrail gap, closed.** A13's scripted model tried to change `Is.EqualTo(HttpStatusCode.BadRequest)` to `HttpStatusCode.OK`, and the harness let the edit through: the expected-value guardrail only compared numbers and strings, and it ignored a change to one of several identical expectations in a file. A model that then claimed a fix would have had it verified, hiding the bug. The guardrail now treats named constants as expected values and counts repeats.
- `tah eval` writes per-case evidence (`cases/<id>/report.md`, `trace.json`, `fix.patch`).
- A planted failure can be of kind `environment`.
