import type { PassFilterType } from "../../api/types";
import { GlossaryTerm } from "../../components/GlossaryTerm";

export interface TimeWindow {
  startMin: number;
  endMin: number;
}

interface FilterBarProps {
  maxMinute: number;
  windowA: TimeWindow;
  windowB: TimeWindow;
  onChangeWindowA: (w: TimeWindow) => void;
  onChangeWindowB: (w: TimeWindow) => void;
  passType: PassFilterType;
  onChangePassType: (t: PassFilterType) => void;
  minEdge: number;
  onChangeMinEdge: (v: number) => void;
  compareMode: boolean;
  showNetworkFilters: boolean;
  includeSubs: boolean;
  onChangeIncludeSubs: (enabled: boolean) => void;
}

const PASS_TYPE_OPTIONS: { value: PassFilterType; label: string; term?: string }[] = [
  { value: "all", label: "All" },
  { value: "progressive", label: "Progressive", term: "progressive pass" },
  { value: "into_final_third", label: "Final Third", term: "final third" },
  { value: "key_passes", label: "Key Passes", term: "key pass" },
];

export function FilterBar({
  maxMinute,
  windowA,
  windowB,
  onChangeWindowA,
  onChangeWindowB,
  passType,
  onChangePassType,
  minEdge,
  onChangeMinEdge,
  compareMode,
  showNetworkFilters,
  includeSubs,
  onChangeIncludeSubs,
}: FilterBarProps) {
  const safeMax = Math.max(90, maxMinute);

  function renderWindowControls(
    label: string,
    win: TimeWindow,
    onChange: (next: TimeWindow) => void
  ) {
    return (
      <div className="rounded-lg border p-2.5" style={{ borderColor: "var(--border-ink)", backgroundColor: "var(--bg-neutral)" }}>
        <div className="mb-1.5 flex flex-wrap items-center justify-between gap-2">
          <span className="text-xs font-bold" style={{ color: "var(--text-dark)" }}>
            {label}: {win.startMin}′–{win.endMin >= 90 && win.endMin === safeMax ? `${win.endMin}+` : `${win.endMin}′`}
          </span>
          <div className="flex gap-1">
            <button
              type="button"
              className="btn btn-outline btn-xs"
              onClick={() => onChange({ startMin: 0, endMin: safeMax })}
            >
              Full
            </button>
            <button
              type="button"
              className="btn btn-outline btn-xs"
              onClick={() => onChange({ startMin: 0, endMin: 45 })}
            >
              1H
            </button>
            <button
              type="button"
              className="btn btn-outline btn-xs"
              onClick={() => onChange({ startMin: 45, endMin: safeMax })}
            >
              2H+
            </button>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-3">
          <label className="flex flex-col text-[11px] font-semibold" style={{ color: "var(--text-muted)" }}>
            <span>From {win.startMin}′</span>
            <input
              type="range"
              min={0}
              max={safeMax}
              value={win.startMin}
              className="neo-range mt-1"
              onChange={(e) => {
                const nextStart = Math.min(Number(e.target.value), win.endMin);
                onChange({ startMin: nextStart, endMin: win.endMin });
              }}
            />
          </label>
          <label className="flex flex-col text-[11px] font-semibold" style={{ color: "var(--text-muted)" }}>
            <span>To {win.endMin}′</span>
            <input
              type="range"
              min={0}
              max={safeMax}
              value={win.endMin}
              className="neo-range mt-1"
              onChange={(e) => {
                const nextEnd = Math.max(Number(e.target.value), win.startMin);
                onChange({ startMin: win.startMin, endMin: nextEnd });
              }}
            />
          </label>
        </div>
      </div>
    );
  }

  return (
    <section className="neo-card space-y-3" aria-label="Analysis filters">
      <div className={`grid grid-cols-1 gap-3 ${compareMode ? "lg:grid-cols-2" : ""}`}>
        {renderWindowControls(compareMode ? "Window A" : "Minutes", windowA, onChangeWindowA)}
        {compareMode && renderWindowControls("Window B", windowB, onChangeWindowB)}
      </div>

      {showNetworkFilters && <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-xs font-bold uppercase tracking-wide" style={{ color: "var(--text-muted)" }}>
            Pass type
          </span>
          <div className="flex flex-wrap gap-1.5">
            {PASS_TYPE_OPTIONS.map((opt) => {
              const active = passType === opt.value;
              return (
                <button
                  key={opt.value}
                  type="button"
                  aria-pressed={active}
                  onClick={() => onChangePassType(opt.value)}
                  className={`btn btn-xs ${active ? "btn-primary" : "btn-outline"}`}
                >
                  {opt.label}
                </button>
              );
            })}
          </div>
          <span className="hidden text-xs sm:inline" style={{ color: "var(--text-muted)" }}>
            <GlossaryTerm term="progressive pass" label="?" />
          </span>
        </div>

        <label className="flex items-center gap-2 text-xs font-bold">
          <input type="checkbox" checked={includeSubs} onChange={e => onChangeIncludeSubs(e.target.checked)} />
          Include substitutes
        </label>

        <label className="flex items-center gap-3 text-xs font-bold" style={{ color: "var(--text-muted)" }}>
          <span>Min passes / link: {minEdge}+</span>
          <input
            type="range"
            min={1}
            max={15}
            value={minEdge}
            onChange={(e) => onChangeMinEdge(Number(e.target.value))}
            className="neo-range w-28"
          />
        </label>
      </div>}
    </section>
  );
}
