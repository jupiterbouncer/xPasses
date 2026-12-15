# 005 · Reuse the neo-tactile design language

Last verified: 2026-12-15 against commit `78a2f3ca8522`.

## Context

The brief identifies Big Minds as the design source. A pitch with player labels, directed links and overlays needs restrained surfaces around it.

## Decision

Reuse the neo-tactile typography, shape and outline conventions with a green, football-specific palette. Give the explorer lighter cards and use the same pitch across views. Define light and dark tokens in a shared stylesheet. [Theme implementation](../../frontend/src/styles/theme.css) · [Design guide](../design-system.md)

## Consequences

Most theme changes can be made in one place. The wordmark has separate light-background and dark-background assets. Test pitch marks, text and interactive states in both themes. TODO(verify): locate the upstream Big Minds design reference with the owner before documenting exact token ancestry.
