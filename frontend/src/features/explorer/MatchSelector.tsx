import type { Competition, MatchItem, TeamInfo } from "../../api/types";

interface MatchSelectorProps {
  competitions: Competition[];
  competitionsLoading: boolean;
  competitionsError: string | null;
  selectedCompetitionId: number | null;
  selectedSeasonId: number | null;
  selectedMatchId: number | null;
  matches: MatchItem[];
  matchesLoading: boolean;
  teams: TeamInfo[];
  teamsLoading: boolean;
  sources?: Record<string, string>;
  selectedTeam: string;
  onSelectCompetition: (id: number) => void;
  onSelectSeason: (id: number) => void;
  onSelectMatch: (id: number) => void;
  onSelectTeam: (team: string) => void;
  onRetryCompetitions: () => void;
}

export function MatchSelector({
  competitions,
  competitionsLoading,
  competitionsError,
  selectedCompetitionId,
  selectedSeasonId,
  selectedMatchId,
  matches,
  matchesLoading,
  teams,
  teamsLoading,
  sources,
  selectedTeam,
  onSelectCompetition,
  onSelectSeason,
  onSelectMatch,
  onSelectTeam,
  onRetryCompetitions,
}: MatchSelectorProps) {
  const activeComp = competitions.find((c) => c.competition_id === selectedCompetitionId);
  const seasons = activeComp?.seasons ?? [];

  return (
    <section className="neo-card space-y-3" aria-label="Match and team selector">
      <div className="grid grid-cols-1 gap-3 md:grid-cols-12 md:items-end">
        <div className="md:col-span-3">
          <label
            htmlFor="competition-select"
            className="mb-1 block text-xs font-bold uppercase tracking-wide"
            style={{ color: "var(--text-muted)" }}
          >
            Competition
          </label>
          <select
            id="competition-select"
            className="neo-input"
            disabled={competitionsLoading || competitions.length === 0}
            value={selectedCompetitionId ?? ""}
            onChange={(e) => onSelectCompetition(Number(e.target.value))}
          >
            {competitionsLoading && <option value="">Loading...</option>}
            {!competitionsLoading &&
              competitions.map((comp) => (
                <option key={comp.competition_id} value={comp.competition_id}>
                  {comp.competition_name}
                </option>
              ))}
          </select>
        </div>

        <div className="md:col-span-2">
          <label
            htmlFor="season-select"
            className="mb-1 block text-xs font-bold uppercase tracking-wide"
            style={{ color: "var(--text-muted)" }}
          >
            Season
          </label>
          <select
            id="season-select"
            className="neo-input"
            disabled={seasons.length === 0}
            value={selectedSeasonId ?? ""}
            onChange={(e) => onSelectSeason(Number(e.target.value))}
          >
            {seasons.length === 0 && <option value="">—</option>}
            {seasons.map((s) => (
              <option key={s.season_id} value={s.season_id}>
                {s.season_name}
              </option>
            ))}
          </select>
        </div>

        <div className="md:col-span-4">
          <label
            htmlFor="match-select"
            className="mb-1 block text-xs font-bold uppercase tracking-wide"
            style={{ color: "var(--text-muted)" }}
          >
            Match
          </label>
          <select
            id="match-select"
            className="neo-input"
            disabled={matchesLoading || matches.length === 0}
            value={selectedMatchId ?? ""}
            onChange={(e) => onSelectMatch(Number(e.target.value))}
          >
            {matchesLoading && <option value="">Loading...</option>}
            {!matchesLoading && matches.length === 0 && <option value="">No matches</option>}
            {matches.map((m) => (
              <option key={m.match_id} value={m.match_id}>
                {m.match_date} · {m.home_team} {m.home_score}–{m.away_score} {m.away_team}
              </option>
            ))}
          </select>
        </div>

        <div className="md:col-span-3">
          <span
            className="mb-1 block text-xs font-bold uppercase tracking-wide"
            style={{ color: "var(--text-muted)" }}
          >
            Team
          </span>
          <div className="flex flex-wrap gap-2">
            {teamsLoading && (
              <span className="text-xs font-semibold" style={{ color: "var(--text-muted)" }}>
                Loading teams...
              </span>
            )}
            {!teamsLoading &&
              teams.map((t) => {
                const active = t.name === selectedTeam;
                const activeClass = t.side === "home" ? "btn-home" : "btn-away";
                return (
                  <button
                    key={t.name}
                    type="button"
                    onClick={() => onSelectTeam(t.name)}
                    aria-pressed={active}
                    className={`btn btn-sm flex-1 ${active ? activeClass : "btn-outline"}`}
                  >
                    <span className="truncate">{t.name}</span>
                  </button>
                );
              })}
          </div>
        </div>
      </div>

      {sources && (
        <div className="flex flex-wrap gap-x-3 gap-y-1 text-xs" aria-label="Match data sources">
          <span>Match data from</span>
          {Object.entries(sources).map(([name, url]) => (
            <a key={url} href={url} target="_blank" rel="noreferrer" className="underline">{name}</a>
          ))}
          {selectedMatchId != null && selectedMatchId < 0 && <span>Receivers and possessions are inferred from events.</span>}
        </div>
      )}

      {competitionsError && (
        <div className="flex items-center justify-between pt-1 text-xs">
          <span style={{ color: "var(--status-danger-text)" }}>
            Could not load competitions from backend.
          </span>
          <button type="button" onClick={onRetryCompetitions} className="btn btn-outline btn-xs">
            Retry
          </button>
        </div>
      )}
    </section>
  );
}
