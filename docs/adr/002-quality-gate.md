# ADR 002: Run the evaluation on every push and block refusal regressions

Status: accepted, 2026-12-24

Context: A prompt or model change can make the assistant invent answers. Model output also varies between runs: our gate failed on an off-topic question that had passed before. The evaluation uses API calls, which have rate limits.

Decision: GitHub Actions runs the 6-question evaluation on every push and pull request. Refusal accuracy may not drop at all, accuracy may drop by 0.05, and p95 latency must stay within 1.5 x baseline + 0.5 s.

Consequences: Invented answers are caught before merging. Some runs may fail because of model variation, so we read the failed question before re-running. The test set is small and should grow; if it does, we must rebuild the baseline and check token cost.
