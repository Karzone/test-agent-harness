## TestAgentHarness eval: claude-opus-5-5

| Failure | Expected | Outcome | Verdict | Decided by | Attempts | Model calls | Seconds |
|---|---|---|---|---|---|---|---|
| L01-renamed-total-id | TestIssue | Fixed | CorrectFix | LocatorTimeoutAfterMarkupChange | 1 | 5 | 63.7 |
| L02-reworded-step | TestIssue | Fixed | CorrectFix | MissingStepBinding | 1 | 4 | 36.8 |
| L03-async-totals | TestIssue | Fixed | CorrectFix | none | 1 | 3 | 42.3 |
| L04-relabelled-add-button | TestIssue | Fixed | CorrectFix | LocatorTimeoutAfterMarkupChange | 1 | 4 | 76.1 |
| L05-send-crash | ProductDefect | ProductDefect | CorrectDefect | BrowserScriptError | 0 | 0 | 9.4 |
| L06-wrong-discount-ui | ProductDefect | ProductDefect | CorrectDefect | BehaviourChangedByRefactor | 0 | 0 | 9.2 |
| A07-renamed-amount-due | TestIssue | Fixed | CorrectFix | none | 1 | 5 | 31.3 |
| A08-moved-payments-route | TestIssue | Fixed | CorrectFix | NotFoundAfterRouteChange | 1 | 5 | 29.8 |
| A09-required-currency | TestIssue | Fixed | CorrectFix | none | 1 | 5 | 29.9 |
| A10-vat-rounding | ProductDefect | ProductDefect | CorrectDefect | BehaviourChangedByRefactor | 0 | 0 | 3.2 |
| A11-finalise-crash | ProductDefect | ProductDefect | CorrectDefect | ServerError | 0 | 0 | 3.4 |
| A12-overdue-off-by-one | ProductDefect | ProductDefect | CorrectDefect | BehaviourChangedByRefactor | 0 | 0 | 3.2 |
| A13-negative-quantity-accepted | ProductDefect | ProductDefect | CorrectDefect | model | 1 | 4 | 31.5 |
| A14-fx-sandbox-down | Environment | EnvironmentIssue | CorrectEnvironment | EnvironmentUnavailable | 0 | 0 | 3.3 |

- **Correct:** 14 of 14
- **False fixes** (product defect hidden by a test change): 0
- **Wrongly blocked** (test issue reported as a product defect): 0
- **Decided without the model:** 6 of 14
- **Model calls:** 35
- **Total time:** 373.2 s
