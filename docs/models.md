# Reading the models

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

Start with the pass network. Circle positions describe where players typically released the ball. Link width describes frequency. Select a player or link for its counts. Filtering to starters can exclude passes to substitutes, so the pitch and full-team summary can have different totals. A tactical interpretation needs context from the match.

## Threat map (xT)

**Question:** How much did completed passes change the value of the ball’s location?

Training uses shots, goals, carries and completed passes from the first 30 date/ID-ordered matches of the 2022 World Cup. In each of the 96 zones, count shots and moves. Divide goals and moves to each destination by total shots plus moves. Start every cell at zero. Repeatedly add the direct scoring reward to the weighted values of possible destinations. Stop at a maximum change below `1e-6` or 50 iterations. Unobserved zones stay at zero.

The deployed model loads its reference weights. An incomplete pass scores zero. A completed pass gets destination value minus origin value, which can be negative. The view shows the surface, team sum, ranked players and up to ten top passes. Both comparison windows share a reference. The model cannot see defensive pressure or a runner creating space. Tests check signed values, carry propagation, zero-shot samples and nullable fields. [Implementation](../backend/app/models/possession_value/model.py) · [Tests](../backend/tests/test_possession_value.py)

## Build-up styles

**Question:** Which passing sequences in this selection have similar shapes?

Group by match, team and possession. Sort by sequence index. The minute window is applied first, so a possession can be clipped. Keep chains with at least three passes by default. The 15 inputs cover start/end coordinates, net forward gain, lateral drift, average lateral position, width, pass count, path length, directness, duration, passes per second, entry into the final third and share of progressive passes.

Standardize features to comparable scales. Fit K-means with seed 42 and ten initializations. Default `k=4`, capped at the number of distinct feature vectors. The example shown is the observed chain nearest its group center in scaled feature space. Independently fitted comparison windows can give different labels or group IDs.

**Naming rules in priority order**, using each group's unscaled mean features:

| First matching condition | Label |
| --- | --- |
| Net gain ≥30 and directness ≥0.65 | Direct counter |
| Net gain >0 and average y <80/3 | Left-wing progression |
| Net gain >0 and average y >160/3 | Right-wing progression |
| Average ending x <60 | Deep circulation |
| Otherwise | Patient central build-up |

The card gives share, average passes, net gain and entry percentage. A label describes geometry. “Direct counter” alone cannot establish a turnover or the opponent’s defensive shape. Tests cover empty chains, identical features, reduced cluster counts and real ordered examples. [Implementation](../backend/app/models/sequence_clustering/model.py) · [Tests](../backend/tests/test_sequence_clustering.py)

## Possession simulator

**Question:** Starting here, how often does a sampled passing chain reach the final third?

1. Use all passes for the selected match and team. Shuffle whole possessions with seed 42. For more than one chain, hold out the greater of one chain or one fifth rounded down. A single chain stays in training.
2. Count observed choices by pass-origin zone. An incomplete pass stops the chain. A completed pass ending in the final third is an entry. A final completed pass elsewhere stops. Otherwise move to the **next pass origin** to account for movement between passes.
3. Offer starting columns 0–7, rows 0–7. Rank supported starts by training starts, then available training passes, then zone. A zone can have training passes even if few possessions began there.
4. Sample an observed option at each step. Run 1,000 trials from a supported start with seed 42 and a cap of 30 steps. Reaching the cap or lacking a next option counts as unresolved. An unsupported start returns zero trials and null rates.
5. Show entry rate over all trials, unresolved share, training support, the first sampled path and observed entry rate among held-out possessions that **started in that cell**. A missing held-out rate means the denominator is zero.

Tests check disjoint possessions, outcome rules, coordinate bounds, seeded results and bounded loops. The comparison is within one match/team. It does not measure generalization to future matches. The example may stitch passes from different possessions. Off-ball runs, defenders and substitutions are outside this simulator's state. [Implementation](../backend/app/models/simulation/model.py) · [Tests](../backend/tests/test_simulation.py) · [Parameter runbook](runbooks/retrain-simulator-parameters.md)
