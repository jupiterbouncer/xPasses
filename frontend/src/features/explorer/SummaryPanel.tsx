import type { NetworkEdge, NetworkNode, TeamSummary } from "../../api/types";
import { GlossaryTerm } from "../../components/GlossaryTerm";

interface SummaryPanelProps {
  summary: TeamSummary | undefined;
  isLoading: boolean;
  selectedNode: NetworkNode | null;
  selectedEdge: NetworkEdge | null;
  compact?: boolean;
}

export function SummaryPanel({
  summary,
  isLoading,
  selectedNode,
  selectedEdge,
}: SummaryPanelProps) {
  if (isLoading) {
    return (
      <div className="neo-card space-y-3">
        <div className="text-xs font-bold" style={{ color: "var(--text-muted)" }}>
          Loading summary...
        </div>
        <div className="h-14 rounded" style={{ backgroundColor: "var(--bg-neutral)" }} />
        <div className="grid grid-cols-2 gap-2.5">
          <div className="stat-card h-16" />
          <div className="stat-card h-16" />
        </div>
      </div>
    );
  }

  if (!summary) return null;

  return (
    <aside className="neo-card space-y-3.5" aria-label="Team passing summary">
      <div className="flex items-baseline justify-between gap-2">
        <h2 className="font-heading m-0 text-sm font-bold" style={{ color: "var(--text-dark)" }}>
          Team Summary
        </h2>
        <span className="text-xs font-semibold" style={{ color: "var(--text-muted)" }}>
          {summary.start_min}′–{summary.end_min}′
        </span>
      </div>

      {/* Plain-English narrative */}
      <p className="m-0 text-xs leading-relaxed" style={{ color: "var(--text-dark)" }}>
        {summary.tactical_summary}
      </p>

      {/* Selected Node or Edge readout */}
      {(selectedNode || selectedEdge) && (
        <div
          className="rounded-lg border p-2.5 text-xs"
          style={{ borderColor: "var(--border-ink)", backgroundColor: "var(--status-success-bg)" }}
        >
          {selectedNode && (
            <div>
              <div className="font-heading font-bold">
                {selectedNode.player}
                {selectedNode.jersey_number != null ? ` #${selectedNode.jersey_number}` : ""}
              </div>
              <div className="mt-0.5" style={{ color: "var(--text-muted)" }}>
                {selectedNode.passes_made} passes ({selectedNode.completion_pct.toFixed(1)}%
                accurate) · {selectedNode.passes_received} received
              </div>
            </div>
          )}
          {selectedEdge && (
            <div>
              <div className="font-heading font-bold">
                {selectedEdge.source} → {selectedEdge.target}
              </div>
              <div className="mt-0.5" style={{ color: "var(--text-muted)" }}>
                {selectedEdge.count} passes · {selectedEdge.completed} completed (
                {selectedEdge.completion_pct.toFixed(1)}%)
              </div>
            </div>
          )}
        </div>
      )}

      {/* Core 4 stat tiles */}
      <div className="grid grid-cols-2 gap-2.5">
        <div className="stat-card">
          <div className="stat-card-label">Passes</div>
          <div className="stat-card-value">{summary.total_passes}</div>
          <div className="stat-card-sub">{summary.completion_pct.toFixed(1)}% complete</div>
        </div>

        <div className="stat-card">
          <div className="stat-card-label">Team Shape</div>
          <div className="stat-card-value">{summary.avg_team_width.toFixed(0)}m wide</div>
          <div className="stat-card-sub">Avg height {summary.avg_team_depth.toFixed(0)}m</div>
        </div>

        <div className="stat-card col-span-2">
          <div className="stat-card-label">Most Connected Player</div>
          <div className="stat-card-value text-base">
            {summary.most_connected_player ? summary.most_connected_player.player : "—"}
          </div>
          <div className="stat-card-sub">
            {summary.most_connected_player
              ? `${summary.most_connected_player.total_involvements} involvements (${summary.most_connected_player.passes_made} made, ${summary.most_connected_player.passes_received} received)`
              : "No passes recorded"}
          </div>
        </div>

        <div className="stat-card col-span-2">
          <div className="stat-card-label">Busiest Passing Lane</div>
          <div className="stat-card-value text-sm">
            {summary.most_used_lane
              ? `${summary.most_used_lane.source} → ${summary.most_used_lane.target}`
              : "—"}
          </div>
          <div className="stat-card-sub">
            {summary.most_used_lane
              ? `${summary.most_used_lane.count} passes · ${summary.most_used_lane.completion_pct.toFixed(1)}% complete`
              : "No repeated links"}
          </div>
        </div>
      </div>

      {/* Minimal inline breakdown */}
      <div className="flex flex-wrap gap-x-4 gap-y-1 pt-1 text-xs font-semibold" style={{ color: "var(--text-muted)" }}>
        <span>
          {summary.progressive_passes} <GlossaryTerm term="progressive pass" label="progressive" />
        </span>
        <span>
          {summary.final_third_passes} <GlossaryTerm term="final third" label="final third" />
        </span>
        <span>
          {summary.key_passes} <GlossaryTerm term="key pass" label="key passes" />
        </span>
      </div>
    </aside>
  );
}
