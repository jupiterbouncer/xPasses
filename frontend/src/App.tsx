import { useEffect, useState } from "react";
import { Header } from "./components/Header";
import { ExplorerPage } from "./features/explorer/ExplorerPage";

const STORAGE_THEME_KEY = "xpasses.theme";

export function App() {
  const [theme, setTheme] = useState<"light" | "dark">(() => {
    try {
      return window.localStorage.getItem(STORAGE_THEME_KEY) === "dark" ? "dark" : "light";
    } catch {
      return "light";
    }
  });

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    try {
      window.localStorage.setItem(STORAGE_THEME_KEY, theme);
    } catch {
      // Ignore storage failures
    }
  }, [theme]);

  return (
    <>
      <Header theme={theme} onToggleTheme={() => setTheme(theme === "light" ? "dark" : "light")} />
      <main><ExplorerPage /></main>
    </>
  );
}

export default App;
