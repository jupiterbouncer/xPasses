import { useEffect, useState } from "react";
import { CircleHelp, ListFilter, UsersRound } from "lucide-react";
import { TraceButton } from "../../components/TraceButton";
import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../../api/client";
import type { ExplorerLayer, PassNetwork, NetworkEdge, NetworkNode, PassFilterType } from "../../api/types";
import { StatusCard } from "../../components/StatusCard";
import { Pitch, edgeKey } from "../pitch/Pitch";
import { AnalysisPanel } from "./AnalysisPanel";
import { ExplainerPanel } from "./ExplainerPanel";
import { FilterBar, type TimeWindow } from "./FilterBar";
import { MatchSelector } from "./MatchSelector";
import { SimulationPanel } from "./SimulationPanel";
import { SummaryPanel } from "./SummaryPanel";

export function ExplorerPage() {
  const [layer, setLayer] = useState<ExplorerLayer>("network");
  const [compare, setCompare] = useState(false);
  const compareMode = compare && layer !== "simulation";
  const [showFilters, setShowFilters] = useState(false);
  const [showExplainer, setShowExplainer] = useState(false);
  const [animateGraph, setAnimateGraph] = useState(true);
  const [selectedCompetitionId, setSelectedCompetitionId] = useState<number | null>(null);
  const [selectedSeasonId, setSelectedSeasonId] = useState<number | null>(null);
  const [selectedMatchId, setSelectedMatchId] = useState<number | null>(null);
  const [selectedTeam, setSelectedTeam] = useState<string>("");

  const [windowA, setWindowA] = useState<TimeWindow>({ startMin: 0, endMin: 95 });
  const [windowB, setWindowB] = useState<TimeWindow>({ startMin: 45, endMin: 95 });
  const [passType, setPassType] = useState<PassFilterType>("all");
  const [minEdge, setMinEdge] = useState<number>(5);
  const [includeSubs, setIncludeSubs] = useState(false);

  const [selectedNode, setSelectedNode] = useState<NetworkNode | null>(null);
  const [selectedEdge, setSelectedEdge] = useState<NetworkEdge | null>(null);

  const competitionsQuery = useQuery({
    queryKey: ["competitions"],
    queryFn: apiClient.getCompetitions,
    staleTime: 1000 * 60 * 30,
  });

  useEffect(() => {
    const comps = competitionsQuery.data;
    if (!comps || comps.length === 0) return;
    if (selectedCompetitionId == null) {
      const firstComp = comps[0];
      setSelectedCompetitionId(firstComp.competition_id);
      if (firstComp.seasons.length > 0) {
        setSelectedSeasonId(firstComp.seasons[0].season_id);
      }
    }
  }, [competitionsQuery.data, selectedCompetitionId]);

  const matchesQuery = useQuery({
    queryKey: ["matches", selectedCompetitionId, selectedSeasonId],
    queryFn: () => apiClient.getMatches(selectedCompetitionId!, selectedSeasonId!),
    enabled: selectedCompetitionId != null && selectedSeasonId != null,
    staleTime: 1000 * 60 * 30,
  });

  useEffect(() => {
    const matches = matchesQuery.data;
    if (!matches || matches.length === 0) return;
    if (selectedMatchId == null || !matches.some((m) => m.match_id === selectedMatchId)) {
      setSelectedMatchId(matches[0].match_id);
      setSelectedTeam("");
    }
  }, [matchesQuery.data, selectedMatchId]);

  const teamsQuery = useQuery({
    queryKey: ["matchTeams", selectedMatchId],
    queryFn: () => apiClient.getMatchTeams(selectedMatchId!),
    enabled: selectedMatchId != null,
    staleTime: 1000 * 60 * 30,
  });

  const maxMinute = teamsQuery.data?.max_minute ?? 95;

  useEffect(() => {
    const data = teamsQuery.data;
    if (!data) return;

    const maxMin = Math.max(90, data.max_minute);
    setWindowA((prev) =>
      compareMode
        ? { startMin: 0, endMin: 45 }
        : { startMin: Math.min(prev.startMin, maxMin), endMin: maxMin }
    );
    setWindowB({ startMin: 45, endMin: maxMin });

    if (data.teams.length > 0 && !data.teams.some((t) => t.name === selectedTeam)) {
      setSelectedTeam(data.teams[0].name);
      setSelectedNode(null);
      setSelectedEdge(null);
    }
  }, [teamsQuery.data, selectedTeam, compareMode]);

  const activeTeamInfo = teamsQuery.data?.teams.find((t) => t.name === selectedTeam);
  const teamSide: "home" | "away" = activeTeamInfo?.side ?? "home";

  const networkEnabled = layer === "network" && selectedMatchId != null && Boolean(selectedTeam);
  // Keep the current pitch mounted while filters refresh the same team's events.
  const sameTeamNetwork = (previous?: PassNetwork) =>
    previous?.match_id === selectedMatchId && previous?.team === selectedTeam ? previous : undefined;
  const networkQueryA = useQuery({
    queryKey: [
      "network",
      selectedMatchId,
      selectedTeam,
      windowA.startMin,
      windowA.endMin,
      passType,
      minEdge,
      includeSubs,
    ],
    queryFn: () =>
      apiClient.getPassNetwork({
        matchId: selectedMatchId!,
        team: selectedTeam,
        startMin: windowA.startMin,
        endMin: windowA.endMin,
        passType,
        minEdge,
        includeSubs,
      }),
    enabled: networkEnabled,
    placeholderData: sameTeamNetwork,
  });

  const summaryQueryA = useQuery({
    queryKey: ["summary", selectedMatchId, selectedTeam, windowA.startMin, windowA.endMin],
    queryFn: () =>
      apiClient.getMatchSummary({
        matchId: selectedMatchId!,
        team: selectedTeam,
        startMin: windowA.startMin,
        endMin: windowA.endMin,
      }),
    enabled: networkEnabled,
  });

  const networkQueryB = useQuery({
    queryKey: [
      "network",
      selectedMatchId,
      selectedTeam,
      windowB.startMin,
      windowB.endMin,
      passType,
      minEdge,
      includeSubs,
    ],
    queryFn: () =>
      apiClient.getPassNetwork({
        matchId: selectedMatchId!,
        team: selectedTeam,
        startMin: windowB.startMin,
        endMin: windowB.endMin,
        passType,
        minEdge,
        includeSubs,
      }),
    enabled: compareMode && networkEnabled,
    placeholderData: sameTeamNetwork,
  });

  const summaryQueryB = useQuery({
    queryKey: ["summary", selectedMatchId, selectedTeam, windowB.startMin, windowB.endMin],
    queryFn: () =>
      apiClient.getMatchSummary({
        matchId: selectedMatchId!,
        team: selectedTeam,
        startMin: windowB.startMin,
        endMin: windowB.endMin,
      }),
    enabled: compareMode && networkEnabled,
  });

  function handleCompetitionChange(compId: number) {
    setIncludeSubs(false);
    setAnimateGraph(true);
    setSelectedCompetitionId(compId);
    const comp = competitionsQuery.data?.find((c) => c.competition_id === compId);
    setSelectedSeasonId(comp?.seasons[0]?.season_id ?? null);
    setSelectedMatchId(null);
    setSelectedTeam("");
    setSelectedNode(null);
    setSelectedEdge(null);
  }

  function handleSeasonChange(seasonId: number) {
    setIncludeSubs(false);
    setAnimateGraph(true);
    setSelectedSeasonId(seasonId);
    setSelectedMatchId(null);
    setSelectedTeam("");
    setSelectedNode(null);
    setSelectedEdge(null);
  }

  function renderPitchCard(
    title: string,
    query: typeof networkQueryA,
    compact: boolean
  ) {
    if (query.isError) {
      return (
        <StatusCard
          variant="error"
          title="Could not load pass network"
          description={
            query.error instanceof Error
              ? query.error.message
              : "Check that the backend API is running."
          }
          actionLabel="Retry"
          onAction={() => query.refetch()}
        />
      );
    }

    const net = query.data;
    if (!net && (matchesQuery.isError || teamsQuery.isError)) {
      return <StatusCard variant="error" title="Could not load match details" description="Retry to load this fixture."
        actionLabel="Retry" onAction={() => matchesQuery.isError ? void matchesQuery.refetch() : void teamsQuery.refetch()} />;
    }
    if (!net && matchesQuery.isSuccess && !matchesQuery.data.length) {
      return <StatusCard variant="empty" title="No matches in this season" description="Choose another season under Change match." />;
    }
    if (net && net.nodes.length === 0) {
      return (
        <StatusCard
          variant="empty"
          title="No passes match these filters"
          description="Widen the minute range, switch Pass Type to All, or lower minimum links."
          actionLabel="Reset filters"
          onAction={() => {
            setPassType("all");
            setMinEdge(1);
            setWindowA({ startMin: 0, endMin: Math.max(90, maxMinute) });
          }}
        />
      );
    }

    return (
      <div className="neo-card pitch-card space-y-2.5" aria-busy={query.isFetching}>
        <div className="flex flex-wrap items-baseline justify-between gap-2">
          <h2 className="font-heading m-0 text-base font-bold" style={{ color: "var(--text-dark)" }}>
            {net ? title : "Loading pass network…"}
          </h2>
          <span className="text-xs font-semibold" style={{ color: "var(--text-muted)" }}>
            {net && <>{net.starters_only ? "Starting XI" : includeSubs ? "All players" : "Lineup unavailable · All players"} · {net.filtered_pass_count} passes · {net.nodes.length} players · {net.edges.length} links</>}
          </span>
        </div>

        <Pitch
          nodes={net?.nodes ?? []}
          graphScope={`${selectedMatchId}-${selectedTeam}`}
          animateGraph={animateGraph}
          edges={net?.edges ?? []}
          teamSide={teamSide}
          teamName={net?.team ?? selectedTeam}
          selectedPlayer={selectedNode?.player ?? null}
          selectedEdgeKey={selectedEdge ? edgeKey(selectedEdge) : null}
          onSelectPlayer={setSelectedNode}
          onSelectEdge={setSelectedEdge}
          compact={compact}
        />

        <div className="flex flex-wrap items-center justify-between gap-2 text-[11px] font-medium" style={{ color: "var(--text-muted)" }}>
          <span>Larger circles indicate more passes.</span>
          {net?.edges.length === 0 && (
            <button
              type="button"
              onClick={() => setMinEdge(1)}
              className="btn btn-outline btn-xs"
            >
              Show 1+ links
            </button>
          )}
        </div>
      </div>
    );
  }

  const sources = teamsQuery.data?.sources;
  const credits = sources && <footer className="match-credits" aria-label="Match data sources">
    <span>Match data from </span>{Object.entries(sources).map(([name, url]) =>
      <a key={url} href={url} target="_blank" rel="noreferrer">{name}</a>)}
    {selectedMatchId != null && selectedMatchId < 0 && <small>Receivers and possessions are inferred from events.</small>}
  </footer>;

  return (
    <div className="neo-container explorer space-y-4 py-5">
      <MatchSelector
        competitions={competitionsQuery.data ?? []}
        competitionsLoading={competitionsQuery.isLoading}
        selectedCompetitionId={selectedCompetitionId}
        selectedSeasonId={selectedSeasonId}
        selectedMatchId={selectedMatchId}
        matches={matchesQuery.data ?? []}
        matchesLoading={matchesQuery.isLoading}
        teams={teamsQuery.data?.teams ?? []}
        teamsLoading={teamsQuery.isLoading}
        selectedTeam={selectedTeam}
        onSelectCompetition={handleCompetitionChange}
        onSelectSeason={handleSeasonChange}
        onSelectMatch={(id) => {
          setAnimateGraph(true);
          setIncludeSubs(false);
          setSelectedMatchId(id);
          setSelectedTeam("");
          setSelectedNode(null);
          setSelectedEdge(null);
        }}
        onSelectTeam={(team) => {
          setAnimateGraph(true);
          setSelectedTeam(team);
          setSelectedNode(null);
          setSelectedEdge(null);
        }}
      />

      <div className="analysis-toolbar">
        <label className="analysis-view">
          <span className="sr-only">Analysis view</span>
          <select value={layer} onChange={e => { setLayer(e.target.value as ExplorerLayer); setAnimateGraph(true); }}>
            <option value="network">Pass network</option><option value="possession_value">Threat map (xT)</option>
            <option value="sequence_clustering">Build-up styles</option><option value="simulation">Possession simulator</option>
          </select>
        </label>
        {layer === "network" && <TraceButton className="control" aria-pressed={includeSubs}
          onClick={() => { setIncludeSubs(!includeSubs); setAnimateGraph(true); setSelectedNode(null); setSelectedEdge(null); }}>
          <UsersRound size={16} /> Include substitutes
        </TraceButton>}
        {layer !== "simulation" && <TraceButton className="control" aria-expanded={showFilters}
          aria-controls="analysis-filters" onClick={() => setShowFilters(!showFilters)}>
          <ListFilter size={16} /> Filters
        </TraceButton>}
        {layer === "network" && <button className="help-control" aria-expanded={showExplainer}
          onClick={() => setShowExplainer(!showExplainer)}><CircleHelp size={16} /> Help</button>}
      </div>
      {layer === "network" && showExplainer && <ExplainerPanel onClose={() => setShowExplainer(false)} />}
      {layer !== "simulation" && showFilters && <FilterBar
        showNetworkFilters={layer === "network"}
        maxMinute={maxMinute}
        windowA={windowA}
        windowB={windowB}
        onChangeWindowA={win => { setAnimateGraph(false); setWindowA(win); }}
        onChangeWindowB={win => { setAnimateGraph(false); setWindowB(win); }}
        passType={passType}
        onChangePassType={type => { setAnimateGraph(true); setPassType(type); }}
        minEdge={minEdge}
        onChangeMinEdge={min => { setAnimateGraph(false); setMinEdge(min); }}
        onToggleCompare={() => setCompare(!compare)}
        compareMode={compareMode}
      />}

      {competitionsQuery.isError && (
        <StatusCard
          variant="error"
          title="Backend API unreachable"
          description="Could not reach FastAPI on /api/competitions. Start both servers with 'npm run dev'."
          actionLabel="Retry"
          onAction={() => competitionsQuery.refetch()}
        />
      )}

      {layer === "simulation" && selectedMatchId != null && selectedTeam &&
        <SimulationPanel key={`${selectedMatchId}-${selectedTeam}`} matchId={selectedMatchId} team={selectedTeam} teamSide={teamSide} />}

      {layer !== "network" && layer !== "simulation" && selectedMatchId != null && selectedTeam && (
        <div className={compareMode ? "grid gap-4 lg:grid-cols-2" : "max-w-4xl"}>
          {(compareMode ? [windowA, windowB] : [windowA]).map((win, i) =>
            <AnalysisPanel key={`${i}-${selectedMatchId}-${selectedTeam}-${win.startMin}-${win.endMin}`}
              layer={layer} matchId={selectedMatchId} team={selectedTeam} teamSide={teamSide} window={win} />
          )}
        </div>
      )}

      {!competitionsQuery.isError && layer === "network" && !compareMode && (
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-12 lg:items-start">
          <div className="lg:col-span-8">
            {renderPitchCard(
              selectedTeam
                ? `${selectedTeam} (${windowA.startMin}′–${windowA.endMin}′)`
                : "Pass Network",
              networkQueryA,
              false
            )}
            {credits}
          </div>
          <div className="lg:col-span-4">
            <SummaryPanel
              summary={summaryQueryA.data}
              isLoading={summaryQueryA.isLoading}
              selectedNode={selectedNode}
              selectedEdge={selectedEdge}
            />
          </div>
        </div>
      )}

      {!competitionsQuery.isError && layer === "network" && compareMode && (
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          <div className="space-y-4">
            {renderPitchCard(
              `${selectedTeam || "Team"} · ${windowA.startMin}′–${windowA.endMin}′`,
              networkQueryA,
              true
            )}
            <SummaryPanel
              summary={summaryQueryA.data}
              isLoading={summaryQueryA.isLoading}
              selectedNode={selectedNode}
              selectedEdge={selectedEdge}
              compact
            />
          </div>
          <div className="space-y-4">
            {renderPitchCard(
              `${selectedTeam || "Team"} · ${windowB.startMin}′–${windowB.endMin}′`,
              networkQueryB,
              true
            )}
            <SummaryPanel
              summary={summaryQueryB.data}
              isLoading={summaryQueryB.isLoading}
              selectedNode={selectedNode}
              selectedEdge={selectedEdge}
              compact
            />
          </div>
        </div>
      )}
      {(layer !== "network" || compareMode) && credits}
    </div>
  );
}
