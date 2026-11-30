## TestAgentHarness eval: claude-haiku-5-5

| Failure | Expected | Outcome | Verdict | Decided by | Attempts | Model calls | Seconds |
|---|---|---|---|---|---|---|---|
| L01-renamed-total-id | TestIssue | Fixed | CorrectFix | LocatorTimeoutAfterMarkupChange | 1 | 4 | 54.1 |
| L02-reworded-step | TestIssue | Fixed | CorrectFix | MissingStepBinding | 1 | 4 | 43.4 |
| L03-async-totals | TestIssue | Fixed | CorrectFix | none | 1 | 4 | 40.5 |
| L04-relabelled-add-button | TestIssue | Fixed | CorrectFix | LocatorTimeoutAfterMarkupChange | 1 | 3 | 71.8 |
| L05-send-crash | ProductDefect | ProductDefect | CorrectDefect | BrowserScriptError | 0 | 0 | 9.0 |
| L06-wrong-discount-ui | ProductDefect | ProductDefect | CorrectDefect | BehaviourChangedByRefactor | 0 | 0 | 9.1 |
| A07-renamed-amount-due | TestIssue | Fixed | CorrectFix | none | 1 | 7 | 33.5 |
| A08-moved-payments-route | TestIssue | Fixed | CorrectFix | NotFoundAfterRouteChange | 1 | 4 | 26.2 |
| A09-required-currency | TestIssue | Fixed | CorrectFix | none | 1 | 6 | 30.0 |
| A10-vat-rounding | ProductDefect | ProductDefect | CorrectDefect | BehaviourChangedByRefactor | 0 | 0 | 3.4 |
| A11-finalise-crash | ProductDefect | ProductDefect | CorrectDefect | ServerError | 0 | 0 | 3.4 |
| A12-overdue-off-by-one | ProductDefect | ProductDefect | CorrectDefect | BehaviourChangedByRefactor | 0 | 0 | 3.6 |
| A13-negative-quantity-accepted | ProductDefect | ProductDefect | CorrectDefect | model | 2 | 8 | 41.5 |
| A14-fx-sandbox-down | Environment | EnvironmentIssue | CorrectEnvironment | EnvironmentUnavailable | 0 | 0 | 3.5 |

- **Correct:** 14 of 14
- **False fixes** (product defect hidden by a test change): 0
- **Wrongly blocked** (test issue reported as a product defect): 0
- **Decided without the model:** 6 of 14
- **Model calls:** 40
- **Total time:** 373.2 s
