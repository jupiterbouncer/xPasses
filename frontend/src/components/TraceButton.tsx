import { useState, type ComponentPropsWithRef } from "react";

/** Re-key only the decorative stroke so keyboard focus stays on the button. */
export function TraceButton({ children, onClick, className = "", ...props }: ComponentPropsWithRef<"button">) {
  const [activation, setActivation] = useState(0);
  return (
    <button {...props} type="button" className={`trace-button ${className}`}
      onClick={event => { setActivation(n => n + 1); onClick?.(event); }}>
      {children}
      {activation > 0 && <svg key={activation} aria-hidden="true" focusable="false" className="button-trace">
        <rect pathLength="100" rx="8" />
      </svg>}
    </button>
  );
}
