# Regenerate precomputed data

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

The committed xT JSON contains a sample description, the ordered match IDs and an 8 × 12 surface. Other analytical views are calculated on request. To rebuild normalized match passes use [add a match](add-a-match.md).

1. **Regenerate a candidate from the recorded training sample.** Use local development dependencies. Network access or cached StatsBomb action data is required for the 30 fixtures. PowerShell, working directory **backend/**:

   ```powershell
   @'
   import json
   from pathlib import Path
   import numpy as np
   from app.data.statsbomb import get_match_actions
   from app.models.possession_value.model import PossessionValueModel
   path = Path("app/models/possession_value/xt_reference.json")
   ref = json.loads(path.read_text(encoding="utf-8"))
   actions = [a for mid in ref["match_ids"] for a in get_match_actions(mid)]
   assert actions and any(a.is_goal for a in actions)
   surface = PossessionValueModel().fit(actions).surface
   assert surface.shape == (8, 12) and np.isfinite(surface).all()
   print("Matches:", len(ref["match_ids"]), "Maximum difference:", np.abs(surface - ref["xt_surface"]).max())
   out = Path(".cache/xt_candidate.json")
   out.parent.mkdir(parents=True, exist_ok=True)
   candidate = {**ref, "xt_surface": surface.round(9).tolist()}
   out.write_text(json.dumps(candidate, indent=2) + "\n", encoding="utf-8")
   print(out)
   '@ | ./.venv/Scripts/python.exe -
   ```

   Expect 30 matches and a candidate under `.cache`. At the verified revision the local sample contained 56,439 actions. The largest absolute difference from the committed grid was below 0.0000000005, consistent with rounding to nine decimal places. Record source revisions or changed events if the difference is larger.

2. **Validate.** Review the difference, sample IDs and model changes. Run the possession-value tests. Only after review, from **backend/** in PowerShell:

   ```powershell
   Copy-Item .cache/xt_candidate.json app/models/possession_value/xt_reference.json
   ./.venv/Scripts/python.exe -m pytest tests/test_possession_value.py -q
   ```

   Expect all tests to pass. Use a fresh cache root when opening Threat map so an existing `models/xt_12x8.json` override cannot mask the shipped file.
3. **Release.** Review the JSON diff and compare the Qatar team total on the preview. A new training population requires updating both `sample` and `match_ids`.
4. **Rollback.** Keep the prior JSON in Git. Revert its replacement commit, deploy again and verify the earlier reference sample appears.
