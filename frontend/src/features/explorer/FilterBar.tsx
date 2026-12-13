import { TraceButton } from "../../components/TraceButton";
import type { PassFilterType } from "../../api/types";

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
  onToggleCompare: () => void;
  showNetworkFilters: boolean;
}

export function FilterBar(props: FilterBarProps) {
  const max = Math.max(90, props.maxMinute);
  function windowControls(label: string, win: TimeWindow, change: (w: TimeWindow) => void) {
    const preset = win.startMin === 0 && win.endMin === max ? "full" : win.startMin === 0 && win.endMin === 45 ? "first" : win.startMin === 45 && win.endMin === max ? "second" : "custom";
    return (
      <fieldset className="window-controls">
        <legend>{label}</legend>
        <select className="neo-input" aria-label={label + " preset"} value={preset}
          onChange={e => change(e.target.value === "first" ? { startMin: 0, endMin: 45 } :
            e.target.value === "second" ? { startMin: 45, endMin: max } : { startMin: 0, endMin: max })}>
          <option value="full">Full match</option><option value="first">First half</option>
          <option value="second">Second half onwards</option>
          {preset === "custom" && <option value="custom">Custom minutes</option>}
        </select>
        <div className="grid grid-cols-2 gap-4">
          <label>From {win.startMin}′
            <input type="range" min="0" max={max} value={win.startMin} onChange={e => change({ ...win, startMin: Math.min(+e.target.value, win.endMin) })} />
          </label>
          <label>To {win.endMin}′
            <input type="range" min="0" max={max} value={win.endMin} onChange={e => change({ ...win, endMin: Math.max(+e.target.value, win.startMin) })} />
          </label>
        </div>
      </fieldset>
    );
  }
  return (
    <section className="filter-panel reveal" aria-label="Analysis filters" id="analysis-filters">
      <div className="filter-group">
        {windowControls(props.compareMode ? "Window A" : "Minutes", props.windowA, props.onChangeWindowA)}
        {props.compareMode && windowControls("Window B", props.windowB, props.onChangeWindowB)}
        <TraceButton className="control" aria-pressed={props.compareMode} onClick={props.onToggleCompare}>Compare windows</TraceButton>
      </div>
      {props.showNetworkFilters && <div className="network-filters">
        <label>Pass type
          <select className="neo-input" value={props.passType} onChange={e => props.onChangePassType(e.target.value as PassFilterType)}>
            <option value="all">All passes</option><option value="progressive">Progressive</option>
            <option value="into_final_third">Into final third</option><option value="key_passes">Key passes</option>
          </select>
        </label>
        <label>Minimum passes per link · {props.minEdge}
          <input type="range" min="1" max="15" value={props.minEdge} onChange={e => props.onChangeMinEdge(+e.target.value)} />
        </label>
      </div>}
    </section>
  );
}
