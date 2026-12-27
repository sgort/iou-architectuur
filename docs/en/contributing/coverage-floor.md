---
scope: cross-cutting
verified:
  date: 2026-12-27
  against:
    CPSV Editor: "ca2e319"
    Linked Data Explorer: "8755c94"
    RONL Business API: "43600653"
    CPRMV: "aa70663"
    Norm Editor: "5a6f509"
---

# Tests & Coverage Gates

This page answers two questions: where the test suites run on the way to production, and
what makes a run fail. In the three applications, the unit suites run in each deploy
workflow's build job, before the build. That job is a required check on `acc`, and the
suites carry an 80% **branch** floor **per file**. End-to-end journeys run in CI too, on
a stack the job starts itself. No git hook runs a test. CPRMV runs
its pytest and bats suites in a required `test` job, and its CI scripts' pytest suite in the required
`requirements-review` job. The Norm Editor runs its suites in
a required `test` check on `acc` and `main`, without a coverage floor.

## How it works

```mermaid
flowchart TD
    A["git commit / git push"] --> B["Hooks: lint and format, no tests"]
    B --> C["Pull request into acc"]
    C --> N["End-to-end journeys on the job's own stack"]
    N -->|red| X
    C --> D["Deploy workflow build job: lint, type check, unit suites with the floor"]
    D -->|red| X["Required check fails: merge blocked"]
    D -->|green| E["Merge into acc"]
    E --> F["Same job again, then ACC deploy"]
    F --> G["Promotion pull request into main"]
    G --> H["Required: audit and scan; CPSV Editor also its full PROD build job; CPRMV and the Norm Editor also test and build"]
    H --> I["Merge into main"]
    I --> J["PROD deploy job runs the suites again"]
    J -->|red| Y["PROD deploy stops; the merge stands"]
    J -->|green| K["PROD deploy"]
```

1. **Locally.** `pre-commit` and `pre-push` run formatting, linting and (in the RONL
   Business API) type checks. None of them runs `npm test`. See
   [Code Standards & Hooks](code-standards.md).
2. **Pull request into `acc`.** Each deploy workflow triggers on `pull_request` to `acc`.
   Its build job runs `npm ci`, the linter, the type check where there is one and the unit
   suites, and only then builds. The deploy steps are skipped on a pull request. The
   rulesets name these jobs as required checks, so a red suite or a file under the floor
   blocks the merge ([Branches & Promotion](branch-protection.md)).
3. **Merge into `acc`.** The push runs the same job again and deploys to ACC.
4. **Promotion into `main`.** The `main` ruleset requires `audit` and `scan`. In the CPSV
   Editor it also requires `Build and deploy PROD`, which runs lint, the suites, the build and
   the journeys on the promotion pull request. In the Linked Data Explorer and the RONL
   Business API no test job is required there.
5. **Merge into `main`.** The PROD deploy (`promote-to-production.yml` in the Linked Data
   Explorer and RONL Business API, the PROD Static Web Apps workflow in the CPSV Editor)
   runs lint and the suites again before it builds. A red run stops that deploy, but it
   cannot undo the merge.

## Per repository

| | Pre-push | PR into `acc` (required) | Before ACC deploy | PR into `main` | Before PROD deploy | End-to-end (Playwright) |
|---|---|---|---|---|---|---|
| **CPSV Editor** | no tests | `Build and deploy ACC`: `lint`, `test:ci`, both sets of journeys | same job | `Build and deploy PROD`: the same steps, required | PROD workflow: the same steps | `e2e/`, in both deploy jobs |
| **Linked Data Explorer** | no tests | `deploy` (backend): `lint`, `lint:openapi`, `typecheck`, `npm test`; `Build and Deploy Frontend`: `lint`, `typecheck`, `npm test`; `Build and Deploy DSO Map Site`: `lint`, `check-format`, `typecheck`, `npm test`; `E2E`; `TTL editor journeys` | the deploy jobs, without the end-to-end checks | the frontend PROD workflow runs for its preview; not required | `promote-to-production.yml` calls the PROD workflows, which run the same steps | `packages/e2e`, in the required `E2E` check |
| **RONL Business API** | no tests | `build` (backend): `lint`, `lint:openapi`, `npm test`, `tsc` build; `Build and Deploy ACC Frontend`: pa-cockpit and frontend suites, `test:perf`; `… PA Demo` and `… Public Site`: `lint`, `type-check`, `npm test`; PA Demo also its Playwright suite; `E2E` | the deploy jobs, without `E2E` | none | `promote-to-production.yml` calls the PROD workflows: the same steps, without the PA Demo end-to-end run | frontend: in the required `E2E` check; pa-demo: in the ACC job; public-site: by hand |
| **CPRMV** | no hooks | `test`: `py_compile`, import check, `pytest`, shellcheck, bats; `build`: image smoke test; `requirements-review`: `pytest scripts/test`; `e2e`: the image's end-to-end tests in its stack | `test` and `build` on the push to `acc` | `test`, `build` and `requirements-review`, required; `e2e` runs, not required | `test` and `build` on the push to `main` | none |
| **Norm Editor** | no tests (hooks check commit messages) | `test`: `npm run lint` and `npm test` (Vitest) in `backend` and `gui`, `pytest` in `rdf_api` and in `nlp_api/API_NLP` (only `test_labeling.py` on the runner), `pytest contracts`, ruff, shellcheck, the scripts' `node --test` and pytest suites, gitleaks over the history; `build`: builds and starts all five images, and runs the NLP tests that need torch inside its image | `test` on the push to `acc`; the deploy job builds, starts and pushes the images | the same six checks, required | none: `deploy-production.yml` rolls out the images acceptance ran | none |

### End-to-end suites in CI

The journeys never touch a shared environment: each job starts its own Keycloak, Operaton,
PostgreSQL and Linked Data Explorer backend from images pinned by digest, through one
composite action, `.github/actions/lde-stack` in the Linked Data Explorer. The suites refuse
to run against a service that is not on the runner.

| Repository | Where | What runs | When |
|---|---|---|---|
| CPSV Editor | both deploy jobs, after the build | the journeys that need no backend, on the bundle about to ship; then the journeys that validate, deploy and evaluate a DMN, against the released `lde-backend` image | every pull request that changes the app, and before each deploy |
| Linked Data Explorer | `E2E` | 13 journeys against the pull request's own frontend and backend | every pull request into `acc` |
| Linked Data Explorer | `TTL editor journeys` | the CPSV Editor's DMN journeys, at a pinned commit, against the pull request's backend: a change that breaks the editor cannot merge | every pull request into `acc` |
| RONL Business API | `E2E` | the frontend suite (19 spec files), the accessibility checks among them, and every RIP phase but R2.2 and R2.4 worked from start to end (R2.1 in its own journey, R2.3 and R3.1 to R6.1 in `rip-phases-journey.spec.ts`; R2.2 and R2.4 are shown only); the side that did not change comes from its `acc` image | pull requests into `acc` that touch the frontend, the backend or the stack |

`Stack action (backend)` in the Linked Data Explorer tests the shared action itself and is
not required.

A few more checks run in CI as their own small tests. Each script's `*.test.mjs` file runs
in the workflow that uses the script. Examples are `lockfile-diff` and the dependency gate
in `lockfile-review`, `promotion-targets` in `audit` and in the promotion, and the SBOM
generator in `sbom.yml`. CPRMV's script tests (`scripts/test/test_*.py`, `test_write_sbom.py` among them) run in `requirements-review` on every
pull request; `sbom.yml` runs `test_write_sbom.py` again on a push to `main` and on pull requests that touch the SBOM
tooling, and `dependency-review.yml` runs `test_dependency_review.py`.

## Coverage floors

| Repository | Package | Runner | Config | Floor | Lines / functions / statements |
|---|---|---|---|---|---|
| CPSV Editor | (root) | Vitest, v8 | `vite.config.mjs` | branches 80, `perFile: true` | none |
| Linked Data Explorer | backend | Jest | `packages/backend/jest.config.js` | branches 80, glob key `./src/**/*.ts` (per file) | none |
| Linked Data Explorer | frontend | Vitest, v8 | `packages/frontend/vite.config.ts` | branches 80, `perFile: true` | none |
| Linked Data Explorer | dso-map-site | Vitest, v8 | `packages/dso-map-site/vite.config.ts` | branches 80, `perFile: true` | none |
| RONL Business API | backend | Jest | `packages/backend/jest.config.js` | branches 80, glob key `./src/**/*.ts` (per file), plus the conformance check | none |
| RONL Business API | frontend, pa-cockpit, pa-demo, public-site | Vitest, v8 | each package's `vite.config.ts` (`vitest.config.ts` in pa-cockpit) | branches 80, `perFile: true` | none |
| RONL Business API | shared | — | — | no tests; `check-shared` in `audit` fails on any function, class, conditional or loop in the package | — |
| CPRMV | `serve_api` | pytest, `pytest-cov` | `scripts/check-coverage.py`, `serve_api/coverage-ratchet.json` | branches 90 per file, with a ratchet that only shrinks, in the `test` job ([open-regels/cprmv#29](https://github.com/open-regels/cprmv/pull/29)) | — |
| Norm Editor | gui, backend, `rdf_api`, `nlp_api/API_NLP` | Vitest, pytest | `vitest.config.js`, `pyproject.toml` | no coverage measured | — |

**What the floor applies to.** Coverage reports every source file, not only the files a
test imports: Jest uses `collectCoverageFrom`, Vitest uses `coverage.include`. An untested
file therefore shows 0% and fails, instead of being left out. Test files, setup and
fixture folders, `main.tsx`/`index.ts` entry points and type-only folders are excluded.
The exact lists are in each config.

**The RONL Business API's conformance check.** The backend's `npm test` is
`jest --coverage && node scripts/check-conformance-coverage.cjs`. After the suite, the
script fails if any operation in `openapi/openapi.json` was never compared against a
real response through `expectToMatchOperation`. A filtered run writes no log, and the
script skips it.

**Which command carries the floor.** Thresholds apply only when coverage is collected.
In the CPSV Editor that is `npm run test:ci` (`vitest run --coverage`). Plain `npm test`
is Vitest in watch mode, without coverage. In the other two, the `npm test` of every package
that has one collects coverage.

### Why branches, per file

- **Per file**, because a package average hides the file that matters. With averages
  near 90%, one file falling to 40% barely moves the number.
- **Branches**, because line and statement coverage mostly say "this file was imported",
  and function coverage rewards splitting code into more functions. An uncovered branch
  is a decision that no test has checked.
- **Branches only.** No config sets a functions, lines or statements threshold. The RONL
  Business API's configs say why: a functions floor at 80 would fail files across its four
  Vitest packages. Measure before adding one.

## Raising coverage without writing hollow tests

A test written to raise a number can pass without being able to fail. Four habits help:

- **Break the branch first.** Disable the branch the new test targets in the source,
  confirm the test fails, then restore the code. A test that stays green against broken
  code covers nothing.
- **An absence needs a throw-watcher.** In React, an error thrown inside an event handler
  goes to `window`'s `error` event and does not reject the interaction. So "nothing was
  saved" stays true when the handler crashes. Fail the test on any error raised during
  the interaction.
- **Leave unreachable branches uncovered.** For example, a guard behind a button already
  disabled on the same condition. Reaching it means calling the handler directly, which
  tests nothing a user can do. Say so in a comment.
- **Test the new branch; do not lower the floor.** The Linked Data Explorer's `GraphView.tsx`
  sits just above 80%. Its uncovered branches are inside d3 simulation and drag handlers,
  and its config comment says the same thing.

To prove that a threshold bites, add a throwaway file with uncovered branches. The run
should fail and name that file. A named file shows the check is per file, not a package
average.

## Running the suites locally

| Repository | Whole suite, with the floor | Serial run | Other scripts |
|---|---|---|---|
| CPSV Editor | `npm run test:ci` | none defined | `test:generator`, `test:roundtrip`, `test:app`, `test:p2` to `test:p6` (subsets, no coverage); `test:e2e`, `test:e2e:stack-free`, `test:e2e:headed`, `test:e2e:ui` |
| Linked Data Explorer | `npm test` (root, every workspace) | none defined | backend `test:contract`, `test:openapi-coverage`, `test:shacl-smoke`; root `test:scripts`; `test:e2e` and `test:support` in `packages/e2e` |
| RONL Business API | `npm test` (root, every workspace) | `npm run test:serial` (Jest `--runInBand`, Vitest `--no-file-parallelism`) | frontend `test:perf`; `test:e2e` in frontend, pa-demo, public-site; backend `test:contract`; root `test:stylelint` |
| CPRMV | `pytest` from `serve_api/` | — | `python -m pytest scripts/test` (the CI scripts); `bats scripts/test deployment/vm/reconciler/test` |
| Norm Editor | `npm test` in `gui/` and `backend/`; `python -m pytest` in `rdf_api/` and `nlp_api/API_NLP/` | — | `pytest contracts`; `node --test scripts/*.test.mjs` and `python -m pytest scripts/test` (the CI scripts) |

The RONL Business API's `*.perf.test.ts` files check wall-clock budgets. They are excluded
from `npm test` and run through `vitest.perf.config.ts` with file parallelism off, as their
own blocking CI step. Vitest test timeouts are raised to 15 s (CPSV Editor) and 20 s (RONL
Business API) so that jsdom suites survive a busy machine.

## What it does not cover

- **No hook runs a test.** A clean push says nothing about the suites. Run them yourself,
  or let the pull request run them.
- **`main` does not require a test in two applications.** In the Linked Data Explorer and the
  RONL Business API, the promotion pull request requires `audit` and `scan`. A red PROD
  deploy run stops the deploy after the merge.
- **A path-filtered job reports without running.** The ACC deploy workflows start a
  `changes` job on every pull request. When nothing relevant changed, the build job is skipped, and a
  skipped job satisfies the required check.
- **End-to-end runs stop at `acc`.** The `E2E` checks of the Linked Data Explorer and the RONL
  Business API run on pull requests into `acc`, not before a production deploy, and the RONL
  Business API's public-site suite runs by hand. Six of the RONL Business API's link-preview
  tests are skipped in CI. Playwright runs do not feed the coverage figures. CPRMV's `e2e` also runs on
  pull requests into `main`, where it is not required.
- **The Norm Editor measures no coverage and has no end-to-end suite.** After its acceptance
  deploy it requests two paths through the App Gateway and compares one model prediction with
  a recorded one.
- **`@ronl/shared` is not measured.** `check-shared` keeps logic out of it instead.

## Where it lives

| What | Where |
|---|---|
| Floors | CPSV Editor `vite.config.mjs`; Linked Data Explorer `packages/backend/jest.config.js`, `packages/{frontend,dso-map-site}/vite.config.ts`; RONL Business API `packages/backend/jest.config.js`, `packages/{frontend,pa-demo,public-site}/vite.config.ts`, `packages/pa-cockpit/vitest.config.ts`; CPRMV `scripts/check-coverage.py` with `serve_api/coverage-ratchet.json` |
| Conformance check | RONL Business API `packages/backend/scripts/check-conformance-coverage.cjs`, `src/openapi/testing/conformance.ts` |
| Perf suite | RONL Business API `packages/frontend/vitest.perf.config.ts` |
| Playwright | CPSV Editor `playwright.config.js`; Linked Data Explorer `packages/e2e`; RONL Business API `packages/{frontend,pa-demo,public-site}/e2e/playwright.config.ts` |
| End-to-end checks | `.github/workflows/e2e.yml` (Linked Data Explorer, RONL Business API); the shared stack `.github/actions/lde-stack` in the Linked Data Explorer; `scripts/e2e-plan.mjs` in the RONL Business API |
| CI test steps | `.github/workflows/azure-*.yml` (CPSV Editor: `azure-static-web-apps-*.yml`); `promote-to-production.yml`; CPRMV `.github/workflows/ci.yml`, `sbom.yml`; Norm Editor `.github/workflows/ci.yml` |
| Required checks | GitHub rulesets `acc supply-chain gate` and `main promotion gate` in each repository |
| Per-component test guides | [CPSV Editor](../cpsv-editor/developer/testing.md) · [Linked Data Explorer](../linked-data-explorer/developer/testing.md) · [RONL Business API](../ronl-business-api/developer/testing/overview.md) · [Norm Editor](../norm-editor/developer/testing.md) |
