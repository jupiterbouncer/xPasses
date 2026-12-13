import { Moon, Sun } from "lucide-react";
import logoLight from "../assets/xpasses-logo.svg";
import logoDark from "../assets/xpasses-logo-light-text.svg";

interface HeaderProps {
  theme: "light" | "dark";
  onToggleTheme: () => void;
}

export function Header({ theme, onToggleTheme }: HeaderProps) {
  return (
    <header className="neo-header">
      <div className="neo-container flex items-center justify-between py-2">
        <img src={theme === "dark" ? logoDark : logoLight} alt="xPasses" className="brand-wordmark" />
        <button type="button" className="utility-button" onClick={onToggleTheme}
          aria-label={theme === "light" ? "Switch to dark mode" : "Switch to light mode"}>
          {theme === "light" ? <Moon size={18} /> : <Sun size={18} />}
        </button>
      </div>
    </header>
  );
}
