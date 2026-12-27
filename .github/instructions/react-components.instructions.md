---
description: Conventions for React UI components and client/server boundaries
applyTo: "src/components/**/*.tsx,apps/web/components/**/*.tsx"
---

# React Components

- Keep components focused on rendering; extract non-trivial data transforms or state machines into hooks under `src/hooks/`.
- Prefer named exports for components and co-located prop types (`Props` or `<ComponentName>Props`).
- Keep Server Components as the default in App Router; only add `"use client"` at the leaf that needs browser APIs, event handlers, or client state.
- Use accessible semantic elements and explicit labels/ARIA attributes before inventing custom div controls.
- Avoid mutating props or triggering side effects inside render; guard async effects with `AbortController` where applicable.
