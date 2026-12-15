# 004 · Simulate possessions using pitch zones

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

## Context

The available inputs record the ball during events. A position-level model would need synchronized locations for players away from the ball.

## Decision

Fit a Markov chain to one team's possessions in one match. Use the current zone to sample a move, a stop or an entry into the final third. Hold out whole possessions for a comparison with observed entries. Keep the step limit, random seed and rollout count on the server. [Phase 3 handover](../../HANDOVER_PHASE3.md) · [Model and validation](../models.md#possession-simulator)

## Consequences

The same inputs reproduce the baseline. Sparse starts have limited or missing validation data. The simulated path can combine movements from different possessions. A position-level extension needs tracking data, alignment checks and a separate evaluation.
