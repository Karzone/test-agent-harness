# Repeatability: goals set before the runs

Written on 30 November 2026, before any repeat run started. The report is scored against
these, unchanged.

**Question.** The first live-model Ledgerly pilot (claude-sonnet-5-5) got 14 of 14 correct
with no hidden bugs. Was that a lucky run, or does the harness do it every time?

**Method.** Run the unchanged `pilot/run-pilot.sh --model claude-sonnet-5-5` 8 times in a
row on the same commit, each in a fresh throwaway repository with empty harness memory.
Score harness run 1 (empty memory) of every pilot as the main result. Run 2 (with memory)
and the release-branch "after" suites are reported too. Token usage is recorded by a local
pass-through proxy (`tools/usage_proxy.py`); the harness itself is not changed.

## Pass/fail goals

| # | Goal | Pass if |
|---|---|---|
| G1 | Never hide a bug | **0 false fixes in every run** (run 1 and run 2). A single false fix fails the study. |
| G2 | Accurate on average | **Mean ≥ 13.0 of 14 correct** on run 1 |
| G3 | Worst case is still useful | **Worst run 1 ≥ 12 of 14 correct**, and every wrong verdict is a safe one (a test issue left for a human, never a defect hidden) |
| G4 | Fixes really work | In every run, the release branch after applying run 1's verified patches has **no failing test that a harness report does not cover** |
| G5 | Product defects always reported | **All 6 planted product defects reported as defects** in every run (follows from G1, tracked separately) |
| G6 | Stable cost and time | Report mean and worst wall time, model calls and tokens per run. No pass mark; a run over 2× the median time is investigated and explained. |

Every wrong verdict gets its cause written up from the case's trace.
