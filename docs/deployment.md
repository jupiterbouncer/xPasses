# Deploy and roll back on Vercel

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

The production address is [xpasses.vercel.app](https://xpasses.vercel.app/). Use one Hobby project for the frontend and API. The architecture uses a Python entrypoint shim, a small file that imports the existing FastAPI app. Vercel Services is not configured. [Project config](../vercel.json) · [Entrypoint](../api/index.py)

## Project setup

1. In Vercel, import `jupiterbouncer/xPasses` from GitHub. Use the **repository root** as Root Directory. Keep the target on the free Hobby plan.
2. In project settings, confirm the production branch is `master`. The branch exists in Git. TODO(verify): confirm the connected repository, production branch and Hobby plan in the Vercel dashboard.
3. Let the checked-in configuration supply the settings below. The project uses `framework: null`. Leave `VITE_API_BASE_URL` unset for same-origin requests.
4. Deploy a preview from a branch. Inspect build logs, then open its `/api/health` and home page. Health should return `status: ok`. Check an archived match, the positive-ID Qatar demo and a model endpoint. Use the [release checklist](testing-and-ci.md#manual-release-check).
5. Promote the verified preview or merge its reviewed commit into the configured production branch. Confirm the deployed commit and repeat the smoke checks on the live URL.

| Setting | Effective value |
| --- | --- |
| Install command (repository root) | `npm ci --prefix frontend` |
| Build command (repository root) | `npm run build` |
| Static output | `frontend/dist` |
| API routing | `/api/:path*` rewrites to `/api/index`; FastAPI handles the original route |
| Python dependencies | Root `requirements.txt` uses fastparquet; local development uses pyarrow |
| Function includes | `backend/{app,demo_data}/**` |
| Function excludes | `{frontend/**,backend/tests/**,backend/.venv/**,backend/.cache/**}` |
| Upload exclusions | See [.vercelignore](../.vercelignore) for caches, virtual environments, node_modules and local build output |

## Function size and cold starts

Budget for the standard **500 MB uncompressed Python function**. This is a platform ceiling. The repository has no smaller enforced budget. Archives, Python packages and model weights count towards the function. The frontend's Vite size report covers different files. [Python runtime limits](https://vercel.com/docs/functions/runtimes/python)

To inspect a build, set **`VERCEL_ANALYZE_BUILD_OUTPUT=1`** for Preview in project environment settings and redeploy. Open the build log and record the function size and largest files. Check exclusions and root dependencies if the function exceeds budget. TODO(verify): record the current deployed Python bundle size from a preview build log. [Vercel function diagnostics](https://vercel.com/docs/functions/limitations)

The packaged filesystem is read-only. On Vercel the default cache is under `/tmp/xpasses`. Temporary files can survive reuse of an instance and disappear when it is replaced. Opening a bundled fixture avoids an upstream match download. A cold Python start still costs time. [Filesystem support](https://vercel.com/docs/functions/runtimes)

## Known build failure

A missing `frontend/package-lock.json` breaks the configured `npm ci` installation. From the **repository root**, PowerShell:

```powershell
git ls-files --error-unmatch frontend/package-lock.json
npm ci --prefix frontend
npm run build
```

Expect a tracked path, a successful install and a `frontend/dist` build. If the lockfile was accidentally omitted, recover the matching version from the last successful commit. For an intentional dependency change, update the manifest and lockfile together. [Dependency runbook](runbooks/update-dependencies.md)

## Rollback

Open the project's production deployment tile, select **Instant Rollback**, inspect the eligible previous deployment and confirm. Hobby supports the immediately previous production deployment. Check health, the initial pitch and one model again. Record which commit now serves traffic. Vercel pauses automatic production-domain assignment after a rollback; follow its undo-rollback procedure when ready to resume releases. [Official rollback procedure](https://vercel.com/docs/instant-rollback)

## Deploy checklist

- [ ] Correct root, production branch, lockfile and pinned source revisions.
- [ ] Backend tests, TypeScript and Vite build pass.
- [ ] Function includes the demo, archives and xT JSON within budget.
- [ ] Preview passes the manual checks and shows the right credits.
- [ ] Record production SHA, health and an eligible rollback deployment.
