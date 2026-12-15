# 003 · Fit expected threat with the in-repo model

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

## Context

The Threat map needs a stable reference grid so two teams or time windows can be scored against the same values.

## Decision

xPasses uses its own NumPy implementation. Its fit counts shots, goals and moves, then repeatedly updates cell values. The service loads a precomputed surface for scoring. The implementation and both Python dependency manifests confirm the choice. [Model](../../backend/app/models/possession_value/model.py) · [Production dependencies](../../requirements.txt) · [Development dependencies](../../backend/requirements.txt)

## Consequences

Contributors can reproduce the fit and inspect the sample in this repo. They also own the numerical checks and the choice of reference matches. No socceraction install is needed to run this model. TODO(verify): check the original xT decision notes and upstream socceraction release metadata before attributing the choice to Python-version limits or maintenance status. [Regeneration runbook](../runbooks/regenerate-precomputed-data.md)
