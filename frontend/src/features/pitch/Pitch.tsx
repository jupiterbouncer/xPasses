import { useId, useLayoutEffect, useMemo, useRef, useState, type ReactNode } from "react";
import * as d3 from "d3";
import type { NetworkEdge, NetworkNode } from "../../api/types";

export interface PitchGeometryHelpers {
  xScale: d3.ScaleLinear<number, number>;
  yScale: d3.ScaleLinear<number, number>;
}

interface PitchProps {
  nodes: NetworkNode[];
  edges: NetworkEdge[];
  teamSide: "home" | "away";
  teamName: string;
  selectedPlayer?: string | null;
  selectedEdgeKey?: string | null;
  onSelectPlayer?: (node: NetworkNode | null) => void;
  onSelectEdge?: (edge: NetworkEdge | null) => void;
  /** Future Phase 2+ overlay hook (heatmaps, xT 12x8 surface, simulated trajectories). */
  renderOverlay?: (helpers: PitchGeometryHelpers) => ReactNode;
  compact?: boolean;
  pitchLabel?: string;
  graphScope?: string;
  animateGraph?: boolean;
}

const SVG_WIDTH = 760;
const SVG_HEIGHT = 516;
const PITCH_LEFT = 32;
const PITCH_RIGHT = 728;
const PITCH_TOP = 20;
const PITCH_BOTTOM = 484;

type HoverTooltip =
  | {
      kind: "node";
      x: number;
      y: number;
      node: NetworkNode;
    }
  | {
      kind: "edge";
      x: number;
      y: number;
      edge: NetworkEdge;
    };

function shortName(fullName: string): string {
  const parts = fullName.trim().split(/\s+/);
  if (parts.length <= 1) return fullName;
  return parts.length === 2 ? parts[1] : parts.slice(-2).join(" ");
}

export function edgeKey(edge: Pick<NetworkEdge, "source" | "target">): string {
  return `${edge.source}__${edge.target}`;
}

// React owns the active marks; the exit layer holds inert copies only during a fade.
function GraphLayer({ children, animate }: { children: ReactNode; animate: boolean }) {
  const active = useRef<SVGGElement>(null);
  const exits = useRef<SVGGElement>(null);
  const previous = useRef(new Map<string, Element>());
  useLayoutEffect(() => {
    if (!active.current || !exits.current) return;
    const current = new Map(Array.from(active.current.children, el => [el.getAttribute("data-mark")!, el]));
    const motion = animate && !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    for (const ghost of Array.from(exits.current.children)) {
      if (!motion || current.has(ghost.getAttribute("data-mark")!)) ghost.remove();
    }
    if (motion) {
      for (const [id, el] of previous.current) {
        if (current.has(id)) continue;
        const ghost = el.cloneNode(true) as SVGElement;
        exits.current.appendChild(ghost);
        const fade = ghost.animate([{ opacity: el.getAttribute("opacity") ?? 1 }, { opacity: 0 }], 180);
        fade.onfinish = () => ghost.remove();
      }
      for (const [id, el] of current) {
        if (!previous.current.has(id)) el.animate([{ opacity: 0 }, { opacity: el.getAttribute("opacity") ?? 1 }], 180);
      }
    }
    previous.current = current;
  });
  return <><g ref={exits} aria-hidden="true" pointerEvents="none" /><g ref={active}>{children}</g></>;
}

export function Pitch({
  nodes,
  edges,
  teamSide,
  teamName,
  selectedPlayer,
  selectedEdgeKey,
  onSelectPlayer,
  onSelectEdge,
  renderOverlay,
  compact = false,
  pitchLabel,
  graphScope = teamName,
  animateGraph = false,
}: PitchProps) {
  const [tooltip, setTooltip] = useState<HoverTooltip | null>(null);

  const xScale = useMemo(
    () => d3.scaleLinear().domain([0, 120]).range([PITCH_LEFT, PITCH_RIGHT]),
    []
  );
  const yScale = useMemo(
    () => d3.scaleLinear().domain([0, 80]).range([PITCH_TOP, PITCH_BOTTOM]),
    []
  );

  const nodeMap = useMemo(() => {
    const map = new Map<string, NetworkNode>();
    for (const n of nodes) map.set(n.player, n);
    return map;
  }, [nodes]);

  const maxPasses = useMemo(
    () => Math.max(1, ...nodes.map((n) => n.passes_made)),
    [nodes]
  );

  const maxEdgeCount = useMemo(
    () => Math.max(1, ...edges.map((e) => e.count)),
    [edges]
  );

  const radiusScale = useMemo(
    () =>
      d3
        .scaleSqrt()
        .domain([1, maxPasses])
        .range(compact ? [10, 19] : [12, 22]),
    [maxPasses, compact]
  );

  const strokeScale = useMemo(
    () =>
      d3
        .scaleLinear()
        .domain([1, maxEdgeCount])
        .range(compact ? [1.8, 6.5] : [2, 8.5]),
    [maxEdgeCount, compact]
  );

  const teamFillVar = teamSide === "home" ? "var(--team-home)" : "var(--team-away)";
  const teamTextVar = teamSide === "home" ? "var(--team-home-text)" : "var(--team-away-text)";
  const pitchId = useId();
  const markerId = `arrow-${pitchId}`;
  const markerActiveId = `arrow-active-${pitchId}`;

  const stripes = useMemo(() => d3.range(0, 120, 12), []);
  const arcRx = xScale(10) - xScale(0);
  const arcRy = yScale(10) - yScale(0);

  return (
    <div className="relative w-full select-none">
      <svg
        viewBox={`0 0 ${SVG_WIDTH} ${SVG_HEIGHT}`}
        role="img"
        aria-label={pitchLabel ?? `Pass network pitch for ${teamName}`}
        className="h-auto w-full block rounded-lg"
        onClick={() => {
          onSelectPlayer?.(null);
          onSelectEdge?.(null);
        }}
      >
        <defs>
          <marker
            id={markerId}
            viewBox="0 0 10 10"
            refX="7"
            refY="5"
            markerWidth="5"
            markerHeight="5"
            orient="auto-start-reverse"
          >
            <path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="var(--pitch-line)" />
          </marker>
          <marker
            id={markerActiveId}
            viewBox="0 0 10 10"
            refX="7"
            refY="5"
            markerWidth="5.5"
            markerHeight="5.5"
            orient="auto-start-reverse"
          >
            <path d="M 0 1 L 9 5 L 0 9 z" fill="var(--accent-highlight)" />
          </marker>
        </defs>

        {/* Mown pitch stripes */}
        <g aria-hidden="true">
          {stripes.map((startX, idx) => (
            <rect
              key={startX}
              x={xScale(startX)}
              y={yScale(0)}
              width={xScale(startX + 12) - xScale(startX)}
              height={yScale(80) - yScale(0)}
              fill={idx % 2 === 0 ? "var(--pitch-turf-light)" : "var(--pitch-turf-stripe)"}
            />
          ))}
        </g>

        {/* StatsBomb 120x80 Pitch Markings */}
        <g
          fill="none"
          stroke="var(--pitch-line)"
          strokeWidth={1.6}
          strokeLinejoin="round"
          strokeLinecap="round"
          aria-hidden="true"
        >
          <rect
            x={xScale(0)}
            y={yScale(0)}
            width={xScale(120) - xScale(0)}
            height={yScale(80) - yScale(0)}
          />
          <line x1={xScale(60)} y1={yScale(0)} x2={xScale(60)} y2={yScale(80)} />
          <circle cx={xScale(60)} cy={yScale(40)} r={arcRx} />
          <circle cx={xScale(60)} cy={yScale(40)} r={2.4} fill="var(--pitch-line)" />

          <rect
            x={xScale(0)}
            y={yScale(18)}
            width={xScale(18) - xScale(0)}
            height={yScale(62) - yScale(18)}
          />
          <rect
            x={xScale(0)}
            y={yScale(30)}
            width={xScale(6) - xScale(0)}
            height={yScale(50) - yScale(30)}
          />
          <rect
            x={xScale(-2)}
            y={yScale(36)}
            width={xScale(0) - xScale(-2)}
            height={yScale(44) - yScale(36)}
          />
          <circle cx={xScale(12)} cy={yScale(40)} r={2.2} fill="var(--pitch-line)" />
          <path
            d={`M ${xScale(18)} ${yScale(32)} A ${arcRx} ${arcRy} 0 0 1 ${xScale(18)} ${yScale(48)}`}
          />

          <rect
            x={xScale(102)}
            y={yScale(18)}
            width={xScale(120) - xScale(102)}
            height={yScale(62) - yScale(18)}
          />
          <rect
            x={xScale(114)}
            y={yScale(30)}
            width={xScale(120) - xScale(114)}
            height={yScale(50) - yScale(30)}
          />
          <rect
            x={xScale(120)}
            y={yScale(36)}
            width={xScale(122) - xScale(120)}
            height={yScale(44) - yScale(36)}
          />
          <circle cx={xScale(108)} cy={yScale(40)} r={2.2} fill="var(--pitch-line)" />
          <path
            d={`M ${xScale(102)} ${yScale(32)} A ${arcRx} ${arcRy} 0 0 0 ${xScale(102)} ${yScale(48)}`}
          />

          <path
            d={`M ${xScale(1)} ${yScale(0)} A ${xScale(1) - xScale(0)} ${yScale(1) - yScale(0)} 0 0 1 ${xScale(0)} ${yScale(1)}`}
          />
          <path
            d={`M ${xScale(119)} ${yScale(0)} A ${xScale(1) - xScale(0)} ${yScale(1) - yScale(0)} 0 0 0 ${xScale(120)} ${yScale(1)}`}
          />
          <path
            d={`M ${xScale(0)} ${yScale(79)} A ${xScale(1) - xScale(0)} ${yScale(1) - yScale(0)} 0 0 1 ${xScale(1)} ${yScale(80)}`}
          />
          <path
            d={`M ${xScale(120)} ${yScale(79)} A ${xScale(1) - xScale(0)} ${yScale(1) - yScale(0)} 0 0 0 ${xScale(119)} ${yScale(80)}`}
          />
        </g>

        {/* Future modular overlay slot */}
        {renderOverlay ? renderOverlay({ xScale, yScale }) : null}

        {/* Directed passing edges */}
        <GraphLayer animate={animateGraph}>
          {edges.map((edge) => {
            const src = nodeMap.get(edge.source);
            const dst = nodeMap.get(edge.target);
            if (!src || !dst) return null;

            const sx = xScale(src.avg_x);
            const sy = yScale(src.avg_y);
            const dx = xScale(dst.avg_x);
            const dy = yScale(dst.avg_y);

            const vx = dx - sx;
            const vy = dy - sy;
            const dist = Math.hypot(vx, vy);
            if (dist < 4) return null;

            const ux = vx / dist;
            const uy = vy / dist;

            const laneOffset = 4;
            const nx = -uy * laneOffset;
            const ny = ux * laneOffset;

            const rSrc = radiusScale(Math.max(1, src.passes_made));
            const rDst = radiusScale(Math.max(1, dst.passes_made));

            const startX = sx + ux * (rSrc + 2) + nx;
            const startY = sy + uy * (rSrc + 2) + ny;
            const endX = dx - ux * (rDst + 6) + nx;
            const endY = dy - uy * (rDst + 6) + ny;

            const key = edgeKey(edge);
            const isSelected = selectedEdgeKey === key;
            const isConnectedToSelectedPlayer =
              selectedPlayer != null &&
              (edge.source === selectedPlayer || edge.target === selectedPlayer);
            const dimmed =
              (selectedPlayer != null && !isConnectedToSelectedPlayer) ||
              (selectedEdgeKey != null && !isSelected);

            const width = strokeScale(edge.count);
            const midX = (startX + endX) / 2;
            const midY = (startY + endY) / 2;

            return (
              <g
                key={`${graphScope}-${key}`} data-mark={`${graphScope}-${key}`}
                className="cursor-pointer"
                opacity={dimmed ? 0.12 : isSelected || isConnectedToSelectedPlayer ? 1 : 0.54}
                onMouseEnter={() => setTooltip({ kind: "edge", x: midX, y: midY, edge })}
                onMouseLeave={() => setTooltip(null)}
                onClick={(ev) => {
                  ev.stopPropagation();
                  onSelectPlayer?.(null);
                  onSelectEdge?.(isSelected ? null : edge);
                }}
              >
                <line
                  x1={startX}
                  y1={startY}
                  x2={endX}
                  y2={endY}
                  stroke="transparent"
                  strokeWidth={Math.max(14, width + 8)}
                />
                <line
                  x1={startX}
                  y1={startY}
                  x2={endX}
                  y2={endY}
                  stroke={isSelected ? "var(--accent-highlight)" : "var(--pitch-line)"}
                  strokeWidth={isSelected ? width + 1.2 : width}
                  strokeLinecap="round"
                  markerEnd={`url(#${isSelected ? markerActiveId : markerId})`}
                />
              </g>
            );
          })}
        </GraphLayer>

        {/* Player nodes */}
        <GraphLayer animate={animateGraph}>
          {nodes.map((node) => {
            const cx = xScale(node.avg_x);
            const cy = yScale(node.avg_y);
            const r = radiusScale(Math.max(1, node.passes_made));
            const isSelected = selectedPlayer === node.player;
            const showHalo = node.is_key_player || isSelected;
            const dimmed = selectedPlayer != null && !isSelected;

            return (
              <g
                key={`${graphScope}-${node.player}`} data-mark={`${graphScope}-${node.player}`}
                className="cursor-pointer"
                opacity={dimmed ? 0.45 : 1}
                onMouseEnter={() => setTooltip({ kind: "node", x: cx, y: cy - r - 8, node })}
                onMouseLeave={() => setTooltip(null)}
                onClick={(ev) => {
                  ev.stopPropagation();
                  onSelectEdge?.(null);
                  onSelectPlayer?.(isSelected ? null : node);
                }}
              >
                {showHalo && (
                  <circle
                    cx={cx}
                    cy={cy}
                    r={r + 5.5}
                    fill="none"
                    stroke="var(--accent-highlight)"
                    strokeWidth={2.5}
                  />
                )}

                {/* Hard offset shadow */}
                <circle cx={cx + 2} cy={cy + 2} r={r} fill="var(--pitch-line)" />

                {/* Node circle */}
                <circle
                  cx={cx}
                  cy={cy}
                  r={r}
                  fill={teamFillVar}
                  stroke="var(--pitch-line)"
                  strokeWidth={2}
                  strokeDasharray={node.low_sample ? "4 3" : undefined}
                />

                {/* Jersey number */}
                <text
                  x={cx}
                  y={cy + 4}
                  textAnchor="middle"
                  fill={teamTextVar}
                  fontFamily="var(--font-heading)"
                  fontWeight={700}
                  className="jersey-label"
                  fontSize={compact ? 11 : 13}
                >
                  {node.jersey_number ?? "·"}
                </text>

                <g transform={`translate(${cx}, ${cy + r + 10})`}>
                  <text
                    x={0}
                    y={2}
                    textAnchor="middle"
                    fill="var(--text-dark)"
                    fontFamily="var(--font-body)"
                    fontWeight={700}
                    stroke="var(--pitch-turf-light)"
                    strokeWidth={3}
                    paintOrder="stroke"
                    className="player-label"
                    fontSize={compact ? 11 : 13}
                  >
                    {node.display_name ?? shortName(node.player)}
                  </text>
                </g>
              </g>
            );
          })}
        </GraphLayer>

        {/* Minimal attack direction label */}
        <g transform={`translate(${SVG_WIDTH / 2}, ${SVG_HEIGHT - 10})`} aria-hidden="true">
          <text
            x={0}
            y={0}
            textAnchor="middle"
            fill="var(--text-muted)"
            fontFamily="var(--font-body)"
            fontWeight={600}
            fontSize={10.5}
          >
            Attacking right →
          </text>
        </g>
      </svg>

      {/* Hover tooltip */}
      {tooltip && (
        <div
          className="neo-box-sm pointer-events-none absolute z-30 max-w-xs p-2.5 text-xs"
          style={{
            left: `${Math.min(78, Math.max(8, (tooltip.x / SVG_WIDTH) * 100))}%`,
            top: `${Math.min(76, Math.max(4, (tooltip.y / SVG_HEIGHT) * 100))}%`,
            transform: "translate(-50%, -105%)",
          }}
        >
          {tooltip.kind === "node" ? (
            <div>
              <div className="font-heading font-bold" style={{ color: "var(--text-dark)" }}>
                {tooltip.node.player}
                {tooltip.node.jersey_number != null ? ` #${tooltip.node.jersey_number}` : ""}
              </div>
              <div className="mt-0.5 font-medium" style={{ color: "var(--text-muted)" }}>
                {tooltip.node.passes_made} passes ({tooltip.node.completion_pct.toFixed(1)}%
                accurate) · {tooltip.node.passes_received} received
              </div>
              {tooltip.node.low_sample && (
                <div className="mt-1 font-semibold" style={{ color: "var(--text-dark)" }}>
                  Fewer than 5 passes
                </div>
              )}
            </div>
          ) : (
            <div>
              <div className="font-heading font-bold" style={{ color: "var(--text-dark)" }}>
                {nodeMap.get(tooltip.edge.source)?.display_name ?? shortName(tooltip.edge.source)} → {nodeMap.get(tooltip.edge.target)?.display_name ?? shortName(tooltip.edge.target)}
              </div>
              <div className="mt-0.5 font-medium" style={{ color: "var(--text-muted)" }}>
                {tooltip.edge.count} {tooltip.edge.count === 1 ? "pass" : "passes"} (
                {tooltip.edge.completion_pct.toFixed(1)}% completed)
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
