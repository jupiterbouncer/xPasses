# HTTP API

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

Working directory for **all examples on this page: repository root**, with the local servers running. Commands use PowerShell and `curl.exe`. On macOS/Linux use `curl`. Every example below was exercised through FastAPI’s test client using bundled data.

[Local interactive docs](http://127.0.0.1:8000/docs) · [Local ReDoc](http://127.0.0.1:8000/redoc) · [Machine-readable schema](http://127.0.0.1:8000/openapi.json). These three GET routes take no application parameters and return HTML, HTML and OpenAPI JSON respectively. FastAPI also registers GET `/docs/oauth2-redirect`, an HTML callback for the interactive docs. The production rewrite covers only `/api/:path*`. [Response models](../backend/app/api/schemas.py)

## Shared query rules

| Routes | `start_min` | `end_min` | Validation |
| --- | ---: | ---: | --- |
| Network and summary | integer, default 0 | integer, default 120 | Both inclusive, each 0–150 |
| Threat map and clustering | integer, default 0 | integer, default 130 | Both inclusive, each 0–150 |

Team names come from the teams route. Matching ignores case and surrounding spaces. An empty or whitespace-only name returns 400. An unrecognized name for a match with teams returns 404. An inverted window returns 400. Team names containing spaces must be URL-encoded.

## GET /api/health

No parameters. Use this to distinguish a running API from a data-loading problem.

```powershell
curl.exe "http://127.0.0.1:8000/api/health"
```

Expected HTTP 200. Example JSON:

```json
{
  "status": "ok",
  "service": "xPasses",
  "version": "0.1.0"
}
```

## GET /api/competitions

No parameters. Returns competitions with their available seasons. Example shows the first competition and its first season.

```powershell
curl.exe "http://127.0.0.1:8000/api/competitions"
```

Expected HTTP 200. Example JSON (excerpt):

```json
[{"competition_id":43,"competition_name":"FIFA World Cup","country_name":"International","competition_gender":"male","seasons":[{"season_id":-2026,"season_name":"2026"}]}]
```

## GET /api/matches

Required integer query parameters `competition_id` and `season_id`. Use the pair from the competition catalog. Example shows the first fixture.

```powershell
curl.exe "http://127.0.0.1:8000/api/matches?competition_id=43&season_id=106"
```

Expected HTTP 200. Example JSON (excerpt):

```json
[{"match_id":3857286,"match_date":"2022-11-20","kick_off":"16:00:00.000","competition_id":43,"season_id":106,"competition_name":"FIFA World Cup","season_name":"2022","home_team":"Qatar","away_team":"Ecuador","home_score":0,"away_score":2,"stadium_name":"Al Bayt Stadium"}]
```

## GET /api/matches/{match_id}/teams

Required integer path parameter `match_id`. Returns match duration, scores, side and pass counts, plus the credit links for this fixture.

```powershell
curl.exe "http://127.0.0.1:8000/api/matches/3857286/teams"
```

Expected HTTP 200. Example JSON:

```json
{
  "match_id": 3857286,
  "max_minute": 95,
  "competition_name": "FIFA World Cup",
  "season_name": "2022",
  "match_date": "2022-11-20",
  "teams": [{"name":"Qatar","side":"home","score":0,"pass_count":468},{"name":"Ecuador","side":"away","score":2,"pass_count":519}],
  "sources": {"StatsBomb Open Data":"https://github.com/statsbomb/open-data"}
}
```

## GET /api/matches/{match_id}/network

Required integer path `match_id` and string query `team`. Uses the network and summary window in [shared query rules](#shared-query-rules). `pass_type` is one of `all` (default), `progressive`, `into_final_third` or `key_passes`. `min_edge` is an integer 1–50, default 1. `include_subs` is boolean, default true at the API. The UI starts with false and minimum link count 5. If the starter list is incomplete the response sets `starters_only` to false. Node and edge arrays are excerpted.

```powershell
curl.exe "http://127.0.0.1:8000/api/matches/3857286/network?team=Qatar&start_min=1&end_min=1"
```

Expected HTTP 200. Example JSON (excerpt):

```json
{
  "starters_only": false,
  "match_id": 3857286,
  "team": "Qatar",
  "start_min": 1,
  "end_min": 1,
  "pass_type": "all",
  "min_edge": 1,
  "max_minute": 95,
  "total_passes_in_window": 4,
  "filtered_pass_count": 4,
  "low_sample_threshold": 5,
  "nodes": [{"display_name":"Abdulaziz Hatem","player":"Abdulaziz Hatem Mohammed Abdullah","jersey_number":6,"avg_x":84.6,"avg_y":27.3,"passes_made":1,"passes_completed":0,"passes_received":1,"total_involvements":2,"completion_pct":0,"low_sample":true,"is_key_player":false}],
  "edges": [{"source":"Abdulaziz Hatem Mohammed Abdullah","target":"Akram Hassan Afif","count":1,"completed":0,"completion_pct":0}]
}
```

## GET /api/matches/{match_id}/summary

Required integer path `match_id` and string query `team`. Uses the network and summary window in [shared query rules](#shared-query-rules). Includes all the selected team’s passes in that window. A most-connected player or most-used lane can be null.

```powershell
curl.exe "http://127.0.0.1:8000/api/matches/3857286/summary?team=Qatar&start_min=1&end_min=1"
```

Expected HTTP 200. Example JSON:

```json
{
  "match_id": 3857286,
  "team": "Qatar",
  "start_min": 1,
  "end_min": 1,
  "max_minute": 95,
  "total_passes": 4,
  "completed_passes": 3,
  "completion_pct": 75,
  "progressive_passes": 0,
  "final_third_passes": 1,
  "key_passes": 0,
  "most_connected_player": {"player":"Akram Hassan Afif","jersey_number":11,"passes_made":1,"passes_received":2,"total_involvements":3},
  "most_used_lane": {"source":"Akram Hassan Afif","target":"Abdulaziz Hatem Mohammed Abdullah","count":1,"completion_pct":100},
  "avg_team_width": 14.4,
  "avg_team_depth": 68.7,
  "depth_spread": 39,
  "tactical_summary": "Qatar played a direct, high-risk passing game, completing 75.0% of their 4 passes between minutes 1–1. On average, the team pushed high up into the opponent's half (avg line 68.7 m) staying compact through central areas (14.4 m wide). Akram Hassan Afif acted as the main passing hub (3 involvements), while the busiest link ran from Akram Hassan Afif to Abdulaziz Hatem Mohammed Abdullah (1 passes, 100.0% complete). They played 0 progressive passes, entered the final third 1 times, and created 0 key passes."
}
```

## GET /api/models/possession_value

Required integer query `match_id` and string `team`. Uses the model window in [shared query rules](#shared-query-rules). `xt_surface` has eight rows of twelve floats. Example shows one row, one player and one ranked pass when present.

```powershell
curl.exe "http://127.0.0.1:8000/api/models/possession_value?match_id=3857286&team=Qatar&start_min=1&end_min=1"
```

Expected HTTP 200. Example JSON (excerpt):

```json
{
  "match_id": 3857286,
  "team": "Qatar",
  "start_min": 1,
  "end_min": 1,
  "training_sample": "2022 FIFA World Cup, first 30 matches",
  "team_total_xt": 0.003287473000000013,
  "xt_surface": [[0.085442378,0.086579166,0.08748133,0.089035541,0.092479451,0.094844071,0.099513459,0.104173114,0.109935594,0.116978102,0.125516724,0.143513966]],
  "player_xt": [{"player":"Boualem Khoukhi","jersey_number":16,"passes":1,"total_xt":0.010198642999999993,"avg_xt_per_pass":0.010198642999999993}],
  "top_passes": [{"player":"Boualem Khoukhi","recipient":"Akram Hassan Afif","x":45.6,"y":32,"end_x":74.9,"end_y":3.1,"minute":1,"xt_added":0.010198642999999993}]
}
```

## GET /api/models/sequence_clustering

Required integer query `match_id` and string `team`. Uses the model window in [shared query rules](#shared-query-rules). `k` is an integer 1–20, default 4. `min_passes` is an integer ≥1, default 3. Cluster count can fall below the request. The example shows one cluster and its first prototype pass when present.

```powershell
curl.exe "http://127.0.0.1:8000/api/models/sequence_clustering?match_id=3857286&team=Qatar&start_min=0&end_min=5"
```

Expected HTTP 200. Example JSON (excerpt):

```json
{
  "match_id": 3857286,
  "team": "Qatar",
  "start_min": 0,
  "end_min": 5,
  "total_sequences": 2,
  "k": 2,
  "clusters": [{"cluster_id":0,"label":"Direct counter","summary":"These chains average 3.0 passes and enter the final third 100% of the time.","count":1,"share_pct":50,"avg_passes":3,"avg_net_gain":45.7,"final_third_pct":100,"prototype_passes":[{"player":"Almoez Ali Zainalabiddin Abdulla","recipient":"Akram Hassan Afif","x":60,"y":40,"end_x":57.8,"end_y":41.4}]}]
}
```

## GET /api/models/simulation

Required integer query `match_id` and string `team`. Optional `start_col` and `start_row` are integers 0–7, supplied together or both omitted. The default selects the best-supported starting zone. Full-match simulation accepts no time-window parameter. Zone and example-pass arrays are excerpted.

```powershell
curl.exe "http://127.0.0.1:8000/api/models/simulation?match_id=3857286&team=Qatar"
```

Expected HTTP 200. Example JSON (excerpt):

```json
{
  "match_id": 3857286,
  "team": "Qatar",
  "start_col": 1,
  "start_row": 3,
  "supported_zones": [[1,3]],
  "status": "ready",
  "seed": 42,
  "rollout_budget": 1000,
  "rollouts": 1000,
  "entries": 148,
  "stops": 852,
  "unresolved": 0,
  "entry_rate": 0.148,
  "unresolved_rate": 0,
  "training_starts": 4,
  "training_passes": 8,
  "held_out_chains": 0,
  "held_out_entries": 0,
  "observed_rate": null,
  "example_passes": [{"player":"Abdelkarim Hassan Al Haj Fadlalla","recipient":"Saad Abdullah Al Sheeb","x":19.7,"y":39.5,"end_x":9.5,"end_y":42.9}]
}
```

## POST /api/models/simulation

No parameters or body. This legacy method returns a structured 501 response. Use GET to run the implemented simulator.

```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/models/simulation"
```

Expected HTTP 501. Example JSON:

```json
{
  "model": "simulation",
  "status": "not_implemented",
  "phase": "Phase 3",
  "detail": "Estimate final-third entry by pass from a starting zone.",
  "planned_capabilities": []
}
```

## Errors

Handler errors use a string detail, for example `{"detail":"start_min must be less than or equal to end_min."}`. A missing query parameter or an out-of-range integer returns 422 with a `detail` array of validation objects containing `loc`, `msg` and `type`. Supplying just one simulation coordinate returns 422 with a string detail. StatsBomb loader errors can return 502, including an unknown archive match ID. The legacy POST response above has its own shape. An empty window or unsupported simulation zone can return 200 with empty results or null rates.
