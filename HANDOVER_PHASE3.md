# Phase 3 — Possession simulator

## First release

For a selected team and starting zone outside the final third, estimate how often a passing chain reaches the final third before the chain ends. Show the estimate alongside observed outcomes and sample sizes. Start with Qatar–Ecuador, match `3857286`, which already ships with the app.

The pass map’s starting-XI switch is a display filter for the network. Fit the initial simulator on all participating players for the selected team.

## Observation and simulation

1. Use the existing normalized passes and 12 × 8 pitch grid. Group by match, team and possession ID, then sort by sequence index. Start at the first pass origin and keep the observed chain intact. If a later release adds a time window, select by chain start time.
2. Treat a completed pass ending at x ≥ 80 as success. Treat an incomplete pass or a chain ending short of the final third as a stop. A chain stop can also mean a shot, foul or period ending. The pass-only data supports a claim about final-third entry by pass.
3. Count outcomes for each origin zone. Each pass contributes one of entry, stop or a completed move to a destination zone. A last completed pass short of the final third contributes a stop. Where successive passes have different end and start zones, use the next pass origin as the state for the next step. Preserve observed endpoints separately for drawing.
4. Sample from those counts with a seeded generator and a fixed rollout budget. Return a separate count for paths that hit the step limit or reach a zone without training data. Report the estimated entry fraction with its denominator and the unresolved fraction. A zone without training observations returns an insufficient-data result.
5. Split training and evaluation by whole possession using a fixed seed. For the selected start zone, show observed entries and total held-out chains, plus the count of training chains that started there. With no held-out examples, omit the observed rate. Evaluate on multiple matches before interpreting discrepancies as tactical effects.

## API and interface

Implement the existing `PossessionSimulationModel` in `backend/app/models/simulation/model.py`. Replace the GET placeholder for `/api/models/simulation` with a typed response. Proposed request:

```text
GET /api/models/simulation?match_id=3857286&team=Qatar&start_col=4&start_row=3
```

Validate the coordinates against the grid and exclude cells already in the final third. Return match, team, start zone, training support, rollout budget, seed, entry/stop/unresolved counts, held-out counts and an example trajectory from the sampled paths. Keep simulation limits on the server so the endpoint is suitable for the Vercel function.

Use the shared pitch overlay to select a zone and draw one example. Label the path as simulated. Make clear that held-out counts describe chains starting in the selected cell. Offer occupied starting zones for sparse matches. Ship the single-window view first.

## Acceptance

- Synthetic chains with only successful entries give 100% and chains with only stops give 0%. Empty zones and repeated-zone loops return explicit outcomes. The same input and seed reproduce the same counts.
- Verify disjoint possession IDs across the split, reconcile counts to the rollout budget, and compute the observed fraction directly from held-out chains.
- On the bundled Qatar–Ecuador match, select a supported cell, inspect the example and switch teams. Repeat on one downloaded match and measure response time on the Vercel preview.

Once the baseline is evaluated, add one scenario that changes the probability of choosing a flank while preserving stop outcomes and renormalizing the available moves. Compare it with the baseline under the same seed. Pressing and position changes need additional assumptions and separate validation.
