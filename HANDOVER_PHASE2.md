# xPasses — Phase 2 Handover Notes

Phase 1 (Pass Network Explorer + minimalist Neo-Tactile UI) is complete and verified.
No external or commercial data APIs are required to start Phase 2 — all modelling runs locally in Python (`scikit-learn`, `numpy`, `pandas`) on the cached StatsBomb Open Data pipeline.

---

## 1. Existing Phase 2 Scaffolding Ready to Implement

| Module | File | Current State |
| :--- | :--- | :--- |
| Base Interface | `backend/app/models/base.py` | `BaseTacticalModel` (`fit()`, `predict()`, `simulate()`) |
| Sequence Clustering | `backend/app/models/sequence_clustering/model.py` | `SequenceClusteringModel` stub raising `NotImplementedError` |
| Possession Value (xT) | `backend/app/models/possession_value/model.py` | `PossessionValueModel` stub raising `NotImplementedError` |
| Simulation (Phase 3) | `backend/app/models/simulation/model.py` | `PossessionSimulationModel` stub raising `NotImplementedError` |
| Model API Router | `backend/app/api/routes_models.py` | `GET|POST /api/models/{model_name}` returning HTTP `501` |
| Spatial Grid | `backend/app/features/zones.py` | `PitchZoneGrid(cols=12, rows=8)` + `zone_to_id()` + `zone_center()` |
| Pitch Overlay Hook | `frontend/src/features/pitch/Pitch.tsx` | `<Pitch renderOverlay={({ xScale, yScale }) => ...} />` |

---

## 2. Phase 2 Implementation Checklist

### A. Data Extension (Only if building full Markov xT)
- `backend/app/data/statsbomb.py` currently filters `events/{match_id}.json` down to `Pass` events in `normalize_events_to_passes()`.
- **Task:** Add a sibling `normalize_events_to_actions()` (or extend the cache with `{match_id}_shots.parquet`) to retain `Shot` (goal vs non-goal) and `Carry` events from the already-downloaded `events/{match_id}.json`.
- `sequence_clustering` needs **no** data changes — `Pass` already carries `possession_id`, `sequence_index`, `x`, `y`, `end_x`, `end_y`, `outcome`, and `pass_type`.

### B. Module 1 — `possession_value` (Expected Threat / xT)
1. **Model (`backend/app/models/possession_value/model.py`):**
   - Implement `fit(passes, shots)` using `PitchZoneGrid(12, 8)` to compute per-zone move probability $P(\text{move}_{z})$, shot probability $P(\text{shot}_{z})$, goal probability $P(\text{goal} \mid \text{shot}_{z})$, and transition matrix $T_{z \to z'}$.
   - Iterate Bellman / value-iteration equation ($xT_z = s_z g_z + m_z \sum_{z'} T_{z \to z'} xT_{z'}$) until convergence (`numpy`).
   - Implement `predict(passes)` returning the `12x8` xT grid (`list[list[float]]`) plus per-pass `xt_added = xT(end_zone) - xT(start_zone)` and top-ranked players/passes by xT added.
2. **API (`backend/app/api/routes_models.py` or `routes_matches.py`):**
   - Replace the `501` response for `possession_value` with a typed Pydantic response returning the `12x8` xT surface and player xT leaderboard for a `match_id` + `team` + window.
3. **Frontend (`Pitch.tsx` `renderOverlay`):**
   - Add an overlay toggle in the Explorer to draw the `12x8` xT heatmap rects via `xScale`/`yScale` inside `<Pitch renderOverlay={...} />`.

### C. Module 2 — `sequence_clustering` (Playing Style Clusters)
1. **Model (`backend/app/models/sequence_clustering/model.py`):**
   - Group `Pass` events by `(match_id, team, possession_id)` ordered by `sequence_index`.
   - Encode fixed-length sequence features (start/end zones, pass count, total forward gain, lateral spread, tempo, final-third entry).
   - Standardize and cluster with `scikit-learn` (`StandardScaler` + `KMeans` / `AgglomerativeClustering`) in `fit()` and assign cluster IDs + representative centroid trajectories in `predict()`.
2. **API & Frontend:**
   - Wire `/api/models/sequence_clustering` to return cluster counts, plain-English cluster labels (e.g., *Direct Counter*, *Left-Flank Build-up*, *Central Progression*), and prototype pass paths.
   - Render prototype trajectories onto `<Pitch renderOverlay={...} />` when selected.

### D. Unit Tests to Add (`backend/tests/`)
- `test_possession_value.py`: xT grid monotonicity (zones closer to opponent goal have higher xT) and `xt_added` conservation/bounds.
- `test_sequence_clustering.py`: deterministic clustering on synthetic distinct possession patterns (e.g., short central vs long wing-switch).
