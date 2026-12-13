import { Columns2, HelpCircle, Map, Moon, Sun } from "lucide-react";
import xPassesIcon from "../assets/xpasses-icon.svg";
import xPassesLogoLight from "../assets/xpasses-logo.svg";
import xPassesLogoDark from "../assets/xpasses-logo-light-text.svg";

interface HeaderProps {
  canCompare: boolean;
  compareMode: boolean;
  onToggleCompare: () => void;
  showExplainer: boolean;
  onToggleExplainer: () => void;
  onOpenRoadmap: () => void;
  theme: "light" | "dark";
  onToggleTheme: () => void;
}

export function Header({
  canCompare,
  compareMode,
  onToggleCompare,
  showExplainer,
  onToggleExplainer,
  onOpenRoadmap,
  theme,
  onToggleTheme,
}: HeaderProps) {
  const logoSrc = theme === "dark" ? xPassesLogoDark : xPassesLogoLight;

  return (
    <header className="neo-header sticky top-0 z-30">
      <div className="neo-container flex flex-wrap items-center justify-between gap-3 py-2.5">
        <div className="flex items-center gap-3">
          <img
            src={xPassesIcon}
            alt="xPasses"
            className="h-8 w-8 sm:hidden"
          />
          <img
            src={logoSrc}
            alt="xPasses"
            className="hidden h-8 w-auto sm:block"
          />
          <span className="hidden text-xs font-semibold md:inline" style={{ color: "var(--text-muted)" }}>
            Pass Network Explorer
          </span>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            disabled={!canCompare}
            title={canCompare ? undefined : "Simulation uses full-match possessions"}
            aria-pressed={compareMode}
            onClick={onToggleCompare}
            className={`btn btn-sm ${compareMode ? "btn-primary" : "btn-outline"}`}
          >
            <Columns2 size={15} />
            <span>Compare</span>
          </button>

          <button
            type="button"
            aria-expanded={showExplainer}
            onClick={onToggleExplainer}
            className={`btn btn-sm ${showExplainer ? "btn-primary" : "btn-outline"}`}
          >
            <HelpCircle size={15} />
            <span>What am I looking at?</span>
          </button>

          <button
            type="button"
            onClick={onOpenRoadmap}
            className="btn btn-outline btn-sm"
          >
            <Map size={15} />
            <span>Roadmap</span>
          </button>

          <button
            type="button"
            onClick={onToggleTheme}
            className="btn btn-outline btn-sm"
            aria-label={theme === "light" ? "Switch to dark mode" : "Switch to light mode"}
            title={theme === "light" ? "Dark mode" : "Light mode"}
          >
            {theme === "light" ? <Moon size={15} /> : <Sun size={15} />}
          </button>
        </div>
      </div>
    </header>
  );
}
