# xPasses

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

xPasses shows how a football team moves the ball. Pick a match to see who passes to whom, how attacks develop and how often a passing move reaches the final third.

> Screenshot placeholder — the opening Spain–Argentina starting-XI map, with its match credits visible.

[Open the live explorer](https://xpasses.vercel.app/)

## What you can do

- Switch teams or include substitutes to see how their passing links differ.
- Choose a time window and compare two spells of play side by side.
- Find passes that moved the ball into more threatening areas.
- Inspect a real passing sequence for each build-up style.
- Pick a starting zone and compare simulated attacks with possessions held back for evaluation.

## How it works

The browser asks a Python service for passes by the selected team. The service reads a bundled match or retrieves StatsBomb events, converts the passes to one pitch layout and calculates the requested view. Each circle on the pass map sits at a player's average pass origin. Each arrow counts passes to a teammate.

## Quick start

Use Python 3.12, Node 22 and npm. These commands use PowerShell. For macOS or Linux, see [development](docs/development.md).

1. **Clone.** From the parent directory where you want the project:

   ```powershell
   git clone https://github.com/jupiterbouncer/xPasses.git
   cd xPasses
   ```

   You should see the root README and the `backend` and `frontend` directories.
2. **Install the backend.** From the repository root:

   ```powershell
   py -3.12 -m venv backend/.venv
   ./backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
   ```

   You should see pip finish installing the Python dependencies.
3. **Install the frontend.** From the root:

   ```powershell
   npm ci --prefix frontend
   ```

   You should see npm install the packages recorded in the frontend lockfile.
4. **Run both servers.** From the root:

   ```powershell
   npm run dev
   ```

   You should see FastAPI listening on port 8000 and Vite printing its local URL.
5. **Open the explorer.** Visit [localhost:5173](http://localhost:5173) in your browser. You should see Spain–Argentina and the starting-XI pitch. [Local health](http://127.0.0.1:8000/api/health) should report `ok`.

## Project structure

| Directory | Contents |
| --- | --- |
| `frontend/src` | Match selection, controls, pitch and analysis views |
| `backend/app` | API, data loading, passing calculations and models |
| `backend/demo_data` | Bundled match and season data |
| `backend/tests` | Backend checks |
| `api`, `scripts` | Hosting entrypoint and local launcher |
| `docs` | Guides, runbooks and decision records |

## Technology

React and TypeScript render the explorer with Vite, Tailwind CSS and D3. FastAPI serves the data. NetworkX builds passing networks, NumPy calculates zone values and scikit-learn groups possessions.

## Deployment

One Vercel project serves the built frontend and a Python function for `/api`. The function includes the match archives and the reference threat map. [Deployment and rollback](docs/deployment.md)

## Limitations

Coverage is a snapshot. The events describe the ball and leave most off-ball runs unobserved. In recent archives, receivers and possession boundaries are inferred. Short windows can have too few passes for a useful comparison.

## Data credit and licensing

**Data: StatsBomb** for StatsBomb fixtures and the reference threat model. Recent archives credit their own providers in the explorer. See [sources and reuse conditions](docs/data.md).

![StatsBomb logo](https://raw.githubusercontent.com/hudl/public-images/master/SB%20-%20Core%20Wordmark%20-%20Colour%20positive.svg)

TODO(decide): licence

## Documentation and credits

Start with the [documentation index](docs/README.md), [glossary](docs/glossary.md) or [maintainer handover](docs/handover.md). See [contributing](CONTRIBUTING.md) and [change history](CHANGELOG.md).

Maintained in [jupiterbouncer/xPasses](https://github.com/jupiterbouncer/xPasses). Match-data credits include StatsBomb, Noah Bair, RShiri, Footy Analysis, WhoScored, FotMob, openfootball and ESPN for the fixtures each supplies or verifies.

<details>
<summary>Earlier project notes, coverage snapshots and setup reference (preserved)</summary>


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

</details>
