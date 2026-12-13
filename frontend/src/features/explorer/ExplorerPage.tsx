import { useEffect, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../../api/client";
import type { ExplorerLayer, NetworkEdge, NetworkNode, PassFilterType } from "../../api/types";
import { StatusCard } from "../../components/StatusCard";
import { Pitch, edgeKey } from "../pitch/Pitch";
import { AnalysisPanel } from "./AnalysisPanel";
import { ExplainerPanel } from "./ExplainerPanel";
import { FilterBar, type TimeWindow } from "./FilterBar";
import { MatchSelector } from "./MatchSelector";
import { SimulationPanel } from "./SimulationPanel";
import { SummaryPanel } from "./SummaryPanel";

interface ExplorerPageProps {
  layer: ExplorerLayer;
  setLayer: (layer: ExplorerLayer) => void;
  compareMode: boolean;
  showExplainer: boolean;
  onCloseExplainer: () => void;
}

export function ExplorerPage({
  layer,
  setLayer,
  compareMode,
  showExplainer,
  onCloseExplainer,
}: ExplorerPageProps) {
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
    setSelectedCompetitionId(compId);
    const comp = competitionsQuery.data?.find((c) => c.competition_id === compId);
    setSelectedSeasonId(comp?.seasons[0]?.season_id ?? null);
    setSelectedMatchId(null);
    setSelectedTeam("");
    setSelectedNode(null);
    setSelectedEdge(null);
  }

  function handleSeasonChange(seasonId: number) {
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
    if (query.isLoading) {
      return (
        <StatusCard
          variant="loading"
          title="Loading pass network"
          description="Fetching match events and computing player positions."
        />
      );
    }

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
    if (!net) {
      return (
        <StatusCard
          variant="empty"
          title="Select a match"
          description="Pick a competition, season, match, and team above."
        />
      );
    }

    if (net.nodes.length === 0) {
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
      <div className="neo-card space-y-2.5">
        <div className="flex flex-wrap items-baseline justify-between gap-2">
          <h2 className="font-heading m-0 text-base font-bold" style={{ color: "var(--text-dark)" }}>
            {title}
          </h2>
          <span className="text-xs font-semibold" style={{ color: "var(--text-muted)" }}>
            {net.starters_only ? "Starting XI" : includeSubs ? "All players" : "Lineup unavailable · All players"} · {net.filtered_pass_count} passes · {net.nodes.length} players · {net.edges.length} links
          </span>
        </div>

        <Pitch
          nodes={net.nodes}
          edges={net.edges}
          teamSide={teamSide}
          teamName={net.team}
          selectedPlayer={selectedNode?.player ?? null}
          selectedEdgeKey={selectedEdge ? edgeKey(selectedEdge) : null}
          onSelectPlayer={setSelectedNode}
          onSelectEdge={setSelectedEdge}
          compact={compact}
        />

        <div className="flex flex-wrap items-center justify-between gap-2 text-[11px] font-medium" style={{ color: "var(--text-muted)" }}>
          <span>Node size = passes made · Ring = top hub · Dashed = &lt;{net.low_sample_threshold} passes</span>
          {net.edges.length === 0 && (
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

  return (
    <div className="neo-container space-y-4 py-5">
      <MatchSelector
        competitions={competitionsQuery.data ?? []}
        competitionsLoading={competitionsQuery.isLoading}
        competitionsError={
          competitionsQuery.isError ? String(competitionsQuery.error) : null
        }
        selectedCompetitionId={selectedCompetitionId}
        selectedSeasonId={selectedSeasonId}
        selectedMatchId={selectedMatchId}
        matches={matchesQuery.data ?? []}
        matchesLoading={matchesQuery.isLoading}
        teams={teamsQuery.data?.teams ?? []}
        teamsLoading={teamsQuery.isLoading}
        sources={teamsQuery.data?.sources}
        selectedTeam={selectedTeam}
        onSelectCompetition={handleCompetitionChange}
        onSelectSeason={handleSeasonChange}
        onSelectMatch={(id) => {
          setSelectedMatchId(id);
          setSelectedTeam("");
          setSelectedNode(null);
          setSelectedEdge(null);
        }}
        onSelectTeam={(team) => {
          setSelectedTeam(team);
          setSelectedNode(null);
          setSelectedEdge(null);
        }}
        onRetryCompetitions={() => competitionsQuery.refetch()}
      />

      {showExplainer && <ExplainerPanel onClose={onCloseExplainer} />}

      <div role="group" aria-label="Analysis layer" className="flex flex-wrap gap-2">
        {([["network", "Pass Network"], ["possession_value", "Threat Map (xT)"],
           ["sequence_clustering", "Build-up Styles"], ["simulation", "Possession Simulator"]] as const).map(([id, label]) =>
          <button key={id} type="button" aria-pressed={id === layer}
            className={`btn btn-sm ${id === layer ? "btn-primary" : "btn-outline"}`}
            onClick={() => setLayer(id)}>{label}</button>
        )}
      </div>

      {layer !== "simulation" && <FilterBar
        showNetworkFilters={layer === "network"}
        includeSubs={includeSubs}
        onChangeIncludeSubs={(enabled) => {
          setIncludeSubs(enabled);
          setSelectedNode(null);
          setSelectedEdge(null);
        }}
        maxMinute={maxMinute}
        windowA={windowA}
        windowB={windowB}
        onChangeWindowA={setWindowA}
        onChangeWindowB={setWindowB}
        passType={passType}
        onChangePassType={setPassType}
        minEdge={minEdge}
        onChangeMinEdge={setMinEdge}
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
    </div>
  );
}
