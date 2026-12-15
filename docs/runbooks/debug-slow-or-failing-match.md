# Diagnose a slow or failing match

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

1. **Separate connectivity from match processing.** With the local backend running, PowerShell, **repository root**:

   ```powershell
   $api = 'http://127.0.0.1:8000/api'
   Invoke-RestMethod "$api/health"
   $teams = Invoke-RestMethod "$api/matches/3857286/teams"
   $teams.teams
   ```

   Expect `ok`, Qatar and Ecuador. A health failure points to the server, URL or startup. A health success with a failing fixture points to the data path or request.
2. **Compare two identical requests.** In the same shell, **repository root**:

   ```powershell
   $url = "$api/matches/3857286/network?team=Qatar&include_subs=false"
   1..2 | ForEach-Object { (Measure-Command { Invoke-RestMethod $url | Out-Null }).TotalMilliseconds }
   ```

   Expect two elapsed times. They measure the API, not time to visible pitch. For rendering latency, record browser navigation and first visible links using the [release table](../testing-and-ci.md#manual-release-check).
3. **Follow the failing path.** Negative IDs require a bundled season file. Check Vercel includes and whether the match came from this release's catalog. For positive IDs inspect the processed passes/meta pair, lineup, match index and source events. For 502 inspect the detail and upstream status. For 400/404/422 compare the team, paired coordinates and window with the [API contract](../api.md).
4. **Isolate cache effects.** Use a fresh writable `XPASSES_CACHE_DIR` in a separate shell and restart. Keep the original cache intact. If only clustering is slow, compare its first and second fit with the same window. On Vercel inspect the function log for initialization or an upstream fetch.
5. **Rollback.** Stop the diagnostic process and restart with the original environment. If a release introduced the failure, roll back the Vercel deployment and retest the same fixture.
