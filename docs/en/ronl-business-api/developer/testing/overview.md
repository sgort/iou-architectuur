---
component: RONL Business API
---

# Testing

RONL Business API is an npm-workspaces monorepo with five tested packages: the
Express/TypeScript backend on **Jest**, and four on **Vitest** — the caseworker
portal (`packages/frontend`) with React Testing Library, the Public Affairs
cockpit (`packages/pa-cockpit`), the public cockpit demo
(`packages/pa-demo`) and the public search site (`packages/public-site`) with
jsdom. All five run with coverage by default.

!!! info "Figures on this page are measured, not estimated"
    Every unit-test count and percentage below was measured. For
    **v2026.12.5** (`main` at `cb8e115`) all five workspaces were measured on
    **25 December 2026** with `npm test` at the repository root, on a tree
    identical to `cb8e115`, on a Windows workstation: 241 s of wall clock in
    all. All passed: the backend (Jest) 122 suites and 3160 tests in 62.4 s;
    the frontend 152 files and 1980 tests in 97.13 s; pa-cockpit 43 and 522 in
    23.69 s; pa-demo 19 and 109 in 9.86 s; the public site 36 and 295 in
    14.25 s.

    **v2026.12.4 and v2026.12.5 together added 7 test files and 226 tests:
    372 files and 6066 tests, from 365 and 5840** — the backend +4 files and
    +139 tests, the frontend +3 files and +87; pa-cockpit, pa-demo and the
    public site kept their counts. v2026.12.4 was not measured on its own.
    The API description now documents 147 operations, six more, counted in
    `openapi.yaml`; the run's conformance line was not recorded for this page.

    **History.** For
    **v2026.12.3** (`main` at `c96a905`, a tree identical to `acc` at
    `baa600e`) all five workspaces were re-run on **19 December 2026**, in
    place, on Node 24.23.0 — the version `.nvmrc` pins — and npm 11.21.3, each
    on its own, one after another, with its **`npm test`**: the backend's
    `jest --coverage` followed by `node scripts/check-conformance-coverage.cjs`,
    and each Vitest workspace's `vitest run --coverage`, at the runners'
    default parallelism. The frontend's `npm test` first runs its
    runtime-config app harness (8 checks) and the `serve.mjs` test (74 checks).
    All passed: the backend 118 files and 3021 tests in `Time: 98.718 s`, ending
    with *"all 141 documented operations were checked against a real
    response"*; the frontend 149 files and 1893 tests in `Duration 92.22s`;
    pa-cockpit 43 and 522 in 38.54s; pa-demo 19 and 109 in 13.09s; the public
    site 36 and 295 in 51.11s.

    v2026.12.3 added one test file and 30 tests: 365 files and 5840 tests,
    from 364 and 5810, all for the versions of a service's rules: eleven in
    the backend and nineteen in the public site, with the new
    `components/RuleVersions.test.tsx` (8). The other three workspaces kept
    their counts.

    For **v2026.12.2** (`main` at `488f184`) all five were re-run the
    same way on 17 December 2026: 364 files and 5810 tests, all passing — the
    backend 118 and 3010, the frontend 149 and 1893, pa-cockpit 43 and 522,
    pa-demo 19 and 109, the public site 35 and 276. It had added three files and
    44 tests.

    For **v2026.12.1** (`main` at `a856500`) all five were re-run
    serially on 13 December 2026, on Node 24.22.3: 361 files and 5766 tests,
    all passing — the backend 117 and 2990, the frontend 147 and 1875,
    pa-cockpit 43 and 516, pa-demo 19 and 109, the public site 35 and 276.

    For **v2026.12.0** (`main` at `a84e936`) the backend and the
    frontend were re-run on 2 December 2026 on Node 24.22.3: 116 files and
    2954 tests in `Time: 32.062 s`, and 147 files and 1865 tests in
    `Duration 255.97s`, all passing; pa-cockpit, pa-demo and the public site
    stood as measured on 27 November. v2026.12.0 added one file and 25 tests
    to the 359 and 5695 of v2026.11.7.

    Before that, for **v2026.11.7** (`main` at `9e8d9ec`) the backend was re-run on
    **28 November 2026**, at `f267d7a`, whose tree is identical to `9e8d9ec`:
    115 files and 2932 tests, all passing, the same all-files coverage to the
    second decimal, in `Time: 220.168 s`. The other four workspaces were not
    re-run on 28 November, because no test file changed between `7416c65` and
    `9e8d9ec`; their figures are those of **27 November 2026**, against
    **v2026.11.6** (`main` at `7416c65`), measured at `aa68931`, whose tree is
    identical to `7416c65`. Both days used Node 24.22.2. Each workspace was run
    on its own, one after another, serially:
    the backend as `npx jest --coverage --runInBand` followed by
    `node scripts/check-conformance-coverage.cjs` — exactly what its
    `test:serial` script runs — and each Vitest workspace with coverage and
    `--no-file-parallelism`, which is what its **`npm run test:serial`** runs.
    All five collect coverage, as their `npm test` counterparts do. Rerun the
    commands in [Running the tests](#running-the-tests) to reproduce them.

    **v2026.11.7 added no test file and no test: 359 files and 5695 tests,
    as for v2026.11.6.** No `*.test.ts(x)`, e2e spec, helper or Playwright
    configuration changed between `7416c65` and `9e8d9ec`: the release moved
    the toolchain to Node 24 and refreshed the lockfile.

    **v2026.11.6 added 7 test files and 253 tests: 359 files and 5695 tests,
    from 352 and 5442.** The backend gained 4 files and 178 tests and the
    frontend 3 files and 75, nearly all of it the Infra-board's linked eDOCS
    documents; pa-cockpit, pa-demo and the public site did not change — set
    out below the table. v2026.11.5 and its hot fix had added one test file
    net and 8 tests to the 351 and 5434 of v2026.11.4, which had added no
    file and 17 tests to the 351 and 5417 of v2026.11.3.

    **On 27 November the frontend's figures came from its parallel run, and the
    serial run was not a finding.** The serial `npm run test:serial` run (707.29s)
    collected 146 files and 1847 tests, all passing, and then failed the
    per-file branch floor for `src/pages/ChangelogPanelContent.tsx` (77.63%
    against 80%) — because Vitest could not start a worker for
    `src/pages/ChangelogPanel.test.tsx` (*"Failed to start forks worker …
    Timeout waiting for worker to respond"*), so that file's 15 tests never
    ran and the component lost their coverage. A default parallel
    `npm test --workspace=@ronl/frontend` run (211.92s) collected all
    **147 files and 1862 tests**, with one timing failure in that same file
    (*"Unable to find role="dialog""*); run on its own, the file passed
    15 of 15. CI's frontend job at the same tree,
    [Deploy Frontend to ACC #1081](https://github.com/open-regels/ronl-business-api/actions/runs/46003889371),
    ran the 147 files green with the floor. A parallel-run failure is not a
    finding until it fails in isolation, and this one did not: the frontend
    was 147 files and 1862 tests, all passing, with no defect, and the floor
    held when every file ran. Its 27 November coverage on
    [Coverage](coverage.md) is the parallel run's; its row below is the serial
    run of 2 December, in which every file ran. The same file became
    [#504](https://github.com/open-regels/ronl-business-api/issues/504): in the
    developer's full parallel run on 28 November it timed out at 60 s, and run
    alone it passed 15 of 15 in 19.9 s. v2026.12.1 closed it: the test that
    checks a card for every release reads the version toggles once instead of
    querying the accessibility tree once per release, 1.0 s instead of 4.7 s
    on its own, and the file still holds 15 tests.

    **The method since 17 December differs from that of the passes since
    3 October**, which ran each workspace serially: each workspace ran its
    default, parallel `npm test`. The counts do not depend on it. The durations do, heavily — see the footnote under the
    table — and the frontend's coverage can move in the second decimal with
    it, which [Coverage](coverage.md) explains. Where this page compares
    against an earlier release it names the date that figure was taken,
    because not every figure here has been re-measured on every pass.

    **The runtime:** the 17 and 19 December runs used Node 24.23.0, the version
    `.nvmrc` names since v2026.12.2, with npm 11.21.3. The 13 December and
    2 December runs used Node 24.22.3, the version `.nvmrc` then named, with
    npm 11.19.1. Those of 27 and 28 November used Node 24.22.2; `.nvmrc` named Node 24.22.3
    from v2026.11.7 to v2026.12.1 (22.23.4 until then), so that Node was one patch
    behind the pinned one, on the same major and the same npm 11.19.1. The
    SBOM check below was run on 18 November with npm 11.19.1.

    For v2026.12.0, promotion [#520](https://github.com/open-regels/ronl-business-api/pull/520) reports the owner's own runs against
    ACC on 2 December, not repeated here. The full suite, before the corrected
    no-access spec: 62 of 67 passed, one skipped, four failed. Three of those
    are the accessibility scans of the Keycloak login form (#497); the fourth
    was the outdated `landing-access-denied.spec.ts`. With that spec corrected,
    the landing specs passed 22 of 22 on the release. `rip-r21-journey.spec.ts`
    passed against localhost with the new RIP models after
    [#518](https://github.com/open-regels/ronl-business-api/pull/518).

    **The frontend Playwright suite ran in CI for v2026.12.5.** Its `E2E`
    gate on the release pull request (run 51778078884, 25 December, head
    `8dad747`) collected 80 tests across nineteen specs: 73 passed, 1 flaky —
    an R5.4 test of `rip-phases-journey.spec.ts` that failed and passed on
    retry — and 6 skipped, the six link-preview tests of
    `landing-single-board.spec.ts`, in 3.9 minutes, on a stack the job started
    on the runner. For v2026.12.3 the same gate (run 50490148551, 19 December)
    had collected 67 tests across eighteen specs: 61 passed and 6 skipped. The PA-demo and public-site suites were **not re-run**:
    their figures are carried forward from 14 November, below. See
    [E2E & live smoke](e2e.md).

    **History: the Playwright suites were not re-run for v2026.12.1**, by the owner's
    decision: no spec, helper or Playwright configuration changed between
    `a84e936` and `a856500`, and the inventory is still twenty specs. Their
    figures were therefore **last measured before React Router 7** replaced
    React Router 6 in the four apps they drive. Nor were they re-run for this
    page on 18, 27 or 28 November, or on 2 December. Their figures are
    **carried forward from the run of 14 November** for v2026.11.3: no spec, helper or Playwright configuration
    changed between `67bac28` and `9e8d9ec`, but the application under them
    did, and Playwright itself moved to 1.65.1 in v2026.11.7. For v2026.11.7,
    promotion [#510](https://github.com/open-regels/ronl-business-api/pull/510)
    reports the developer's own runs, not repeated here: against localhost
    with the new RIP models, 65 of 67 passed, with one known failure and
    [#508](https://github.com/open-regels/ronl-business-api/issues/508); against ACC
    at `f267d7a`, all passed except the known accessibility failures on the
    Keycloak login pages (#497). The stalled R2.1 journey (#508) is resolved
    in v2026.12.0 — see
    [Infra-board](dashboards/infra-board.md#e2e). That 14 November run was
    against the full local stack the developer had running — the frontend on
    `:5173`, the backend on `:3002`, Keycloak on `:8080` and the Linked Data
    Explorer backend on `:3001`, with the `bes` test users present; nothing
    was started or stopped for it. Frontend **60 passed, 7 skipped** across
    eighteen specs, pa-demo **11 passed**, public-site **6 passed** with one
    worker after two timeouts in its parallel run — 84 tests, see
    [E2E & live smoke](e2e.md). The inventory is still **twenty specs**:
    eighteen frontend, plus `pa-demo/e2e/plato-demo` and
    `public-site/e2e/publiek`. The live-smoke shell scripts remain described
    from their configuration only.

    **`npm run test:perf` was not re-run on 27 November or 13 December; on
    18 November it was 1 file · 1 test · passing, 1.28s.**
    Because `vite.config.ts` excludes `src/**/*.perf.test.ts`, that one test is
    **not** part of the 149 frontend files or the repository-wide 365 / 5840
    below. It was not re-run on 17 or 19 December. Wherever this page states a repository-wide file count, that count
    excludes the performance spec — and the self-contained script tests under
    `scripts/`, which no workspace runner collects. **All fourteen ran on
    13 December, each alone with `node`, and passed.** v2026.12.1 added two
    and extended two: `audit-tree.test.mjs` (7 tests) and
    `check-security-txt.test.mjs` (9) are new, `write-sbom.test.mjs` went
    from 7 checks to 12 and `promotion-targets.test.mjs` from 8 to 11. The
    other ten are unchanged: `lockfile-diff.test.mjs` (84),
    `dependency-gate.test.mjs` (130), `dependency-review.test.mjs` (49),
    `cooldown-proof.test.mjs` (25), `check-upstream-certs.test.mjs` (22), the
    two stylelint rule tests under `scripts/stylelint/` —
    `selector-root-class.test.mjs` (18) and `summary.test.mjs` (12) —
    `keycloak-add-lde-clients.test.mjs` (24),
    `keycloak-restrict-rba-client.test.mjs` (22) and
    `keycloak-add-brp-raadpleger.test.mjs` (12); see [CI](#ci).
    `cooldown-proof.mjs` itself, which installs from the npm registry, is not
    a unit test and was not run for this page.

    On 19 December `npm run lint` was clean.
    **The other gates were not re-run** on 17 or 19 December. On 13 December `npm run lint`, `npm run lint:css` and
    `npm run check-format` were clean. The other root gates were last run
    on 18 November, for v2026.11.5, and all exited 0; they were not re-run
    on 27 or 28 November or on 13 December.
    `type-check`, `lint`, `check-format`, `check-shared` (13 files),
    `check-supply-chain` (45 pinned references), `check-swimlane-fixtures`
    (14 fixtures match) and `audit:signatures` (1452 registry signatures and
    225 attestations verified) — see
    [Linting, formatting, git hooks, and CI](#linting-formatting-git-hooks-and-ci).
    The SBOM check, `node scripts/write-sbom.mjs --check` under npm 11.19.1 —
    the npm CI uses — passed:
    *"docs\sbom\ronl-business-api-2026.11.5.cdx.json matches the lockfile"*.
    It was not run on npm 10.9.9; in the v2026.11.3 pass it **exited 1**
    there, which is not a defect: the committed SBOM is written with
    npm 11.19.1, and npm 10 resolves the tree differently. `lint:openapi` was
    not re-run. The backend's `test:contract` and `test:openapi-coverage` were
    not run on their own; their scope is contained in the full backend run.

**At a glance:**

| Package | Runner | Files | Tests | Result | Duration¹ | Statements | Branches | Functions | Lines |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|
| `packages/backend` | Jest + ts-jest | 122 | 3160² | all passing | 62.4s | 98.96% | 94.79% | 98.29% | 99.34% |
| `packages/frontend` | Vitest + RTL | 152 | 1980 | all passing³ | 97.13s³ | 96.19% | 93.87% | 93.35% | 96.63% |
| `packages/pa-cockpit` | Vitest + RTL | 43 | 522 | all passing | 23.69s | 92.62% | 94.02% | 89.59% | 93.14% |
| `packages/pa-demo` | Vitest + jsdom | 19 | 109 | all passing | 9.86s | 93.75% | 96.15% | 85.00% | 93.10% |
| `packages/public-site` | Vitest + jsdom | 36 | 295 | all passing | 14.25s | 96.75% | 97.51% | 95.23% | 97.28% |

**372 files · 6066 tests**, all passing. Every row is the root `npm test` run
of 25 December, 241 s of wall clock in all. On 19 December the default
`npm test` runs took 293.68s of runner-reported time in all, against 224.97s
on 17 December. On 13 December the serial runs took 460.23s. On 2 December the backend took 32.06s and the frontend 255.97s. On 27 November the serial runs
took 306.30s, 117.40s, 93.32s and 112.53s of runner-reported time for the
backend, pa-cockpit, pa-demo and the public site; the frontend took 707.29s
serially, on the 146 files that run collected, and 211.92s in its parallel
run (see ³). Wall clock per command was not recorded on
27 November. The v2026.11.5 pass on 18 November took 808.16s of
runner-reported time and 15 minutes 0 seconds of wall clock, the v2026.11.4
pass on 14 November 628.66s and 11 minutes 41 seconds, and the v2026.11.3
pass that morning 804.8s and 15 minutes 23 seconds: the spread is the
machine, not the suite.
One performance spec runs separately and is excluded from both the 152 and
the 372. See [Coverage](coverage.md) for what those
percentages mean and where the remaining gaps are.

**Against v2026.12.3: +7 files and +226 tests**, the backend +4 files and +139 tests
and the frontend +3 files and +87, for the case folder of a RIP project, the
access-token check and the engine address. Per-file counts were not read for
this pass. The new files:

- backend `infra-zaakmap/structuur.test.ts`, `infra-zaakmap/filing.test.ts`,
  `infra-zaakmap/zaakmap.db.test.ts` and `routes/rip-zaakmap.routes.test.ts` —
  the template's structure and its checks, which subfolder an upload goes into,
  the versions and a project's choice, and the template and case folder routes;
- frontend `InfraBoardDashboard/ZaakmapSjabloonPagina.test.tsx`,
  `InfraBoardDashboard/useFollowAutomaticSteps.test.ts` and
  `pages/infra-board/zaakmap-model.test.ts` — the template page, following
  the automatic steps, and the folder model.

Existing files changed with the two releases include, in the backend,
`jwt.middleware.test.ts` (access tokens only), `edocs.service.test.ts`,
`externalTaskWorker.service.test.ts` and the RIP document tests, and in the
frontend `PhaseDetail.test.tsx`, `ProjectDetail.test.tsx`,
`GereedschapSection.test.tsx`, `config.test.ts` and `services/keycloak.test.ts`.

New tests outside the five workspaces — not in the 372 — came with the ACC VM:
six bats suites for the two reconcilers, the VM scripts and the owner's
script, which run in CI only (`keycloak-acc-site.yml`, `operaton-acc-site.yml`;
see [CI/CD](../cicd.md)), and `node --test` files for the two status checks,
the compose files and the workflows, and the scripts
`keycloak-add-entra-idp`, `keycloak-compare-realms`, `check-regular-files`
and `e2e-target`. They were not counted for this page.

**History, 19 December: against v2026.12.2, +1 file and +30 tests**, the backend +11 tests and the public
site +1 file and +19 tests:

| File | Tests | What it covers |
|---|---:|---|
| backend `services/regelcatalogus.service.test.ts` | 23 → **31** | The versions on their service, the current one first; no field without versions; the last known versions when their query fails; none current when the graph names two; the order along the links; a damaged list |
| backend `routes/public.routes.test.ts` | 60 → **62** | The `versies` of a service and of a regel item in the API description |
| backend `services/search.service.test.ts` | 23 → **24** | A service's versions copied to its regel item |
| public site `components/RuleVersions.test.tsx` | **8** (new) | The table with dates, notes and marks, the line under the title, and nothing without a current version |
| public site `scripts/prerender.test.ts` | **+6** | The same in the prerendered page, with the notes escaped |
| public site `pages/Detail.test.tsx` and `pages/Regelcatalogus.test.tsx` | **+4** and **+1** | The service page in both languages, and the services tab |

**History, 17 December: against v2026.12.1, +3 files and +44 tests** — the backend +1 file and
+20 tests, the frontend +2 files and +18 tests, pa-cockpit +6 tests. The new
files, by the measurement of 17 December:

| File | Tests | What it covers |
|---|---:|---|
| backend `openapi/servers.test.ts` | **15** (new) | The server `/v1/openapi.json` names: `PUBLIC_URL` when set, else the request's Host and `X-Forwarded-Proto`, the placeholder for a Host that is not a plain host and port; and the Keycloak token URL of this instance |
| frontend `src/config.test.ts` | **6** (new) | `getConfig()` returns the settings from `config.js` and names every one that is absent or empty; the Dutch sentence the page shows |
| frontend `src/startApp.test.tsx` | **4** (new) | The app starts only when the settings are present; otherwise the sentence, and no sign-in |

Existing files changed with the release — `utils/config.test.ts` and
`routes/openapi.routes.test.ts` in the backend, `services/keycloak.test.ts`
and `indexHtml.test.ts` in the frontend, `host.test.ts` and the API tests in
pa-cockpit — make up the rest; their per-file counts were not read for this
pass.

**History, 13 December: against v2026.12.0, +1 file and +46 tests** — the backend +1 file and
+36 tests, the frontend +10 tests. By file, the counts read from the
runners' own JSON reports of the 13 December runs:

| File | Tests | What changed |
|---|---:|---|
| backend `utils/request-timing.test.ts` | **5** (new) | The slow-request log: a request over `SLOW_LOG_MS` logged with its Operaton calls, their total and longest duration and the time before the first; a faster one not logged |
| backend `routes/edocs.access.test.ts` | 23 → **31** | The RIP document routes admit a caseworker, an admin or an Infra-board role; `/v1/edocs` stays caseworker or admin |
| backend `services/operaton.service.test.ts` | 230 → **236** | `getRipPhaseLists`: one history query for every phase and one variable query; the timing of every Operaton call |
| backend `routes/m2m.routes.test.ts` | 93 → **97** | `POST /v1/m2m/task/{id}/complete` checks the task's documents as the service account, drops `linkedDoc_*`, refuses with `422 LINKED_DOCUMENT_MISSING`, and completes with the variables the gate sets |
| backend `routes/rip.routes.test.ts` | 77 → **80** | The phase lists asked once for every phase, ordered by phase, and a 500 when Operaton fails; `uploadMaxBytes` in the documents list; the list with `?edocs=false` needs no eDOCS access |
| backend `services/rip-documents/rip-documents.service.test.ts` | 45 → **48** | Linking follows `mayWorkTask`: the assignee of the open task may link outside its candidate groups |
| backend `rip-swimlane/bpmn-swimlane.test.ts` | 204 → **206** | A lane without `flowNodeRef` gets no row; R2.1 draws *Uitvoeren PSU* in the Projectleider row |
| backend `services/externalTaskWorker.service.test.ts` | 42 → **44** | `edocsWorkspaceError` says whether the search found nothing and eDOCS refused the create, or the search failed |
| backend `services/edocs.service.test.ts` | 96 → **98** | `EdocsWorkspaceCreateError` for a refused create, not for a failed search |
| backend `utils/config.test.ts` | 42 → **43** | `CPRMV_URL` ends in a slash, and one that has it is left alone |
| backend `services/mcp/CprmvMcpProvider.test.ts` | **17** (changed, same count) | Two legislation tools out of what CPRMV 0.4.3 lists, `rules_raw` left out, and no prompt naming `celex_cellar_by_celex` |
| frontend `rip-documents/TaskCompletion.test.tsx` | 26 → **30** | The upload limit the server reports, above and below 20 MB, and the document an upload linked, shown by its eDOCS name and number |
| frontend `CaseworkerDashboardV2/TakenInbox.test.tsx` | 34 → **36** | Documents read only for a task of a RIP phase |
| frontend `rip-documents/model.test.ts` | 23 → **25** | `isRipTask`, by definition key or definition id |
| frontend `process/PhaseSwimlane.test.tsx` | 48 → **49** | Linked documents drawn on the node, marked apart |
| frontend `process/laneSteps.test.ts` | 23 → **24** | A linked document as a step's document when the task makes none |
| frontend `pages/ChangelogPanel.test.tsx` | **15** (changed, same count) | Every version toggle read in one pass (#504) |
| frontend `pages/PaCockpitRoute.test.tsx` | **5** (changed, same count) | React Router 7 |
| public site `pages/Home.test.tsx` | **8** (changed, same count) | React Router 7 |

**History, 2 December: against v2026.11.7, +1 file and +25 tests** — the
backend +1 file and +22 tests, the frontend +3 tests:

| File | Tests | What changed |
|---|---:|---|
| backend `auth/task-access.test.ts` | **8** (new) | `mayWorkTask`: a member of a candidate group, a named candidate and the assignee may work a task; anyone else, and everyone on a task that names nobody, may not |
| backend `routes/task.routes.test.ts` | 63 → **73** | `403 NOT_CANDIDATE` on a claim and a completion, audited and with nothing sent to the engine; a colleague completing a claimed task; an error when the candidates cannot be read |
| backend `services/operaton.service.test.ts` | 227 → **230** | `getTaskCandidates`, reading groups and people from the task's identity links, and throwing when it cannot |
| backend `routes/validsign.routes.test.ts` | 125 → **126** | `403 NOT_CANDIDATE` on a signature request |
| frontend `rip-documents/TaskCompletion.test.tsx` | 23 → **26** | No form until the documents are read, the form kept while they are read again, and an upload for a project without a projectmap |

**v2026.11.7 changed no count:** the backend's 28 November run matched
27 November's, and no other workspace's tests changed. **Against v2026.11.5
plus hot fix #473, measured on 18 November: +7 files and +253 tests** — the backend +4 files and +178 tests, the frontend +3 files
and +75, pa-cockpit, pa-demo and the public site unchanged. **Against
v2026.11.4 (14 November): +8 files and +261 tests.** Against the 11 October
measurement of v2026.10.2 — nine releases ago — that is **+28 files and
+621 tests**. Written out:

| | 30 Sep · v2026.09.15 | 3 Oct · v2026.10.0 | 9 Oct · v2026.10.1 | 11 Oct · v2026.10.2 | 7 Nov · v2026.11.1 and 12 Nov · v2026.11.2 | 14 Nov · v2026.11.3 | 14 Nov · v2026.11.4 | 18 Nov · v2026.11.5 + #473 | 27 Nov · v2026.11.6 | 2 Dec · v2026.12.0 | 13 Dec · v2026.12.1 | 17 Dec · v2026.12.2 | 19 Dec · v2026.12.3 | 25 Dec · v2026.12.5 | Δ since v2026.12.3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `packages/backend` | 97 files · 2370 | 100 · 2457 | 105 · 2633 | 105 · 2638 | 109 · 2681 | 111 · 2737 | 111 · 2753 | 111 · 2754 | 115 · 2932 | 116 · 2954 | 117 · 2990 | 118 · 3010 | 118 · 3021 | **122 · 3160** | +4 · +139 |
| `packages/frontend` | 120 files · 1318 | 124 · 1378 | 130 · 1540 | 130 · 1540 | 143 · 1738 | 144 · 1781 | 144 · 1782 | 144 · 1787 | 147 · 1862 | 147 · 1865 | 147 · 1875 | 149 · 1893 | 149 · 1893 | **152 · 1980** | +3 · +87 |
| `packages/pa-cockpit` | 43 files · 515 | 43 · 515 | 43 · 515 | 43 · 515 | 43 · 515 | 43 · 515 | 43 · 515 | 43 · 516 | 43 · 516 | 43 · 516 | 43 · 516 | 43 · 522 | 43 · 522 | **43 · 522** | — |
| `packages/pa-demo` | 19 files · 106 | 19 · 106 | 19 · 106 | 19 · 106 | 19 · 109 | 19 · 109 | 19 · 109 | 19 · 109 | 19 · 109 | 19 · 109 | 19 · 109 | 19 · 109 | 19 · 109 | **19 · 109** | — |
| `packages/public-site` | 33 files · 265 | 34 · 275 | 34 · 275 | 34 · 275 | 34 · 275 | 34 · 275 | 34 · 275 | 35 · 276 | 35 · 276 | 35 · 276 | 35 · 276 | 35 · 276 | 36 · 295 | **36 · 295** | — |
| **Total** | **312 · 4574** | **320 · 4731** | **331 · 5069** | **331 · 5074** | **348 · 5318** | **351 · 5417** | **351 · 5434** | **352 · 5442** | **359 · 5695** | **360 · 5720** | **361 · 5766** | **364 · 5810** | **365 · 5840** | **372 · 6066** | **+7 · +226** |

**History, 27 November: what v2026.11.6 changed**, by workspace — per-file counts from the runners' own
JSON reports of the measured runs (Jest's `--json`, Vitest's `json`
reporter), which sum to each runner's total; the earlier count of each file
is the 18 November figure:

- **Backend, four new files and +75 in existing ones.**
  `services/rip-documents/rip-documents.service.test.ts` (45) and
  `services/rip-documents/logic.test.ts` (35), the documents of a RIP
  instance, linking and uploading one, and the completion check;
  `rip-swimlane/linked-docs.test.ts` (16) and
  `rip-swimlane/document-spec.test.ts` (7), reading the linked documents a
  model declares. In existing files: `routes/rip.routes.test.ts` 47 →
  **77**, `services/edocs.service.test.ts` 81 → **96**,
  `services/operaton.service.test.ts` 218 → **227**,
  `services/externalTaskWorker.service.test.ts` 36 → **42**,
  `routes/edocs.access.test.ts` 17 → **23**, `routes/task.routes.test.ts`
  58 → **63** (`422 LINKED_DOCUMENT_MISSING`), `rip-swimlane/bpmn-swimlane.test.ts`
  201 → **204** and `rip-swimlane/doc-label.test.ts` 5 → **6**;
  `utils/config.test.ts` changed and kept its 42. See
  [Backend suite](backend.md).
- **Frontend, three new files and +19 in existing ones.** In the new shared
  `components/rip-documents/`: `TaskCompletion.test.tsx` (23),
  `model.test.ts` (23) and `DocumentsPanel.test.tsx` (10). In existing files:
  `CaseworkerDashboard/TaskFormViewer.test.tsx` 14 → **21**,
  `InfraBoardDashboard/PhaseDetail.test.tsx` 31 → **35**,
  `CaseworkerDashboardV2/TakenInbox.test.tsx` 32 → **34**,
  `InfraBoardDashboard/ProjectDetail.test.tsx` 27 → **29**,
  `services/keycloak.test.ts` 8 → **10** (`logoutTo`),
  `LoginChoice/AccessDeniedDialog.test.tsx` 11 → **12** and
  `pages/login-choice/boards.config.test.ts` 9 → **10**, its boards with an
  Entra role now four, Woo included. Five more were edited and kept their
  count: `pages/LoginChoice.test.tsx` (28), `pages/infra-board/rip-model.test.ts`
  (26), `css-colour.test.ts` (33), `css-tokens.test.ts` (25) and
  `WooDashboard/WooNoAccessPanel.test.tsx` (1). See
  [Infra-board](dashboards/infra-board.md) and
  [Caseworker](dashboards/caseworker.md).
- **pa-cockpit, pa-demo and the public site: no test change.** pa-cockpit's
  `package.json` moved `vite` from ^6.4.5 to ^6.4.6.

**History, 18 November: what v2026.11.5 and hot fix #473 changed**, by
workspace — the earlier count of each file is the 14 November figure, less
the change `git diff 67bac28 1784a72` shows in it:

- **Backend, one file in, one out, +1 test.** New:
  `auth/brp-access.test.ts` (19), who may look up whom in the BRP (#319).
  Removed with the European Parliament scrape (#57):
  `pa-monitoring/sources/ep-texts-submitted.client.test.ts` (24). In existing
  files: `routes/brp.routes.test.ts` 12 → **20**,
  `pa-monitoring/curation.service.test.ts` 61 → **53**,
  `auth/tenant-access.test.ts` 29 → **31**,
  `routes/validsign.routes.test.ts` 123 → **125**,
  `routes/process.routes.test.ts` 134 → **135** and
  `auth/jwt.middleware.test.ts` 25 → **26**. See
  [Backend suite](backend.md).
- **Frontend, no new file, +5 tests.** `services/infra.api.test.ts` 38 →
  **41** (the shared Infra-board data under its provider, #78),
  `InfraBoardDashboard/InfraCommandPalette.test.tsx` 9 → **10** (a project
  waiting between phases, #382), `signing/SigningPanel.test.tsx` 16 → **17**
  (a signer who is the ValidSign sender), `services/keycloak.test.ts` 7 →
  **8** (PKCE with S256), `css-tokens.test.ts` 24 → **25** (every
  `var(--v2-*)` without a fallback is declared) and
  `services/bsn.mapping.test.ts` 5 → **3**, the username table gone: the BSN
  now comes from the token alone. See
  [Infra-board](dashboards/infra-board.md).
- **pa-cockpit, no new file, +1 test.**
  `components/PADashboardV2/BronnenSection.test.tsx` 7 → **8**: a disabled
  flag shows as *uitgeschakeld*. See [PA cockpit](dashboards/pa-cockpit.md).
- **Public site, one new file, +1 test.** `scripts/prerender.guard.test.ts`
  (1): importing `prerender.ts` starts nothing (#290). See
  [Public site suite](public-site.md).
- **pa-demo: no test change.** Only the version in its `package.json` moved.

**History, 14 November: what v2026.11.4 added**, by workspace — per-file counts
from the runners' own JSON reports of the measured runs, which sum to each
runner's total:

- **Backend, +16 in three existing files.**
  `services/operaton.service.test.ts` 210 → **218** (`getHistoryVariables`
  parsing the `Json` values of an ended instance from their text, matched
  by row id; `Object` variables kept deserialised; `getVariableHints`
  reading without deserialising; a malformed `Json` value kept as text and
  logged), `utils/operaton-variables.test.ts` 11 → **15**
  (`fromJsonVariableText`) and `utils/starter-groups.test.ts` 14 → **18**
  (`hasStartForm` counting a `formKey`). See [Backend suite](backend.md).
- **Frontend, +1 in one existing file.**
  `CaseworkerDashboardV2/ProcesStartenSection.test.tsx` 17 → **18**: the
  button reads *Start proces*, and keeps its visible text in its accessible
  name while starting, *Bezig…*. See [Caseworker](dashboards/caseworker.md).
- **pa-cockpit, pa-demo and the public site: no test change.**

**History, 14 November: what v2026.11.3 added**, by workspace:

- **Backend, two new files and +35 in existing ones.**
  `utils/starter-groups.test.ts` (14), which groups may start a process and
  whether it has a start form, and `services/brp-upstream.test.ts` (7), the
  BRP upstream's health probe. In existing files:
  `routes/process.routes.test.ts` 117 → **134** (the candidate-starter check
  at start, and `GET /v1/process/startable`),
  `services/operaton.service.test.ts` 203 → **210**,
  `routes/health.routes.test.ts` 22 → **26** (the BRP upstream under
  `dependencies`), `utils/operaton-variables.test.ts` 7 → **11**,
  `routes/brp.routes.test.ts` 10 → **12** and `routes/task.routes.test.ts`
  57 → **58**. See [Backend suite](backend.md).
- **Frontend, one new file and +26 in existing ones.**
  `components/CaseworkerDashboardV2/ProcesStartenSection.test.tsx` (17), the
  caseworker's *Proces starten* section. In existing files:
  `components/LoginChoice/SingleBoardLanding.test.tsx` 18 → **27**,
  `pages/login-choice/tenants-landing.test.ts` 26 → **33**,
  `pages/caseworker-v2/modes.config.test.ts` 24 → **27**,
  `services/tenant.test.ts` 46 → **49**, `vite-plugin-tenant-pages.test.ts`
  20 → **22**, `CaseworkerDashboardV2/SectionRouter.test.tsx` 31 → **32** and
  `services/bsn.mapping.test.ts` 4 → **5** — the new organisation `bes`
  (Caribisch Nederland) and its landing page, and the section's place in
  the caseworker's *Werk* rail. See [Caseworker](dashboards/caseworker.md).
- **pa-cockpit, pa-demo and the public site: no test change.** v2026.11.3
  changed only the version in the first two's `package.json`.

**History, 7 November: what v2026.10.3 to v2026.11.1 added**, by workspace:

- **Backend, four new files and +24 in existing ones.**
  `utils/engine-segment.test.ts` (8), the encoding of every value placed in
  an engine URL path; `utils/operaton-auth.test.ts` (5), the worker's
  credentials; `services/llm/StubLlmProvider.test.ts` (3) and
  `utils/config.llmStub.test.ts` (3), the E2E suite's stub model and its
  refusal in production. In existing files: `services/operaton.service.test.ts`
  197 → **203** (`firstDocumentRef`, `engineSegment`, the decision
  definition the decision route now reads), `routes/rip.routes.test.ts`
  (**47**, with `GET /v1/rip/phases/completed`),
  `services/externalTaskWorker.service.test.ts` (**36**, credentials on every
  call), `services/mcp/CprmvMcpProvider.test.ts` (**17**, the fastmcp-4 names
  and the missing-tool warning), a failed-connect case in each of the other
  four providers and in `McpRegistry.test.ts` (**15**),
  `utils/config.test.ts` (**42**, the production credential rule) and
  `routes/decision.routes.test.ts` (**11**). See [Backend suite](backend.md).
- **Frontend, thirteen new files.** Six in `components/process/` for
  ProcessView — `processMarks.test.ts` (21), `ProcessView.test.tsx` (6),
  `ProcessVarsDisclosure.test.tsx` (3), `process-view-guard.test.ts` (3),
  `status.test.ts` (3) and `useViewer.test.ts` (3) — and seven at `src/` for
  the colours: `css-colour.test.ts` (33), `css-move.test.ts` (32),
  `css-tokens.test.ts` (24), `tailwind-palette.test.ts` (6),
  `inline-colours.test.ts` (5), `keycloak-theme.test.ts` (5) and
  `css-hex.test.ts` (2). Together 146; the other +52 went into existing
  files, the largest `PhaseSwimlane.test.tsx` 38 → **48**,
  `ProjectDetail.test.tsx` (**27**, the Infra-board on ProcessView),
  `infra-board.data.test.ts` (**45**, the waiting projects) and
  `ProcessOverlay.test.tsx` 13 → **17**.
- **pa-demo, +3** in `src/demo/shims/tenant.test.ts` (**6**), which keeps the
  demo's tenant marker equal to the frontend's.
- **pa-cockpit and the public site: no test change.** v2026.11.0 moved
  pa-cockpit's colours onto the tokens and its shared chrome into
  `v2-chrome.css`; its 515 tests did not move.

**History, 11 October: what v2026.10.2 added**, by workspace:

- **Backend, no new file and +5 in one existing one:**
  `services/operaton.service.test.ts` 192 → **197**, all in
  `getDecisionDocument`. Since v2026.10.2 that returns the decision document
  of the path the case took (sgort/linked-data-explorer#246), where it used
  to take the first `ronl:documentRef` in the BPMN. The five cases: on the
  ordinary path, the document of the signing task; after escalation, the
  authority's document, even though the signing task ran first; canceled
  task instances skipped; the first entry of a `documentRef` list; and the
  fallback to the first `documentRef` when no completed task carries one.
  The other backend test changes moved no count: v2026.10.2 refreshed five
  Awb fixtures and the two declared ones under
  `rip-swimlane/__fixtures__/`, and `bpmn-swimlane.test.ts` lost one line of
  an expected mapping for the HR capacity claim and kept its 201 tests. See
  [Backend suite](backend.md).
- **Frontend, pa-cockpit, pa-demo and the public site: no test change.** The
  one change in any of the four packages is the frontend's
  `changelog-data.ts`, the in-app release notes.

**History, 9 October: what v2026.10.1 added**, by workspace:

- **Backend, five new files and +108 in existing ones.** The new files are
  `auth/entra-token.service.test.ts` (24), the stored Entra ID token a person
  reaches eDOCS with; `routes/edocs.access.test.ts` (17), who may use
  `/v1/edocs` and as whom; `services/edocs-author.test.ts` (11), the
  `edocsAuthor` and `edocsAuthorName` stamp; `auth/citizen-services.test.ts`
  (10), which services a citizen is offered; and `utils/config.edocs.test.ts`
  (6), the Entra settings a live eDOCS connection requires. The largest
  growth in existing files is `services/edocs.service.test.ts` 49 → **81**,
  `routes/process.routes.test.ts` 104 → **117**,
  `routes/task.routes.test.ts` 47 → **57**,
  `services/operaton.service.test.ts` 182 → **192**,
  `mcp-servers/edocs/index.test.ts` 16 → **25** and
  `routes/edocs.routes.test.ts` 36 → **44**. See [Backend suite](backend.md).
- **Frontend, eight new files and two removed.** New:
  `pages/login-choice/tenants-landing.test.ts` (26),
  `vite-plugin-tenant-pages.test.ts` (20, at the package root),
  `components/LoginChoice/SingleBoardLanding.test.tsx` (18),
  `services/board-request.test.ts` (12),
  `components/LoginChoice/AccessDeniedDialog.test.tsx` (11),
  `pages/login-choice/landing-login.test.tsx` (5), `services/landing.test.ts`
  (5) and `pages/citizen/citizenServices.test.ts` (3) — the organisation
  landing pages, the no-access dialog and the citizen services. Removed with
  the DVTP sections: `CaseworkerDashboard/DvtpStartSection.test.tsx` (5) and
  `DvtpTakenSection.test.tsx` (7). The largest growth in existing files is
  `services/tenant.test.ts` 12 → **39**, `pages/LoginChoice.test.tsx`
  8 → **27**, `pages/Dashboard.test.tsx` 32 → **45** and
  `pages/AuthCallback.test.tsx` 18 → **24**.

Vitest's console reports only package totals, and Jest's default reporter
prints no per-file counts either. On 11 October the backend's per-file counts
were read from Jest's JSON report of the measured run (`--json`), which lists
every test of every file: the 105 files sum to the runner's 2638, with
`operaton.service.test.ts` at 197 and `bpmn-swimlane.test.ts` at 201. Every
9 October per-file figure above is counted
from the source at `ebec288` and at `0625d48`, by parsing each test file with
the TypeScript compiler and expanding every `.each` table and `for … of`
loop whose table is a literal in the file. Six tables are not literals, and
were resolved by hand: in the backend, `SHELLS.slice(1)` in
`bpmn-swimlane.test.ts` (2 cases, not 1) and the router's route layers in
`public.routes.security.test.ts` (16, not 1); in the frontend,
`boards.config.test.ts`'s boards with an Entra role (3 then; 4 since
v2026.11.6, which gave the Woo board one) and the five
`tenants.json`-driven tables in `tenants-landing.test.ts` (25 cases, not 5).
With those, the parse gives **2633, 1540, 515, 106 and 275** — each runner's
total exactly — and, at `0625d48`, 2457 and 1378, the 3 October totals.

**History, 3 October: the eight files v2026.10.0 added**, by workspace:

- **Backend, three:** `middleware/error.middleware.test.ts` (8) for the 404,
  catch-all and rate-limit handlers that now answer
  [RFC 9457 problem details](../../features/api-design.md),
  `utils/problem.test.ts` (13) for `sendProblem` and the title derived from a
  code, and `routes/besluitvorming.routes.test.ts` (10) for
  `GET /v1/besluitvorming/active` and `/completed`. The other +56 went into
  existing files: `rip-swimlane/bpmn-swimlane.test.ts` +27 (process-declared
  phases, and the Gedelegeerd besluit and HR capacity claim BPMNs as
  fixtures), `services/operaton.service.test.ts` +11,
  `routes/m2m.routes.test.ts` +10 (the reserved-variable refusals, `POST`
  history and the deprecated `GET`), and +4 each in
  `routes/validsign.routes.test.ts` and
  `services/validsignCompletion.service.test.ts` (signing state per task,
  archive names). See [Backend suite](backend.md).
- **Frontend, four:** `CaseworkerDashboard/BesluitOverzichtSection.test.tsx`
  (7) and `BesluitStartSection.test.tsx` (3) for Besluitvorming,
  `components/signing/useTaskSignature.test.ts` (5), and
  `src/utils/problem.test.ts` (23), the response interceptor's mapping of a
  problem back onto `ApiResponse`. `SigningPanel.test.tsx` (15 → 16) and
  `resolveSigningUrl.test.ts` (4) are not new: they moved from
  `InfraBoardDashboard/` to the shared `components/signing/`. The largest
  growth in existing files is `TakenInbox.test.tsx` +4 — the signing panel in
  the caseworker inbox — and `modes.config.test.ts`, `SectionRouter.test.tsx`
  and `ProcessWhere.test.tsx` +3 each.
- **Public site, one:** `src/lib/problem.test.ts` (9), which reads a problem's
  `detail`; `lib/api.test.ts` gained one.

On 3 October the backend's per-file figures were the 30 September run's JSON
counts plus the parsed change in each touched file; the 9 October parse at
`0625d48`, described above, reproduces every one of them.

**History, 30 September: the twelve files v2026.09.14 and v2026.09.15
added**, by workspace:

- **Backend, one:** `openapi/testing/conformance.test.ts` (20 tests), for the
  helper that checks a real response against the documented schema (#269) —
  see [Backend suite](backend.md). The other +148 backend tests went into
  existing files, most of them in the route suites (+46), `rip-swimlane`
  (+56, the parser that now reads any laned process and its Awb phases) and
  `services` (+29); `openapi/coverage.test.ts` *shrank* from 7 tests to 3
  when the pending list it policed was emptied and deleted.
- **Frontend, ten:** seven in the new `components/process/` directory — the
  caseworker's process view — plus `PaletteActions.test.tsx`,
  `StartFailureNotice.test.tsx` and `src/indexHtml.test.ts`, the link-preview
  tags per build mode. An eighth file in `components/process/`,
  `PhaseSwimlane.test.tsx`, is not new: it moved there from
  `InfraBoardDashboard/` and grew from 22 tests to 38. The directory holds
  119 tests across those eight. Vitest's console reports only the package
  total, so these per-file figures are counted from the source by parsing
  every test file with `.each` tables expanded — a method that reproduces the
  runner's total exactly, 1318 at `ae06c9e` and 1122 at `963fe24`.
- **Public site, one:** `src/indexHtml.test.ts`, its own link-preview check,
  23 tests across four build modes.

**pa-cockpit gained 39 tests and no file** in that window, all from the two
branch-margin commits (see [Coverage](coverage.md)): `391b1a8` added four to
`DossierRow.test.tsx`, and `73a6764` the other 35 —
`pages/public-affairs-v2/Monitoring.test.tsx` (+16) and
`services/pa.api.test.ts` (+13) above all.

² The backend reported **2011** for several releases, of which 2008 ran and
three were permanently skipped; those three went with the unreachable
`PHASE_NOT_MODELLED` branch they guarded (issue #85). The 3160 measured here is
growth on top of that 2008 — **2011 → 2008 → 2028 → 2072 → 2198 → 2202 →
2370 → 2457 → 2633 → 2638 → 2681 → 2737 → 2753 → 2754 → 2932 → 2954 → 2990 → 3010 → 3021 → 3160**. The 25 December run is reported here as all passing; it was not read for skips. The 19 December run ended with the same 141 operations:
v2026.12.3 added a field to two of them. So did the 17 December run:
v2026.12.2 documented no new operation; it made the document's server and
token URL per instance. The 13 December run ended with *"✓ all 141 documented
operations were checked against a real response"*: v2026.12.1 documented no
new operation; it rewrote the descriptions of the phase lists and of the
422 responses. The 2 December run checked the same 141 operations. The 27 November run ended with *"✓ all 141 documented
operations were checked against a real response"*: three more than on
18 November, for `GET /v1/rip/instances/{instanceId}/workspace` and the
link and upload of a RIP document, which v2026.11.6 added and documented.
The 18 November run ended with 138, as on 14 November.
v2026.11.4 documented no new operation; it reworded one description in
`openapi.yaml`. The v2026.11.3 run ended with *"✓ all 138 documented operations were
checked against a real response"*, the conformance-coverage step `npm test`
and `test:serial` carry after Jest: one more than on 12 November, for
`GET /v1/process/startable`, which v2026.11.3 added and documented. On 7 and
12 November it was 137, one more than on 11 October, for
`GET /v1/rip/phases/completed`, which v2026.10.3 added and documented. On
11 October it was 136, as on 3 and 9 October: v2026.10.2 documented no
operation and removed none; it changed the description of two. On 9 October
it was the same number for two opposite reasons: v2026.10.1 documented
`GET /v1/process/available` and removed the deprecated `GET` spelling of
`/v1/m2m/process/history`. See [Backend suite](backend.md).

³ The frontend's row is its run within the root `npm test` of 25 December,
97.13s, in which all 152 files ran and passed. On 19 December its default parallel `npm test` took
92.22s (93.31s on 17 December), in which all 149 files ran and passed. On 13 December its serial run
took 241.47s, in which all 147 files ran and passed,
`pages/ChangelogPanel.test.tsx` included. On
2 December its serial run took 255.97s. On 27 November the figures were those of its
**default parallel run**, 211.92s: the 147 files and 1862 tests, with one timing failure in
`pages/ChangelogPanel.test.tsx` that passed 15 of 15 run on its own, and CI
green on the same tree. Its serial run that day (707.29s) could not start a
worker for that file and so collected 146 files and 1847 tests, all passing —
see the measured box at the top. On 18 November the frontend was
**1787/1787 green in its serial run**. No default parallel run was made on 7, 12, 14 or 18 November; the one before 27 November, on
11 October, was 1540/1540 green in 116.45s, with pa-cockpit, pa-demo and the
public site green beside it — the first parallel frontend run measured since
30 September, when it was 1318/1318 green. The file that failed under
load in four of the five passes before that, `ChangelogPanel.variants.test.tsx`,
was fixed at its own boundary in `afc2001`, which closed
[issue #199](https://github.com/open-regels/ronl-business-api/issues/199) on
28 September — see
[A parallel failure is not a finding](#a-parallel-failure-is-not-a-finding).

!!! note "A coverage campaign, and every workspace moved at once"
    v2026.09.2 extended the backend-only coverage push to **all five workspaces
    that have a test runner**, against a per-file 80% branch floor: 53 files were
    below it, and none are now. Every package gained on every measure, which is
    unusual — the previous release's figures moved in one package and held to the
    decimal in the others.

    Branches moved furthest, which is the point of a *branch* floor, and the
    27 November figures hold the gain: public-site **70.39% → 97.41%**,
    pa-cockpit **75.55% → 93.89%**, frontend **80.33% → 93.39%**, backend
    **90.01% → 94.86%**, pa-demo **86.95% → 96.15%**.

    **The floor is a gate, and it is per file.** v2026.09.6 configured it in
    all five runner configs — a glob key `'./src/**/*.ts': { branches: 80 }` in
    `packages/backend/jest.config.js`, and
    `thresholds: { branches: 80, perFile: true }` in the four Vitest configs —
    so one file dropping below 80% branches exits the run non-zero and names
    that file. **The five thresholds are unchanged at `7416c65`.** On
    27 November the frontend's serial run named one file,
    `pages/ChangelogPanelContent.tsx` at 77.63%, because the test file that
    covers it never started (see the measured box at the top); the parallel
    run and CI, in which every file ran, named none. Reading every file entry
    in the five workspaces' coverage reports — the frontend's from its
    parallel run — finds **zero of 358 files below 80% branches** in any
    workspace.

    **The floor is still 80, and the 85 margin still fails in the same two
    places.** On 30 September every file cleared 85, after `391b1a8` (#256)
    and `73a6764` had lifted the files at or near the line. v2026.10.0 brought
    two new frontend files in below it, and no release since has moved
    either; v2026.11.6 brought a third, in the backend. Restated from the
    27 November coverage reports, every file below 85% branches in the
    repository:

    | Workspace | File | Branches |
    |---|---|---:|
    | frontend | `components/CaseworkerDashboard/BesluitOverzichtSection.tsx` | **80.43** (37/46) |
    | frontend | `components/process/phaseSet.ts` | 83.33 (10/12) |
    | backend | `rip-swimlane/document-spec.ts` | 84.21 (16/19) — new in v2026.11.6 |

    No other file in any workspace is below 85. The lowest file per
    workspace on 11 October — the same five files as on 3 and 9 October, at
    the same figures:

    | Workspace | Lowest file by branches | Branches |
    |---|---|---:|
    | backend | `pa-monitoring/pa-cache.ts`, `services/llm/OpenAILlmProvider.ts` | 86.36 |
    | frontend | `components/CaseworkerDashboard/BesluitOverzichtSection.tsx` | **80.43** |
    | pa-cockpit | `services/dossierbeheer.api.ts` | 85.10 |
    | pa-demo | `demo/changelog/DemoChangelogPanel.tsx` | 87.50 |
    | public-site | `lib/useQueryState.ts`, `pages/herkomst/HerkomstTrace.tsx` | 87.50 |

    `BesluitOverzichtSection.tsx` — the *Lopende* and *Afgeronde besluiten*
    list — still passes the gate with 37 of 46 branches, half a point clear:
    one more uncovered branch there fails a required check. Of the files
    v2026.10.1 changed, the nearest to the margin are `SigningPanel.tsx` at
    85.93%, the new `routes/edocs.access.ts` at 89.28% and
    `routes/brp.routes.ts` at 89.47% (91.66% on 14 November, **89.28%** on
    18 November, 25 of 28, after v2026.11.5 added the access check). Of the files
    v2026.11.3 changed or added, the nearest were `routes/brp.routes.ts`,
    `utils/starter-groups.ts` and `services/api.ts` in the frontend, each at
    91.66%; v2026.11.4 took `starter-groups.ts` to 92.85%. The one source file under coverage
    that v2026.10.2 changed, `services/operaton.service.ts`, reads 92.78%.
    Of the files v2026.11.6 added, besides `document-spec.ts`, the nearest are
    the frontend's `rip-documents/DocumentsPanel.tsx` at 91.25% and
    `TaskDocuments.tsx` at 92.69%; of those it changed,
    `InfraBoardDashboard/PhaseDetail.tsx` at 86.78% and `routes/rip.routes.ts`
    at 90.66%.
    It is a margin, not a floor; the configs say 80.

    The floor is **branches only**, deliberately: measured the same way, a
    functions floor at 80 would now fail **23 files** (frontend 8, pa-cockpit 7,
    pa-demo 5, public-site 3, backend 0) — as on 9 October and 27 November, and one fewer than
    on 3 October, because `DvtpTakenSection.tsx` was deleted with the DVTP
    sections. The configs' own comments were corrected from 31 to 26 in
    `391b1a8`, dated 28 September, and are three high today. See
    [Coverage Floor](../../../contributing/coverage-floor.md) and
    [Coverage](coverage.md).

¹ Until 13 December these were **elapsed** times for one `npm run test:serial` per workspace —
Jest's `Time:` and Vitest's `Duration` — run one workspace at a time, with
**file parallelism off**. They are not comparable with the parallel figures
earlier passes published, and they are not slow suites: on 28 September the
frontend took **133.15s** parallel and **372.31s** under `test:serial`, about
2.8 times longer, and the serial runs since are the same shape — **589.43s**
on 1378 tests on 3 October, **418.01s** on 1540 on 9 October, **413.76s**
on the same 1540 on 11 October, against **116.45s** for that morning's
parallel run of the same tree, about 3.6 times faster, **424.71s** on
1738 on 7 November, **745.75s** on the same 1738 on 12 November, and
**453.73s** on 1781 on 14 November for v2026.11.3, **362.97s** on 1782 that evening for v2026.11.4, **460.60s** on 1787 on 18 November, and **707.29s** on the 1847 its serial run collected on 27 November. That the larger suite
took less time on 9 October than the smaller one on 3 October says how much
of the figure is the machine. Treat them as an order of magnitude rather
than a figure to match, and compare like with like. The backend's 110.81s
on 11 October against 228.05s on 9 October, on five more tests, is the same
lesson; on 7 November it took 137.58s, on 12 November 198.03s on the
same 2681 tests, on 14 November 102.29s on 2737 for v2026.11.3 and
127.35s on 2753 for v2026.11.4, on 18 November 131.91s on 2754, and on
27 November 306.30s on 2932, on 2 December 32.06s on 2954, and on
13 December 79.29s on 2990; the frontend took 255.97s on 1865 on
2 December and 241.47s on 1875 on 13 December. The durations in the table
are not serial: they are the 25 December root `npm test` run, so compare
them with the parallel figures below, not with these.

They are machine-dependent to a degree worth keeping in mind even within one
mode: the same parallel backend suite was measured at **118.06s** (24 Sep),
**59.86s** (26 Sep), **94.98s** (28 Sep) and **54.67s** (30 Sep), and the
parallel frontend at 176.97s, 119.31s, 133.15s and 114.82s across the same
dates. Spread like that says more about the host than about the suites, which
is why nothing on this page is compared on time alone.

!!! warning "Vitest's `tests` line is not elapsed time"
    On 30 September the parallel frontend run took **114.82 seconds** by
    Vitest's own `Duration`, and the same summary block printed
    `tests 286.64s` beside it — and `environment 588.41s`, which is larger
    still. Those figures sum per-worker time across parallel workers; nobody
    ever waited for either. Read as elapsed, they turn a two-minute suite into
    a claimed ten-minute one — which is the most likely origin of the ~444s
    this table carried for v2026.09.5. (On 11 October the same tree showed
    both shapes in one morning: the serial run read `tests 129.01s` and
    `environment 150.33s` against a `Duration` of 413.76s — smaller than
    elapsed, the other way round — and the parallel run `tests 279.81s` and
    `environment 637.03s` against 116.45s. Neither is quotable.) Quote
    `Duration` from Vitest and `Time:` from Jest, and quote nothing else.

    The same trap has a second form in the JSON reporters. Vitest's
    `numTotalTestSuites` counts **`describe` blocks, not files** — public-site
    reported 88 against its 32 files on 28 September. The file count is `testResults.length`,
    which is what the console's `Test Files` line shows.

---

## Where to look

| Page | Covers |
|---|---|
| [Coverage](coverage.md) | Headline and per-area coverage for all five packages, and why the last two decimals are noise |
| [Backend suite](backend.md) | The 117 files and 2990 tests in `packages/backend`, by area |
| [Public site suite](public-site.md) | The 36 files and 295 tests in `packages/public-site`, plus its own Playwright suite |
| [PA-demo suite](pa-demo.md) | The 19 files and 109 tests in `packages/pa-demo`, and the one Playwright suite that runs in CI |
| [Caseworker](dashboards/caseworker.md) · [PA cockpit](dashboards/pa-cockpit.md) · [Infra-board](dashboards/infra-board.md) · [Woo-dashboard](dashboards/woo-dashboard.md) | The frontend and cockpit suites, split the way the product is — one page per board |
| [E2E & live smoke](e2e.md) | The Playwright suites, what they need running, and the cross-app shell scripts |
| [Writing tests](writing-tests.md) | Conventions for adding tests here, and the traps that have already cost time |

!!! note "The four board pages do not add up to the frontend total, by design"
    Re-derived on **27 November 2026** from Vitest's JSON report of the
    measured run, and raised by the 3 tests of v2026.12.0 and the 10 of
    v2026.12.1, they account for **1109 of the 1875** frontend tests:
    Caseworker 497, the shared process view in `components/process/` 184
    (listed on the Caseworker page), Infra-board 260, the shared signing panel
    in `components/signing/` 26 and the shared linked documents in
    `components/rip-documents/` 65 (both listed on the Infra-board page) and
    Woo-dashboard 77. v2026.12.1 moved Caseworker 495 → 497 (`TakenInbox` +2),
    `components/process/` 182 → 184 (`PhaseSwimlane` +1, `laneSteps` +1) and
    `components/rip-documents/` 59 → 65 (`TaskCompletion` +4, `model` +2).
    The PA cockpit's 516 live in their own package and are
    not part of the 1875. The other **766** are not board-specific — among
    them v2026.11.0's colour guards at the package root (`css-colour`,
    `css-move`, `css-tokens`, `tailwind-palette`, `inline-colours`,
    `keycloak-theme`, `css-hex`: 108 tests) and the tenant and API services.

    v2026.11.6 moved four and added one: Caseworker 486 → **495**
    (`TaskFormViewer` +7, `TakenInbox` +2), Infra-board 254 → **260**
    (`PhaseDetail` +4, `ProjectDetail` +2), `components/rip-documents/` new
    at **56**, and the rest 762 → **766** (`keycloak` +2, `AccessDeniedDialog`
    +1, `boards.config` +1).

    v2026.11.5 moved three: Infra-board 253 → **254** (`InfraCommandPalette`
    +1), signing 25 → **26** (`SigningPanel` +1) and the rest 759 → **762**
    (`infra.api` +3, `css-tokens` +1, `keycloak` +1, `bsn.mapping` −2).

    v2026.11.4 moved one: Caseworker 485 → **486**, on
    `ProcesStartenSection` 17 → 18.

    v2026.11.3 moved both sides: Caseworker 464 → **485** on *Proces
    starten* (`ProcesStartenSection` 17, `modes.config` +3, `SectionRouter`
    +1), and the rest 737 → **759** on the `bes` landing page
    (`SingleBoardLanding` +9, `tenants-landing` +7, `tenant` +3,
    `vite-plugin-tenant-pages` +2, `bsn.mapping` +1).

    History, 9 October: they accounted for **923 of the 1540** — Caseworker
    464, process view 123, Infra-board 234, signing 25, Woo 77. Per-file
    frontend counts were then taken from the source, with `.each` tables
    expanded, because Vitest's console reports only the package total;
    summed, they reproduced that total exactly. Caseworker is down 11 on 3 October: the two DVTP section files
    (12) went, and `CaseworkerDashboardV2.test.tsx` gained one. The other
    **617** are not board-specific and so have no board page to live on — and
    v2026.10.1's growth, the organisation landing pages and the citizen
    services, landed entirely here:

    - **304** in `src/services` (207), the three root test files (38 —
      `App.test.tsx`, `indexHtml.test.ts`, `pa-cockpit-class-coverage.test.ts`),
      `vite-plugin-tenant-pages.test.ts` at the package root (20), `src/hooks`
      (5) and `src/utils` (34, of which `problem.test.ts` is 23)
    - **102** in shared widgets reused across boards — `ProcessStartFormViewer`,
      `TimeLine`, `DecisionViewer`, `StartFailureNotice`, `AltchaWidget`,
      `SessionExpiryWarning`, `PersonalDataPanel` and the four `LoginChoice`
      components (38: `SingleBoardLanding` and `AccessDeniedDialog` new
      beside `BoardCard` and `BoardPreview`)
    - **40** in the frontend's host side of the PA cockpit —
      `components/PADashboardV2` (30), `PaCockpitRoute` and
      `pa-cockpit-host` (5 each)
    - **171** in pages that belong to no board — the citizen's `Dashboard`
      (45) and `pages/citizen` (3), `LoginChoice` (27) and
      `pages/login-choice` (40), `AuthCallback` (24), `ChangelogPanel` and its
      variants (22) and `no-eager-changelog` (10)

    The citizen dashboard and the landing pages have no board page of their
    own; their end-to-end coverage is tabulated under
    [E2E & live smoke](e2e.md#coverage-per-board).

    Note also that `components/CaseworkerDashboard/` is counted under
    [Caseworker](dashboards/caseworker.md) but is the **shared section-component
    library**, reused across three of the four V2 dashboards. Its 239 tests
    protect more than that one board — and `components/process/` is shared the
    same way, since the Infra-board's `ProjectDetail` draws its phase stepper
    and swimlane with the same `PhaseStepper` and `PhaseSwimlane` the
    caseworker's process overview uses. Since v2026.10.0 so is
    `components/signing/`: the caseworker inbox and the Infra-board both render
    the same `SigningPanel` through `useTaskSignature` — and since v2026.11.6
    `components/rip-documents/`, whose `TaskCompletion` both render.

---

## Running the tests

Run from the repository root after `npm install` (`node_modules` must already
be installed in every workspace).

| Command | Scope | Files | Tests |
|---|---|---:|---:|
| `npm test` | Every workspace with a `test` script (see below) — what the figures above were measured with, one workspace at a time | 372 | 6066 |
| `npm run test:serial` | The same, without file parallelism — what the figures up to 13 December were measured with | 372 | 6066 |
| `npm test --workspace=@ronl/backend` | Backend only (Jest, coverage on by default), then the conformance-coverage check | 122 | 3160 |
| `npm run test:contract --workspace=@ronl/backend` | `src/openapi` and `src/routes` — the OpenAPI gates plus every route suite, coverage off. Not re-counted since `openapi/servers.test.ts` joined `src/openapi` | — | — |
| `npm run test:openapi-coverage --workspace=@ronl/backend` | `src/openapi` only — the coverage gate, the conformance helper and their helpers, coverage off. Not re-counted since `openapi/servers.test.ts` joined it | — | — |
| `npm run lint:openapi --workspace=@ronl/backend` | Builds `openapi/openapi.json` and lints it with Spectral against the NL API Design Rules 2.2.1 ruleset, failing on `error` | — | — |
| `npm test --workspace=@ronl/frontend` | Frontend only: the runtime-config and `serve.mjs` self-tests, then Vitest, coverage on by default | 152 | 1980 |
| `npm test --workspace=@ronl/pa-cockpit` | The cockpit package | 43 | 522 |
| `npm test --workspace=@ronl/pa-demo` | The public demo | 19 | 109 |
| `npm test --workspace=@ronl/public-site` | Public site only (Vitest, coverage on by default) | 36 | 295 |
| `npm run test:perf --workspace=@ronl/frontend` | The wall-clock budget, run without file parallelism | 1 | 1 |

```bash
# Everything
npm test

# Everything, serially — see the warning below
npm run test:serial

# One workspace
npm test --workspace=@ronl/backend
npm test --workspace=@ronl/pa-cockpit

# Single file / pattern
npx jest --config packages/backend/jest.config.js --no-coverage --testPathPattern=rules
npx vitest run --config packages/frontend/vite.config.ts session
npx vitest run --config packages/public-site/vite.config.ts SectionIndex
```

**To reproduce the figures in the table above**, rather than just run the
suites, ask each runner for machine-readable output and read the counts from
that instead of from the console:

```bash
# Backend — Jest
npm test --workspace=@ronl/backend -- --json --outputFile=<OUT>/backend.json \
  --coverageReporters=json-summary --coverageReporters=text-summary

# Each Vitest workspace: frontend, pa-cockpit, pa-demo, public-site
npm test --workspace=@ronl/<pkg> -- --reporter=default --reporter=json \
  --outputFile.json=<OUT>/<pkg>.json \
  --coverage.reporter=json-summary --coverage.reporter=text
```

!!! warning "`--outputFile.json` resolves against the workspace, not the repo root"
    `npm test --workspace=…` runs with the cwd set to the package directory, so
    a relative `--outputFile.json=../out/frontend.json` lands in `packages/`
    rather than where you meant. **Give it an absolute path.** Jest's
    `--outputFile` has the same behaviour. This cost a stray directory inside
    the clone during the 28 September pass, which is why it is written down.

    Read the file count from `testResults.length` and the coverage figures from
    each workspace's `coverage/coverage-summary.json` — never by grepping the
    console output, and never from `numTotalTestSuites`, which counts
    `describe` blocks (see the warning above).

`lint:openapi` was run on its own on 9 October and passed, with *"No results
with a severity of 'error' found!"*; it was not re-run on 11 October, after a
release that changed two operations' descriptions and nothing else in the
document. The two contract test scripts were not run on their own on either
date:
their counts in the table are the 27 November full run's `src/routes`
(21 files, 784 tests) and `src/openapi` (4 and 43), which is exactly what
they select; neither script was run on its own that day either.
When they were last run on their own, on 30 September, they reported
**23 suites · 668 tests** and **4 suites · 43 tests**, reconciling with that
day's full run the same way. The two test scripts are subsets of the backend's own `npm test`, which runs the same
files with coverage on — they exist to check the contract quickly, not as
extra gates — and, being filtered Jest runs, **neither ends with the
conformance-coverage check** that `npm test` runs after Jest; see
[Backend suite](backend.md). `lint:openapi` is the one that is not covered by
`npm test`: both backend workflows run it as its own step, before the tests.

!!! warning "Reach for `test:serial`, not for a flag"
    This repository runs **two test runners behind one command shape** — the
    backend on Jest, the other four on Vitest. Any serial flag you reach for is
    right in four places and wrong in the fifth: `--no-file-parallelism` is
    Vitest's, `--runInBand` is Jest's, and Jest rejects the Vitest flags
    outright. Every workspace defines a `test:serial` script for exactly this
    reason, so the runner's identity stops being something the caller has to
    know.

    Note that a **parallel-run failure is not a finding until it fails
    serially.** The flakiness chased through August turned out to be timeouts at
    Vitest's 5000ms default under machine load, not a defect in the code under
    test; `testTimeout` is now 20s in all four Vitest workspaces.

### A parallel failure is not a finding

The 24 September pass is the worked example of the rule above. The same file
was the one to go red under load in four of five passes — **one test on
20 September, five on 24 September, none on 26 September, one again on
28 September** — which is what made the mechanism worth publishing rather than
merely noting. **On 30 September, at v2026.09.15, the frontend's default
parallel run was 1318/1318 green**, the first measured pass since the file was
fixed at its own boundary in `afc2001`, which closed
[issue #199](https://github.com/open-regels/ronl-business-api/issues/199) on
28 September. One green run does not prove a fix; what the fix changed, and why
it removes the cause rather than widening a timeout, is set out
[below](#why-this-file-and-why-the-count-moves). The 3 and 9 October passes
ran every unit suite serially, so they add no parallel evidence either way.
**On 11 October, at v2026.10.2, a default parallel run was green again** —
1540/1540 in 116.45s — beside the serial run the figures come from: the
second measured parallel pass since the fix, and the second green one.
The accounts that follow are history, kept as they were measured.

!!! note "3 and 9 October: the rule applied to a Playwright suite"
    The same rule decided the one red result of the 3 October pass, and of
    the 9 October pass again. The public-site Playwright suite, run with its
    config's default parallel workers (six on that machine), came back
    **4 passed, 2 failed** both times: both search-journey tests
    (`publiek.spec.ts:6` and `:27`) timed out after 10s waiting for the
    search-result filter checkbox. Re-run serially with `--workers=1`, against
    the same running backend, it passed **6/6** — in 7.8s on 3 October and
    6.4s on 9 October. Recorded as *6/6 serially; 2 timeouts in the parallel
    run* — not as a defect. Two identical parallel results a week apart make
    the 10-second wait under six workers worth fixing at the spec's own
    boundary before the suite goes into CI, but they are still not a failure
    on its own. See
    [E2E & live smoke](e2e.md#public-site-playwright-suite).

!!! note "History, 28 September: one failure, and it is contention — established, not assumed"
    The v2026.09.13 pass ran the frontend's default parallel `npm test` and got
    **110 files · 1122 tests · 1121 passed · 1 failed · 133.15s**. The failure
    was in `ChangelogPanel.variants.test.tsx` again, and again on
    `findByRole('dialog')`:

    ```text
    FAIL  src/pages/ChangelogPanel.variants.test.tsx >
          ChangelogPanel with an empty changelog >
          opens without expanding anything, rather than throwing on a missing first entry
    TestingLibraryElementError: Unable to find role="dialog"
    ```

    Two checks before drawing any conclusion, in this order, exactly as the
    rule requires:

    1. **The file on its own** —
       `npx vitest run --config packages/frontend/vite.config.ts --coverage.enabled=false src/pages/ChangelogPanel.variants.test.tsx`
       → exit 0, **1 file · 7 tests · passing · 2.55s**.
    2. **The whole suite serially** — `npm run test:serial --workspace=@ronl/frontend`
       → exit 0, **110 files · 1122 tests · passing · 372.31s**.

    Then, for good measure, **two further parallel runs of the whole suite**,
    one with coverage off and one with it on: **1122/1122 green** both times, in
    69.40s and 45.02s, with the variants file taking 930ms in the second.

    So it is contention, not a defect — and the circumstance is worth recording
    because it is the same one every time. The failing run was the **first of
    the five workspace runs after the backend's Jest suite**, on a machine that
    had not yet quietened down; the three green runs came later, on a host with
    less on it. A contention failure needs contention.

    That run did not close
    [issue #199](https://github.com/open-regels/ronl-business-api/issues/199), and
    was not meant to. The fix landed the same evening, in `afc2001` — see
    [Why this file](#why-this-file-and-why-the-count-moves).

**The 24 September account, kept as it was measured.** The frontend's default
`npm test` came back **1112 passed, 5 failed**, every one of them in the same
file and with the same `Unable to find role="dialog"` error. The file on its
own passed **7/7** twice in a row, in 5.32s and 3.70s; run from
`packages/frontend` the command is
`npx vitest run --config vite.config.ts --coverage.enabled=false src/pages/ChangelogPanel.variants.test.tsx`,
and from the repository root
`npx vitest run --config packages/frontend/vite.config.ts ChangelogPanel.variants`
— `setupFiles` resolves against the config rather than the cwd, so both work.
The whole suite serially was **110 files · 1117 tests · passing · 408.71s**,
with the file taking **654ms** inside that run against **7225ms** inside the
parallel one.

So the honest way to publish the frontend, through 28 September, was **all
green serially, with contention-only failures in the default parallel run in a
file that passes in isolation**. On 30 September it was simply all green, and
on 3 and 9 October, run serially, it was again — and on 11 October it was
green both ways.

#### Why this file, and why the count moves

!!! success "Closed — [issue #199](https://github.com/open-regels/ronl-business-api/issues/199), fixed in `afc2001`"
    Opened 24 September 2026 on the evidence below and **closed on
    28 September** by `afc2001`, *"stop the changelog variants test loading the
    real history"*, which reached production with v2026.09.14. The diagnosis
    below is kept as history, because the mechanism is not the one most people
    reach for and the same shape can recur in any test that awaits a lazy
    chunk.

    **What four passes showed was the shape of the symptom.** One failing
    test, then five, then none, then one again — and on 28 September two of the
    three parallel runs of the same suite on the same commit were green. The
    failure was **intermittent and load-dependent**, not the reliable, worsening
    one the 24 September reading suggested: the kind of check CI teaches people
    to re-run rather than read, which is why it was fixed rather than lived
    with.

The mechanism, as diagnosed before the fix:

- `ChangelogPanel` is a **`lazy()` + `Suspense` shim**, split so the changelog
  data does not ship in the entry chunk. Its content therefore resolves
  *asynchronously*, and every test in `ChangelogPanel.variants.test.tsx` opens
  with `await screen.findByRole('dialog')` for exactly that reason — the file's
  own comment says so, and warns that dropping those awaits would make the
  negative assertions pass against an empty DOM.
- **`findBy*` does not use `testTimeout`.** It uses testing-library's own
  async-util timeout, which defaults to **1000 ms** and is configured nowhere in
  this package. So the config's `testTimeout: 20000` — the setting that fixed
  the August flakiness — has no bearing on this failure at all. A dynamic import
  slower than one second fails the assertion rather than extending it, and the
  error reads *"Unable to find role=dialog"* against an empty body rather than
  as a timeout.
- **The module it waits on keeps growing.** `changelog-data.ts` was
  **572,299 bytes** at v2026.09.9, **612,980** at v2026.09.11 (+7.1%),
  **648,881** at v2026.09.12, and **659,684 bytes** at v2026.09.13 — up
  **46,704 bytes, +7.6%, in the four days** since v2026.09.11. Over the same
  window neither the test nor the component moved at all:
  `git diff --name-status 86af73e 963fe24 -- 'packages/frontend/src/pages/ChangelogPanel*'`
  returns nothing. It has kept growing since: **689,070 bytes** at
  v2026.09.15, **701,168** at v2026.10.0, **735,513** at v2026.10.1 and
  **741,165** at v2026.10.2.

The test did not get worse. The module it waited on got bigger, and the
one-second budget it was measured against did not move — though four passes
showed not a clean upward trend in failures, but an intermittent one whose
count tracked how busy the machine was. The growth was real and monotonic; the
failure count was not.

**The fix was at the file's own boundary, and it stopped the clock rather than
widening the budget.** The issue had carried three candidates: an explicit
`findByRole('dialog', { timeout })` in that file, a package-wide
`configure({ asyncUtilTimeout })` in `src/test/setup.ts`, or decoupling the
test from the real module. `afc2001` took the third, and in doing so corrected
the diagnosis above in one respect. This page had said the file *"already mocks
`./changelog-data`"*; it did, but through `importActual`, spreading the real
module before overriding `changelog`, its only runtime export — so every run
loaded the whole release history inside the `lazy()` import the first
`findByRole` waited on, only to throw the data away. The commit:

- mocks `./changelog-data` **without** `importActual`, so the real history is
  never loaded by this file at all; and
- resolves the lazy `ChangelogPanelContent` chunk once in a `beforeAll`, under
  the hook timeout, so no `findBy*` pays for an import.

By the commit's own measurement the first test dropped from 409–662 ms to
99–125 ms on an idle machine, and it no longer grows with the changelog.
Neither timeout was raised, and parallelism was not touched.

!!! note "Its sibling was left as it is, deliberately"
    `ChangelogPanel.test.tsx` renders every real version entry and does **not**
    fail — but on 28 September it took **44.1 seconds** in the measured parallel
    run, and 30.4s in another run of the same suite on the same commit. It
    passes because `testTimeout` was raised to 20s package-wide and this file
    was given 60s on top of that. `afc2001` left it alone on purpose: it imports
    the data and the content module statically, so its `findBy*` never waits on
    an import, and its real-history rendering is what its own 60s timeout is
    for. It still carries the changelog's growth; its time was not re-measured
    on 30 September or on 3, 9 or 11 October, because Vitest's console does
    not print per-file times.

This class of failure is not a surprise here; `packages/frontend/vite.config.ts`
already documents it in the comment above `testTimeout: 20000`, which records
the suite as green in five consecutive parallel runs on an idle machine and
producing 8–16 timeout failures under concurrent load, across a file set that
changes with how busy the machine is. `ChangelogPanel.test.tsx` is named in that
same comment as a file needing more headroom still. What that comment does not
cover, and what every one of the variants file's failures was, is the *other*
timeout — the one testing-library owns rather than Vitest.

!!! danger "The fix is not to turn parallelism off"
    Disabling file parallelism globally would make the symptom go away and take
    the signal with it. It diverges local runs from CI, where the gating suites
    still run parallel; it costs real time on every later run — **372.31s against
    133.15s** on this suite alone, as measured on 28 September, and 408.71s
    against 176.97s on 24 September; and flakiness under parallelism is usually a genuine
    defect worth finding, in shared module state, an unisolated temp directory
    or a port collision. `test:serial` exists to *diagnose* a suspect failure,
    not to become the default. Where a suite really is parallelism-sensitive,
    fix it at its own boundary — the `*.perf.test.ts` convention and the
    per-file timeouts below are both that pattern.

**What `npm test` at the root actually runs.** The root script is
`npm run test --workspaces --if-present`, fanning out over every package under
`packages/*`. Five of the six have a `test` script — `@ronl/backend`,
`@ronl/frontend`, `@ronl/pa-cockpit`, `@ronl/pa-demo`, `@ronl/public-site` — and
`--if-present` silently skips the sixth, `@ronl/shared`, which has no `test`
script at all (only `build`, `prepare`, `clean`, `type-check`). That is
expected, not a gap: `shared` is a types-only package with nothing to unit test.

!!! warning "Clear the Jest cache before trusting a green backend run"
    ts-jest caches type diagnostics per file, so a warm cache can skip
    re-checking a file that no longer compiles and report the suite green. That
    is not hypothetical: nine backend test files were latently broken for
    weeks — every top-level declaration landing in the global scope, colliding
    across files — while `npm test` passed locally every time. The first CI run
    on a cold runner failed immediately.

    ```bash
    npx jest --config packages/backend/jest.config.js --clearCache
    ```

    Which files fail also varies between runs, because it depends on the order
    the type program reaches them. See
    [Writing tests](writing-tests.md#make-every-test-file-a-module).

### The performance budget

`simEngine.ts` carries a real budget: `run(cfg)` must process the default
3,150-application population in under **250ms**. Its source comment is emphatic
that if the assertion ever fails the threshold must not be loosened — the
intended remedy is a web worker, not a bigger number.

The problem was never the threshold. A single `performance.now()` call measures
the machine as much as the engine: on a contended host the assertion was
observed at 302ms, then 837ms, then 1297ms across three consecutive runs, and
inside a full `npm test` — where Vitest saturates every core with 133 parallel
test files — even the fastest of three CPU-time samples came out at 468ms,
against ~100ms in isolation. Wiring the CI test gate would have made that a
permanently red pipeline.

So the budget moved rather than moved up:

- The assertion lives in `simEngine.perf.test.ts`, still asserting `< 250ms`,
  now with a warm-up run and the fastest of three samples so a JIT pause or a
  stray GC cannot decide it.
- `vite.config.ts` excludes `src/**/*.perf.test.ts` from the default run.
- `vitest.perf.config.ts` mirrors it — same plugins, aliases and setup, but the
  perf specs are the only thing *included*, and `fileParallelism` is off. It
  spreads and overrides the base test block rather than using `mergeConfig`,
  which concatenates arrays and would have kept the base `exclude`, hiding the
  perf specs from their own run.
- `npm run test:perf` runs it, and both frontend workflows run that as their
  own blocking CI step. **Re-run on 18 November 2026: 1 file · 1 test ·
  passing · `Duration 1.28s`**, of which the test itself took 568ms and the
  setup 127ms, with coverage off (14 November, for v2026.11.4: about 1.08s;
  that morning, for v2026.11.3: `Duration 1.89s`, of which the test itself
  took 1.04s and the setup 271ms; 12 November: 1.91s; 7 November: 1.56s;
  11 October: 1.98s; 9 October: 5.80s, 4.02s of it setup;
  3 October: 1.18s in all; 12 September: 1.04s). Because `vite.config.ts`
  excludes `src/**/*.perf.test.ts`, the
  frontend's 147 files and 1875 tests above do **not** include it, and
  neither does the repository-wide **361 files / 5766 tests** — it is the one
  frontend test that has to be counted separately.

`ChangelogPanel.test.tsx` was the other casualty of the same contention: its
15-second timeout sufficed in isolation but not inside a full run, where it was
observed taking 22s. `changelog-data.ts` renders every real version entry, so
the test is genuinely slow rather than unreliable — and a timeout exists to
catch a hang, not to assert a speed. It was raised to 60s, which costs no
coverage; the perf spec remains the one place a real budget is asserted. It was
green in the 24 September serial run at **22.66s**, which is the same figure
that prompted the raise and a reminder of how little headroom 15s left.

**On 28 September it took 44.1 seconds** in the measured parallel run, and
30.4s in another parallel run of the same suite on the same commit. That is
double the 24 September figure and three quarters of the 60s ceiling, on a
file whose only input that changed is `changelog-data.ts`. It still passes, and
it is the clearest quantity on this page for how fast that module is growing.
It was not timed on 30 September or on 3, 9 or 11 October: the suite was run
with Vitest's default console reporter, which prints no per-file times.

Its sibling `ChangelogPanel.variants.test.tsx` is the file that failed under
parallel load on 20 September, five times over on 24 September, not at all on
26 September and once again on 28 September — same component, same growth,
but a different timeout. What it needed was **not** `testTimeout`, which is
what was raised for this file, and it did not get a bigger budget of any kind:
`afc2001` stopped it loading the real history at all, closing
[issue #199](https://github.com/open-regels/ronl-business-api/issues/199). See
[Why this file, and why the count moves](#why-this-file-and-why-the-count-moves).

---

## Linting, formatting, git hooks, and CI

All the root gates were run again on **18 November 2026**, at the same tree
as the suites above, and all exited 0 — all but `lint:openapi`, which was not
re-run (see [Running the tests](#running-the-tests)). One output moved since
14 November: `audit:signatures` verifies 1452 registry signatures, 22 fewer.
Times are wall clock on 18 November, counting npm's start-up, where the row
gives one without a date.

| Command | What it does | Result (measured 18 Nov) |
|---|---|---|
| `npm run type-check` | `npm run type-check --workspaces --if-present` — the fifth step of `pre-push` | exit 0 (80s; 179s on 14 Nov, 117s on 12 Nov) |
| `npm run lint` | `npm run lint --workspaces --if-present` — `eslint .` in backend, frontend, pa-cockpit, pa-demo and public-site | exit 0, no errors (77s; 122s on 14 Nov, 97s on 12 Nov) |
| `npm run check-format` | `prettier --check "**/*.{ts,tsx,json,md}" --ignore-path .gitignore --ignore-path .prettierignore` — **one repo-wide glob, not a per-workspace fan-out** | *All matched files use Prettier code style!* (26s; 42s on 14 Nov, 32s on 12 Nov) |
| `npm run lint:css` | `stylelint "**/*.css"` — no hex colours, no duplicate selectors, no `!important`, and the custom `rba/selector-root-class` rule — new in v2026.10.3, **report-only**: warnings, in no workflow or hook | Not run; a hex colour is gated instead by `css-hex.test.ts` in the frontend suite, which CI runs |
| `npm run lint:openapi --workspace=@ronl/backend` | Builds `openapi/openapi.json`, then `spectral lint` against the NL API Design Rules 2.2.1 ruleset with `--fail-severity error` — new in v2026.09.12 | Not re-run; on 9 Oct *No results with a severity of 'error' found!* |
| `npm run check-shared` | `node scripts/check-shared-declarations.mjs` — what stands in for tests in `packages/shared` | `check-shared-declarations: 13 file(s) in packages/shared/src/ — declarations and constant data only.` (13 on 9 and 11 Oct and 7, 12 and 14 Nov; the stylesheets in `packages/shared/styles/` are outside `src/` and not checked; 12 on 3 Oct, before `citizen-services.ts`; 11 on 20 Sep) |
| `npm run check-supply-chain` | `node scripts/check-supply-chain.mjs` — every action pin against its version comment and the register | `45 pinned reference(s) across 6 action(s) in .github/workflows/` … `OK — digests, version comments and the register all agree.` (45 on 14 Nov; 43 on 12 Nov, before the two in `upstream-certs.yml`, and on 11 Oct and 7 Nov — v2026.11.1 moved three of the six actions to new digests without adding a reference; 41 on 9 Oct, before `dependency-review.yml`; 39 on 3 Oct, before the two `lockfile-review` jobs; 31 across 5 on 20 Sep, before the two workflows added in v2026.09.12) |
| `npm run check-swimlane-fixtures` | `node scripts/check-swimlane-fixtures.mjs` — the parser's RIP and declared-phase fixtures against their fingerprints (see [Git hooks](#git-hooks)) | `✓ 14 swimlane fixtures match their fingerprints; 14 compared against ..\linked-data-explorer.` (14 on 9 Oct and 7, 12 and 14 Nov, 12 on 3 Oct) |
| `npm run audit:signatures` | `bash scripts/audit-signatures.sh` — `npm audit signatures` over the **installed** tree: the registry signature of every package, and the provenance attestation of those that have one (#249) — new in v2026.10.2 | *1452 packages have verified registry signatures*, *225 packages have verified attestations* (94s; 1474 and 225 on 12 and 14 Nov, 86s on 14 Nov; 1635 and 223 on 7 Nov, 1575 and 213 on 11 Oct) |

!!! success "The SBOM check passed on 18 November — run with npm 11.19.1"
    `node scripts/write-sbom.mjs --check`, the check behind `npm run
    sbom:check`, run under npm 11.19.1, the npm `sbom.yml` uses:
    *"docs\sbom\ronl-business-api-2026.11.5.cdx.json matches the lockfile"*.
    That committed file lists **471 components**, against 493 for v2026.11.3
    and v2026.11.4. It was not run on npm 10.9.9; the warning below, from the
    v2026.11.3 pass, still describes what to expect there.

!!! warning "`npm run sbom:check` failed locally on 14 November for v2026.11.3 — the npm in this directory, not the SBOM"
    Run beside the gates above, `sbom:check` **exited 1** again:
    *"docs\sbom\ronl-business-api-2026.11.3.cdx.json does not match the
    current lockfile. Run: npm run sbom"*. As on 7 and 12 November, the npm
    this directory resolves is 10.9.9, where the committed file was written
    with npm 11.19.1 — the npm `sbom.yml` uses — and records it in
    `metadata.tools`; npm 10 resolves the tree differently besides (on
    7 November it generated **505** components against the **487** of the
    v2026.11.1 file). **Re-run with npm 11.19.1 on `PATH`, the check
    passed**: *"docs\sbom\ronl-business-api-2026.11.3.cdx.json: 493
    components"*. Not a defect; run the strict check with the npm CI uses. Since v2026.10.4 `/bump-release`
    generates the release SBOM under the Node `sbom.yml` pins, so the
    committed file carries CI's npm by construction.

!!! note "History: `npm run sbom:check` failed locally on 11 October — a check, not a test, and only the npm version"
    `sbom:check` (`node scripts/write-sbom.mjs --check`), a root script since
    v2026.10.1, regenerates the release SBOM from `package-lock.json` and
    compares it with the committed
    `docs/sbom/ronl-business-api-<version>.cdx.json`. Run beside the gates
    above, it **exited 1**: *"docs\sbom\ronl-business-api-2026.10.2.cdx.json
    does not match the current lockfile. Run: npm run sbom"*. Neither the
    lockfile nor any component is the cause. The committed file records in
    its `metadata.tools` the npm that CI uses, 11.19.0 — `3f9c3a3`
    regenerated it with that npm deliberately — while the local npm is
    11.21.0, and `--check` compares everything but `serialNumber` and
    `metadata.timestamp`, the npm version included. With the two versions
    set equal, all 487 components and the rest of the document match
    exactly. It moves no test count on this page, and it is not in
    `pre-push` or the `audit` job.

    On 9 October the cause was larger: the v2026.10.1 file had been
    generated with npm 10.9.9 and listed 423 components, where npm 11
    generated 409 from the same lockfile. v2026.10.2 also stopped relying on
    `npm sbom --omit=dev`, which dropped production packages such as `react`,
    and reads the production set from the lockfile instead (#368).

    **In CI the comparison can now fail.** Until v2026.10.2 `sbom.yml` ran
    *Generate the SBOM* — which rewrites the file in the runner's
    workspace — before its `--check` and `--verify-release` steps, so each
    compared the freshly written file with itself and could not fail (issue
    354). Since v2026.10.2 it tests the generator first, then runs
    `--verify-release` on a push to `main` and `--check` on a release pull
    request, and only then generates and uploads the SBOM — so both checks
    compare the **committed** file. See [CI/CD](../cicd.md).

`npm run lint` skips `@ronl/shared` the same way `test` does — no `lint` script
there. `npm run check-format`, by contrast, is **not** scoped by workspace
scripts at all: it is a single Prettier invocation over the whole tree (minus
`.gitignore`d paths), so it reaches `packages/shared` too even though `shared`
defines no format-check script of its own. The second ignore file is new in
v2026.09.14 (`96fabb6`): `.prettierignore` holds one pattern, `*-handoff/`,
keeping design handoff folders — scratch input that is never committed — out
of the check.

!!! note "`packages/shared` has no test script, and that is the design"
    It defines `build`, `prepare`, `clean` and `type-check` and nothing else,
    so `--if-present` skips it. What polices it instead is `check-shared`,
    which asserts that every file under `packages/shared/src/` holds
    declarations and constant data only — no runtime behaviour, hence nothing
    to unit test. It runs in the `audit` job, a required check on both `acc`
    and `main`, so the package with no tests is in fact the one whose rule is
    enforced on every pull request.

### Git hooks

| Hook | Runs | Scope |
|---|---|---|
| `pre-commit` | `npx lint-staged` | Staged files only |
| `pre-push` | `npm run deps:check` → build `@ronl/shared` → **`npm run check-swimlane-fixtures`** → `npm run type-check` → `npm run lint` → `npm run check-format` | All workspaces (type-check, lint) / whole tree (check-format) / the fourteen BPMN fixtures (check-swimlane-fixtures) |

!!! important "The hooks do not run the tests"
    Re-read against `.husky/pre-push` at `ae06c9e` on 30 September 2026, and
    `.husky/` is unchanged at `1784a72`, so still true: `pre-commit` runs `npx lint-staged` and nothing else, and
    `pre-push` runs the **six** commands above in that order. Neither invokes
    any `test` script, so nothing client-side stops a push that breaks a suite
    — run `npm test` yourself before pushing anything nontrivial.

    **`check-swimlane-fixtures` is the sixth, and it is third in the order** —
    between the `@ronl/shared` build and the type check. These pages said five
    until 28 September 2026; the step was added without this table following.
    It does not weaken the claim above: it compares
    `packages/backend/src/rip-swimlane/__fixtures__/`'s twelve RIP phase BPMNs,
    and since v2026.10.1 the two under `__fixtures__/declared/`, against sha256
    fingerprints committed identically in this repository and in
    linked-data-explorer, and byte-for-byte against the real files when that
    checkout is alongside. A fixture edited here fails it, because the edit
    belongs upstream. That is a file comparison, not a suite. Since
    v2026.09.14 (`97e0534`, #268) the check tells the two directions of drift
    apart from the fingerprint file: a fixture that disagrees with its
    fingerprint is stale and `--sync` fixes it, while one that agrees but
    differs from the linked-data-explorer checkout means *that checkout* is out
    of step — and `--sync` now refuses to copy from it unless `--force` is
    given. The seven Awb fixtures added under
    `__fixtures__/awb/` in the same release are **not** part of it: those
    seven are exercised by the parser's tests but not drift-checked against
    linked-data-explorer. The two fixtures v2026.10.0 added under
    `__fixtures__/declared/` — `GedelegeerdBesluitProcess` and
    `ManagementCapacityClaimProcess`, the HR capacity claim, whose copy here
    lost its `.nl` suffix in the same change — were in the same position on
    3 October, when the run reported twelve. v2026.10.1 brought them under
    contract (#312 item 3): a fingerprint entry's `source` now says where
    upstream a model lives, so the declared ones need not sit in a
    `rip-phase-NN` folder, and the 9 and 11 October runs report
    **fourteen**. The same check also runs in the `audit` job, between
    *Verify registry signatures* and *Verify @ronl/shared holds no logic*.

    **`deps:check` is new at the front of `pre-push`**, and it is there for a
    reason the hook file records: on 14 September 2026 a clone still on Prettier
    3.8.1, after the lockfile had moved to 3.9.6, failed `check-format` on seven
    correctly-formatted files and nothing said why. Running it first means a
    push from an install that no longer matches `package-lock.json` stops with
    the fix named — `npm ci` — rather than the later checks running against the
    wrong tool versions.

    What has changed is on the server. Since 20 August 2026 each deploy
    workflow runs the suite of the package it ships; since v2026.09.6 the
    frontend workflows also run `@ronl/pa-cockpit`'s; and since v2026.09.7 the
    backend suite runs on the pull request rather than only on the merge. As of
    19 September 2026 those runs also **gate** on `acc` — see
    [What actually gates a merge](#what-actually-gates-a-merge).

### CI

**Eighteen** workflows under `.github/workflows/`. **v2026.12.2 added two** —
`e2e.yml`, the `E2E` gate that runs the frontend's Playwright suite on every
pull request into `acc` on a stack started on the runner, and `images.yml`,
which builds, smoke-tests and publishes the container images — and changed no
unit-test step of the five workspaces. The frontend's `npm test` now runs
`scripts/runtime-config.app.test.mjs` and `scripts/serve.test.mjs` before
Vitest; `lockfile-review` runs `check-lockfile-complete.test.mjs` and the
completeness check; `audit` runs `check-supply-chain.test.mjs` before the
check; and both Azure frontend workflows gained the *Shipped configuration*
step. See [CI/CD](../cicd.md#e2e-the-frontend-suite-on-every-pull-request-into-acc).

**History: v2026.12.1 added one workflow and
edited eleven** — `git diff --name-status a84e936 a856500 -- .github/` — and
changed no unit-test step of the five workspaces. What changed around the
suites:

- **`security-txt.yml` is new**: a daily check of the platform VM's
  `security.txt` files, at 05:53 UTC, on `workflow_dispatch`, and on a pull
  request that touches the workflow, `scripts/check-security-txt.mjs`, its
  test or a `security.txt` under `deployment/vm/caddy/static/`. Its first
  step runs the script's own test, `scripts/check-security-txt.test.mjs`;
  see [CI/CD](../cicd.md#security-txt-daily).
- `dependency-audit.yml` gained *Test the audit script*,
  `node scripts/audit-tree.test.mjs`, before the audit, which now reads
  `audit-accepted.json`; its pull-request paths gained both files.
- `azure-backend-acc.yml` leaves out `packages/shared/styles/**`, in its push
  filter and in its `changes` job, and `scripts/promotion-targets.sh` does
  the same for the backend's production deploy; `promotion-targets.test.mjs`
  gained three cases.
- `zizmorcore/zizmor-action` went to v0.9.1, then v0.9.2; zizmor stays at
  1.29.0. The six static-site deploy workflows' comments now name Node 24,
  and `semgrep.yml`, `dependency-review.yml` and `zizmor.yml` changed
  comments.

**History, 28 November: v2026.11.7 added none
and edited seven** — `git diff --name-status 7416c65 9e8d9ec -- .github/`
lists only modifications — and changed no unit-test step of the five
workspaces. What changed around the suites:

- `dependency-audit.yml` gained the *Cooldown proof* step, `node
  scripts/cooldown-proof.test.mjs && node scripts/cooldown-proof.mjs`,
  before the audit, and its pull-request paths gained both files; see
  [CI/CD](../cicd.md#dependency-audit-daily-on-acc-and-main).
- `zizmor.yml`'s required `lockfile-review` gained *Test the dependency
  gate* — `node scripts/dependency-gate.test.mjs`, then
  `node scripts/dependency-gate.mjs --check-register` — before the
  comparison, and the job gained `issues: read` and `pull-requests: read`
  for the gate; see
  [CI/CD](../cicd.md#lockfile-review-what-a-lockfile-change-contains).
- `dependency-review.yml`'s pull-request paths gained
  `scripts/dependency-gate.mjs` and `dependency-register.json`.
- The tooling Node literal went from 24.22.2 to **24.22.3** in
  `dependency-audit.yml`, `dependency-review.yml`, `sbom.yml`,
  `upstream-certs.yml` and both `zizmor.yml` jobs, and
  `zizmorcore/zizmor-action` to v0.8.1. The two `azure-backend-*` edits
  are comments only.

**History, 18 November: v2026.11.5 added none
and edited one**, `zizmor.yml` — `git diff --stat 67bac28 1784a72 --
.github/` lists that one file — and changed no unit-test step of the five
workspaces. Its required `audit` job gained two steps beside the other
script tests, each with `if: always()` so one failure does not hide the next:

- *Test the ronl-business-api client restriction* — `node
  scripts/keycloak-restrict-rba-client.test.mjs`: the script must refuse a
  wildcard or a path in its origins (#188).
- *Test the BRP role and bsn script* — `node
  scripts/keycloak-add-brp-raadpleger.test.mjs`: the script must refuse a
  `TEST_BSN` outside the reserved `99999xxxx` range (#319).

Both stop before any network call. `scripts/promotion-targets.sh` also gained
`keycloak-themes/` in its frontend pattern, because the theme's guard tests
run in the frontend suite, so a theme-only promotion runs that suite on
`main` as it did on `acc` (#457); `promotion-targets.test.mjs` gained the case.

**History, 14 November: v2026.11.4 added none and edited one**, `zizmor.yml` —
`git diff --stat f54e4f0 67bac28 -- .github/` lists that one file — and changed
no unit-test step of the five workspaces. Its required `audit` job gained three
steps after *Check formatting*, each with `if: always()`:

- *Test the stylelint rules* — `npm run test:stylelint`, the two tests under
  `scripts/stylelint/`, which import stylelint and so run here, after the
  job's `npm ci` (#433). Until v2026.11.4 nothing ran them.
- *Test the Keycloak production guard* — `node
  scripts/keycloak-add-lde-clients.test.mjs`, new in v2026.11.4: the
  script refuses its test accounts on production by host name (#445).
- *Test the promotion targets* — `node scripts/promotion-targets.test.mjs`,
  new in v2026.11.4: the table of cases for `scripts/promotion-targets.sh`,
  which decides which production deploys a promotion runs (#354). The same
  release added `package-lock.json` and `package.json` to the frontend,
  pa-demo and public-site patterns there, as the backend's already had, so a
  promotion that changes only the lockfile now deploys, and tests, all four.

**History, 14 November: v2026.11.3** added `upstream-certs.yml` and edited no other workflow —
`git diff --stat ad0fd62 f54e4f0 -- .github/` lists that one file — and
changed no unit-test step:

- **`upstream-certs.yml` is new**: a daily check of the TLS certificate of
  each upstream the API depends on but does not host — that it validates for
  its hostname and does not expire within 14 days — written after the BRP
  mock's proxy served a certificate for another host on 13 November 2026. It
  runs on a clock — cron `41 5 * * *`, 05:41 UTC daily — on
  `workflow_dispatch`, and on a pull request that touches the workflow,
  `scripts/check-upstream-certs.mjs` or its test. **Its first step runs the
  script's own test**, `scripts/check-upstream-certs.test.mjs`; then it checks
  the certificates and opens, updates or closes a tracking issue — a step
  skipped on a pull request, and the reason the job holds `issues: write`.

Fourteen from v2026.10.2 to v2026.11.2. v2026.10.3 to v2026.11.1 edited twelve of them —
`git diff --stat 7117914 35fb3a8 -- .github/` — and changed **no unit-test
step**: `actions/setup-node` 7.1.0, `actions/upload-artifact` 7.0.2 and
`zizmorcore/zizmor-action` 0.8.0 at new digests, the tooling Node literal
24.21.0 → **24.22.1** in `dependency-audit.yml`, `dependency-review.yml`,
`sbom.yml` and `zizmor.yml`, and `keycloak-themes/**` added to
`azure-frontend-acc.yml`'s path filter, because the login theme's guard tests
(`keycloak-theme.test.ts`, `css-hex.test.ts`) run in the frontend suite.
v2026.11.2 edited four more — the tooling Node literal 24.22.1 →
**24.22.2** in the same four workflows (`git diff --stat 35fb3a8 ad0fd62 --
.github/`) — and again changed no test step.
`css-hex.test.ts` is the one colour rule CI enforces: a new hex colour in a
stylesheet fails the frontend job. Stylelint itself (`npm run lint:css`) runs
in no workflow.

**History, 11 October: v2026.10.2 added one workflow and edited two** —
`git diff --name-status ebec288 c51ec0a -- .github/` — and changed no
unit-test step. What changed were the checks and script tests around the
suites:

- **`dependency-review.yml` is new**: a quarterly review that every direct
  dependency is still maintained (ICTU recommendation 11, #250). It runs on
  a clock — cron `23 6 2 1,4,7,10 *`, 06:23 UTC on the second day of each
  quarter — on `workflow_dispatch`, and on a pull request that touches the
  workflow, `scripts/dependency-review.mjs` or `scripts/lockfile-diff.mjs`.
  Its first step runs the script's own test,
  `scripts/dependency-review.test.mjs`; then it gathers the evidence and
  opens the quarter's review issue, a step skipped on a pull request.
- `zizmor.yml`'s **`audit` job gained an eleventh step**, *Verify registry
  signatures* — `npm run audit:signatures`, after *Check formatting*. Since
  `audit` is required on both branches, every pull request now fails on a
  package whose registry signature is invalid or missing.
- `sbom.yml` now **tests its generator first** —
  `node scripts/write-sbom.test.mjs` — and runs its two checks **before**
  generating the file, so they compare the committed SBOM and can fail; see
  the warning under the gates table above.

Since v2026.12.2 there are **twenty self-contained script tests** under
`scripts/`, all of which ran and passed on 17 December, each alone with
`node`: the fourteen below, and six that v2026.12.2 added to a workflow —
`check-lockfile-complete.test.mjs` (34, in `lockfile-review`),
`check-supply-chain.test.mjs` (13, in `audit`), `image-tags.test.mjs` (22, in
`images.yml`), and, with `node:test` in the `E2E` job's first step,
`e2e-plan.test.mjs` (8), `e2e-stack.test.mjs` (10) and
`e2e-gitlab-stub.test.mjs` (4). The fourteen kept their counts. The frontend's
own `scripts/runtime-config.app.test.mjs` (8) and `scripts/serve.test.mjs` (74)
run inside its `npm test`.

Until v2026.12.2 that made **fourteen self-contained script tests** outside
the five workspaces' runners — no test runner, a pass count, exit 1 on any
failure — none of them part of the 361 files. All fourteen run in a workflow:
eight in the workflow that uses their script (`lockfile-diff` and
`dependency-gate` in `lockfile-review`, `dependency-review`, `write-sbom`,
`check-upstream-certs`, `cooldown-proof`, `audit-tree` and
`check-security-txt`), and six in `zizmor.yml`'s
required `audit` job — the two stylelint ones, new in v2026.10.3 and run by
nothing but `npm run test:stylelint` by hand until v2026.11.4, the two added
in v2026.11.4 and the two added in v2026.11.5. All fourteen ran and passed on
13 December, each alone with `node`:

| Script test | Result, 13 Dec | Runs in |
|---|---|---|
| `scripts/audit-tree.test.mjs` | *PASS: 7 tests* | `dependency-audit.yml`, *Test the audit script*, before the audit (new in v2026.12.1) |
| `scripts/check-security-txt.test.mjs` | *PASS: 9 tests* | `security-txt.yml`, before the check (new in v2026.12.1) |
| `scripts/lockfile-diff.test.mjs` | *PASS: 84 checks* (77 on 18 Nov) | `zizmor.yml`, job `lockfile-review`, before it compares `package-lock.json` with the base (since v2026.10.1) |
| `scripts/dependency-gate.test.mjs` | *PASS: 130 checks* | `zizmor.yml`, job `lockfile-review`, before `--check-register` and the comparison (new in v2026.11.7) |
| `scripts/dependency-review.test.mjs` | *PASS: 49 checks* (24 on 18 Nov) | `dependency-review.yml`, before the review (new in v2026.10.2) |
| `scripts/cooldown-proof.test.mjs` | *PASS: 25 checks* | `dependency-audit.yml`, the *Cooldown proof* step, before `cooldown-proof.mjs` (new in v2026.11.7) |
| `scripts/write-sbom.test.mjs` | *PASS: 12 checks* (7 until v2026.12.1) | `sbom.yml`, before the two checks (new in v2026.10.2) |
| `scripts/check-upstream-certs.test.mjs` | *PASS 22* | `upstream-certs.yml`, before the certificate check (new in v2026.11.3) |
| `scripts/stylelint/selector-root-class.test.mjs` | *18 PASS, 0 FAIL* | `zizmor.yml`, job `audit`, through `npm run test:stylelint` since v2026.11.4 (new in v2026.10.3; no workflow or hook ran it before) |
| `scripts/stylelint/summary.test.mjs` | *12 PASS, 0 FAIL* | `zizmor.yml`, job `audit`, through `npm run test:stylelint` since v2026.11.4 (new in v2026.10.3; no workflow or hook ran it before) |
| `scripts/keycloak-add-lde-clients.test.mjs` | *24 PASS, 0 FAIL* | `zizmor.yml`, job `audit` (new in v2026.11.4) |
| `scripts/promotion-targets.test.mjs` | *11 PASS, 0 FAIL* (8 until v2026.12.1, 7 on 14 Nov) | `zizmor.yml`, job `audit` (new in v2026.11.4) |
| `scripts/keycloak-restrict-rba-client.test.mjs` | *22 PASS, 0 FAIL* | `zizmor.yml`, job `audit` (new in v2026.11.5) |
| `scripts/keycloak-add-brp-raadpleger.test.mjs` | *12 PASS, 0 FAIL* | `zizmor.yml`, job `audit` (new in v2026.11.5) |

See [CI/CD](../cicd.md).

**History, 9 October: v2026.10.1 edited five workflows and added none** —
`git diff --name-status 0625d48 ebec288 -- .github/` listed only
modifications — and no unit-test step changed:

- `zizmor.yml` gained two jobs, **`lockfile-review`** and
  `lockfile-review-comment`. The first runs `scripts/lockfile-diff.test.mjs`
  and then compares `package-lock.json` with the base branch; the second
  posts the result as a pull-request comment. That test file was then the
  one test in the repository outside the five workspaces' runners.
- The three acc site workflows — frontend, pa-demo, public-site — added
  `package-lock.json` and `package.json` to their path filters, as the
  backend's already had, so a lockfile-only change is built and tested.
- `azure-pa-demo-acc.yml` bounds *Install Playwright browser* with
  `timeout-minutes: 10`, after an unanswering Ubuntu mirror hung the step
  for over ten minutes on 7 October. The E2E step itself is unchanged.
- `sbom.yml` gained the release-pull-request `--check` — which, as the
  warning above explains, could not yet fail in CI.

Re-read at `ae06c9e` on 30 September against `2443adc`, the last full
reading before that: no workflow was added or removed, and **no test step
changed**. What did change then is a
`node scripts/check-og.mjs acceptance|production` check of the built
link-preview tags inside the build step of the four frontend and public-site
deploy workflows, and Node 24.22.1 in `dependency-audit.yml` and `sbom.yml`.

The sixteen are an acc/prod pair per deployable package, the supply-chain
`audit` gate, the Semgrep `scan` job added in v2026.09.7, the promotion
orchestrator added since v2026.09.9, two added in v2026.09.12 — a daily
dependency audit and a release SBOM — the quarterly dependency review
added in v2026.10.2, the daily upstream-certificate check added in
v2026.11.3 and the daily `security.txt` check added in v2026.12.1:

| Workflow | Lint | Type-check | **Tests** | E2E | Perf budget | Build | Deploys? |
|---|:---:|:---:|:---:|:---:|:---:|:---:|---|
| `azure-backend-acc.yml` / `-prod.yml` | ✅ + OpenAPI (`lint:openapi`) | – | **✅**, with the conformance-coverage check | – | – | ✅ | Yes — over OIDC since v2026.09.10, then a liveness check and a check that `/v1/health` reports the deployed commit; the acc workflow skips all three on a pull request |
| `azure-frontend-acc.yml` / `-prod.yml` | ✅ | – | **✅ ×2** — pa-cockpit, then frontend | – | **✅** | ✅ | Yes |
| `azure-pa-demo-acc.yml` / `-prod.yml` | ✅ | ✅ | **✅** | **✅ (acc only)** | – | ✅ | Yes |
| `azure-publicsite-acc.yml` / `-prod.yml` | ✅ | ✅ | **✅** | – | – | ✅ | Yes |
| `promote-to-production.yml` | – | – | – | – | – | – | Orchestrates the four `-prod` workflows in order |
| `zizmor.yml` | – | – | – | – | – | – | No — the required `audit` gate, which since v2026.09.12 also checks that the lockfile matches `package.json` and since v2026.10.2 verifies registry signatures, and which runs the stylelint and promotion-targets script tests and the three Keycloak script tests (`keycloak-add-lde-clients`, `keycloak-restrict-rba-client`, `keycloak-add-brp-raadpleger`); and `lockfile-review`, required on `acc`, which runs `lockfile-diff.test.mjs`, `dependency-gate.test.mjs` and the register check first |
| `semgrep.yml` | – | – | – | – | – | – | No — `scan`, required on `acc` and, since the end of September, on `main` |
| `dependency-audit.yml` | – | – | – | – | – | – | No — a daily scheduled audit of the dependency tree; with `dependency-review`, `upstream-certs` and `security-txt`, one of the four checks here that run on a clock rather than a commit; runs `cooldown-proof.test.mjs` and the npm cooldown proof first (since v2026.11.7), then `audit-tree.test.mjs` (since v2026.12.1) |
| `dependency-review.yml` | – | – | – | – | – | – | No — the quarterly maintenance review of every direct dependency, which opens an issue; runs `dependency-review.test.mjs` first. New in v2026.10.2 |
| `sbom.yml` | – | – | – | – | – | – | No — tests the generator (`write-sbom.test.mjs`), checks the **committed** release SBOM, then generates and uploads it on a push to `main` |
| `upstream-certs.yml` | – | – | – | – | – | – | No — the daily check of each upstream's TLS certificate, which opens, updates or closes a tracking issue; runs `check-upstream-certs.test.mjs` first. New in v2026.11.3 |
| `security-txt.yml` | – | – | – | – | – | – | No — the daily check of the platform VM's `security.txt` files, which opens, updates or closes a tracking issue; runs `check-security-txt.test.mjs` first. New in v2026.12.1 |

None of the five workflows added since v2026.09.12 — `dependency-audit`,
`sbom`, `dependency-review`, `upstream-certs` and `security-txt` — is a
required check: the first three in the rules as read on 11 October, and
neither `upstream-certs` nor `security-txt` is
among the checks the `acc` ruleset requires (see
[What actually gates a merge](#what-actually-gates-a-merge)).

**The backend's contract is now linted before its tests run.** Both backend
workflows gained a *Lint the OpenAPI document* step in v2026.09.12, placed
before *Unit tests* so a document that breaks the NL API Design Rules ruleset
fails fast and names the rule. The checks that the document matches the routes
actually served, and that every documented operation's response was compared
against its schema, are not separate steps: they are
`src/openapi/coverage.test.ts` and the conformance-coverage script that the
backend's ordinary `npm test` runs after Jest — see
[Backend suite](backend.md).

!!! note "The four `-prod.yml` workflows no longer trigger themselves"
    Read at `86af73e` and still so at `2443adc`: all four declare `on: workflow_call` and
    `workflow_dispatch` **only**. A push to `main` no longer starts them — it
    starts `promote-to-production.yml`, which decides what changed and calls
    them in order, backend first so the three sites never deploy against a
    backend that has not been promoted yet. The test steps inside each of them
    are unchanged; what moved is who invokes them. See [CI/CD](../cicd.md).

**Every deployable package has had a real CI test step since 20 August 2026** —
a failing test fails the pipeline in all eight Azure workflows. Public-site had
one already. Backend CI runs Jest alongside its existing lint step; frontend CI
before that ran neither lint nor test, going straight from `npm ci` to
`vite build`.

**`@ronl/pa-cockpit` was the package that phrasing missed.** It is a library
with no deploy workflow of its own, so until v2026.09.6 nothing triggered its
suite and **its tests ran nowhere in CI** — a suite third in size only to the
backend's and the frontend's (515 tests on 11 October), covered locally and
only locally. Both frontend
workflows now run it, as a step placed *before* the frontend's own, because the
frontend imports it: there is no point testing the consumer while the library
is broken. The pa-demo workflows consume the cockpit too, and watch
`packages/pa-cockpit/**` in their path filters, but run only pa-demo's own
suite.

**The backend suite now runs before a merge, not only after one.** Both backend
workflows triggered on `push` alone, so a backend pull request reached `acc`
with `audit` as its only check and the backend suite ran retrospectively —
including, after v2026.09.6, the per-file branch floor it carries. A
`pull_request` trigger on `azure-backend-acc.yml` closed that in v2026.09.7
(issue #87), and both path filters gained `package-lock.json` and
`package.json`, so a lockfile-only change — Renovate's above all — is
no longer built and tested by nothing. A concurrency group keyed on the
pull-request number keeps a twice-pushed branch from running the suite twice. It
paid for
itself immediately: an `axios` 1.18 security bump broke the backend build *on
the pull request*, 1859 tests passing and one suite failing to compile against a
widened header type. `azure-backend-prod.yml` has no `pull_request` trigger,
deliberately — `main` is promoted from `acc`, where that same suite has already
run.

### What actually gates a merge

**This changed on 19 September 2026, and the two branches are deliberately
different.** Read from the repository rulesets
(`gh api repos/sgort/ronl-business-api/rulesets`) on 20 September 2026, not
re-read on 24, 26 or 28 September, **re-read on 30 September**, not re-read
on 3 October, and **re-read on 9 and 11 October** as the rules in force per
branch (`gh api repos/sgort/ronl-business-api/rules/branches/<branch>`) — a
gating claim is only as current as the last time somebody ran that command:

| Branch | Ruleset | Required status checks |
|---|---|---|
| `acc` | *acc supply-chain gate* | `audit`, `scan`, `build`, `Build and Deploy ACC Frontend`, `Build and Deploy ACC PA Demo`, `Build and Deploy ACC Public Site`, **`lockfile-review`** |
| `main` | *main promotion gate* | `audit`, `scan` |

**Unchanged on 11 October.** `acc` has also required `lockfile-review`,
the job v2026.10.1 added to `zizmor.yml`, since that release; its other six
checks are unchanged since 20 September. **`main` requires `scan` as well
as `audit`** since the end of September, where the 20 September reading had
`audit` alone. v2026.10.2 added no required check, but it widened one:
`audit` now also verifies registry signatures, so that verification gates
every pull request to either branch. Re-checked on 11 October, both rulesets
are active and neither branch carries classic branch protection —
`gh api repos/sgort/ronl-business-api/branches/<branch>/protection`
answers *Branch not protected* for both, as on 30 September — so the
rulesets are the whole of the gate.

So on `acc` a red suite now **does** block the merge. `build` is
`azure-backend-acc.yml`'s build job, which runs the backend's `npm test`; the
three `Build and Deploy ACC …` contexts are the frontend, pa-demo and
public-site deploy jobs, each of which runs its package's suite — and the
frontend's runs `@ronl/pa-cockpit`'s first. Between them, every one of the five
suites is now a required check on `acc`. `scan` — Semgrep — became required in
the same change; test files remain excluded from its Code scanning, a fixture
credential not being a leaked one. Both rulesets also forbid deletion and
non-fast-forward pushes, and require a pull request to change the branch at
all — merged with a merge commit, the only method either allows, and with no
approving review required.

!!! note "`main` requiring no suite is not an oversight"
    **No production workflow has a `pull_request` trigger.** A check that never
    runs on the pull request cannot be required of it: adding one would block
    every promotion forever. `main` is promoted from `acc`, where those same
    suites have already run and now also gate. `audit` and `scan` are the two
    workflows that do trigger on any pull request, which is what makes them
    requirable there — and both now are.

    This is now doubly true. Read at `86af73e`, at `2443adc` and again at `ae06c9e`, the four `-prod.yml` files have
    no `push` trigger either — they are `workflow_call` and `workflow_dispatch`
    only, invoked by `promote-to-production.yml`. Through v2026.09.9 they fired
    on `push` to `main`, which is what this note used to say.

!!! warning "This page said the opposite until 20 September 2026"
    Through v2026.09.7 these pages stated that `audit` was the only required
    check on **both** branches and that "a suite that runs is not a suite that
    gates". That was true when written and is now false for `acc`. The claim
    outlived the ruleset by a day; a gating claim is only as current as the last
    time somebody read the rulesets, which is why the command to do so is quoted
    above rather than described.

**`azure-pa-demo-acc.yml` is the only workflow that runs an end-to-end suite** —
the first Playwright in CI anywhere in this repository. See
[PA-demo suite](pa-demo.md#the-playwright-suite).

**The backend workflows deploy too, since v2026.09.10.** Until then they ended
at *Create deployment zip* → *Upload deployment artifact*, and the artifact
was deployed separately, from a developer machine — which is what this
paragraph still said through the 28 September pass, although the change
(`e3c7dd6`, 20 September) was already in the `2443adc` reading above. They now
log in to Azure over OIDC, run `az webapp deploy`, poll `/v1/health/live` for
liveness, and then fail the job unless `/v1/health` reports the commit that was
just deployed as its `build.sha` — a liveness check alone passes against the
previous build while Azure starts the new one. On `azure-backend-acc.yml` all
of that is skipped on a pull request, so `build` can stay a required check
without a pull request shipping anything. See
[CI/CD](../cicd.md) and the [supply-chain gate](../../../contributing/supply-chain.md).

**The coverage gap closed differently from the test gap.** Gating on coverage
while it was still climbing was judged theatre — the same call the
[Linked Data Explorer](../../../linked-data-explorer/developer/testing.md#ci-the-test-gate)
made and has since reversed for the same reason — so there is still no coverage
job in any workflow, and there does not need to be.

It closed from the other direction rather than by adding a coverage job. Since
v2026.09.6 the per-file branch floor lives in the five runner configs and
`npm test` already runs with coverage, so coverage is checked wherever the
suites run — in CI and on a developer's machine, by the same command, with no
separate step to keep in step.

---

## Roadmap

**E2E CI wiring is done for two of the three Playwright suites.** The
[PA-demo suite](pa-demo.md#the-playwright-suite) runs as a blocking step of
`azure-pa-demo-acc.yml`, which was possible because that demo needs no backend,
database or Keycloak. Since v2026.12.2 the frontend suite runs as the required
`E2E` check on every pull request into `acc`: `e2e.yml` starts Keycloak,
Operaton, the LDE backend, Postgres, Redis and RBA's backend and frontend on
the runner, fresh for every run — see [CI/CD →
`E2E`](../cicd.md#e2e-the-frontend-suite-on-every-pull-request-into-acc).

The public-site suite still runs locally only. It has no blocker and is the
obvious next candidate: it already declares its own
`webServer` and needs only the backend. One thing to settle first: on
3 and 9 October and again on 14 November its two search-journey tests timed
out under six parallel workers and passed serially (see [E2E & live smoke](e2e.md#public-site-playwright-suite)),
so the 10-second wait for the filter checkbox is the first thing a CI run
would test.

The Node v24-on-Windows exit crash that used to be listed here as a third
blocker is **fixed**, and `e2e/global-setup.ts` records how: `AbortSignal.timeout()`
left its internal timer uncleaned before the fetch settled, tripping a libuv
`UV_HANDLE_CLOSING` assertion on process exit. A manually managed
`AbortController` with an explicit `clearTimeout` replaced it.

**One board has no end-to-end coverage.** [Woo-dashboard](dashboards/woo-dashboard.md)
is well covered by unit tests and has no Playwright spec at all. That is a gap
rather than a decision — the PA cockpit work showed exactly which class of
defect unit tests cannot see, and the Woo-dashboard has the same shape.

The [Infra-board](dashboards/infra-board.md) **was** in that sentence and should
not have been: two specs driving it landed on 24 August 2026, and this roadmap
item kept naming it through two subsequent syncs. E2E coverage per board is now
tabulated on [E2E & live smoke](e2e.md#coverage-per-board), which is the place
to check it rather than this paragraph.

**Doccle has no live-tested results yet.** `test-doccle-live.sh` exists and is
ready to run, but every run so far has been in `DOCCLE_STUB_MODE=true` — see
[Doccle — Live Testing](doccle-live-testing.md).

**Branch-coverage depth** is the natural next target across the frontend and
public site: defensive guards and catch-block edges inside already-tested
files, not new files to reach. The two frontend files v2026.10.0 left below
85% branches — `BesluitOverzichtSection.tsx` at 80.43% and `phaseSet.ts` at
83.33% — are still the only two in the repository on 14 November, and the
nearest such targets.

**Deliberately out of scope for now:** visual regression and screenshot
diffing, a cross-browser matrix (Chromium only in both Playwright suites), and
parallel or sharded E2E execution tuning — none are blockers at current suite
size.
