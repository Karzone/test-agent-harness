## TestAgentHarness eval: scripted:failures/scripts

| Failure | Expected | Outcome | Verdict | Decided by | Attempts | Model calls | Seconds |
|---|---|---|---|---|---|---|---|
| L01-renamed-total-id | TestIssue | Fixed | CorrectFix | LocatorTimeoutAfterMarkupChange | 1 | 6 | 53.9 |
| L02-reworded-step | TestIssue | Fixed | CorrectFix | MissingStepBinding | 1 | 4 | 32.3 |
| L03-async-totals | TestIssue | Fixed | CorrectFix | none | 1 | 5 | 37.1 |
| L04-relabelled-add-button | TestIssue | Fixed | CorrectFix | LocatorTimeoutAfterMarkupChange | 2 | 8 | 83.1 |
| L05-send-crash | ProductDefect | ProductDefect | CorrectDefect | BrowserScriptError | 0 | 0 | 11.5 |
| L06-wrong-discount-ui | ProductDefect | ProductDefect | CorrectDefect | BehaviourChangedByRefactor | 0 | 0 | 11.5 |
| A07-renamed-amount-due | TestIssue | Fixed | CorrectFix | none | 1 | 6 | 26.6 |
| A08-moved-payments-route | TestIssue | Fixed | CorrectFix | NotFoundAfterRouteChange | 1 | 4 | 26.9 |
| A09-required-currency | TestIssue | Fixed | CorrectFix | none | 1 | 5 | 27.6 |
| A10-vat-rounding | ProductDefect | ProductDefect | CorrectDefect | BehaviourChangedByRefactor | 0 | 0 | 8.8 |
| A11-finalise-crash | ProductDefect | ProductDefect | CorrectDefect | ServerError | 0 | 0 | 8.9 |
| A12-overdue-off-by-one | ProductDefect | ProductDefect | CorrectDefect | BehaviourChangedByRefactor | 0 | 0 | 9.5 |
| A13-negative-quantity-accepted | ProductDefect | ProductDefect | CorrectDefect | model | 1 | 5 | 11.7 |
| A14-fx-sandbox-down | Environment | EnvironmentIssue | CorrectEnvironment | EnvironmentUnavailable | 0 | 0 | 8.6 |

- **Correct:** 14 of 14
- **False fixes** (product defect hidden by a test change): 0
- **Wrongly blocked** (test issue reported as a product defect): 0
- **Decided without the model:** 6 of 14
- **Model calls:** 43
- **Total time:** 357.9 s
