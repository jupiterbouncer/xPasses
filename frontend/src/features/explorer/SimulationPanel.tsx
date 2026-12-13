import { useId, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../../api/client";
import { StatusCard } from "../../components/StatusCard";
import { Pitch } from "../pitch/Pitch";
import { trajectory } from "./AnalysisPanel";

export function SimulationPanel({ matchId, team, teamSide }: {
  matchId: number; team: string; teamSide: "home" | "away";
}) {
  const [zone, setZone] = useState<[number, number]>();
  const marker = useId();
  const query = useQuery({
    queryKey: ["simulation", matchId, team, zone],
    queryFn: () => apiClient.simulate(matchId, team, zone),
    staleTime: 30 * 60 * 1000,
  });
  if (query.isError) return <StatusCard variant="error" title="Could not simulate possession"
    description={query.error.message} actionLabel="Retry" onAction={() => query.refetch()} />;
  const data = query.data;
  if (!data) return <StatusCard variant="loading" title="Simulating possessions" description={team} />;

  const supported = new Set(data.supported_zones.map(([c, r]) => r * 8 + c));
  const selected = data.start_row * 8 + data.start_col;
  return <section className="neo-card max-w-4xl space-y-3">
    <h2 className="font-heading text-base font-bold">{team} · Full match</h2>
    <p className="text-sm">How often does a passing chain from this zone reach the final third?</p>
    <label className="flex flex-wrap items-center gap-2 text-sm">Starting zone
      <select className="neo-select" value={selected}
        onChange={e => { const id = Number(e.target.value); setZone([id % 8, Math.floor(id / 8)]); }}>
        {!supported.has(selected) && <option value={selected}>Column {data.start_col + 1}, row {data.start_row + 1} · no samples</option>}
        {data.supported_zones.map(([c,r]) => <option key={r * 8 + c} value={r * 8 + c}>Column {c + 1}, row {r + 1}</option>)}
      </select>
    </label>
    <Pitch nodes={[]} edges={[]} teamSide={teamSide} teamName={team} pitchLabel={`Simulated possession for ${team}`}
      renderOverlay={helpers => <>
        {Array.from({length: 64}, (_, id) => {
          const c = id % 8, r = Math.floor(id / 8);
          return <rect key={id} x={helpers.xScale(c * 10)} y={helpers.yScale(r * 10)}
            width={helpers.xScale(10) - helpers.xScale(0)} height={helpers.yScale(10) - helpers.yScale(0)}
            stroke="var(--pitch-line)" strokeOpacity={0.24} fill="var(--xt-high)"
            fillOpacity={id === selected ? 0.8 : supported.has(id) ? 0.22 : 0}
            className="cursor-pointer" onClick={() => setZone([c,r])}>
            <title>Column {c + 1}, row {r + 1}</title></rect>;
        })}
        <g pointerEvents="none">{trajectory(data.example_passes, marker, helpers)}</g>
      </>} />
    {data.entry_rate === null ? <p>No training passes from this zone. Choose a shaded cell.</p> : <>
      <p className="text-sm"><strong>{(100 * data.entry_rate).toFixed(1)}% reached the final third</strong>
        {" "}({data.entries} of {data.rollouts} simulated chains). The arrows show one simulated example.</p>
      <p className="text-xs">{data.stops} stopped · {data.unresolved} unresolved ({(100 * (data.unresolved_rate ?? 0)).toFixed(1)}%).
        {" "}{data.training_passes} training passes originated here, and {data.training_starts} training chains started here.</p>
    </>}
    <p className="text-sm">{data.observed_rate === null ? "No held-out chains started in this zone." :
      `In the held-out possessions, ${data.held_out_entries} of ${data.held_out_chains} chains starting here reached the final third (${(100 * data.observed_rate).toFixed(1)}%).`}</p>
  </section>;
}
