import { useId, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../../api/client";
import type { ModelLayer, PassSegment } from "../../api/types";
import { GlossaryTerm } from "../../components/GlossaryTerm";
import { StatusCard } from "../../components/StatusCard";
import { Pitch, type PitchGeometryHelpers } from "../pitch/Pitch";
import type { TimeWindow } from "./FilterBar";

interface AnalysisProps {
  layer: ModelLayer;
  matchId: number;
  team: string;
  teamSide: "home" | "away";
  window: TimeWindow;
}

function heatmap(surface: number[][], { xScale, yScale }: PitchGeometryHelpers) {
  const peak = Math.max(...surface.flat(), 1e-8);
  return surface.map((row, r) => row.map((value, c) => (
    <rect key={`${r}-${c}`} x={xScale(c * 10)} y={yScale(r * 10)}
      width={xScale(10) - xScale(0)} height={yScale(10) - yScale(0)}
      fill="var(--xt-high)" fillOpacity={0.8 * value / peak}>
      <title>{`Zone ${c + 1}, ${r + 1} · ${(value * 100).toFixed(1)}% xT`}</title>
    </rect>
  )));
}

export function trajectory(passes: PassSegment[], marker: string, { xScale, yScale }: PitchGeometryHelpers) {
  return <g>
    <defs><marker id={marker} viewBox="0 0 10 10" refX="9" refY="5" markerWidth="4" markerHeight="4" orient="auto">
      <path d="M0 0 L10 5 L0 10 Z" fill="var(--cluster-stroke)" />
    </marker></defs>
    {passes.map((p, i) => {
      const x = xScale(p.x), y = yScale(p.y);
      const endX = xScale(p.end_x), endY = yScale(p.end_y);
      const midX = (x + endX) / 2 - (endY - y) * 0.08;
      const midY = (y + endY) / 2 + (endX - x) * 0.08;
      return <path key={i} d={`M${x},${y} Q${midX},${midY} ${endX},${endY}`}
        className="edge-animated" fill="none" strokeWidth="3" stroke="var(--cluster-stroke)" markerEnd={`url(#${marker})`}>
        <title>{`${i + 1}. ${p.player} → ${p.recipient ?? "Unreceived"}`}</title>
      </path>;
    })}
  </g>;
}

export function AnalysisPanel({ layer, matchId, team, teamSide, window }: AnalysisProps) {
  const marker = useId();
  const [selected, setSelected] = useState(0);
  const query = useQuery({
    queryKey: [layer, matchId, team, window.startMin, window.endMin],
    queryFn: () => apiClient.getAnalysis(layer, matchId, team, window.startMin, window.endMin),
    staleTime: 30 * 60 * 1000,
  });
  if (query.isError) return <StatusCard variant="error" title="Could not load analysis"
    description={query.error.message} actionLabel="Retry" onAction={() => query.refetch()} />;
  if (!query.data) return <StatusCard variant="loading" title="Loading analysis" description="Reading match data." />;

  const data = query.data;
  const title = `${team} · ${window.startMin}′–${window.endMin}′`;
  const pitchProps = { nodes: [], edges: [], teamSide, teamName: team };
  if ("xt_surface" in data) return (
    <section className="neo-card space-y-3">
      <h2 className="font-heading text-base font-bold">{title}</h2>
      <Pitch {...pitchProps} pitchLabel={`Threat map for ${team}`} renderOverlay={helpers => heatmap(data.xt_surface, helpers)} />
      <p className="text-xs">Stronger shading means a higher chance of scoring from that zone. The reference sample is {data.training_sample}. <a className="underline" href="https://github.com/statsbomb/open-data" target="_blank" rel="noreferrer">StatsBomb Open Data</a></p>
      <h3 className="font-bold">Team <GlossaryTerm term="xt" label="xT" /> added · {data.team_total_xt.toFixed(3)}</h3>
      {data.player_xt.length === 0 ? <p>No passes in this window.</p> :
        <div className="grid gap-4 text-sm sm:grid-cols-2">
          <div><h4 className="font-bold">Player contributions</h4>
            <ol>{data.player_xt.map(p => <li className="flex justify-between gap-2" key={p.player}>
              <span>{p.player}</span><span>{p.total_xt.toFixed(3)}</span></li>)}</ol></div>
          <div><h4 className="font-bold">Top passes by xT</h4>
            <ol>{data.top_passes.map((p, i) => <li key={i}>{p.minute}′ {p.player} → {p.recipient ?? "Unreceived"} · {p.xt_added.toFixed(3)}</li>)}</ol></div>
        </div>}
    </section>
  );
  const cluster = data.clusters[selected] ?? data.clusters[0];
  return <section className="neo-card space-y-3">
    <h2 className="font-heading text-base font-bold">{title}</h2>
    {cluster ? <>
      <label className="flex flex-wrap items-center gap-2 text-sm font-semibold">Example passing chain
        <select className="neo-select" value={cluster.cluster_id} onChange={e => setSelected(e.target.selectedIndex)}>
          {data.clusters.map(c => <option key={c.cluster_id} value={c.cluster_id}>{c.label} · {c.count} chains</option>)}
        </select>
      </label>
      <Pitch {...pitchProps} pitchLabel={`Example passing chain for ${team}`}
        renderOverlay={helpers => trajectory(cluster.prototype_passes, marker, helpers)} />
      <p className="text-sm">This <GlossaryTerm term="build-up style" /> accounts for {cluster.count} of {data.total_sequences} chains ({cluster.share_pct.toFixed(0)}%). {cluster.summary}</p>
    </> : <p>No chains of three or more passes in this window.</p>}
  </section>;
}
