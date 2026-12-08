import { useId, useState } from "react";
import { HelpCircle } from "lucide-react";

const GLOSSARY: Record<string, string> = {
  "progressive pass":
    "A forward pass that moves the ball significantly closer (25%+) to the opponent's goal or into their box.",
  "final third":
    "The attacking third of the pitch closest to the opponent's goal — where chances are created.",
  "key pass":
    "The final pass directly leading to a teammate's shot on goal (including assists).",
  xt:
    "Expected Threat (xT): measures how much a pass increases the team's chance of scoring soon.",
  "build-up style":
    "A group of passing chains with similar starting positions, movement and speed. Each example is a real possession from this window.",
  overload:
    "Packing extra players into one area of the pitch to outnumber defenders and create a free teammate.",
  "low-sample":
    "Fewer than 5 passes in this window (often a substitute), so their average spot may shift.",
};

interface GlossaryTermProps {
  term: keyof typeof GLOSSARY | string;
  label?: string;
}

/** Inline football jargon badge with a friendly plain-English one-line tooltip. */
export function GlossaryTerm({ term, label }: GlossaryTermProps) {
  const [open, setOpen] = useState(false);
  const tooltipId = useId();
  const explanation =
    GLOSSARY[term.toLowerCase()] ?? "Football tactical term explained in plain English.";

  return (
    <span
      className="relative inline-flex items-center gap-1 align-middle"
      onMouseEnter={() => setOpen(true)}
      onMouseLeave={() => setOpen(false)}
    >
      <button
        type="button"
        aria-describedby={open ? tooltipId : undefined}
        onFocus={() => setOpen(true)}
        onBlur={() => setOpen(false)}
        onClick={() => setOpen((prev) => !prev)}
        className="inline-flex items-center gap-1 rounded border-b-2 border-dotted px-0.5 font-bold cursor-help bg-transparent border-x-0 border-t-0 p-0"
        style={{
          color: "var(--text-dark)",
          borderBottomColor: "var(--accent-primary)",
          fontSize: "inherit",
          fontFamily: "inherit",
        }}
      >
        <span>{label ?? term}</span>
        <HelpCircle size={13} aria-hidden="true" style={{ color: "var(--accent-primary)" }} />
      </button>
      {open && (
        <span
          id={tooltipId}
          role="tooltip"
          className="neo-box-sm pointer-events-none absolute left-0 top-full z-40 mt-1.5 w-64 p-2.5 text-xs font-medium leading-snug"
          style={{ color: "var(--text-dark)" }}
        >
          {explanation}
        </span>
      )}
    </span>
  );
}
