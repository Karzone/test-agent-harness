**What it shows**

- The harness's main promise, never hide a product bug, held on three models that differ about 40 times in price. No pass on any model produced a false fix.
- Accuracy does depend on the model, but only on the hard judgement call. Opus and Sonnet were right every time. Haiku was wrong on A13 in some passes. Every miss was the safe kind: the failure was left for a person, not hidden.
- The memory works the same way on every model. In run 2 the seven test fixes were replayed from memory with 0 model calls on all three models.
- Haiku costs about 4% of Opus per pilot run, so a team could run it first and send only the hard cases to a larger model.

**What it does not show**

- **One product, 14 planted failures.** These are realistic, but they were written for the pilot. Real projects are messier. The open-source replay (a separate thread) tests that.
- **Six of the 14 failures never reach a model.** The triage rules decide them, so they cannot vary between models. Only eight decisions per pass test the model.
- **Small samples.** Three pilot runs per model for Opus and Haiku, one for Sonnet (plus the earlier PR #2 run). Six passes cannot measure a rare failure rate. They show that nothing went badly wrong in these runs.
- **Claude models only.** No GPT, Gemini or open-weight model was run. The harness talks to any OpenAI-compatible endpoint, so this needs only another key.
- **Run 2 traces are not saved.** The pilot keeps per-attempt traces for run 1 only, so the Haiku A13 story is told from the three run-1 traces. Run 2 scores come from `eval.json`.
- **Timing is approximate.** One Opus run and one Haiku run ran side by side on a 4-core container, so their wall-clock times include contention. Sonnet ran alone. Treat the time column as rough.
- **Default model settings.** The harness sends no effort or thinking settings, so each model ran at its API default.
