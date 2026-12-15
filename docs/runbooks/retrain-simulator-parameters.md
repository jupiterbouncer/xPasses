# Refit or change the simulator

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

Each GET fits one team’s full-match passing chains in memory. There is no persistent simulator parameter file, league-wide training job or offline retraining command.

1. **Capture the baseline.** Start the local servers. In PowerShell from the **repository root**:

   ```powershell
   $url = 'http://127.0.0.1:8000/api/models/simulation?match_id=3857286&team=Qatar'
   $r = Invoke-RestMethod $url
   $r | Select-Object start_col,start_row,seed,rollouts,entries,stops,unresolved,observed_rate
   ($r.entries + $r.stops + $r.unresolved) -eq $r.rollouts
   ```

   Expect seed 42, 1,000 trials for a supported zone and `True` for the count check. A null observed rate means that zone had no held-out starts.
2. **Choose the change.** To refit after a data correction, select the corrected fixture in a fresh process. For an algorithm experiment, change only the intended parameter on a branch in [model.py](../../backend/app/models/simulation/model.py). Check `SEED`, `ROLLOUTS`, `STEP_LIMIT` and `split_possessions`. A changed seed also changes the evaluation split.
3. **Evaluate before release.** PowerShell, **backend/**:

   ```powershell
   ./.venv/Scripts/python.exe -m pytest tests/test_simulation.py -q
   ```

   Expect the boundary, split and loop checks to pass. Repeat step 1 with both teams and several matches. Record training starts, held-out denominator, observed fraction, simulated fraction and unresolved count for the same starting cells.
4. **Rollback.** Revert the algorithm or data commit, restart and rerun the baseline. The same input and seed should reproduce the original counts.
