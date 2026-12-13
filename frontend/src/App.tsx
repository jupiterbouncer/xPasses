import { useEffect, useState } from "react";
import type { ExplorerLayer } from "./api/types";
import { Header } from "./components/Header";
import { Toast, type ToastMessage } from "./components/Toast";
import { ExplorerPage } from "./features/explorer/ExplorerPage";

const STORAGE_THEME_KEY = "xpasses.theme";

const ROADMAP_MODULES = [
  {
    key: "sequence_clustering",
    title: "Playing Style Clusters",
    phase: "Available",
    summary: "Groups similar passing chains and shows an example of each build-up style.",
  },
  {
    key: "possession_value",
    title: "Possession Value (xT)",
    phase: "Available",
    summary: "Scores passes by how much they increase scoring probability across pitch zones.",
  },
  {
    key: "simulation",
    title: "Possession Simulator",
    phase: "Available",
    summary: "Estimate final-third entry from a starting zone and compare with held-out possessions.",
  },
];

export function App() {
  const [layer, setLayer] = useState<ExplorerLayer>("network");
  const [compareMode, setCompareMode] = useState(false);
  const [showExplainer, setShowExplainer] = useState(false);
  const [showRoadmap, setShowRoadmap] = useState(false);

  const [theme, setTheme] = useState<"light" | "dark">(() => {
    try {
      return window.localStorage.getItem(STORAGE_THEME_KEY) === "dark" ? "dark" : "light";
    } catch {
      return "light";
    }
  });

  const [toast, setToast] = useState<ToastMessage | null>(null);

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    try {
      window.localStorage.setItem(STORAGE_THEME_KEY, theme);
    } catch {
      // Ignore storage failures
    }
  }, [theme]);

  useEffect(() => {
    if (!toast) return;
    const timer = window.setTimeout(() => setToast(null), 4000);
    return () => window.clearTimeout(timer);
  }, [toast]);

  return (
    <div className="min-h-screen flex flex-col">
      <Header
        canCompare={layer !== "simulation"}
        compareMode={layer !== "simulation" && compareMode}
        onToggleCompare={() => setCompareMode((prev) => !prev)}
        showExplainer={showExplainer}
        onToggleExplainer={() => setShowExplainer((prev) => !prev)}
        onOpenRoadmap={() => setShowRoadmap(true)}
        theme={theme}
        onToggleTheme={() => setTheme((prev) => (prev === "light" ? "dark" : "light"))}
      />

      <main className="flex-1">
        <ExplorerPage
          layer={layer}
          setLayer={setLayer}
          compareMode={compareMode}
          showExplainer={showExplainer}
          onCloseExplainer={() => setShowExplainer(false)}
        />
      </main>

      {showRoadmap && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center p-4"
          style={{ backgroundColor: "var(--backdrop-dim)" }}
          role="dialog"
          aria-modal="true"
          aria-labelledby="roadmap-title"
          onClick={() => setShowRoadmap(false)}
        >
          <div
            className="neo-card w-full max-w-lg space-y-3"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between">
              <h2 id="roadmap-title" className="font-heading m-0 text-base font-bold">
                xPasses Modelling Roadmap
              </h2>
              <button
                type="button"
                onClick={() => setShowRoadmap(false)}
                className="btn btn-outline btn-xs"
              >
                Close
              </button>
            </div>
            <p className="m-0 text-xs" style={{ color: "var(--text-muted)" }}>
              Choose an analysis layer in the match explorer.
            </p>
            <div className="space-y-2.5">
              {ROADMAP_MODULES.map((mod) => (
                <div key={mod.key} className="stat-card">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-heading text-sm font-bold">{mod.title}</span>
                    <span className="badge badge-neutral">{mod.phase}</span>
                  </div>
                  <p className="mt-1 mb-0 text-xs" style={{ color: "var(--text-muted)" }}>
                    {mod.summary}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      <Toast toast={toast} onDismiss={() => setToast(null)} />
    </div>
  );
}

export default App;
