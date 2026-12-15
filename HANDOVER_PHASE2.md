# xPasses — Phase 2 Comprehensive Engineering Handover

**Status at handover:** Phase 1 (Pass Network Explorer, minimalist Neo-Tactile UI, routed favicons/logos, StatsBomb Parquet/JSON cache, and 13 passing backend unit tests) is complete and verified.
**External APIs:** None required. Phase 2 models run locally in Python (`scikit-learn`, `numpy`, `pandas`) on the StatsBomb Open Data already fetched and cached by Phase 1.

---

## 1. Current Codebase Snapshot & Contracts

### Key Directories & Entry Points
| Layer | Path | Purpose |
| :--- | :--- | :--- |
| Root runner | `scripts/dev.mjs`, `package.json`, `Makefile` | `npm run dev` starts FastAPI (`127.0.0.1:8000`) + Vite (`localhost:5173`) |
| Config | `backend/app/config.py` | Pitch bounds (`120.0 x 80.0`), `DEFAULT_ZONE_COLS=12`, `DEFAULT_ZONE_ROWS=8`, `CACHE_DIR` |
| Data & Cache | `backend/app/data/statsbomb.py`, `cache.py`, `schemas.py` | Fetches raw StatsBomb JSON, normalizes `Pass`, caches Parquet + JSON |
| Features | `backend/app/features/zones.py`, `progressive.py`, `network.py`, `summary.py` | `PitchZoneGrid`, progressive/final-third logic, NetworkX graph, narrative |
| Future Models | `backend/app/models/base.py`, `possession_value/`, `sequence_clustering/`, `simulation/` | `BaseTacticalModel` interface + `MODEL_REGISTRY` |
| API Routers | `backend/app/api/routes_matches.py`, `routes_models.py`, `schemas.py` | Phase 1 endpoints + `/api/models/{name}` returning HTTP `501` |
| Tests | `backend/tests/` | 13 tests (`pytest -v`) covering zones, progressive, network, minutes, `501` routes |
| Theme & Assets | `frontend/src/styles/theme.css`, `frontend/public/`, `frontend/src/assets/` | Minimalist Neo-Tactile CSS variables + routed favicons & logos |
| Reusable Pitch | `frontend/src/features/pitch/Pitch.tsx` | D3+SVG `120x80` pitch with `renderOverlay` prop for Phase 2+ layers |
| Explorer UI | `frontend/src/features/explorer/` | `ExplorerPage`, `MatchSelector`, `FilterBar`, `ExplainerPanel`, `SummaryPanel` |

### Existing `Pass` Schema (`backend/app/data/schemas.py`)
Every cached Parquet file (`backend/.cache/statsbomb/processed/{match_id}_passes.parquet`) already contains:
- `match_id`, `team`, `player`, `recipient` (nullable), `minute`, `second`, `period`
- `x`, `y`, `end_x`, `end_y` (clamped to `[0, 120] x [0, 80]`)
- `outcome` (`"Complete"` when StatsBomb `pass.outcome` is absent, else outcome name)
- `pass_type` (`"Open Play"`, `"Throw-in"`, `"Corner"`, `"Free Kick"`, `"Goal Kick"`, `"Kick Off"`, etc.)
- `possession_id`, `sequence_index` (0-based index within each possession)
- `player_id`, `recipient_id`, `jersey_number`, `is_key_pass`, `is_assist`

### Existing `BaseTacticalModel` Interface (`backend/app/models/base.py`)
All Phase 2+ models inherit from `BaseTacticalModel`:
```python
class BaseTacticalModel(ABC):
    name: str
    description: str
    phase: str
    planned_capabilities: tuple[str, ...]

    @abstractmethod
    def fit(self, passes: list[Pass], **kwargs: Any) -> "BaseTacticalModel": ...

    @abstractmethod
    def predict(self, passes: list[Pass], **kwargs: Any) -> dict[str, Any]: ...

    def simulate(self, passes: list[Pass], **kwargs: Any) -> dict[str, Any]: ...
```
And `MODEL_REGISTRY` in `backend/app/models/__init__.py` maps:
- `"sequence_clustering"` -> `SequenceClusteringModel`
- `"possession_value"` -> `PossessionValueModel`
- `"simulation"` -> `PossessionSimulationModel`

---

## 2. Data Layer Extensions Needed for Phase 2

1. **`sequence_clustering` needs NO schema changes.** It operates directly on `list[Pass]` grouped by `(match_id, team, possession_id)` and ordered by `sequence_index`.
2. **`possession_value` (Expected Threat / xT) needs `Shot` (and ideally `Carry`) events:**
   - Currently `normalize_events_to_passes()` in `backend/app/data/statsbomb.py` discards non-`Pass` events (except `Starting XI`).
   - **Do NOT break `{match_id}_passes.parquet`.** Instead:
     - Add a `PossessionAction` Pydantic model in `backend/app/data/schemas.py`:
       `match_id`, `team`, `player`, `player_id`, `minute`, `second`, `period`, `possession_id`, `sequence_index`, `action_type` (`"Pass" | "Carry" | "Shot"`), `x`, `y`, `end_x`, `end_y`, `outcome`, `is_goal: bool`, `statsbomb_xg: Optional[float]`.
     - Add `get_match_actions(match_id: int) -> list[PossessionAction]` in `backend/app/data/statsbomb.py` that reads the already-cached `events/{match_id}.json` (so zero extra GitHub downloads for cached matches) and caches `{match_id}_actions.parquet` under `backend/.cache/statsbomb/processed/`.
     - StatsBomb event mapping notes:
       - `Carry`: `location = [x, y]`, `carry.end_location = [end_x, end_y]`, always considered successful transition to `end_location`.
       - `Shot`: `location = [x, y]`, `shot.end_location` (may be 3D `[x, y, z]` — take `[:2]`), `is_goal = (shot.outcome.name == "Goal")`, `statsbomb_xg = shot.statsbomb_xg`.
   - Add a helper `get_competition_actions(competition_id: int, season_id: int, max_matches: int = 30)` so xT can be fitted on a full tournament/season sample rather than a single match (single-match xT matrices are too sparse).

---

## 3. Module 1 Specification: `possession_value` (Expected Threat / xT)

**File:** `backend/app/models/possession_value/model.py`
**Grid:** Reuse `PitchZoneGrid(cols=12, rows=8)` from `backend/app/features/zones.py` (`96` zones; `zone_to_id(col, row)` returns `0..95`).

### Algorithm
1. **Estimate empirical zone matrices across training `actions`** (using `np.zeros` arrays of shape `(96,)` and `(96, 96)`):
   - Total actions starting in zone $z$: $N_z = \text{moves}_z + \text{shots}_z$.
   - Move probability: $m_z = \text{moves}_z / N_z$ (where moves = completed `Pass` + `Carry`).
   - Shot probability: $s_z = \text{shots}_z / N_z$.
   - Goal probability given shot: $g_z = \text{goals}_z / \text{shots}_z$ (apply small Laplace smoothing or `0.0` when `shots[z] == 0`; optionally use `statsbomb_xg` sum as a smoothed numerator when goal counts are sparse, and document whichever you choose).
   - Transition matrix: $T_{z \to z'} = \text{moves\_to}[z, z'] / \max(1, \text{moves}[z])$.
2. **Value Iteration (Bellman update):**
   - Initialize $xT^{(0)} = \mathbf{0} \in \mathbb{R}^{96}$.
   - Iterate:
     $$xT^{(t+1)}_z = s_z \cdot g_z + m_z \sum_{z'=0}^{95} T_{z \to z'} \, xT^{(t)}_{z'}$$
   - Stop when $\max_z |xT^{(t+1)}_z - xT^{(t)}_z| < 10^{-6}$ (or `max_iter=50`).
   - Store the fitted `12x8` matrix (`shape=(8, 12)` indexed `[row][col]`) and cache fitted weights to `backend/.cache/models/xt_12x8.json` so cold restarts don't retrain.
3. **Pass Valuation (`predict(passes)`):**
   - For each pass $p$:
     - `start_id = grid.zone_to_id(*grid.coordinates_to_zone(p.x, p.y))`
     - `end_id = grid.zone_to_id(*grid.coordinates_to_zone(p.end_x, p.end_y))`
     - If `p.outcome == "Complete"`: `xt_added = xT[end_id] - xT[start_id]`.
     - If incomplete: `xt_added = 0.0` (or keep `xt_threat_created = 0.0` separate from `xt_lost` so fans aren't confused by negative scores — keep Phase 2 fan-friendly!).
   - Aggregate:
     - `team_total_xt`, `xt_surface` (`8 x 12` float matrix for heatmap rendering)
     - `player_xt`: sorted leaderboard (`player`, `jersey_number`, `passes`, `total_xt`, `avg_xt_per_pass`)
     - `top_passes`: top 10 passes (`player`, `recipient`, `minute`, `x`, `y`, `end_x`, `end_y`, `xt_added`)

### API Contract (`backend/app/api/routes_models.py` + `schemas.py`)
Replace `501` for `possession_value`:
- `GET /api/models/possession_value?match_id=&team=&start_min=0&end_min=130`
  - Auto-loads or fits cached `12x8` xT surface (e.g., fitted on the match's competition-season if not cached yet, or ships a pre-computed StatsBomb default surface fallback if offline), then evaluates the filtered team passes.
- `POST /api/models/possession_value` (optional explicit retrain body `{competition_id, season_id}`).
- Keep `PossessionValueResponse` strictly typed in `backend/app/api/schemas.py`.

---

## 4. Module 2 Specification: `sequence_clustering`

**File:** `backend/app/models/sequence_clustering/model.py`

### Algorithm
1. **Build Possession Sequences:**
   - Group `passes` by `(p.match_id, p.team, p.possession_id)` sorted by `p.sequence_index`.
   - Keep sequences with `len(seq) >= min_passes` (default `min_passes = 3`, configurable).
2. **Feature Vector per Sequence (`numpy`):**
   - `start_x`, `start_y` (first pass origin)
   - `end_x`, `end_y` (last pass destination)
   - `net_x = end_x - start_x` (territorial progression)
   - `abs_net_y = abs(end_y - start_y)`
   - `mean_y` (flank usage: `< 26.7` left, `26.7..53.3` center, `> 53.3` right)
   - `width_span = max(ys) - min(ys)`
   - `pass_count = len(seq)`
   - `total_length = sum(hypot(end_x - x, end_y - y))`
   - `directness = hypot(end_x - start_x, end_y - start_y) / max(1e-6, total_length)`
   - `duration_sec = max(1, (last.minute * 60 + last.second) - (first.minute * 60 + first.second))`
   - `tempo = pass_count / duration_sec`
   - `entered_final_third = float(any(is_into_final_third(p) for p in seq))`
   - `progressive_share = sum(is_progressive_pass(p) for p in seq) / pass_count`
3. **Fit & Predict (`scikit-learn`):**
   - `Pipeline([("scaler", StandardScaler()), ("kmeans", KMeans(n_clusters=k, n_init=10, random_state=42))])`
   - Guard when `len(sequences) < k` (reduce `k = max(1, len(sequences))` cleanly instead of crashing!).
   - Compute representative **prototype trajectory** per cluster (pick the sequence closest to the cluster centroid in scaled space!) so the UI can draw an authentic example passing chain on the pitch.
   - Generate deterministic plain-English **cluster labels** from centroid stats (e.g., *Direct Counter*, *Left-Wing Progression*, *Right-Wing Progression*, *Patient Central Build-up*, *Deep Circulation*).

### API Contract
- `GET /api/models/sequence_clustering?match_id=&team=&start_min=0&end_min=130&k=4`
- Response `SequenceClusteringResponse`:
  - `match_id`, `team`, `start_min`, `end_min`, `total_sequences`, `k`
  - `clusters`: `list[{cluster_id, label, summary, count, share_pct, avg_passes, avg_net_gain, final_third_pct, prototype_passes: list[{x, y, end_x, end_y, player, recipient}]}]`

---

## 5. Frontend Integration Rules (Strict Continuity)

1. **Preserve Minimalist Neo-Tactile Theme (`frontend/src/styles/theme.css`):**
   - **Never hard-code colours in `.tsx` files.** Add any new heatmap/cluster tokens (e.g., `--xt-low`, `--xt-high`, `--cluster-stroke`) as CSS variables in `theme.css` (with `[data-theme="dark"]` overrides).
   - Keep copy concise, plain-English, and free of emojis/stickers. Add `<GlossaryTerm />` tooltips for any new tactical terms introduced.
2. **Use `<Pitch renderOverlay={...} />` (`frontend/src/features/pitch/Pitch.tsx`):**
   - **Do NOT duplicate the SVG pitch.** Pass `renderOverlay={({ xScale, yScale }) => ...}` from `ExplorerPage.tsx`:
     - **xT Heatmap overlay:** Render the `12 x 8` rectangles (`width = xScale(10) - xScale(0)`, `height = yScale(10) - yScale(0)`) with opacity proportional to `xt_surface[row][col] / maxXt` + hover tooltip showing zone xT%.
     - **Sequence Cluster overlay:** Render the selected cluster's `prototype_passes` as curved/arrowed segments using `xScale`/`yScale` and `.edge-animated` class.
3. **Explorer Layer Switcher:**
   - Add a clean segmented control in `ExplorerPage.tsx` or `FilterBar.tsx`: `Pass Network` (Phase 1 default) | `Threat Map (xT)` | `Build-up Styles`.
   - Keep **Compare Mode** working or clearly disable/adapt overlays cleanly if a view doesn't compare two windows.
4. **Keep `simulation` as HTTP `501`:**
   - Phase 3 (`simulation`) stays as a `501` placeholder in `routes_models.py` and in the `App.tsx` Roadmap modal until Phase 3 begins.

---

## 6. Testing & Verification Checklist for Phase 2

1. **Keep all 13 Phase 1 tests passing** (`cd backend; .\.venv\Scripts\python.exe -m pytest -v`).
2. **Add new unit tests:**
   - `backend/tests/test_possession_value.py`:
     - Synthetic matches with shots/goals near `(110, 40)` produce higher xT in attacking penalty-box zones than defensive corners.
     - Forward pass into high-xT zone yields positive `xt_added`; backward pass yields negative/zero `xt_added`.
     - Value iteration converges cleanly and handles zero-shot edge cases without `ZeroDivisionError` / `NaN`.
   - `backend/tests/test_sequence_clustering.py`:
     - Synthetic sequences separating distinct styles (e.g., short central vs long left-flank transitions) cluster cleanly with valid prototype paths.
     - Handles fewer sequences than `k` gracefully without raising `ValueError`.
   - `backend/tests/test_models_api.py`:
     - `/api/models/possession_value` and `/api/models/sequence_clustering` return `200` with valid schema; `/api/models/simulation` still returns `501`.
3. **Frontend verification:**
   - Run `npm --prefix frontend run build` (`tsc -b && vite build`) with zero TypeScript errors.
   - Smoke-test both servers with `npm run dev` on cached match `3857286` (Qatar vs Ecuador) in both light and dark modes.

## Current maintainer guide

For shipped behavior, setup and outstanding checks, see the [maintainer handover](docs/handover.md) and [documentation index](docs/README.md).
