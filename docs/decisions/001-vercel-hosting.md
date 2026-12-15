# 001 · Host the explorer on Vercel

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

## Context

The browser needs static assets and a Python API. The staging and production design targets a free project with one public origin.

## Decision

Build Vite from the repository root and serve its output from `frontend/dist`. Route `/api/:path*` to the FastAPI app through `api/index.py`. The project brief identifies Hobby as the target. Account settings must be checked in the dashboard. [Effective configuration](../../vercel.json) · [Deployment guide](../deployment.md)

## Consequences

Relative API URLs work from the same domain on preview and production. The Python function must fit the platform bundle limit and may need to start a new instance before returning data. The frontend build and the function bundle need separate release checks.
