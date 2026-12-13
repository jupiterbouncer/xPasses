"""Read the bundled match archives. Negative IDs keep provider IDs distinct from StatsBomb."""

import gzip
import json
import sqlite3
from contextlib import closing
from functools import lru_cache
from pathlib import Path

from pydantic import TypeAdapter

from app.config import DEMO_DIR
from app.data.schemas import CompetitionSeason, MatchSummaryInfo, Pass

ARCHIVE_DIR = DEMO_DIR / "archives"
PASS_LIST = TypeAdapter(list[Pass])


def _connect(path: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro&immutable=1", uri=True)


@lru_cache(maxsize=1)
def catalog():
    seasons = []
    fixtures = {}
    locations = {}
    for path in sorted(ARCHIVE_DIR.glob("*.sqlite3")):
        with closing(_connect(path)) as db:
            season = CompetitionSeason.model_validate_json(db.execute("SELECT info FROM season").fetchone()[0])
            matches = [MatchSummaryInfo.model_validate_json(info) for (info,) in db.execute("SELECT info FROM matches")]
        seasons.append(season)
        fixtures[season.competition_id, season.season_id] = sorted(
            matches, key=lambda m: (m.match_date, m.match_id), reverse=True
        )
        for match in matches:
            locations[match.match_id] = path
    return seasons, fixtures, locations


@lru_cache(maxsize=12)
def load_match(match_id: int):
    path = catalog()[2][match_id]
    with closing(_connect(path)) as db:
        info, starters, duration, passes, season = db.execute(
            "SELECT matches.info, starters, duration, passes, season.info FROM matches, season WHERE id = ?", (match_id,)
        ).fetchone()
    meta = json.loads(info)
    meta["max_minute"] = duration
    meta["sources"] = json.loads(season)["sources"]
    columns = json.loads(gzip.decompress(passes))
    rows = [dict(zip(columns, values), match_id=match_id) for values in zip(*columns.values(), strict=True)]
    return PASS_LIST.validate_python(rows), meta, json.loads(starters)
