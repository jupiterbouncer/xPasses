import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import process from "node:process";

const rootDir = process.cwd();
const isWin = process.platform === "win32";

const venvPython = isWin
  ? path.join(rootDir, "backend", ".venv", "Scripts", "python.exe")
  : path.join(rootDir, "backend", ".venv", "bin", "python");

const pythonBin = fs.existsSync(venvPython) ? venvPython : isWin ? "python" : "python3";

console.log("[xPasses] Starting FastAPI backend on http://127.0.0.1:8000 ...");
const backend = spawn(
  pythonBin,
  ["-m", "uvicorn", "app.main:app", "--reload", "--reload-dir", "app", "--host", "127.0.0.1", "--port", "8000"],
  {
    cwd: path.join(rootDir, "backend"),
    stdio: "inherit",
    shell: false,
  }
);

console.log("[xPasses] Starting Vite frontend on http://localhost:5173 ...");
const frontendCmd = isWin ? "cmd.exe" : "npm";
const frontendArgs = isWin
  ? ["/c", "npm", "--prefix", "frontend", "run", "dev"]
  : ["--prefix", "frontend", "run", "dev"];

const frontend = spawn(frontendCmd, frontendArgs, {
  cwd: rootDir,
  stdio: "inherit",
  shell: false,
});

function shutdown(signal) {
  console.log(`\n[xPasses] Shutting down (${signal})...`);
  if (!backend.killed) backend.kill();
  if (!frontend.killed) frontend.kill();
  process.exit(0);
}

process.on("SIGINT", () => shutdown("SIGINT"));
process.on("SIGTERM", () => shutdown("SIGTERM"));

backend.on("exit", (code) => {
  if (code !== null && code !== 0) {
    console.error(`[xPasses] Backend exited with code ${code}`);
    if (!frontend.killed) frontend.kill();
    process.exit(code);
  }
});

frontend.on("exit", (code) => {
  if (code !== null && code !== 0) {
    console.error(`[xPasses] Frontend exited with code ${code}`);
    if (!backend.killed) backend.kill();
    process.exit(code);
  }
});
