import { useRef, useState } from "react";
import { ChevronDown } from "lucide-react";
import { TraceButton } from "../../components/TraceButton";
import type { Competition, MatchItem, TeamInfo } from "../../api/types";

interface MatchSelectorProps {
  competitions: Competition[];
  competitionsLoading: boolean;
  selectedCompetitionId: number | null;
  selectedSeasonId: number | null;
  selectedMatchId: number | null;
  matches: MatchItem[];
  matchesLoading: boolean;
  teams: TeamInfo[];
  teamsLoading: boolean;
  selectedTeam: string;
  onSelectCompetition: (id: number) => void;
  onSelectSeason: (id: number) => void;
  onSelectMatch: (id: number) => void;
  onSelectTeam: (team: string) => void;
}

export function MatchSelector({
  competitions,
  competitionsLoading,
  selectedCompetitionId,
  selectedSeasonId,
  selectedMatchId,
  matches,
  matchesLoading,
  teams,
  teamsLoading,
  selectedTeam,
  onSelectCompetition,
  onSelectSeason,
  onSelectMatch,
  onSelectTeam,
}: MatchSelectorProps) {
  const activeComp = competitions.find((c) => c.competition_id === selectedCompetitionId);
  const seasons = activeComp?.seasons ?? [];

  const [open, setOpen] = useState(false);
  const changeButton = useRef<HTMLButtonElement>(null);
  const match = matches.find(m => m.match_id === selectedMatchId);
  return (
    <section className="fixture" aria-label="Match and team selector">
      <div className="fixture-heading">
        <div className="min-w-0">
          <p className="fixture-meta">{activeComp?.competition_name} {seasons.find(s => s.season_id === selectedSeasonId)?.season_name}{match && ` · ${match.match_date}`}</p>
          <h1>{match ? <>{match.home_team} <span className="score">{match.home_score}–{match.away_score}</span> {match.away_team}</> : matchesLoading || competitionsLoading ? "Loading match…" : "Select a match"}</h1>
        </div>
        <TraceButton ref={changeButton} className="control" aria-expanded={open} aria-controls="match-options" onClick={() => setOpen(!open)}>
          Change match <ChevronDown size={15} />
        </TraceButton>
      </div>
      <div id="match-options" hidden={!open} className="match-options reveal">
        <div className="min-w-0">
          <label
            htmlFor="competition-select"
            className="field-label"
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

        <div className="min-w-0">
          <label
            htmlFor="season-select"
            className="field-label"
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

        <div className="min-w-0">
          <label
            htmlFor="match-select"
            className="field-label"
            style={{ color: "var(--text-muted)" }}
          >
            Match
          </label>
          <select
            id="match-select"
            className="neo-input"
            disabled={matchesLoading || matches.length === 0}
            value={selectedMatchId ?? ""}
            onChange={e => {
              onSelectMatch(Number(e.target.value));
              setOpen(false);
              changeButton.current?.focus();
            }}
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


      </div>
      <div className="team-row" role="group" aria-label="Team to analyse">
        {teamsLoading && <span className="text-sm">Loading teams…</span>}
        {teams.map(team => (
          <TraceButton key={team.name} className="control team-control" aria-pressed={team.name === selectedTeam}
            onClick={() => onSelectTeam(team.name)}>{team.name}</TraceButton>
        ))}
      </div>
    </section>
  );
}
