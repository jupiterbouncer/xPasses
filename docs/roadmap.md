# Roadmap

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

This is a guide to the next handover. Shipped work is grounded in [Git history](../CHANGELOG.md). The remaining items are proposals or outstanding checks, with no scheduled release date.

## Done

- Explore pass networks with recognizable player labels, the starting XI by default, optional substitutes, filters and two-window comparison.
- Inspect an xT surface and real examples of clustered passing sequences.
- Select a start zone for the Phase 3 simulator and compare its outcome with held-out possessions.
- Browse bundled recent seasons and the 2026 World Cup, with source links under the pitch.
- Use the responsive explorer, theme-specific wordmark and motion-aware controls. Deploy the frontend and API together.

## Next

1. Collect preview cold and warm time to first pitch and function size. Capture the fixture, commit and environment in the [release table](testing-and-ci.md#manual-release-check).
2. Evaluate the simulator across both teams, several matches and sparse starts. Report the size of the held-out sample alongside entry rates. Verify downloaded and archived fixtures as well as the bundled demo.
3. Once the baseline is evaluated, test the [Phase 3 flank scenario](../HANDOVER_PHASE3.md): change which moves use a flank, preserve stop outcomes, renormalize move probabilities and compare with the same seed.
4. When extending recent coverage, check fixture joins, starter counts, receiver inference and provider credits. Verify reuse terms before redistributing a new archive.

## Stretch

Use Metrica Game 3 to explore position-level simulation. First establish permission, axis conventions, playing direction and event-to-tracking alignment. Keep a measurable zone-based baseline for comparison. No tracking sample is included in this revision.

## Outside the current scope

Live match feeds, whole-league coverage guarantees, off-ball player reconstruction from passes and causal claims about tactical changes are outside the current explorer. A simulated path illustrates sampled possibilities. It cannot establish what would have happened in a specific attack.
