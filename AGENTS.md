# Repository Agent Instructions

## Public Site Scope

The public site consists of `web/templates/site`, `assets/scripts`, and `assets/styles`. The admin UI and rich-text editor are separate and are not subject to the limited-network rule below.

## Legacy Browser Support and BEM

- The browser targets in `assets/.browserslistrc` are the source of truth for the public site. Use syntax, APIs, and polyfills that work for every listed target. Never raise or remove a target to accommodate new code.
- Use BEM naming (`block`, `block__element`, `block--modifier`) for public-site classes and selectors. Do not introduce ad-hoc class names or style based on element nesting.

## Limited Network Capability

Public-site visitors may have limited network capability. Keep HTML, CSS, JavaScript, fonts, and images small:

- Reuse existing dependencies and assets; do not add a client-side dependency without a clear need.
- Prefer progressive enhancement and load non-critical assets only when needed.
- Avoid eager loading, unbounded lists, large inline assets, and unconditionally loaded resources.

## Constrained Host

The host has limited CPU and 1 GB of memory.

- Avoid heavy computation in application code and local tooling. Prefer incremental or bounded work and stream or iterate over large data instead of loading it all into memory.
- Do not run unnecessary builds, watch modes, or multiple resource-intensive commands in parallel. Run only targeted tests and checks required for the change.

## JavaScript Linting

All changed JavaScript and TypeScript files must pass the repository ESLint configuration before work is complete.

- Run `npx eslint <paths>` on every touched JS/TS file, using the root `eslint.config.mjs`.
- Fix all lint errors. Do not disable rules without a specific justification.
