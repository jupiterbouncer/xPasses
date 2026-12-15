# Update dependencies

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

1. **Choose the scope.** Make the update on a branch. Record the passing baseline with [local checks](../testing-and-ci.md). Frontend constraints live in `frontend/package.json`. Local Python requirements, backend project metadata and the lean Vercel requirements are separate files.
2. **Update the frontend.** Edit the intended dependency constraint. From the **repository root**, PowerShell:

   ```powershell
   npm install --package-lock-only --prefix frontend
   npm ci --prefix frontend
   npm run build
   git diff --stat -- frontend/package.json frontend/package-lock.json
   ```

   Expect an installable lockfile and a successful type-check and build. Inspect transitive changes alongside the manifest.
3. **Update Python where required.** Keep development requirements and `backend/pyproject.toml` compatible. Change root `requirements.txt` only for a dependency needed at runtime. The local Parquet engine is pyarrow; the Vercel engine is fastparquet. From the **repository root**, PowerShell:

   ```powershell
   ./backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
   ./backend/.venv/Scripts/python.exe -m pip check
   ./backend/.venv/Scripts/python.exe -m pytest backend/tests -q
   ```

   Expect compatible dependencies and passing tests. A clean preview tests the separate runtime manifest.
4. **Check deployment size.** Enable `VERCEL_ANALYZE_BUILD_OUTPUT=1` on a preview and record the Python function size against the 500 MB standard ceiling. Open a positive-ID Parquet fixture and a SQLite fixture on that preview. [Deployment diagnostics](../deployment.md)
5. **Rollback.** Revert the dependency commit including its lockfile, reinstall from the restored files in a fresh environment, and repeat the tests. Use the previous production deployment if already released.
