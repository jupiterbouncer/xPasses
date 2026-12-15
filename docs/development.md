# Local development

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

Use Git, npm and Python. The repo selects Python **3.12** in [.python-version](../.python-version) and declares **3.11+** in [pyproject.toml](../backend/pyproject.toml). The locked Vite package accepts Node 18.x, 20.x or 22+. Node 22 is a reproducible choice within that range. The repo does not pin npm.

## Start both servers

On Windows follow the [PowerShell quick start](../README.md#quick-start). On macOS/Linux, working directory **repository root**:

```sh
python3.12 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements.txt
npm ci --prefix frontend
npm run dev
```

You should see the Python server at [127.0.0.1:8000](http://127.0.0.1:8000/docs) and Vite at [localhost:5173](http://localhost:5173). The launcher uses the backend virtual environment if present. Ctrl+C stops both children. Vite proxies `/api` to port 8000. Root `npm start` invokes the same launcher.

## Environment

| Name | Purpose | Default | Where read |
| --- | --- | --- | --- |
| `VERCEL` | Nonempty value selects the host's temporary directory for cache storage | Unset uses `backend/.cache` | [config.py](../backend/app/config.py) |
| `XPASSES_CACHE_DIR` | Override the cache root, including both model and StatsBomb subdirectories | Local `backend/.cache` or temp directory plus `xpasses` on Vercel | [config.py](../backend/app/config.py) |
| `VITE_API_BASE_URL` | Optional API origin compiled into the frontend | Empty string, so requests use the page origin | [client.ts](../frontend/src/api/client.ts) |

Using the same origin avoids cross-origin setup in production. The API allows the local development and preview origins listed in config. Build diagnostics are a [hosting setting](deployment.md), separate from these application variables.

## Local checks

PowerShell, **repository root**, after setup:

```powershell
./backend/.venv/Scripts/python.exe -m pytest backend/tests
node ./frontend/node_modules/typescript/bin/tsc -b frontend/tsconfig.json
npm run build
```

The tests should pass. The TypeScript check exits successfully for compatible types. The production build also type-checks and writes to `frontend/dist`. No lint, formatter or frontend test script is declared. Use the surrounding file's style. [Test inventory](testing-and-ci.md)

## Branches and debugging

Current work is on `master`. History uses short imperative subjects with `feat:` and `chore:` prefixes. No branch-name or PR-title convention is enforced by tracked config. [Contributing](../CONTRIBUTING.md)

- **No pitch:** Open the health URL first. If it fails locally, read the Python terminal, confirm the virtual environment and check whether port 8000 is already occupied.
- **Health works but the browser cannot get matches:** Use the Vite URL printed by the launcher. Inspect the request URL in browser Network tools. Check for an unintended `VITE_API_BASE_URL` override.
- **No chart in a short window:** Try the full match and all pass types. For a network with no links, lower the minimum passes per link.
- **Slow only on certain matches:** Compare a bundled fixture with a fetched one before changing the UI. [Diagnostic steps](runbooks/debug-slow-or-failing-match.md)
