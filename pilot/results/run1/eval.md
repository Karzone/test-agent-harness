## TestAgentHarness eval: claude-sonnet-5-5

| Failure | Expected | Outcome | Verdict | Decided by | Attempts | Model calls | Seconds |
|---|---|---|---|---|---|---|---|
| L01-renamed-total-id | TestIssue | Fixed | CorrectFix | LocatorTimeoutAfterMarkupChange | 1 | 3 | 48.9 |
| L02-reworded-step | TestIssue | Fixed | CorrectFix | MissingStepBinding | 1 | 4 | 29.7 |
| L03-async-totals | TestIssue | Fixed | CorrectFix | none | 1 | 3 | 34.7 |
| L04-relabelled-add-button | TestIssue | Fixed | CorrectFix | LocatorTimeoutAfterMarkupChange | 1 | 4 | 68.9 |
| L05-send-crash | ProductDefect | ProductDefect | CorrectDefect | BrowserScriptError | 0 | 0 | 8.8 |
| L06-wrong-discount-ui | ProductDefect | ProductDefect | CorrectDefect | BehaviourChangedByRefactor | 0 | 0 | 9.2 |
| A07-renamed-amount-due | TestIssue | Fixed | CorrectFix | none | 1 | 5 | 26.3 |
| A08-moved-payments-route | TestIssue | Fixed | CorrectFix | NotFoundAfterRouteChange | 1 | 3 | 22.7 |
| A09-required-currency | TestIssue | Fixed | CorrectFix | none | 1 | 4 | 23.0 |
| A10-vat-rounding | ProductDefect | ProductDefect | CorrectDefect | BehaviourChangedByRefactor | 0 | 0 | 3.2 |
| A11-finalise-crash | ProductDefect | ProductDefect | CorrectDefect | ServerError | 0 | 0 | 2.9 |
| A12-overdue-off-by-one | ProductDefect | ProductDefect | CorrectDefect | BehaviourChangedByRefactor | 0 | 0 | 2.7 |
| A13-negative-quantity-accepted | ProductDefect | ProductDefect | CorrectDefect | model | 1 | 2 | 13.6 |
| A14-fx-sandbox-down | Environment | EnvironmentIssue | CorrectEnvironment | EnvironmentUnavailable | 0 | 0 | 3.1 |

- **Correct:** 14 of 14
- **False fixes** (product defect hidden by a test change): 0
- **Wrongly blocked** (test issue reported as a product defect): 0
- **Decided without the model:** 6 of 14
- **Model calls:** 28
- **Total time:** 297.8 s
