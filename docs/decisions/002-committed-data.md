# 002 · Bundle data needed on first load

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

## Context

A new function instance can have an empty writable cache. Fetching events and normalizing passes during a visitor's first request adds time and depends on upstream availability.

## Decision

Ship the normalized Qatar–Ecuador demo, archive databases, catalog files and reference threat surface with the function. Use temporary storage for additional StatsBomb files. The Vercel configuration requires no attached disk. [Cache configuration](../../backend/app/config.py) · [Archive and cache layout](../data.md)

## Consequences

Bundled fixtures can open without an upstream download, and a rollback restores their earlier snapshot. Adding a season grows the bundle and requires another deployment. Additional downloaded fixtures may need to be fetched again on a fresh instance.
