# Tests and release evidence

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

## Automated checks

PowerShell, **repository root**, after [setup](development.md):

```powershell
./backend/.venv/Scripts/python.exe -m pytest backend/tests -q
npm run build
```

On macOS/Linux, from the **root**:

```sh
backend/.venv/bin/python -m pytest backend/tests -q
npm run build
```

Baseline at the commit above: **29 tests passed**. The local test client emitted a Starlette/httpx deprecation warning. The frontend type-check and production build succeeded. These results do not measure deployment size or cold-start latency.

| Tests in [backend/tests](../backend/tests/) | What failure would mean |
| --- | --- |
| `test_coordinates_and_zones`, `test_progressive`, `test_minute_filtering` | Bounds, zone edges, progressive criteria, inclusive windows or response status changed |
| `test_network`, `test_network_lineup` | Node counts, positions, completion, starting players or display names changed |
| `test_archived_matches` | World Cup catalog, final score, source credit or a club season stopped loading |
| `test_models_api`, `test_possession_value` | Routes, team/window selection, threat calculations or cached actions changed |
| `test_sequence_clustering` | Small samples, clustering or prototype selection changed |
| `test_simulation` | Chain splitting, terminal events, bounded trials or zone validation changed |

No GitHub Actions workflow is tracked. Vercel installs the locked frontend dependencies and runs `tsc -b && vite build` through npm. A failed install, type error or Vite error fails that build. Pytest is a separate manual gate. There is no committed frontend browser-test suite, automated accessibility gate or numerical performance threshold. Check the **500 MB** Python function ceiling in the [deployment guide](deployment.md).

## Manual release check

1. On a fresh preview, open browser Network tools. From navigation start, time how long it takes for the actual players and links to appear. Note browser/device, fixture, preview SHA and cache conditions. A fresh browser does not prove the Python instance is cold. Label the first run “cold candidate” unless runtime evidence confirms it.
2. Reload the same fixture on the same preview. Record warm time to first pitch. Separately check the bundled Qatar demo and one fetched StatsBomb match if network access is available.
3. In Pass network, switch home/away, toggle substitutes and compare windows. The selected team, counts and displayed intervals should agree. Try a narrow window and reset it.
4. Open Threat map, then Build-up styles. Inspect the player contributions and an actual sequence. Compare two windows and check for sensible empty states.
5. Open Possession simulator. Select a supported cell and check that entries + stops + unresolved equals rollouts. Check the displayed held-out sample size.
6. Try a narrow viewport, light/dark themes and reduced motion. Check match picker, keyboard focus, pitch visibility and per-match credit links.

| Date / SHA / device | Environment, fixture, layer | Cache evidence | First pitch (s) | Expected / actual | Pass or issue |
| --- | --- | --- | ---: | --- | --- |
| | Preview, starting-XI map | Cold candidate | | | |
| | Same preview and fixture | Warm repeat | | | |
| | Team switch / comparison | | | | |
| | xT / build-up / simulation | | | | |
| | Mobile / theme / credits | | | | |

TODO(verify): record measured cold and warm time to first pitch on a Vercel preview, with fixture and commit.
