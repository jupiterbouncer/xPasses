# Architecture

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

A match ID connects every view. Positive IDs use the StatsBomb loader. Imported archives have negative IDs to keep their namespace separate. The browser can switch views without knowing which provider supplied the match.

```mermaid
flowchart LR
    B[Browser] -->|Page and assets| V[Vercel static frontend]
    B -->|/api requests| F[Python function via api/index.py]
    F --> D[Bundled demo JSON and Parquet]
    F --> A[Read-only SQLite season archives]
    F --> X[Bundled xT reference JSON]
    F <--> T[Writable cache under /tmp on Vercel]
    F -->|Missing StatsBomb file| S[StatsBomb Open Data]
    S -->|Downloaded data| T
```

## Opening a match

1. React Query loads `/api/competitions`. The API groups seasons, prioritizes the World Cup and sorts seasons newest first.
2. The explorer selects a competition and season, then calls `/api/matches`. Recent archives list the most recent fixture first, so the 2026 final opens first. StatsBomb fixtures sort by date ascending.
3. The teams endpoint returns home/away order, scores, duration and credit links. The browser selects the first team.
4. The network and summary requests run for the team and minute window. The UI requests the starting XI for the network. The summary covers the whole team in that window.
5. D3 scales place players and links on the SVG pitch. A layer change calls the relevant model endpoint. Compare mode requests a second window. Simulation uses the full match.

## Code map

| Directory | Responsibility |
| --- | --- |
| [data](../backend/app/data/) | Read archives and StatsBomb files, normalize events, cache JSON and Parquet |
| [features](../backend/app/features/) | Filter passes, calculate player positions and links, describe the team and assign pitch zones |
| [models](../backend/app/models/) | Load the xT reference, cluster chains or fit and run a simulator |
| [api](../backend/app/api/) | Validate requests, resolve teams and serialize typed responses |
| [frontend API client](../frontend/src/api/) | Fetch JSON and describe response types |
| [explorer](../frontend/src/features/explorer/) | Select fixtures, manage queries, controls, summaries and layer views |
| [pitch](../frontend/src/features/pitch/) | Draw the pitch, overlays, directed links and interactive marks |
| [components](../frontend/src/components/) and [styles](../frontend/src/styles/) | Shared controls, header, glossary and theme |

## First request and cache lifetime

A new Python instance imports the app. Its first archive lookup builds an in-memory catalog from bundled season files. Reading one archived match decompresses its passes. The catalog and recently loaded matches can be reused in that process. Clustering imports scikit-learn when fitting that layer.

For StatsBomb, the loader checks the writable cache, then the bundled copy at the same relative path. A missing source file triggers an upstream fetch. The demo has normalized passes, metadata and a lineup ready for offline use. xT checks for a local override before reading the shipped JSON. Scratch files and process memory can disappear between function instances. See [data](data.md) and [slow-match diagnosis](runbooks/debug-slow-or-failing-match.md).
