# xPasses

Explore a team's passing network, threat map and possession patterns. The opening match is Spain–Argentina, the 2026 World Cup final. Use the competition and season selectors to explore other matches. Each match links to its data sources below the picker.

---

## Tech Stack

- **Backend:** Python 3.11+, FastAPI, pandas, numpy, networkx, scikit-learn, pydantic, pyarrow (Parquet + JSON local file cache)
- **Data:** Bundled recent-match archives in `backend/demo_data/archives/` and StatsBomb Open Data cached under `backend/.cache/statsbomb/`
- **Frontend:** React 19, Vite, TypeScript, Tailwind CSS v4, D3 v7, TanStack React Query v5

---

## Recent match coverage

| Competition | 2024/25 | 2025/26 | 2026/27 snapshot |
| --- | ---: | ---: | ---: |
| Premier League | 380 | 380 | 140 |
| La Liga | 380 | 380 | 151 |
| Champions League | 189 | 189 | 99 |
| Bundesliga | — | 306 | — |
| Ligue 1 | — | 304 | — |

The 2026 World Cup archive contains all 104 matches. The club snapshot includes published matches with pass events and starting lineups. Each archive is read locally on Vercel. The data import runs before deployment.

- For the World Cup, pass the downloaded event ZIP to `python backend/import_openplay.py <zip>`. Starting players and shirt numbers come from the opening formations. The importer converts the bottom-origin pitch coordinates and includes extra-time goals. [World Cup source snapshot](https://github.com/nlbair/wc2026-events/tree/4674e5c674a852a60def48456d5bbfec0627932a)
- For England, Spain and the Champions League, run `python backend/import_club_reports.py <checkout>` for each named repository. The importer joins each season's schedule to its published match reports by fixture ID. [XEPL snapshot](https://github.com/RShiri/XEPL/tree/a13bd5b18d079ca0bacb202bc1b2be415be4fdd3) · [XLALIGA snapshot](https://github.com/RShiri/XLALIGA/tree/9fe158c08fded65fc2acfa15a8f90874f261273b) · [XUCL snapshot](https://github.com/RShiri/XUCL/tree/d90c29078c105394b9ff9fc7cb8a3be49956c444)
- For Germany and France, run `python backend/import_league_csv.py <footy_analysis/league_games> <football.json/2025-26>`. Fixture dates and both teams' goals identify the home and away legs. ESPN match reports resolve identical scorelines. [Event archive](https://github.com/caffeine1005/footy_analysis/tree/b68c9df50327f4ee06dea74cb32c987a45559ec6/league_games) · [Fixture archive](https://github.com/openfootball/football.json/tree/3b8066e9c5825a84536185b8f11482cee3c7cb97/2025-26)

Use the backend development requirements for imports. Restart the API after replacing season files. Archive receivers and possession chains are inferred, and the RSoccer reports omit restart types. A future OpenPlay release can be imported with `python backend/import_openplay.py <parquet-directory>` when its season events, matches and lineups are available. [OpenPlay Python client](https://github.com/nlbair/openplay-py)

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
- `GET /api/competitions` — Available archive and StatsBomb seasons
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
