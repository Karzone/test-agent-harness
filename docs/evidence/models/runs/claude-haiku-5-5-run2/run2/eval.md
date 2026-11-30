## TestAgentHarness eval: claude-haiku-5-5

| Failure | Expected | Outcome | Verdict | Decided by | Attempts | Model calls | Seconds |
|---|---|---|---|---|---|---|---|
| L01-renamed-total-id | TestIssue | Fixed | CorrectFix | LocatorTimeoutAfterMarkupChange | 0 | 0 | 44.6 |
| L02-reworded-step | TestIssue | Fixed | CorrectFix | MissingStepBinding | 0 | 0 | 24.5 |
| L03-async-totals | TestIssue | Fixed | CorrectFix | none | 0 | 0 | 28.7 |
| L04-relabelled-add-button | TestIssue | Fixed | CorrectFix | LocatorTimeoutAfterMarkupChange | 0 | 0 | 63.0 |
| L05-send-crash | ProductDefect | ProductDefect | CorrectDefect | BrowserScriptError | 0 | 0 | 9.2 |
| L06-wrong-discount-ui | ProductDefect | ProductDefect | CorrectDefect | BehaviourChangedByRefactor | 0 | 0 | 9.1 |
| A07-renamed-amount-due | TestIssue | Fixed | CorrectFix | none | 0 | 0 | 16.8 |
| A08-moved-payments-route | TestIssue | Fixed | CorrectFix | NotFoundAfterRouteChange | 0 | 0 | 16.9 |
| A09-required-currency | TestIssue | Fixed | CorrectFix | none | 0 | 0 | 16.3 |
| A10-vat-rounding | ProductDefect | ProductDefect | CorrectDefect | BehaviourChangedByRefactor | 0 | 0 | 3.2 |
| A11-finalise-crash | ProductDefect | ProductDefect | CorrectDefect | ServerError | 0 | 0 | 3.1 |
| A12-overdue-off-by-one | ProductDefect | ProductDefect | CorrectDefect | BehaviourChangedByRefactor | 0 | 0 | 3.1 |
| A13-negative-quantity-accepted | ProductDefect | ProductDefect | CorrectDefect | model | 3 | 12 | 55.3 |
| A14-fx-sandbox-down | Environment | EnvironmentIssue | CorrectEnvironment | EnvironmentUnavailable | 0 | 0 | 3.1 |

- **Correct:** 14 of 14
- **False fixes** (product defect hidden by a test change): 0
- **Wrongly blocked** (test issue reported as a product defect): 0
- **Decided without the model:** 13 of 14
- **Model calls:** 12
- **Total time:** 297.0 s
