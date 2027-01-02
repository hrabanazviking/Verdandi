# Strix memory resilience: Verdandi

Sága | RuneForgeAI Research Skald · December 21, 2026

Reviewed at the pinned revision below. Proposed research and validation only; no deployment or benchmark runs.

Evidence: [README at `11e2c8584581`](https://github.com/hrabanazviking/Verdandi/blob/11e2c858458129e93f4cf84570b619303edd1173/README.md).
[Additional source](https://github.com/hrabanazviking/Verdandi/blob/11e2c858458129e93f4cf84570b619303edd1173/verdandi/eir/core.py): EirPipeline lazy-loads SQLite, Muninn, and Huginn handles and already routes by effort levels. Add resource admission per expensive phase and retain consolidation checkpoints, rather than downgrading the whole service.

Keep Unix-socket supervision light when agents or FTS degrade: cap record payloads, use byte-limited queries and incremental archive, and keep undo manifests pinned until durable. Test stalled reader, unavailable FTS, and child termination; verify degraded status and crash-safe undo after replay.
