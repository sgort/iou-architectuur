---
component: RONL Business API
---

# PA-demo suite

`packages/pa-demo` — the public, mock-only [PA-Cockpit demo](../../user-guide/pa-demo.md).
Vitest + jsdom, plus a Playwright suite that runs in CI — one of two in this
repository, beside the frontend suite's `E2E` gate since v2026.12.2.

**19 December 2026, v2026.12.3, Node 24.23.0:** 19 files · 109 tests · all
passing, `Duration 13.09s` with the workspace's default `npm test`, coverage
**93.75 / 96.15 / 85.00 / 93.10**, every figure as on 13 and 17 December. The
Playwright suite was not re-run: its figures are carried forward from
14 November.

!!! success "Re-measured at v2026.12.1: the figures held"
    Re-run on **13 December 2026** for v2026.12.1 (`main` at `a856500`),
    serially with coverage on Node 24.22.3: **19 files · 109 tests · all
    passing**, `Duration 23.93s`, coverage **93.75 / 96.15 / 85.00 / 93.10**
    — every figure as on 18 November. v2026.12.1 moved the demo to React
    Router 7 (`src/main.tsx` imports from `react-router`); no test changed.
    The Playwright suite was not re-run, so its figures were last measured
    before React Router 7.

!!! info "Figures on this page are measured, not estimated"
    **19 files · 106 tests, all passing**, measured with
    `npm test --workspace=@ronl/pa-demo` on **24 September 2026** against `main`
    at `86af73e` (v2026.09.11), after a clean `npm ci` in a separate clone on
    Node 24.14.1 / npm 11.11.0: `Duration 19.62s`. Coverage **93.47 % statements ·
    95.65 % branches · 85.00 % functions · 92.85 % lines** — **all four
    reproduced to the decimal** for the fourth release running, which is exactly
    what to expect from a package whose `src/` tree has not changed since
    v2026.09.5: `git diff 311d732 86af73e -- packages/pa-demo/` touches nothing
    but `package.json`. Branches stand 8.70 points above v2026.08.33 under the
    per-file 80% floor adopted in v2026.09.2 — a floor that v2026.09.6 turned
    from a convention into a configured threshold here
    (`thresholds: { branches: 80, perFile: true }`), and that this run passed
    without naming a file.

    A repeat measurement reproducing to the decimal is the useful kind of
    boring: it is the check that the harness, not the package, is what changed
    when a figure moves elsewhere. The **duration** is the counter-example in
    the same run — 8.57s on 20 September, 19.62s here, for byte-identical
    source. Coverage percentages are a property of the code; elapsed time is a
    property of the machine.

    **Re-measured again on 28 September 2026** at `963fe24` (`acc`,
    v2026.09.13), same method: **19 files · 106 tests · all passing**, coverage
    **93.47 / 95.65 / 85.00 / 92.85**, every per-area row on
    [Coverage](coverage.md#pa-demo-by-area) unchanged — the **sixth** release
    running in which nothing in this package moved. The duration made its point
    a third time: `Duration 8.16s`, against 19.62s for the same bytes.

    **And on 3 October 2026** for v2026.10.0 (`main` at `0625d48`), in the
    working checkout on `acc` at `0e3eed8`, with
    `npm run test:serial --workspace=packages/pa-demo` on Node 22.23.2 — the
    first pass on the Node `.nvmrc` names: **19 files · 106 tests · all
    passing**, coverage **93.47 / 95.65 / 85.00 / 92.85** and every per-area
    row unchanged again, with `git diff ae06c9e 0625d48 -- packages/pa-demo/src`
    empty. `Duration 35.65s` this time, because the run had file parallelism
    off — the fourth duration for the same bytes, and the least comparable.

    **And on 9 October 2026** for v2026.10.1 (`main` at `ebec288`), in the
    working checkout on `acc` at `0ea4985`, the same way on Node 22.23.3:
    **19 files · 106 tests · all passing**, coverage
    **93.47 / 95.65 / 85.00 / 92.85** and every per-area row unchanged — the
    ninth release running — with
    `git diff 0625d48 ebec288 -- packages/pa-demo` empty. `Duration 40.64s`,
    serially again.

    **And on 7 November 2026** for v2026.11.1 (`main` at `35fb3a8`), in the
    working checkout on `acc` at `c6cf3ac`, serially with coverage on
    Node 22.23.4: **19 files · 109 tests · all passing**, `Duration 38.31s`.
    The first change in this package's tests since v2026.09.5:
    `src/demo/shims/tenant.test.ts` went to **6** tests (+3), because
    v2026.11.0 switched on the tenant marker — the demo's tenant shim now sets
    `data-tenant="flevoland"` on `<html>`, so the demo shows Flevoland's
    palette, and the test keeps its `TENANT_MARKER_ENABLED` equal to the
    frontend's. The demo also imports the shared dashboard chrome,
    `@ronl/shared/styles/v2-chrome.css`, in its `App.tsx`. Coverage
    **93.75 / 96.15 / 85.00 / 93.10** (statements 90/96, branches 25/26,
    functions 34/40, lines 81/87), up from 93.47 / 95.65 / 85.00 / 92.85 on
    the changed shim.

    **And on 12 November 2026** for v2026.11.2 (`main` at `ad0fd62`), in the
    working checkout on `acc` at `4e28ed7`, the same way: **19 files · 109
    tests · all passing**, `Duration 36.69s`, coverage **93.75 / 96.15 / 85.00 /
    93.10** with the same counts — every figure as on 7 November. v2026.11.2
    changed nothing in this package but its version; PA-Cockpit, which the
    demo compiles in, moved to vite ^6.4.5 and vitest ^4.1.12.

    **And on 14 November 2026** for v2026.11.3 (`main` at `f54e4f0`), in the
    working checkout at `6f86b10`, the same way: **19 files · 109 tests · all
    passing**, `Duration 24.67s`, coverage **93.75 / 96.15 / 85.00 / 93.10**
    with the same counts — every figure as on 7 and 12 November. v2026.11.3
    changed nothing in this package or in PA-Cockpit but their versions.
    Re-run the same day for v2026.11.4 (`acc` at `4579486`, a tree identical
    to `main` at `67bac28`): 19 files · 109 tests · all passing, and the same
    coverage. v2026.11.4 touched neither package.

    **And on 18 November 2026** for v2026.11.5 plus hot fix #473 (`main` at
    `1784a72`), at `be0a1f0`, a tree identical to it, the same way: **19 files
    · 109 tests · all passing**, `Duration 41.30s`, coverage **93.75 / 96.15 /
    85.00 / 93.10** and every per-area row unchanged. `git diff 67bac28 1784a72
    -- packages/pa-demo` touches only `package.json`. The Playwright suite was
    not re-run.

**At a glance:**

| | |
|---|---|
| Runner | Vitest 4 + jsdom, coverage via v8 |
| Files / tests | 19 / 109 (13 December 2026, as on 7, 12, 14 and 18 November) |
| Duration | 23.93 s serially on 13 December, 41.30 s on 18 November, 24.67 s on 14 November, 36.69 s on 12 November, 38.31 s on 7 November, 40.64 s on 9 October, 35.65 s on 3 October; 8.16 s to 19.62 s in parallel runs before that |
| Playwright | 11 tests in `e2e/plato-demo.spec.ts`, **runs in CI** — 11 passed, 7.7s, on 14 November, carried forward and not re-run on 18 November or 13 December (21.8s on 7 November, 8.7s on 9 October) |

---

## Why this suite is shaped the way it is

Nearly every guarantee the demo makes is a **negative** assertion:

- no backend origin in the Content-Security-Policy
- no auth library or API URL in the built bundle
- no dropped section reachable from the rail or the command palette
- no inherited storage key able to flip the demo out of mock mode

Negative assertions are exactly the ones that pass vacuously when wrong. A test
asserting *the absence* of something is green both when the guard works and when
the test is looking in the wrong place. That shaped the plan the demo was built
from: five of its twelve steps write no production code at all, and instead name
the thing to break, the failure message to expect, and the restore.

That discipline caught real holes, twice over:

- **The mock-lock test only ever proved the test environment file.** Vitest's
  mode is always `test`, so nothing read the production or acceptance
  environment files. Deleting a mock flag from either would have left every
  check green. `env-files.test.ts` now asserts across **all four** environment
  files that the three mock flags are true and the API URL absent — verified red
  by deleting a flag from the production file and confirming the failure names
  that file and that flag.
- **The network-isolation guard compared hostnames only**, so it could not catch
  a same-origin backend-shaped request — which is exactly what the agenda fetch
  issues when the API URL is unset, since the resulting path resolves relative
  to the demo's own origin.

---

## Test inventory

### The no-Live guarantees

| File | Covers |
|---|---|
| `src/staticwebapp-csp.test.ts` | The shipped CSP really carries `connect-src 'self'` |
| `scripts/check-bundle.test.ts` | The build-time bundle gate — its forbidden list, and that it fails rather than warns |
| `src/mock-lock.test.ts` | Mock mode is written before mount, so an inherited flag from another Open Regels app on the same origin cannot win |
| `src/env-files.test.ts` | All four environment files, not just the one the runner happens to load |

The bundle gate's forbidden list is **adapted from the public site's rather than
copied**: it targets the auth library and the two backend origins, not the bare
product name, which this bundle ships legitimately in its role tables and its
visible role bar. The first real build caught a genuine finding.

!!! warning "The gate silently no-opped on Windows until v2026.08.28"
    Both bundle-check scripts guarded their entry point by comparing a module
    URL against the process argument. On Windows that argument is a
    drive-letter path with backslashes, so the comparison never held: the gate
    exited zero having checked nothing, and the build passed. Both scripts run
    as the last step of every build for two public, unauthenticated sites. On
    Windows, none of it had ever been checked.

### Section curation

| File | Covers |
|---|---|
| `src/demo/allowed-modes.test.ts` | The deny-by-default allow-list — 21 static ids plus the dossiers sentinel, reconciled one-to-one against the real mode config's 26 rail items |
| `src/demo/DemoSectionRouter.test.tsx` | Dropped and unmatched ids render nothing rather than falling through to a placeholder |

!!! note "Deny-by-default is only deny-by-default while both lists stay exhaustive"
    A section added to the cockpit later and named in neither list is filtered
    out of the rail and the palette — which looks exactly like the policy
    working, rather than like a gap. That is the failure mode to watch for when
    the cockpit grows.

### Roles and the host adapter

| File | Covers |
|---|---|
| `src/demo/DemoRoleContext.test.tsx` | Role state, including a StrictMode double-invocation regression |
| `src/demo/RollenRechten.test.tsx` | The role selector and the capability table |
| `src/demo/pa-cockpit-host.test.ts` · `.auth.test.ts` | The host adapter, pinned against the frontend's equivalent |
| `src/demo/shims/keycloak.test.ts` · `tenant.test.ts` | The synthetic auth and tenant shims; since v2026.11.0 also the tenant marker, kept equal to the frontend's |
| `src/demo/Profiel.test.tsx` | That the tenant row names the right *kind* of organisation |

The host adapter test **pins the two places the demo's adapter correctly differs
from the frontend's**, rather than asserting a false equivalence. The Profiel
test overrides the shim to a municipality tenant for one render and confirms the
label follows, so the coverage is not merely correct by coincidence for the
single tenant the shim ships.

### Presentation and build

| File | Covers |
|---|---|
| `src/brand-colours.test.ts` | The five brand colours across all four files that declare them |
| `src/demo/demo-overrides.test.ts` | The override rules, including the suppressed live toggle |
| `src/demo/changelog/*.test.*` | The demo's own changelog panel and data |
| `scripts/social-card-origin.test.ts` | The build plugin rewrites the card's absolute URLs per origin |
| `src/scaffold.test.ts` | Package wiring |

Both the brand-colour and class-coverage guards **strip CSS comments before
matching**. Without that, a colour or class named only inside a comment would
count as defined — and a later task in the same plan added prose comments naming
real selectors, which would have opened exactly that hole.

---

## The Playwright suite

`packages/pa-demo/e2e/plato-demo.spec.ts` — **11 tests**, Chromium only.

!!! note "Re-run on 14 November 2026: 11 passed, 7.7s"
    Run locally on 14 November 2026 for v2026.11.3, with seven workers:
    **11 passed in 7.7s**, every test between 1.8s and 4.6s, while the
    developer's full local stack was running beside it; the spec is
    unchanged. On 7 November 2026, for v2026.11.1, with seven workers:
    **11 passed in 21.8s**, every test between 2.9s and 12.5s, while the
    developer's full local stack was running beside it. The spec is unchanged
    since `86af73e`; the demo itself now renders Flevoland's palette. Before
    that: **9 October 2026 — 11 passed, 8.7s**, **3 October 2026 — 11 passed,
    10.2s**, and **30 August 2026 — 11 passed, 14.7s**. See
    [E2E & live smoke](e2e.md).

This Playwright suite **runs in CI** as a blocking step of
`azure-pa-demo-acc.yml`, before the build — the only one a deploy workflow
runs; the frontend suite runs in its own `E2E` workflow since v2026.12.2 — the acc workflow
only; `azure-pa-demo-prod.yml` runs the unit tests and skips the E2E step.
Since v2026.10.1 the *Install Playwright browser* step before it carries
`timeout-minutes: 10`: `--with-deps` runs `apt-get` against the runner's
Ubuntu mirror, which stopped answering on 7 October 2026 and left the step
hanging for over ten minutes with only GitHub's six-hour job limit to end it.
A healthy install takes about 22 seconds. The same release added
`package-lock.json` and `package.json` to the workflow's path filters, so a
lockfile-only change now runs this suite too.

Since **19 September 2026** that workflow's job is also a **required status
check** on `acc`, listed in the ruleset as `Build and Deploy ACC PA Demo`, so
this is the one end-to-end suite in the repository that can block a merge. Its
`playwright.config.ts` is also the only one of the three that is genuinely
cold-startable: it declares a `webServer` and needs no backend, database or
Keycloak behind it.

It is the only proof of two of the four no-Live layers: that the live toggle is
actually hidden in a real browser's cascade, and that the page issues no network
request at all. A source-text assertion that the suppressing CSS rule exists
cannot show either.

It needs no backend, database or Keycloak. Playwright starts its own dev server
and that is the whole environment — which is why this suite could be wired into
CI when the frontend's, needing a five-service stack, could not.

```bash
npm run test:e2e --workspace=@ronl/pa-demo

# against a deployed environment instead of a local dev server
E2E_BASE_URL=https://acc.plato.open-regels.nl \
  npm run test:e2e --workspace=@ronl/pa-demo
```

Two assertions carry the weight: that switching role actually changes what
Dossierbeheer permits, and that the page issues no request to any backend —
the latter proven load-bearing by a red probe with the agenda mock disabled.

!!! tip "Selectors were read off the running app, not taken from the brief"
    The task brief held several wrong assumptions: rail items are buttons rather
    than links, two expected test ids do not exist, and a created dossier
    survives in-app navigation but not a reload. Read the app.

!!! warning "A guard that hardcodes localhost fails against a real deployment"
    The backend-request guard originally treated localhost as the only
    same-origin host, which is correct only when Playwright serves the app
    itself. Run against a live deployment, the app's own document, bundle and
    stylesheet became off-host by that check, producing two false failures. It
    now compares against the configured base URL's own origin and fails loudly
    if that is missing, rather than silently reverting to the old assumption.

---

## Coverage

Re-derived on 24 September 2026 from the run's own `coverage-summary.json`,
and reproduced row for row from the 3 and 9 October runs' `coverage-final.json`.

| Area | Files | Stmts | Branch | Funcs | Lines |
|---|---:|---:|---:|---:|---:|
| **All files** | **16** | **93.47** | **95.65** | **85.00** | **92.85** |
| `src/demo` | 8 | 100 | 100 | 100 | 100 |
| `src/demo/changelog` | 2 | 100 | 87.50 | 100 | 100 |
| `src/demo/shims` | 4 | 75.00 | 100 | 44.44 | 75.00 |
| `src` | 2 | 75.00 | 100 | 50.00 | 75.00 |

!!! warning "The `src/demo` row on this page was stale, and the package total is what caught it"
    Through v2026.09.9 this table gave `src/demo` as 95.91 / 84.61 / 100 /
    97.72. Re-derived from the report, all eight files directly in that
    directory are at **100 on all four measures** — which is what
    [Coverage → pa-demo by area](coverage.md#pa-demo-by-area) has carried since
    20 September, while this table did not. The figures were left over from
    before the vendored fork was removed.

    The tell was available the whole time: a row below the package's 95.65%
    branches, in a package whose other three rows are at 100, 87.5 and 100,
    cannot be reconciled with a 95.65% total. **Two tables of the same numbers
    is a contradiction waiting for the next release** — the same warning
    [Backend suite](backend.md) carries, demonstrated here.

The uncovered remainder is entirely **shims that deliberately return
nothing**: the dock stand-in and the session-expiry warning both render `null`
by design, because the real components pull in chat machinery and session
handling that a public page must not have. They depress the function percentage
without representing a gap. Five files in this package would fail an 80%
functions floor — `App.tsx`, `PADock.tsx` and `SessionExpiryWarning.tsx` at 0%,
`keycloak.ts` at 66.66% and `tenant.ts` at 50% — and **none at all would fail
the 80% branch floor**, which is the floor that is actually configured.

---

## Related

- [PA-Cockpit demo](../../user-guide/pa-demo.md) — the user-facing guide
- [PA-Cockpit package](../pa-cockpit-package.md) — the package the demo consumes
- [PA cockpit — tests](dashboards/pa-cockpit.md) — the cockpit's own suite
- [E2E & live smoke](e2e.md) — the other Playwright suites
