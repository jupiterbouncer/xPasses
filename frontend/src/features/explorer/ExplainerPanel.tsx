import { GlossaryTerm } from "../../components/GlossaryTerm";

interface ExplainerPanelProps {
  onClose: () => void;
}

export function ExplainerPanel({ onClose }: ExplainerPanelProps) {
  return (
    <aside
      className="neo-card"
      aria-label="Plain-English guide to reading pass networks"
    >
      <div className="flex items-center justify-between gap-2 pb-2.5 border-b" style={{ borderColor: "var(--bg-neutral)" }}>
        <h2 className="font-heading m-0 text-sm font-bold" style={{ color: "var(--text-dark)" }}>
          How to read this pitch
        </h2>
        <button type="button" onClick={onClose} className="btn btn-outline btn-xs">
          Hide
        </button>
      </div>

      <div className="mt-3 grid grid-cols-1 gap-3 text-xs sm:grid-cols-2 lg:grid-cols-4">
        <div>
          <div className="font-heading font-bold">Circles = players</div>
          <p className="mt-1 mb-0 leading-relaxed" style={{ color: "var(--text-muted)" }}>
            Positioned at each player&apos;s average pass origin. Larger circles mean more passes.
          </p>
        </div>
        <div>
          <div className="font-heading font-bold">Arrows = passing lanes</div>
          <p className="mt-1 mb-0 leading-relaxed" style={{ color: "var(--text-muted)" }}>
            Thicker lines show more passes between two players. Hover for completion %, click to animate.
          </p>
        </div>
        <div>
          <div className="font-heading font-bold">Rings &amp; dashed borders</div>
          <p className="mt-1 mb-0 leading-relaxed" style={{ color: "var(--text-muted)" }}>
            A pulsing ring marks the top hub. Dashed outlines flag{" "}
            <GlossaryTerm term="low-sample" label="low-sample" /> substitutes (&lt;5 passes).
          </p>
        </div>
        <div>
          <div className="font-heading font-bold">Attacking left to right</div>
          <p className="mt-1 mb-0 leading-relaxed" style={{ color: "var(--text-muted)" }}>
            Both teams attack right so shapes and{" "}
            <GlossaryTerm term="progressive pass" label="progressive passes" /> compare directly.
          </p>
        </div>
      </div>
    </aside>
  );
}
