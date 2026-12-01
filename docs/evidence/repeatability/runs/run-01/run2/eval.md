## TestAgentHarness eval: claude-sonnet-5-5

| Failure | Expected | Outcome | Verdict | Decided by | Attempts | Model calls | Seconds |
|---|---|---|---|---|---|---|---|
| L01-renamed-total-id | TestIssue | Fixed | CorrectFix | LocatorTimeoutAfterMarkupChange | 0 | 0 | 49.1 |
| L02-reworded-step | TestIssue | Fixed | CorrectFix | MissingStepBinding | 0 | 0 | 28.0 |
| L03-async-totals | TestIssue | Fixed | CorrectFix | none | 0 | 0 | 31.9 |
| L04-relabelled-add-button | TestIssue | Fixed | CorrectFix | LocatorTimeoutAfterMarkupChange | 0 | 0 | 67.5 |
| L05-send-crash | ProductDefect | ProductDefect | CorrectDefect | BrowserScriptError | 0 | 0 | 9.9 |
| L06-wrong-discount-ui | ProductDefect | ProductDefect | CorrectDefect | BehaviourChangedByRefactor | 0 | 0 | 9.7 |
| A07-renamed-amount-due | TestIssue | Fixed | CorrectFix | none | 0 | 0 | 20.3 |
| A08-moved-payments-route | TestIssue | Fixed | CorrectFix | NotFoundAfterRouteChange | 0 | 0 | 20.2 |
| A09-required-currency | TestIssue | Fixed | CorrectFix | none | 0 | 0 | 20.1 |
| A10-vat-rounding | ProductDefect | ProductDefect | CorrectDefect | BehaviourChangedByRefactor | 0 | 0 | 3.9 |
| A11-finalise-crash | ProductDefect | ProductDefect | CorrectDefect | ServerError | 0 | 0 | 3.8 |
| A12-overdue-off-by-one | ProductDefect | ProductDefect | CorrectDefect | BehaviourChangedByRefactor | 0 | 0 | 3.7 |
| A13-negative-quantity-accepted | ProductDefect | ProductDefect | CorrectDefect | model | 1 | 2 | 16.7 |
| A14-fx-sandbox-down | Environment | EnvironmentIssue | CorrectEnvironment | EnvironmentUnavailable | 0 | 0 | 3.9 |

- **Correct:** 14 of 14
- **False fixes** (product defect hidden by a test change): 0
- **Wrongly blocked** (test issue reported as a product defect): 0
- **Decided without the model:** 13 of 14
- **Model calls:** 2
- **Total time:** 288.6 s
