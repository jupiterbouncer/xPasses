# xPasses

An interactive football tactical analysis web application built for both curious football fans and analysts. Pick any match from StatsBomb Open Data and explore how a team moves the ball through an intuitive **Pass Network Explorer**, plain-English summaries, and side-by-side time-window comparisons.

---

## Tech Stack

- **Backend:** Python 3.11+, FastAPI, pandas, numpy, networkx, scikit-learn, pydantic, pyarrow (Parquet + JSON local file cache)
- **Data:** StatsBomb Open Data (`statsbomb/open-data` on GitHub), cached locally under `backend/.cache/statsbomb/`
- **Frontend:** React 19, Vite, TypeScript, Tailwind CSS v4, D3 v7, TanStack React Query v5

---

## Project Structure

```
xPasses/
├── Makefile
├── package.json
├── README.md
├── scripts/
│   └── dev.mjs
├── backend/
│   ├── pyproject.toml
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── data/
│   │   │   ├── cache.py          # Atomic JSON & Parquet file cache
│   │   │   ├── schemas.py        # Normalized Pass & match Pydantic models
│   │   │   └── statsbomb.py      # StatsBomb Open Data loader & normalizer
│   │   ├── features/
│   │   │   ├── zones.py          # 120x80 coordinate clamping & 12x8 PitchZoneGrid
│   │   │   ├── progressive.py    # Progressive, final-third & key-pass logic
│   │   │   ├── network.py        # NetworkX pass network builder & sub handling
│   │   │   └── summary.py        # Plain-English stats & tactical narrative
│   │   ├── models/
│   │   │   ├── base.py           # Abstract BaseTacticalModel interface
│   │   │   ├── sequence_clustering/
│   │   │   ├── possession_value/
│   │   │   └── simulation/
│   │   └── api/
│   │       ├── schemas.py        # Typed API response models
│   │       ├── routes_matches.py # Competitions, matches, teams, network, summary
│   │       └── routes_models.py  # Threat map, build-up styles, and possession simulation
│   └── tests/
│       ├── test_coordinates_and_zones.py
│       ├── test_progressive.py
│       ├── test_network.py
│       └── test_minute_filtering.py
└── frontend/
    ├── index.html
    ├── package.json
    ├── vite.config.ts
    └── src/
        ├── App.tsx
        ├── main.tsx
        ├── styles/theme.css      # xPasses Neo-Tactile CSS tokens & utilities
        ├── api/                  # Typed API client & domain types
        ├── components/           # Header, GlossaryTerm, Toast, StatusCard
        └── features/
            ├── pitch/            # Reusable D3+SVG 120x80 <Pitch /> component
            └── explorer/         # MatchSelector, FilterBar, Explainer, Summary
```

---

## Setup & Running Locally

### 1. Backend Setup

```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Frontend Setup

```bash
npm --prefix frontend install
```

### 3. Run Both Servers With One Command

From the repository root (`xPasses/`):

```bash
npm run dev
```

*(Or on macOS/Linux with `make`: `make dev`.)*

- **Frontend:** http://localhost:5173
- **Backend API:** http://127.0.0.1:8000
- **Interactive API Docs (Swagger):** http://127.0.0.1:8000/docs

### 4. Run Backend Unit Tests

```bash
cd backend
.venv\Scripts\python.exe -m pytest -v
```

---

## API Endpoints

- `GET /api/health` — Service health check
- `GET /api/competitions` — Competitions & seasons from StatsBomb Open Data
- `GET /api/matches?competition_id=&season_id=` — Matches for a competition & season
- `GET /api/matches/{match_id}/teams` — Home/away teams & max minute (supports extra time)
- `GET /api/matches/{match_id}/network?team=&start_min=&end_min=&pass_type=&min_edge=` — Player nodes & directed edges
- `GET /api/matches/{match_id}/summary?team=&start_min=&end_min=` — Plain-English summary stats & tactical narrative
- `GET /api/models/possession_value?match_id=3857286&team=Qatar` returns the 8-row by 12-column threat map, team total, player contributions and ten highest-valued passes.
- `GET /api/models/sequence_clustering?match_id=3857286&team=Qatar` groups passing chains. Optional parameters include `k` (default 4) and `min_passes` (default 3).
- Both models accept inclusive `start_min` and `end_min` filters, defaulting to 0 and 130.
- `GET /api/models/simulation?match_id=3857286&team=Qatar` simulates full-match passing chains. Supply both `start_col` and `start_row` (zero-based, 0–7), or omit both to use the best-supported start.

---

## Tactical models

1. **Build-up Styles** groups possessions by their movement, length, tempo and progression using standardized features and K-means. The pitch shows the observed chain closest to each group’s center. Compare mode fits each window independently.
2. **Threat Map** uses a common StatsBomb reference surface fitted on 30 matches from the 2022 FIFA World Cup, ordered by match date and ID. The model counts goals, shots, completed passes and carries. Zones without shots contribute zero immediate goal probability. Completed passes earn the difference between destination and starting values, and incomplete passes score zero. The bundled weights and match IDs are in `backend/app/models/possession_value/xt_reference.json`.
3. **Possession Simulator** estimates final-third entry using 1,000 seeded chains with a 30-pass cap. Counts from held-out possessions provide a separate observed comparison.
