# Documentation index

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

New to xPasses? Open the [project overview](../README.md) for the live explorer, then use the glossary while reading a pitch. Returning maintainers can start with the 30-minute handover.

## Guides

| Page | Who it is for and what it answers |
| --- | --- |
| [Project overview](../README.md) | Visitors — what xPasses shows, where to try it and how to start locally |
| [Glossary](glossary.md) | Everyone — football, modelling and engineering terms used here |
| [Architecture](architecture.md) | Contributors — how opening a match connects the browser, API, cache and upstream data |
| [Development](development.md) | Contributors — install tools, start the app and diagnose local failures |
| [HTTP API](api.md) | API users — methods, parameters, responses and errors for each route |
| [Data](data.md) | Analysts and contributors — providers, pass fields, coordinates, coverage and attribution |
| [Models](models.md) | Readers and analysts — how to interpret threat, build-up styles and simulated entries |
| [Design system](design-system.md) | Designers and frontend contributors — tokens, pitch visuals, interaction and assets |
| [Testing and CI](testing-and-ci.md) | Contributors and release owners — automated checks and a manual results table |
| [Deployment](deployment.md) | Release owners — set up Vercel, diagnose bundle size and roll back |
| [Roadmap](roadmap.md) | Everyone — shipped work, next checks and longer-term ideas |
| [Maintainer handover](handover.md) | Returning maintainers — first 30 minutes, risks, open decisions and verification list |
| [Contributing](../CONTRIBUTING.md) | Contributors — propose, test and submit a change |
| [Changelog](../CHANGELOG.md) | Everyone — user-visible milestones and the commits that introduced them |

## Task runbooks

| Page | Who it is for and what it covers |
| --- | --- |
| [Add a bundled match](runbooks/add-a-match.md) | Data maintainers — stage a StatsBomb fixture and verify it offline |
| [Regenerate precomputed data](runbooks/regenerate-precomputed-data.md) | Model maintainers — reproduce the reference xT surface and inspect the difference |
| [Refit simulator parameters](runbooks/retrain-simulator-parameters.md) | Model maintainers — capture a baseline and validate a parameter change |
| [Diagnose a slow or failing match](runbooks/debug-slow-or-failing-match.md) | Support and developers — isolate startup, transfer, provider and model delays |
| [Ship a release](runbooks/ship-a-release.md) | Release owners — run checks, verify preview, promote and recover |
| [Update dependencies](runbooks/update-dependencies.md) | Contributors — update the right manifests, lockfile and function-size evidence |

## Decisions and historical handovers

| Page | Who it is for and which decision it explains |
| --- | --- |
| [001 · Vercel hosting](decisions/001-vercel-hosting.md) | Maintainers — one origin for the frontend and Python API |
| [002 · Committed data](decisions/002-committed-data.md) | Data and release owners — reliable first loads with temporary runtime storage |
| [003 · Expected threat](decisions/003-expected-threat.md) | Model maintainers — the in-repo xT implementation and reference sample |
| [004 · Zone simulator](decisions/004-zone-simulator.md) | Analysts — the state, evaluation split and limits of the simulation |
| [005 · Design reuse](decisions/005-neo-tactile-design.md) | Designers — the lineage and explorer-specific treatment of neo-tactile components |
| [Phase 2 handover](../HANDOVER_PHASE2.md) | Maintainers — original threat-map and clustering plan, acceptance criteria and historical dependencies |
| [Phase 3 handover](../HANDOVER_PHASE3.md) | Maintainers — original simulator design, evaluation criteria and proposed flank scenario |
