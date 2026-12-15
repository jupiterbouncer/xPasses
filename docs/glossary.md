# Glossary

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

The in-app definitions live in a [TypeScript object](../frontend/src/components/GlossaryTerm.tsx). There is no glossary JSON at this revision. This page follows that object and adds terms used in the guides.

| Term | Meaning in xPasses |
| --- | --- |
| Pass network | A map of players and the passes linking them for one team and time window. |
| Node / edge | A player circle and a directed link from passer to receiver. The arrow points towards the receiver. |
| Starting XI / substitute | The eleven players on the field at kickoff / a player brought on later. |
| Low sample | Fewer than five passes in the window. The average position may be unrepresentative. |
| Progressive pass | A pass entering the penalty box from outside, or gaining at least five units and reducing the distance to goal by at least 25%. A gain of 30 units within the team's own half also qualifies. The [classifier](../backend/app/features/progressive.py) excludes throw-ins, corners, goal kicks and kickoffs by default. |
| Key pass / assist | A pass leading to a teammate's shot / a pass setting up a goal. Assists count as key passes. |
| Final third | The attacking third of the pitch, beginning at x = 80 on the 120-unit pitch. |
| Overload | Players outnumber defenders in an area, creating a possible free teammate. Pass events alone cannot establish this. |
| Zone grid | A rectangular division of the pitch, normally 12 columns by 8 rows. |
| xT (expected threat) | An estimate of how likely possession in a zone is to lead to a goal. Pass xT is the change between two zones for a completed pass. |
| Possession / passing chain | A spell of team control / its ordered sequence of passes. An archive may infer boundaries from events. |
| Build-up style / cluster | A group of passing chains similar in geometry and speed. K-means groups observations by distance to estimated centers. |
| Prototype | An actual chain near its cluster center, used as its illustrated example. |
| Markov chain | A sequence model that chooses the next outcome from the current state. Here the state is a pitch zone. |
| Rollout / seed | One simulated passing chain / the starting value that makes repeated random sampling reproducible. |
| Held-out chain | A whole possession reserved for evaluation and excluded from fitting. |
| Unresolved | A simulation stopped without an observed entry or stop, for example at the step limit. |
| Precomputed data / cache | Results prepared before they are requested / saved data that can be reused. |
| Cold start | Starting a new server instance and loading application code before serving a request. |
| API / endpoint / schema | The interface the browser calls / one method and path / the agreed shape of its inputs or outputs. |
| Bundle / preview / rollback | Packaged deployment files / a test deployment / restoring an earlier production deployment. |
| CI / PR / SHA / ADR | Automated integration checks / a proposed Git change for review / a Git revision identifier / a short record of an architecture decision. |
| Parquet / SQLite / JSON | A column-oriented data file / a database stored in a file / a text format for structured data. |
