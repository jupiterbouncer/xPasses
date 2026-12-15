# Add a bundled StatsBomb match

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

Use this when a positive-ID fixture already exists in a shipped competition-season but its first load should work offline. For negative IDs use the season importers in [data](../data.md). Work on a branch with a clean `backend/demo_data`. The example selects the first unbundled match in World Cup 2022. Network access is needed for upstream files.

1. **Stage the assets.** PowerShell, working directory **backend/**. Run the whole block in one shell:

   ```powershell
   @'
   from pathlib import Path
   from tempfile import mkdtemp
   from app.data.statsbomb import get_matches, get_match_passes_and_meta, get_network_lineup
   from app.config import DEMO_DIR
   root = Path(".cache")
   root.mkdir(exist_ok=True)
   stage = Path(mkdtemp(prefix="match-", dir=root))
   match = next(m for m in get_matches(43, 106, stage)
                if not (DEMO_DIR / "processed" / f"{m.match_id}_passes.parquet").exists())
   passes, meta = get_match_passes_and_meta(match.match_id, stage)
   starters, _ = get_network_lineup(match.match_id, match.home_team, stage)
   assert passes and len(starters) == 11
   paths = ["matches/43/106.json", f"match_index/{match.match_id}.json",
            f"lineups/{match.match_id}.json", f"processed/{match.match_id}_meta.json",
            f"processed/{match.match_id}_passes.parquet"]
   assert all((stage / p).is_file() for p in paths)
   print(stage, match.match_id, match.home_team, match.away_team, len(passes))
   (stage / "files.txt").write_text("\n".join(paths), encoding="utf-8")
   '@ | ./.venv/Scripts/python.exe -
   ```

   Expect a staging path, match ID, two teams and a positive pass count. For older feeds, the source lineup can lack kickoff positions. Include the raw events file as well **if** the offline starting-XI fallback needs it, then verify the function size.

2. **Review and copy only the selected files.** PowerShell, **backend/**. The command prompts for the staging path printed above. Review changes to the shared season list before committing.

   ```powershell
   $stage = Read-Host "Staging directory printed by step 1"
   foreach ($item in Get-Content (Join-Path $stage 'files.txt')) {
     $dest = Join-Path 'demo_data' $item
     New-Item -ItemType Directory -Force (Split-Path $dest) | Out-Null
     Copy-Item -LiteralPath (Join-Path $stage $item) -Destination $dest
   }
   git status --short -- demo_data
   ```

   Expect the new match assets and possibly an updated season list. A new competition-season would also require an updated `competitions.json` and its matching fixture list.

3. **Verify offline.** Restart the API with an empty `XPASSES_CACHE_DIR`, disable upstream access for the check, open the new fixture and switch teams. Expect the correct score, 11 starters per side where supported, pass links and StatsBomb credit. Run [tests and the preview size check](../testing-and-ci.md).
4. **Rollback.** Before release, keep or discard the isolated branch. After release, revert the data commit, rebuild and recheck the previous fixture. A changed season file takes effect in a fresh process.
