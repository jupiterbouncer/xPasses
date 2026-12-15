# Ship a release

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

1. **Identify the change.** From the **repository root**, PowerShell:

   ```powershell
   git status --short
   git rev-parse --short HEAD
   git ls-files --error-unmatch frontend/package-lock.json
   ```

   Expect a known revision and the tracked frontend lockfile. Review any uncommitted files before promoting a commit.
2. **Validate locally.** Follow the commands in [testing and CI](../testing-and-ci.md). Expect passing tests and `frontend/dist`. Review data-source credits if a fixture changed.
3. **Verify a preview.** Follow [deployment setup](../deployment.md). Check the function size, health, archive and StatsBomb paths, three analysis layers, simulator and mobile controls. Fill out the release table including first and repeat pitch timings.
4. **Promote.** Use the preview’s verified SHA on the production branch or promote that deployment through the dashboard. Visit [production health](https://xpasses.vercel.app/api/health) and open a fixture. Record the revision, checks and rollback target.
5. **Rollback.** Use the [Instant Rollback procedure](../deployment.md#rollback) if smoke checks fail. Verify the restored URL and reconcile the source branch before enabling subsequent production releases.
