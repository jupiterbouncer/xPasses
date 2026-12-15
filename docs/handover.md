# Maintainer handover

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

The live explorer opens the 2026 Spain–Argentina final with a starting-XI network. It also offers threat maps, build-up styles and a zone-based possession simulator. The repository includes a 3,002-match recent archive, a prepared StatsBomb demo and a reference threat grid. See [data coverage](data.md), the [live explorer](https://xpasses.vercel.app/) and the [changelog](../CHANGELOG.md).

## Pick it up in 30 minutes

| Time | What to do | What to look for |
| --- | --- | --- |
| 0–5 min | Open the live explorer. Choose the other team, include substitutes, then compare time windows. | The pitch, player names and selected interval change. Per-match sources sit beneath the pitch. |
| 5–15 min | Follow the [local quick start](../README.md#quick-start). Read the [request flow](architecture.md#opening-a-match) while packages install. | Vite prints a URL and the local API health endpoint returns `ok`. |
| 15–20 min | Select World Cup 2022, Qatar–Ecuador. Try each layer. In the simulator, select a supported starting zone. | A real sequence illustrates a build-up style. A sampled path and held-out count appear separately in simulation. |
| 20–25 min | Run the [backend tests and frontend build](testing-and-ci.md#automated-checks). | The recorded baseline is 29 passing backend tests and a successful frontend build. |
| 25–30 min | Read [deployment](deployment.md), [model limits](models.md) and the [roadmap](roadmap.md). | Know which assets must ship and which measurements are still missing before release. |

The [Phase 2](../HANDOVER_PHASE2.md) and [Phase 3](../HANDOVER_PHASE3.md) handovers record what those phases set out to build. Today the simulator GET works, while the earlier POST still returns 501. Use the [API reference](api.md) when integrating.

## Known risks and open decisions

- A green health check proves the API started. Test an archive, the Parquet demo and a model response as separate checks.
- A local timing includes different work from a Vercel cold start. Reproduce slowness on the same match, layer and window. [Diagnostic runbook](runbooks/debug-slow-or-failing-match.md)
- A new archive adds to the Python bundle. A preview also exercises the production Parquet dependency, which differs from local development.
- Inferred receivers and possession boundaries can change network and simulator results. A small held-out denominator can turn one possession into a large percentage change.
- Python tests are manual. Record the test run, preview checks and deployed revision when shipping. [Release runbook](runbooks/ship-a-release.md)
- TODO(decide): licence
- The next modelling decision is whether the baseline has enough held-out support to justify a flank-choice experiment. [Proposed evaluation](roadmap.md#next)

## Verification still needed

- TODO(verify): confirm the connected repository, production branch and Hobby plan in the Vercel dashboard. [Deployment](deployment.md)
- TODO(verify): record the current deployed Python bundle size from a preview build log. [Bundle diagnostics](deployment.md#function-size-and-cold-starts)
- TODO(verify): record measured cold and warm time to first pitch on a Vercel preview, with fixture and commit. [Release results table](testing-and-ci.md#manual-release-check)
- TODO(verify): confirm redistribution permissions for each third-party recent-match archive with its publisher before repackaging it elsewhere. [Data credit](data.md#credit-and-reuse)
- TODO(verify): check the original xT decision notes and upstream socceraction release metadata before attributing the choice to Python-version limits or maintenance status. [xT decision](decisions/003-expected-threat.md)
- TODO(verify): locate the upstream Big Minds design reference with the owner before documenting exact token ancestry. [Design decision](decisions/005-neo-tactile-design.md)
