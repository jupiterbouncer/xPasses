# Match data and coordinates

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

## Sources and coverage

| Viewable data | Source and preparation |
| --- | --- |
| Positive match IDs, including Qatar–Ecuador 2022 | [StatsBomb Open Data](https://github.com/statsbomb/open-data). Events supply passes, lineups and source IDs. |
| 2026 World Cup | [Noah Bair's event archive](https://github.com/nlbair/wc2026-events) with WhoScored events. Kickoff formations identify starters. The import adds extra-time goals to regulation scores. |
| Premier League, La Liga, Champions League | RShiri's [English](https://github.com/RShiri/XEPL), [Spanish](https://github.com/RShiri/XLALIGA) and [European](https://github.com/RShiri/XUCL) reports. FotMob schedule IDs join reports to fixtures. WhoScored events supply pass locations. |
| Bundesliga and Ligue 1 | [Footy Analysis](https://github.com/caffeine1005/footy_analysis) events and [openfootball](https://github.com/openfootball/football.json) fixtures. ESPN checks distinguish legs with matching scorelines. |

The snapshot includes **3,002 recent matches** across 12 season files. The README retains a competition-by-season coverage table. Archive possession boundaries and receivers are inferred from events. Links under the pitch identify the selected match's sources. A fixture or score alone cannot supply a passing network.

## The internal Pass record

| Fields | Type and meaning |
| --- | --- |
| `match_id`, `team`, `player` | Integer match ID and two required names |
| `recipient` | String or null for unknown receiver |
| `minute`, `second`, `period` | Nonnegative minute, second 0–59, period integer (default 1). Keep stoppage and extra time. |
| `x`, `y`, `end_x`, `end_y` | Four floats for origin and destination in internal pitch units |
| `outcome`, `pass_type` | Strings. A completed pass has outcome `Complete`. The source determines available restart detail. |
| `possession_id`, `sequence_index` | Integer chain ID and nonnegative order within the chain |
| `player_id`, `recipient_id`, `jersey_number` | Nullable integers. IDs can be local to a provider or match. |
| `is_key_pass`, `is_assist` | Booleans, both default false |

[Pass and action schemas](../backend/app/data/schemas.py)

## Pitch conventions

- StatsBomb coordinates span **120 × 80**. The attack moves towards increasing x. Width runs top to bottom. The StatsBomb normalizer clamps out-of-bounds values. These units express relative position. For a 105 × 68 m reference pitch, multiply by 105/120 and 68/80 respectively.
- The recent event importers convert a bottom-origin 0–100 pitch using `x = 1.2 × source_x` and `y = 0.8 × (100 − source_y)`. Apply the same transform to the destination. [Import code](../backend/import_openplay.py)
- The default grid has **12 columns × 8 rows**, numbered from zero. Each cell is 10 × 10 internal units. Clamp first, then take the integer column and row. At the right and bottom edges, the index is capped at column 11 or row 7. A flat ID is `row × 12 + column`. The final third starts at `x ≥ 80`.
- Metrica Game 3 is a proposed tracking-data extension. For already aligned, top-origin coordinates normalized to 0–1 on a 105 × 68 m pitch, the arithmetic would be `(105u, 68v)` in metres and `(120u, 80v)` internally. This is a design example. No Metrica loader or sample ships here. Before importing, verify axis origin and playing direction against the specific export.

## File layout

| Location | Contents and lifetime |
| --- | --- |
| `backend/demo_data/archives/*.sqlite3` | Read-only season, match and kickoff metadata plus compressed pass columns |
| `backend/demo_data/{competitions.json,matches/,match_index/,lineups/,processed/}` | Shipped StatsBomb catalog and demo materials. The committed positive match is `3857286`. |
| `<cache root>/statsbomb/` | Same source hierarchy plus `events/<id>.json`, `processed/<id>_passes.parquet`, `<id>_meta.json` and optionally `<id>_actions.parquet` in `processed/` |
| `backend/app/models/possession_value/xt_reference.json` | Committed reference sample, match IDs and 8 × 12 surface |
| `<cache root>/models/xt_12x8.json` | Optional reference override, read before the committed file |

StatsBomb cache writes use a temporary file followed by replacement. Negative match IDs read the bundled archive. See [add a match](runbooks/add-a-match.md) and [regenerate precomputed data](runbooks/regenerate-precomputed-data.md).

## Credit and reuse

**Data: StatsBomb.** When publishing work based on StatsBomb Open Data, credit StatsBomb and include its logo. Read the upstream terms before reusing or redistributing the files. [StatsBomb Open Data terms](https://github.com/statsbomb/open-data#terms--conditions)

![StatsBomb logo](https://raw.githubusercontent.com/hudl/public-images/master/SB%20-%20Core%20Wordmark%20-%20Colour%20positive.svg)

Other match providers have separate terms. The per-match links document provenance. TODO(verify): confirm redistribution permissions for each third-party recent-match archive with its publisher before repackaging it elsewhere. The repository's software licence is a separate owner decision.
