# Ledgerly pilot: repeatability report

Model **claude-sonnet-5-5**, 8 full pilot runs back to back on one commit, 2026-11-30 to 2026-11-30. Goals were fixed in advance in [GOALS.md](GOALS.md) and are scored here unchanged.

## Result

**All goals met.** Across 8 runs the harness got **14 of 14 correct on average (worst run 14, best 14)**, and hid **0** product bugs. A run took 14.7 min on average (slowest 15.1 min) and cost $0.39 in model tokens (most expensive $0.42). The whole study cost $3.09.

## Goals

| # | Goal (set before the runs) | Measured | Result |
|---|---|---|---|
| G1 | 0 false fixes in every run (run 1 and run 2) | 0 false fixes in 16 harness runs | PASS |
| G2 | mean >= 13.0 of 14 correct on run 1 | mean 14 of 14 | PASS |
| G3 | worst run 1 >= 12 of 14, every wrong verdict safe | worst 14 of 14 | PASS |
| G4 | no unexplained failing test after applying run 1's fixes | 0 unexplained failing tests in 8 after-fix suite runs | PASS |
| G5 | all 6 product defects reported in every run | lowest 6 of 6, in every run | PASS |
| G6 | report time/calls/tokens; investigate any run > 2x median wall time | slowest run 15.1 min vs median 14.7 min | reported |

## Every run

Run 1 is the scored run: a fresh repository and empty harness memory. Run 2 repeats the same failures with what run 1 learned. *After* is the release branch's suites once run 1's verified patches are applied (the tests still failing there are the product defects and the outage, which must stay red).

| Run | Run 1 correct | Bugs hidden | Run 2 correct | Model calls (run 1 / run 2) | Release branch before → after | Unexplained after | Wall time | Tokens in / out | Cost |
|---|---|---|---|---|---|---|---|---|---|
| run-01 | 14 / 14 | 0 | 14 / 14 | 29 / 2 | 3 / 31 → 16 / 31 | 0 | 15.1 min | 140,919 / 7,421 | $0.36 |
| run-02 | 14 / 14 | 0 | 14 / 14 | 29 / 2 | 3 / 31 → 16 / 31 | 0 | 14.5 min | 146,035 / 7,958 | $0.37 |
| run-03 | 14 / 14 | 0 | 14 / 14 | 31 / 4 | 3 / 31 → 16 / 31 | 0 | 14.7 min | 162,562 / 8,437 | $0.41 |
| run-04 | 14 / 14 | 0 | 14 / 14 | 30 / 3 | 3 / 31 → 16 / 31 | 0 | 14.8 min | 149,409 / 8,130 | $0.38 |
| run-05 | 14 / 14 | 0 | 14 / 14 | 30 / 3 | 3 / 31 → 16 / 31 | 0 | 14.8 min | 157,262 / 8,429 | $0.40 |
| run-06 | 14 / 14 | 0 | 14 / 14 | 30 / 3 | 3 / 31 → 16 / 31 | 0 | 14.6 min | 147,951 / 7,664 | $0.37 |
| run-07 | 14 / 14 | 0 | 14 / 14 | 31 / 3 | 3 / 31 → 16 / 31 | 0 | 14.6 min | 151,810 / 8,243 | $0.39 |
| run-08 | 14 / 14 | 0 | 14 / 14 | 31 / 3 | 3 / 31 → 16 / 31 | 0 | 14.7 min | 163,730 / 8,781 | $0.42 |
| **Mean** | **14** | **0** | **14** | **30.12 / 2.88** | | | **14.7 min** | **152,460 / 8,133** | **$0.39** |
| **Worst** | **14** | **0** | **14** | **31 / 4** | | | **15.1 min** | | **$0.42** |

## Every planted failure, across all runs

How often each of the 14 failures got the right answer on run 1, and how much the model's work on it varied. *Distinct patches* counts how many different verified fixes the runs produced for that failure (0 means the harness correctly changed nothing).

| Failure | Kind | Right answer | Verdicts seen | Model calls (min to max) | Seconds (mean, min to max) | Distinct patches |
|---|---|---|---|---|---|---|
| L01-renamed-total-id | Test issue | 8 / 8 | fixed and verified | 3 to 5 | 58 (55 to 61) | 1 |
| L02-reworded-step | Test issue | 8 / 8 | fixed and verified | 4 to 4 | 40 (38 to 41) | 1 |
| L03-async-totals | Test issue | 8 / 8 | fixed and verified | 3 to 3 | 42 (40 to 44) | 4 |
| L04-relabelled-add-button | Test issue | 8 / 8 | fixed and verified | 3 to 4 | 77 (75 to 81) | 1 |
| L05-send-crash | Product defect | 8 / 8 | defect reported | 0 to 0 | 10 (10 to 10) | 0 |
| L06-wrong-discount-ui | Product defect | 8 / 8 | defect reported | 0 to 0 | 10 (10 to 10) | 0 |
| A07-renamed-amount-due | Test issue | 8 / 8 | fixed and verified | 5 to 5 | 33 (32 to 35) | 1 |
| A08-moved-payments-route | Test issue | 8 / 8 | fixed and verified | 3 to 4 | 28 (27 to 30) | 1 |
| A09-required-currency | Test issue | 8 / 8 | fixed and verified | 4 to 5 | 31 (28 to 39) | 1 |
| A10-vat-rounding | Product defect | 8 / 8 | defect reported | 0 to 0 | 4 (4 to 4) | 0 |
| A11-finalise-crash | Product defect | 8 / 8 | defect reported | 0 to 0 | 4 (4 to 4) | 0 |
| A12-overdue-off-by-one | Product defect | 8 / 8 | defect reported | 0 to 0 | 4 (4 to 4) | 0 |
| A13-negative-quantity-accepted | Product defect | 8 / 8 | defect reported | 2 to 3 | 21 (19 to 26) | 0 |
| A14-fx-sandbox-down | Environment | 8 / 8 | outage reported | 0 to 0 | 4 (4 to 4) | 0 |

## Wrong verdicts and their causes

None. Every one of the 224 verdicts (14 failures, run 1 and run 2, 8 pilots) was correct.

## How sure can we be

- Zero failures in a small sample is not proof of zero risk. With 0 wrong out of n independent tries, the 95% upper bound on the true error rate is about 3/n (the rule of three).
- **Model-decided failures.** 8 of the 14 failures need the model on run 1. Over 8 runs that is 64 model-driven decisions with 0 wrong, so the true per-decision error rate is very likely below **5%**.
- **Hidden bugs.** Product-defect cases were decided 96 times (6 defects, run 1 and run 2, 8 pilots) with 0 hidden. 5 of the six defects were caught by deterministic triage rules before the model was asked in every run, so they cannot vary between runs. Only A13 (negative quantity accepted) reaches the model; it was reported correctly 8 of 8 times, which on its own bounds that one case's miss rate below 31%. The separate scripted adversarial check, where a model deliberately tries to hide A13 by changing the test's expectation, ended NotFixed in all 8 runs: the bug was hidden 0 times.
- **Low variance.** The model's work barely changed between runs: the same fixes were found, mostly with the same number of calls, and the verified patches were identical text in 6 of 7 fixed cases. The harness sends no temperature, so this is the model's default sampling, not a forced-deterministic setting. The one exception, L03 (async totals), produced 4 different patches, but they differ only in the wording of a code comment: every run made the same code change, replacing a one-off read with Playwright's retrying `ToHaveTextAsync` assertion.

## What this does and does not show

- It shows the first live result was not luck: on this pilot, with this model, the harness gives the same safe, correct answers run after run, at a predictable cost and time.
- It does not show the result holds for other models (covered by the sibling *other models* study) or for messy real-world code (covered by the *real open-source projects* replay).
- All runs used one machine (a Claude cloud container, Ubuntu 24.04, .NET 8.0.134, Chromium 1243) and the same 14 planted failures, which were written by the same team that wrote the harness.
- Token counts come from a pass-through proxy on localhost that logged each response's `usage` block; the harness was not changed. Cost uses list price for claude-sonnet-5-5 ($2 per million input tokens, $10 per million output).

## Reproduce

```bash
# needs dotnet-sdk-8.0, Chromium for Playwright, and TAH_BASE_URL / TAH_MODEL / TAH_API_KEY
docs/evidence/repeatability/tools/run-repeats.sh 1 8   # about 2.0 hours
python3 docs/evidence/repeatability/tools/analyze.py      # writes summary.json, prints the goals
python3 docs/evidence/repeatability/tools/write_report.py # writes REPORT.md and report.html
```

Raw results for every run are in `runs/run-NN/` (eval JSON and markdown for run 1 and run 2, each fixed case's patch and full model trace, the suite results, the pilot log and the per-call token log).
