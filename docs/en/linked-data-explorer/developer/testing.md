---
component: Linked Data Explorer
---

# Testing

The Linked Data Explorer is an npm-workspaces monorepo, and its three tested
packages use two runners: the Express/TypeScript backend runs on **Jest**, the
Vite/React frontend and the [DSO map site](dso-quality-map.md) on **Vitest**. The
first two suites were built from zero in v2026.07.0, the map site's came with the
site in v2026.12.0. Before v2026.07.0 the repository had no test files at all and `npm test` exited 1 with
*"No tests found"*.

Since v2026.12.4 a fourth workspace, `packages/e2e`, holds **Playwright browser journeys** that run against the built frontend and backend; `npm test` does not run them. See [End-to-end journeys](#end-to-end-journeys).

!!! info "Figures on this page are measured, not estimated"
    The headline counts, the coverage totals, the runner times and the script
    harness counts below were produced by running the suites against **v2026.12.8**
    on **25 December 2026**, on a Windows workstation, in a checkout whose suites are
    identical to `main` (`34e7ce7`). The run used **Node 24.23.0**, the version
    `.nvmrc` names.

    The backend and DSO map site figures are from `npm test` at the root, which runs
    the packages one after the other, with coverage and each runner's default
    parallelism inside the package. The frontend's are from its own
    `npm test -w packages/frontend`, run alone. In the root run one frontend test,
    `config.readers.test.ts` *./App.tsx imports without throwing*, timed out at 30 s;
    run alone, the file passed 24 of 24. The CI-only script harnesses and
    `check-rip-bpmn` ran on an export of `main` the same day. The browser journeys
    were not run locally: their figures are from CI, see
    [End-to-end journeys](#end-to-end-journeys).

    The backend's per-area table further down is of v2026.12.7, 19 December 2026. The frontend's is of
    **v2026.12.3**, 12 December 2026. The per-file coverage figures, where they name a
    date, are of that date and were not read again.

**At a glance:** 201 test files · **4262 tests**, all passing · backend 98.48%
statements, frontend 95.87%, DSO map site 97.92% · and, in CI, 20 browser journeys
in 13 files, all passing.

| Package | Runner | Files | Tests | Runner time | Statements | Branches | Functions | Lines |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `packages/backend` | Jest + ts-jest | 95 | 2523 | 62.4 s | 98.48% | 92.53% | 98.19% | 99.02% |
| `packages/frontend` | Vitest + RTL | 98 | 1677 | 52.88 s | 95.87% | 93.02% | 94.41% | 96.90% |
| `packages/dso-map-site` | Vitest | 8 | 62 | 32.24 s | 97.92% | 93.43% | 98.24% | 98.15% |
| `packages/e2e` | Playwright (Chromium) | 13 | 20 | 19.6 s (CI, 25 December) | – | – | – | – |

The frontend's `npm test` runs two Node harnesses before Vitest,
`scripts/runtime-config.app.test.mjs` (10 checks) and `scripts/serve.test.mjs`
(74 checks); both passed, and neither is in the 1677. The 1677 are from the
package's own run; the root run had one timeout under load, see
[When the frontend suite fails only in parallel](#when-the-frontend-suite-fails-only-in-parallel).

`packages/ropa-site` has no `package.json` and is not an npm workspace member, so
`npm test` never reaches it. `packages/e2e` is a workspace but defines no `test`
script, so `npm test` skips it too. Thirteen further test files live in `scripts/`,
outside the packages and outside the total above — see
[Script harnesses outside `npm test`](#script-harnesses-outside-npm-test).

**Against v2026.12.7 that is the same 201 files and 21 more tests**: 19 in the backend
and 2 in the frontend. `e2e-fixtures.test.ts` gained 1, the manifest listing all twelve
RIP phases with every form and document their models name, and
`example-fixture-parity.test.ts` went from 11 to 29, two cases for each of the nine RIP
bundles newly mirrored. In the frontend, `ChainComposer.test.tsx` gained the Cockpit link
that follows `operatonUrl`, and `config.readers.test.ts` a case for `ChainComposer.tsx`,
now on its list of readers (24). The coverage of all three packages reads as at v2026.12.7.

**Against v2026.12.6, v2026.12.7 had 1 more file and 21 more tests**, all in the backend.
New is `services/triplydb.replaceGraph.test.ts` (19): a republished service replaces its
earlier graph, and the earlier graph stays when anything fails before the new one is in.
`example-fixture-parity.test.ts` went from 9 to 11 for the mirrored R2.4 bundle. The
backend's statements moved 98.60% → **98.48%**, branches 93.04% → **92.53%**, functions
98.27% → **98.19%** and lines 99.16% → **99.02%**. The frontend and the DSO map site had
the same tests and the same coverage.

**Against v2026.12.3, v2026.12.6 had 10 more files and 182 more tests**, for v2026.12.4,
v2026.12.5 and v2026.12.6 together.

- **Backend, +5 files and +103 tests.** New: `openapi/servers.test.ts` (14), the
  server each OpenAPI document lists — `PUBLIC_URL`, the forwarded protocol and
  `Host`, and a malformed `Host` never echoed; `utils/triplydbAssets.test.ts` (15),
  the assets URL on the configured TriplyDB; `db/migrateOrExit.test.ts` (6), the
  logged and masked stop when migrations fail
  ([#422](https://github.com/open-regels/linked-data-explorer/issues/422)); and `routes/triplydb.read-target.test.ts` (3) and
  `routes/triplydb.readTarget.routes.test.ts` (3), the read target and its root-page
  entry ([#335](https://github.com/open-regels/linked-data-explorer/issues/335),
  [#444](https://github.com/open-regels/linked-data-explorer/issues/444)). Those
  are 41; the other 62 are growth in existing files, which the 17 December run did not
  split per file. Statements moved 98.57% → **98.60%**, branches 92.53% → **93.04%**,
  functions 98.46% → **98.27%**, lines 99.15% → **99.16%**, over 81 instrumented files.
- **Frontend, +5 files and +79 tests.** New: `src/config.readers.test.ts` (23), every
  reader imported with no `config.js` present; `src/readTarget.test.ts` (12), the read
  target and every way it can fail; `src/config.test.ts` (8), `getConfig()` and the
  not-configured message; `src/startApp.test.tsx` (6), the start-up gate; and
  `vite/renamedSettings.test.ts` (3), the refusal of `VITE_API_BASE_URL`. Those are 52;
  the other 27 are growth in existing files, not split per file. Statements moved
  95.76% → **95.87%**, branches 92.98% → **93.02%**, functions 94.22% → **94.41%**,
  lines 96.79% → **96.90%**.
- **DSO map site: no test file changed**, and its coverage is unchanged.
- **Browser journeys: 13 files and 20 tests**, all new; see
  [End-to-end journeys](#end-to-end-journeys).

**v2026.12.3 added 2 files and 40 tests** against v2026.12.2.

- **Backend, +2 files (3 new, 1 removed) and +30 tests.** New: `services/e2eFixtures.sync.test.ts`
  (23), the check that keeps ACC's engine in step with `e2e-fixtures/`: decisions
  before processes, one unit at a time, what counts as in step, the engine
  mismatch and the problem lines; `services/e2eFixtures.units.test.ts` (20), the
  units and their fingerprints; and `services/processBundleDeploy.test.ts` (4), the
  bundle deploy the route and the sync share
  ([#414](https://github.com/open-regels/linked-data-explorer/pull/414)). Grown:
  `services/operaton.service.test.ts` +8 (now 90), the three engine reads the sync
  uses; `utils/config.test.ts` +4 (now 55), `E2E_FIXTURES_SYNC` and
  `E2E_FIXTURES_ROOT`; `routes/health.routes.test.ts` +2 (now 23), `e2eFixtures`
  on `/v1/health` without changing its status; `routes/dmn.testdeploy.routes.test.ts`
  +2 (now 19), the cap of 25 decisions; `middleware/auth.middleware.test.ts` +1
  (now 19), a JWKS rate limit answering `401`, not `503`; and
  `services/testDeploy.service.test.ts` +1 (now 24), a repeated key looked up once
  ([#358](https://github.com/open-regels/linked-data-explorer/issues/358)).
  `routes/edocs.routes.test.ts` keeps its 13. Removed:
  `services/externalTaskWorker.service.test.ts`, with its 35 tests, together with the
  worker ([#372](https://github.com/open-regels/linked-data-explorer/issues/372)).
  Statements moved 98.53% → **98.57%**, branches 92.57% → **92.53%**, functions
  98.12% → **98.46%**, lines 99.17% → **99.15%**, over 76 measured files.
- **Frontend, +10 tests, in no new file.**
  `BpmnModeler/ronlModdleDescriptor.test.ts` +8 (now 19): the four linked-document
  attributes registered on a user task, and the RIP models R2.1 to R2.4 round-tripped
  with every one of them intact; `services/bpmnService.test.ts` +2 (now 28): a
  refused save restores the cached copy, or leaves none behind. `PhaseMarkerSelector.test.tsx`
  (12), `BpmnCanvas.test.tsx` (76) and `FormTemplateSelector.test.tsx` (7) changed
  their expected labels to the English ones, with no change in count
  ([#300](https://github.com/open-regels/linked-data-explorer/issues/300)).
  Statements moved 95.75% → **95.76%**, branches 93.00% → **92.98%**, functions
  94.21% → **94.22%**, lines 96.78% → **96.79%**.
- **DSO map site: no test file changed**, and its coverage is unchanged.

**Against v2026.12.1, v2026.12.2 added 6 tests, in no new file.**

- **Backend, +5 tests.** `services/dso.service.test.ts` +5 (now 103): the DMN download
  names the output of a single-output table after its decision's FEEL-safe result
  variable, leaves a named output and a table with several outputs alone, and makes a
  RuleArts DMN 1.1 export evaluable while keeping it DMN 1.1
  ([#404](https://github.com/open-regels/linked-data-explorer/pull/404)). Branches moved
  92.55% → **92.57%** and functions 98.11% → **98.12%**.
- **DSO map site, +1 test.** `app.test.ts` +1 (now 21): the header's contact address,
  also when there are no data ([#410](https://github.com/open-regels/linked-data-explorer/pull/410)).
- **Frontend: no test file changed.**

**Against v2026.11.4, v2026.12.0 and v2026.12.1 added 17 files and 294 tests**, for v2026.12.0 and
v2026.12.1 together. Nearly all of it is the DSO quality map.

- **Backend, +8 files and +215 tests.** New: `services/mapCell.service.test.ts`
  (48), the state of every map cell; `services/dsoMap.service.test.ts` (28), the
  batch: matching, resuming and failing; `routes/dsoMap.public.routes.test.ts` (26)
  and `routes/dsoMap.routes.test.ts` (17); `utils/dsoMapConfig.test.ts` (22);
  `services/dsoMap.store.test.ts` (19); `utils/dsoPace.test.ts` (17), the pace and
  the pause on a `429`; and `services/dsoMap.timer.test.ts` (11), when the nightly
  run starts. Grown: `utils/config.test.ts` +7 (now 51),
  `services/dso.service.test.ts` +6 (now 98) with the DMN prefixes,
  `routes/registry.test.ts` +4 (now 52), `middleware/auth.middleware.test.ts` +3
  (now 18), `utils/publicPaths.test.ts` +3 (now 18), `routes/write-auth.test.ts` +2
  (now 32), `db/migrate.test.ts` +1 (now 13) and `utils/etag.test.ts` +1 (now 15).
  Statements moved 98.38% → **98.53%**, branches 91.99% → **92.55%**, functions
  97.67% → **98.11%**, lines 99.07% → **99.17%**.
- **Frontend, +1 file and +18 tests.** `utils/dsoDeepLink.test.ts` (12) is new;
  `App.test.tsx` +4 (now 40) and `DsoExplorer.test.tsx` +2 (now 90) cover opening
  the Explorer from a link. Against the 22 November figures, statements moved
  95.72% → **95.75%**, branches 92.94% → **93.00%**, functions 94.18% → **94.21%**
  and lines 96.76% → **96.78%**.
- **DSO map site, 8 files and 61 tests**, all new: see
  [DSO map site suite](#dso-map-site-suite-vitest).

**v2026.11.4 changed no test file in either package**: the same 171 files and 3698
tests as v2026.11.3.

**v2026.11.3 added 1 file and 35 tests**: sign-in
and publishing hardened ([#332](https://github.com/open-regels/linked-data-explorer/issues/332),
[#336](https://github.com/open-regels/linked-data-explorer/issues/336)) and the
`dct:requires` follow-ups.

- **Backend, +1 file and +32 tests.** `routes/triplydb.publish.transport.test.ts`
  (2) is new: a real Axios error carries the token through the TriplyDB service
  and the publish route, and the token reaches no answer and no log line.
  `services/triplydb.service.test.ts` +7 (now 58) covers why publishing is off
  and TriplyDB's failure reason; `routes/triplydb.routes.test.ts` +2 (now 87) a
  failed logo logged with its reason and the `503` for a configuration that
  cannot be built. `middleware/auth.middleware.test.ts` +4 (now 15) refuses an ID
  token and a token without `typ`, and pins `503 AUTH_UNAVAILABLE` against a
  `401` for an unknown key; `utils/config.test.ts` +4 (now 44) the production
  default for `AUTH_CLIENTS` and the trailing slash on `TRIPLYDB_BASE_URL`;
  `routes/write-auth.test.ts` +2 (now 30) two more `/api` aliases; and
  `routes/dmn.testdeploy.routes.test.ts` +1 (now 17) that a refused test deploy
  spends no slot. `services/sparql.service.test.ts` +6 (now 75) pins the title
  preference and the requirements query running alongside the vendor counts,
  and `services/shacl-validation.service.test.ts` +4 (now 56) the `dct:requires`
  warning and the cases that stay errors. `middleware/auth.middleware.ts` gained
  eleven branches, all covered, and reads 87.50% of 40;
  `services/sparql.service.ts` gained seven, all covered, and reads 86.40% of
  103. Statements held at **98.38%**, branches moved 92.00% → **91.99%**,
  functions 97.65% → **97.67%**, lines 99.06% → **99.07%**. Since the new
  branches in those two files are all covered, the 0.01-point fall in branches
  comes from other files the release touched; the v2026.11.2 measurement kept no
  per-file figures for them, so it cannot be pinned to one.
- **Frontend, no new file and +3 tests.** `ServiceLinks/ServiceLinks.test.tsx`
  +2 (now 11) names a linked service by the fragment of a hash IRI, and ignores
  an empty fragment; `services/auth.test.ts` +1 (now 25) pins that a late report
  from this tab's own popup starts no second session check. `services/auth.ts`
  reads 94.44% of 36 branches, and `BpmnModeler/BpmnCanvas.tsx`, whose deploy
  state v2026.11.3 types rather than casts, counts two more branches, one of them
  covered: 84.27% of 248. Statements moved 95.71% → **95.72%**, branches 92.95% →
  **92.94%**, functions held at **94.18%** and lines at **96.76%**.

These deltas compare the per-file counts of the 22 November run with those this
page gave at v2026.11.2. Where the page gave none, the earlier count is the new
one less the cases the diff adds; the per-file changes sum to the change in each
package's total.

**v2026.11.2 added 9 files and 200 tests**: the
sign-in for state-changing routes ([#163](https://github.com/open-regels/linked-data-explorer/issues/163)) and publishing to
TriplyDB through the backend.

- **Backend, +4 files and +99 tests.** Four files are new:
  `middleware/auth.middleware.test.ts` (11), the token check — `401` without a
  token or with a bad one, `403` without `lde-author`, and the optional variant;
  `routes/write-auth.test.ts` (28), every closed route answering `401` on every
  mount while reads, validation and chain execution stay open;
  `routes/dmn.testdeploy.routes.test.ts` (16), the anonymous test deploy on
  `POST /v1/dmns/deploy`; and `services/testDeploy.service.test.ts` (23), the key
  check, the rate limit, the client address and the hourly sweep.
  `routes/triplydb.routes.test.ts` +23 (now 85) and
  `services/triplydb.service.test.ts` +14 (now 51) cover publishing with the
  server's token, `utils/config.test.ts` +8 (now 40) the Keycloak, test-deploy and
  publishing settings, and `services/operaton.service.test.ts` +6 (now 82)
  deploying and evaluating under a tenant, a key's tenants, and listing and
  cascade-deleting deployments. `routes/edocs.routes.test.ts` lost 30 (now 13)
  with the three removed routes. `services/testDeploy.service.ts` reads 88.88% of
  27 branches and `middleware/auth.middleware.ts` 82.75% of 29. Statements moved
  98.43% → **98.38%**, branches 92.29% → **92.00%**, functions 97.83% →
  **97.65%**, lines 99.16% → **99.06%**.
- **Frontend, +5 files and +101 tests.** New: `services/auth.test.ts` (24), the
  keycloak-js wrapper — popup sign-in and sign-out, the silent session check,
  the token refresh and its fallbacks — with `common/SignInMenu.test.tsx` (6),
  `common/LockedAction.test.tsx` (4), `common/LocalOnly.test.tsx` (4) and
  `utils/authProblem.test.ts` (3). Signed-out saves grew the storage services:
  `bpmnService.test.ts` +10 (now 26), `documentService.test.ts` +9 (now 18),
  `formService.test.ts` +9 (now 17) and `ropaService.test.ts` +4 (now 15). Locked
  actions and local-only items grew `ProcessList.test.tsx`, `FormList.test.tsx`
  and `DocumentList.test.tsx` by 4 each (now 17, 25 and 28),
  `BpmnCanvas.test.tsx` by 4 (now 76), `ChainConfig.test.tsx` and `App.test.tsx`
  by 3 each (now 31 and 36), `RopaList.test.tsx` by 2 (now 10) and
  `RopaRecordEditor.test.tsx` by 1 (now 29); `vite/cspPlugin.test.ts` +3 (now 12)
  pins the Keycloak sources in the policy. `services/auth.ts` reads 94.11% of 34
  branches and `common/LockedAction.tsx` 83.33% of 6. Statements moved 95.58% →
  **95.71%**, branches 92.76% → **92.95%**, functions 93.64% → **94.18%**, lines
  96.65% → **96.76%**.

These deltas compare the runners' JSON reports of 7 November and of 12 November
test file by test file.

**v2026.10.3 to v2026.11.1 added 3 files and 45 tests**, over three releases.
v2026.10.3 changed no test; the growth follows v2026.11.0's service links and
v2026.11.1's Operaton login.

- **Backend, +2 files and +33 tests.** `utils/engine-segment.test.ts` (8) and
  `utils/operaton-auth.test.ts` (5) are new: path values encoded for the engine,
  with `.` and `..` refused, and credentials sent only when both are set.
  `utils/config.test.ts` +5 (now 32) pins that ACC and production refuse to
  start without the Operaton login while local development does not.
  `src/services` grew by 13, across `operaton.service.test.ts` (now 76),
  `sparql.service.test.ts` (now 69) and `externalTaskWorker.service.test.ts`
  (now 35): basic auth on every call, encoded path values, and the
  `dct:requires` query and how its pairs attach to DMNs. `src/routes` grew by 2,
  one each in `dmn.routes.test.ts` (now 115), the contract test for
  `GET /v1/dmns` carrying both lists, and `health.routes.test.ts` (now 21), the
  health probe's login. The two new utilities read 100% of their branches, and
  `services/sparql.service.ts` went from 82.85% of 70 branches to **85.41% of
  96**. Statements moved 98.39% → **98.43%**, branches 92.23% → **92.29%**,
  functions 97.60% → **97.83%**, lines 99.10% → **99.16%**.
- **Frontend, +1 file and +12 tests.** `ServiceLinks/ServiceLinks.test.tsx` (9)
  is new, for the component and its naming helper; `ChainBuilder` grew by 2,
  one each in `ChainComposer.test.tsx` (now 24) and `DmnList.test.tsx` (now 19),
  and `BpmnModeler/DmnTemplateSelector.test.tsx` by 1 (now 8) — the service
  links on each card that shows them. `ServiceLinks.tsx` and
  `serviceLinkName.ts` read 100% of their branches. Statements moved 95.57% →
  **95.58%**, branches 92.71% → **92.76%**, functions 93.62% → **93.64%**, lines
  96.64% → **96.65%**.

The per-area deltas compare the runner's JSON reports of 10 October and of
7 November. Where an area's growth is split between files above, the split is
read from the diff, which adds one test to each file named.

**v2026.10.2 added 8 files and 184 tests**, all eight files in the
frontend. It was the release of the Modeler's phase editor, and most of the
growth follows it.

- **Backend, no new file and +24 tests**, all in five existing files.
  `services/assets.service.test.ts` +8 (now 31) and `routes/assets.routes.test.ts`
  +3 (now 85) pin one stored process per organisation and process id: the
  `409 PROCESS_ID_TAKEN` refusal, a save that loses a race against the unique
  index, the exempt E2E and placeholder rows, the deploy stamp keyed by
  organisation, and the `?organization=` scope. `db/migrate.test.ts` +5 (now 12)
  covers the start-up deduplication, the archive table it writes to and the
  unique index; `example-fixture-parity.test.ts` +5 (now 9) the Heusden bundles
  and the authored-copy rule; and `besluitvorming-gedelegeerd-bundle.test.ts`
  +3 (now 20) the bestuur besluit document. `services/assets.service.ts` went
  from 98.68% of 76 branches to 96.07% of 102, and `db/migrate.ts` from one
  branch to four, all of them covered. Statements moved 98.42% → **98.39%**,
  branches 92.25% → **92.23%**, functions 97.57% → **97.60%**, lines 99.09% →
  **99.10%**.
- **Frontend, +8 files and +160 tests.** Six of the new files are the phase
  editor: `utils/phases/assignPhases.test.ts` (20), which includes parity with
  the RONL Business API on its declared-phase examples, `phaseCommands.test.ts`
  (16), `phaseSet.test.ts` (12) and `phaseChecks.test.ts` (11), and
  `BpmnModeler/ProcessPhasesEditor.test.tsx` (24) and
  `PhaseMarkerSelector.test.tsx` (12). The other two are
  `utils/processIdentity.test.ts` (13), for renaming the process id of an
  import, and `utils/ropaGrouping.test.ts` (9), for nesting RoPA records under
  the shell that calls them. Growth in seven existing files:
  `BpmnModeler/BpmnCanvas.test.tsx` +12 (now 72), for the phase panel, the
  badges and the deploy dialog's phase findings;
  `BpmnModeler/ronlModdleDescriptor.test.ts` +9 (now 11), for the phase
  attributes and their round trip; `DocumentComposer/defaultTemplates.test.ts`
  +8 (now 55), for the bestuur besluit template;
  `BpmnModeler/BpmnModeler.test.tsx` +5 (now 55), for a process id the
  organisation already uses; `services/bpmnService.test.ts` +4 (now 16);
  `BpmnModeler/FormTemplateSelector.test.tsx` +3 (now 7), for the binding on
  the confirmation card; and `RopaEditor/RopaList.test.tsx` +2 (now 8).
  Statements moved 95.36% → **95.57%**, branches 92.92% → **92.71%**, functions
  93.22% → **93.62%**, lines 96.40% → **96.64%**.

v2026.10.2's per-file deltas are the difference between two runner reports — the
Jest and Vitest JSON reports of the 6 October run at v2026.10.1 and of the
10 October run — compared test by test, not inferred from the diff.

**v2026.10.1 added 4 files and 111 tests**, two files in each package. It was
the `/v2/norms` release. The backend gained `routes/norms.v2.routes.test.ts`
(35) — defaults, parameter validation, caching and conditional requests,
failures, and every status checked against the `/v2` OpenAPI document — and
`utils/amsterdamDate.test.ts` (23), and 43 tests in eleven existing files; its
three new source files read 100% on all four metrics. The frontend gained
`utils/deployBundle.test.ts` (5), for the lookups both deploy handlers share,
`BpmnModeler/ronlModdleDescriptor.test.ts` (2), and three tests in two
existing files. Backend branches moved 91.98% → **92.25%**, frontend 92.89% →
**92.92%**. Those deltas, too, compared two runner reports: the 3 October run
at v2026.10.0 and the 6 October run.

**v2026.10.0 added 2 files and 40 tests**, one file in each package, and no
backend source file changed. The backend gained
`src/besluitvorming-gedelegeerd-bundle.test.ts` (17): the Besluitvorming bundle
is hand-written BPMN, DMN, form and document files that refer to each other by
id and variable name, and its tests check that `GedelegeerdBesluitRoute` is a
FIRST-hit decision reading exactly the five inputs the forms produce, that the
twelve forms set every DMN input and every value the besluit document binds,
that the process draws six lanes, declares six phases, calls the DMN
untenanted, signs the besluit document and escalates a declined signature, and
that it keeps the schema's element order. The frontend gained
`utils/documentRefs.test.ts` (7), for the comma-separated `ronl:documentRef`
list, and 16 tests in four existing files.

**v2026.09.8 added no file and one test**, in the backend: the
`buildInfo.test.ts` case *"reports the build it loaded with, even after the file
changes underneath"*, which pins that `deploy/build-info.json` is read once, at
start-up, rather than on first request. The frontend count and all four of its
coverage figures were unchanged. Backend branches moved 92.49% → **91.98%**; the
only backend source files changed in that release were `utils/buildInfo.ts`,
`routes/openapi.routes.ts` and `services/quality.service.ts`, and which of them
moved the average was not measured per file.

**v2026.09.6 added 8 files and 261 tests** — backend +174, frontend +87. It was
a DSO release, and its tests follow the new services. Six modules arrived with
their own suites, and two of them landed clean (coverage as measured at
v2026.09.6):

| New module | Package | Tests | Statements | Branches | Functions | Lines |
|---|---|---:|---:|---:|---:|---:|
| `src/services/dossier.service.ts` | backend | 57 | 97.77% | 95.52% (134 br) | 100% | 98.71% |
| `src/services/quality.service.ts` | backend | 38 | 96.47% | 91.11% (45 br) | 95.45% | 100% |
| `src/services/ozon.service.ts` | backend | 13 | **100%** | **100%** (28 br) | **100%** | **100%** |
| `src/utils/ttl-cache.ts` | backend | 13 | **100%** | **100%** (11 br) | **100%** | **100%** |
| `components/DsoExplorer/QualityProfileTab.tsx` | frontend | 43 | 98.77% | 90.65% (246 br) | 98.76% | 99.55% |
| `src/services/deployTargetService.ts` | frontend | 5 | 100% | 91.66% (12 br) | 100% | 100% |

`ozon.service.ts` — the client for Omgevingsdocumenten Presenteren — is the
cleanest new module in the release at 100% on all four metrics, and `ttl-cache.ts`
matches it. Both are small and pure enough to test exhaustively, which is the
point: the branching that resists coverage lives in the components, not here.
The Ozon and dossier suites are backed by a **captured production annotation
payload**, `src/__fixtures__/annotaties-gm0995-prod.json`, rather than a
hand-written stub — so the parsing they assert is parsing that a real response
actually requires.

The two largest existing suites grew to meet them: `routes/dso.routes.test.ts` to
110 tests and `services/dso.service.test.ts` to 92, and on the frontend
`DsoExplorer.test.tsx` to 88 and `services/dsoService.test.ts` to 53. A new
`DsoExplorer/shared.tsx` extracted from the explorer reads 100% on all four.

Package branch averages barely moved — backend 92.41% → **92.49%**, frontend
93.26% → **92.93%** — which is the expected shape when a release adds heavily
branching code and covers it to roughly the existing standard. The average is
not what holds a release to account here; see
[The per-file branch floor](#the-per-file-branch-floor).

**v2026.09.5 added 579 tests, 498 of them in the backend**, almost all of them
new code under test rather than margin on old. The outbound guard alone brought
82 — `outboundUrl.test.ts` 62 and `outboundHttp.test.ts` 20. `src/openapi` is a
new area of 38 tests across four files, and the route suites grew by validating
every response against the published OpenAPI document. Problem details,
build provenance and the extracted CORS middleware each gained their own file.
Backend branches moved 92.96% → **92.41%**: the release added a great deal of
branching code, and the per-file floor, not the package average, is what holds
each file to account. The frontend added 81 tests and four files — among them
`vite/cspPlugin.test.ts` for the Content-Security-Policy generator and
`src/data/dsoAuthorities.test.ts` for the generated authority list — and moved
branches 92.88% → **93.26%**.

**The frontend nearly doubled, and then was given margin.** v2026.09.1 raised
per-file branch coverage above 80% across both packages: the frontend gained
**8 files and 447 tests**, taking branches from 65.67% to 90.62% and statements
from 74.72% to 94.30%. The backend moved far less because it had further to go —
six tests, and branches from 91.49% to 92.22%.

v2026.09.2 took the frontend from 1020 to **1073** tests. **31 of those came from
one commit** that added them to twelve existing files and no new file, taking
branches to **92.88%** and changing no production code — margin above the floor
rather than new behaviour. See
[The per-file branch floor](#the-per-file-branch-floor). The rest of the delta is
ordinary work in the same release, minus the nine tests deleted with the Tutorial
component.

**v2026.09.3 added a test file to each package**, both for defects the first
Semgrep triage found rather than for coverage. `publicPaths.test.ts` asserts that
wildcard CORS reaches the two public mounts and paths below them, and **never a
sibling that shares the prefix** — `/v1/ropa/publications`, `/v1/ropa/public-admin`
and `/v1/bundles/publicity` must all fall through to the allowlist.
`ronlAttributes.test.ts` pins the escaping of BPMN process metadata, including the
`$'` value that `String.replace` used to expand into the rest of the document.
Across v2026.09.3 and v2026.09.4 together, backend branches moved 92.22% →
**92.96%**; the frontend's held at 92.88%.

Two jsdom limitations had to be worked around to reach the d3 drag and zoom
paths, and they are the kind that make a branch look untestable when it is not:
jsdom rejects `view` in the `MouseEvent` constructor, and `SVGSVGElement`
carries no `width`/`height` `baseVal` for the default extent `d3-zoom`
computes.

!!! note "An invocation caveat that no longer reproduces"
    Through v2026.08.9 this page warned that backend branch coverage read 91.49%
    via `npm test -w packages/backend` but 92.22% when Jest was invoked directly
    from the repository root, with the same config and the same tests. The
    measurement above used the **workspace** invocation and read 92.22%, so the
    discrepancy is not reproducible as described. Whether v2026.09.1 closed it or
    the original diagnosis was wrong is not established here — only that the two
    invocations no longer disagree in the way the warning claimed. The root
    invocation was not separately re-run.

---

## Running the tests

Run from the repository root after `npm ci`. The root scripts fan out over
the three workspaces with `--workspaces --if-present`.

| Command | Scope | Files | Tests | Time |
|---|---|---:|---:|---:|
| `npm test` | All three packages | 201 | 4262 | not timed as one command |
| `npm test -w packages/backend` | Backend only (Jest, with coverage) | 95 | 2523 | 62.4 s |
| `npm test -w packages/frontend` | Frontend only (two Node harnesses, then Vitest with coverage) | 98 | 1677 | 52.88 s |
| `npm test -w packages/dso-map-site` | DSO map site only (Vitest, with coverage) | 8 | 62 | 32.24 s (in the root run) |
| `npm run test:contract -w packages/backend` | `src/openapi` and `src/routes`, without coverage | 36 | 960 | 21.3 s (4 December) |
| `npm run test:dso-map-smoke -w packages/backend` | The DSO map's SQL against a real scratch database — **not** part of `npm test`, and not run for this page | 1 | — | — |
| `npm run test:shacl-smoke -w packages/backend` | The four SHACL smoke scripts against the real shapes — **not** part of `npm test` | 4 | 4 checks | — |
| `npm run test:scripts` | Eight of the thirteen script harnesses in `scripts/` — **not** part of `npm test` | 8 | 26 + 24 + 5 + 34 + 22 checks, and three that print `ok` | — |
| `npm run test:support -w @linked-data-explorer/e2e` | The E2E harness's own checks, with `node --test`, no browser | 9 | 63 | — |
| `npm run test:e2e -w @linked-data-explorer/e2e` | The browser journeys — **not** part of `npm test`; needs Operaton, Keycloak and Postgres on this machine | 13 | 20 | 19.6 s (CI, 25 December) |
| `node scripts/promotion-targets.test.mjs` | The promotion decision script alone | 1 | 26 checks | — |
| `node scripts/dso-dossier.test.mjs` | The dossier renderer alone | 1 | 24 checks | — |
| `node scripts/lockfile-diff.test.mjs` | The lockfile review script — in no npm script; CI runs it | 1 | 146 checks | — |
| `node scripts/dependency-gate.test.mjs` | The dependency register gate — in no npm script; CI runs it | 1 | 143 checks | — |
| `node --test scripts/check-regular-files.test.mjs` | The regular-file check of the lockfile review — in no npm script; CI runs it | 1 | 8 tests | — |
| `node scripts/write-sbom.test.mjs` | The SBOM generator's production filter and `--check` comparison — in no npm script; CI runs it | 1 | 12 checks | — |
| `node scripts/dependency-review.test.mjs` | The quarterly dependency review script — in no npm script; CI runs it | 1 | 50 checks | — |

Times are the runners' own figures from the 25 December 2026 runs, each with its
runner's default parallelism. They depend on the
machine's load and are not comparable across measurements: on 19 December the three
packages, each on its own, took 44.13 s, 66.19 s and 39.05 s. The journeys' 19.6 s is
Playwright's own figure in CI.
The contract subset last ran on its own on 4 December. Its 960 is the sum of the full
run's counts for `src/routes` (899) and `src/openapi` (61). `test:shacl-smoke` was not run for this page; it last printed a
`PASS` line for each of its four scripts on 12 December.

On 19 December 2026 `npm run test:scripts` passed on Windows: 26, 24, 5, 34 and 22
checks, and `ok` from `wake-deploy-service.test.mjs`, `wait-for-fixtures.test.mjs` and
`triplydb-health-warnings.test.mjs`. `test:support` passed 63 of 63. On 25 December the
five CI-only harnesses, run on an export of `main` (`34e7ce7`), passed: 146, 143 and 50
checks for `lockfile-diff`, `dependency-gate` and `dependency-review`, 8 of 8 tests for
`check-regular-files`; `write-sbom`'s 12 are of 4 December. Each figure is the `PASS: <n> checks`
line a harness printed; the three that print `ok` give no count. Until v2026.11.3 the
CI-only harnesses were not run locally, and their figures were counts of the `check`
and `throws` calls in their source.

Both packages' `test` scripts include coverage by default, so a plain run always
produces a report. Watch modes are `test:watch` in either package; the backend
additionally has `test:coverage` as an explicit alias.

```bash
# Everything
npm test

# One package
npm test -w packages/backend
npm test -w packages/frontend
npm test -w packages/dso-map-site

# The contract subset — the fast loop while editing openapi.yaml or a route
npm run test:contract -w packages/backend

# Watch mode while working on the backend
npm run test:watch -w packages/backend

# Eight of the thirteen script harnesses, which npm test does not run
npm run test:scripts

# The browser journeys, and the harness's own checks
npm run test:e2e -w @linked-data-explorer/e2e
npm run test:support -w @linked-data-explorer/e2e

# The five harnesses CI runs, which no npm script runs
node scripts/lockfile-diff.test.mjs
node scripts/dependency-gate.test.mjs
node --test scripts/check-regular-files.test.mjs
node scripts/write-sbom.test.mjs
node scripts/dependency-review.test.mjs

# The dossier renderer's harness alone
node scripts/dso-dossier.test.mjs

# Diagnostic only — see "When the frontend suite fails only in parallel"
cd packages/frontend && npx vitest run --no-file-parallelism --coverage
```

### The contract subset is a backend run, selected by path

`test:contract` is a **subset** of the backend run, not an addition to it, and
not a frontend concern:

```
jest --config jest.config.js src/openapi src/routes --coverage=false
```

**Selection is by path prefix.** Not a filename convention, not a tag, not a
`describe` name: every `*.test.ts` under `src/openapi` or `src/routes` is in the
subset, and everything else is out. That is the whole rule, and it is what you
need to know to add a test to it — put the file under one of those two
directories and it is included; put a contract assertion anywhere else and it
will never run in the fast loop.

At v2026.12.3 that is **33 files and 918 tests**: **871 tests from `src/routes`**
and **47 from `src/openapi`**, summed from the full backend run. Against v2026.12.2
that is four tests more: `health.routes.test.ts` and `dmn.testdeploy.routes.test.ts`
grew by 2 each. At v2026.12.1 it was 33 files and 914 tests. The subset last ran
on its own on 4 December 2026, all passing, and Jest reported 21.3 seconds. It is the
loop to use while editing `openapi.yaml`, `openapi.v2.yaml` or a route.

**There is no frontend contract subset.** `packages/frontend` defines no
`test:contract` script and carries no test file with `contract` in its name; its
only test entry points are `test` and `test:watch`. If this page's contract
figure is ever quoted beside the frontend total, that is a misreading — the
number belongs to the backend row.

### Script harnesses outside `npm test`

Thirteen test files live in `scripts/`, outside the workspaces, and `npm test` runs
none of them. The root script `npm run test:scripts` runs eight, in order:
`promotion-targets.test.mjs`, `dso-dossier.test.mjs`, then, new in v2026.12.0 and
v2026.12.1, `generate-gemeente-boundaries.test.mjs` and
`wake-deploy-service.test.mjs`, new in v2026.12.3, `wait-for-fixtures.test.mjs`, and,
new in v2026.12.5 and v2026.12.6, `triplydb-health-warnings.test.mjs`,
`check-lockfile-complete.test.mjs` and `image-tags.test.mjs`.
The other five have no npm script; each runs in CI, in the workflow that uses
the script it tests: `lockfile-diff.test.mjs`, new in v2026.10.1,
`write-sbom.test.mjs` and `dependency-review.test.mjs`, new in v2026.10.2,
`dependency-gate.test.mjs`, new in v2026.11.4, and `check-regular-files.test.mjs`, new
in v2026.12.8, the one that runs with `node --test`.

| Harness | Covers | Runs in CI | Checks |
|---|---|---|---:|
| `promotion-targets.test.mjs` | `scripts/promotion-targets.mjs`, which decides which production deploys a promotion needs — including a drift guard that the production site workflows' `pull_request` paths agree with its patterns | **Yes** — `promote-to-production.yml` runs it in its `changes` job, before the script it tests makes the decision | 26 |
| `dso-dossier.test.mjs` | The DSO activity dossier renderer | **No** — no workflow and neither git hook invokes it | 24 |
| `generate-gemeente-boundaries.test.mjs` | `scripts/generate-gemeente-boundaries.mjs`, which writes the DSO map's gemeente boundaries: what it keeps, rounding and closed rings, and failing when the gemeenten and the boundaries do not match | **No** | 5 |
| `wake-deploy-service.test.mjs` | `scripts/wake-deploy-service.mjs`, which wakes Azure's deployment service before a backend deploy | **No** — the deploy workflows run the script, not its test | prints `ok`, no count |
| `wait-for-fixtures.test.mjs` | `scripts/wait-for-fixtures.mjs`, the ACC deploy's *E2E fixtures in step* step: its verdict on a `/v1/health` answer — `in-sync` with a `checkedAt` passes, `failed` fails even before a first check, `off` fails, and an answer from the previous build, a `checking` state, a build without the field or an unreadable body waits — and its time-out reasons, a build that never answered or a first check that did not finish within five minutes | **No** — the ACC workflow runs the script, not its test | prints `ok`, no count |
| `triplydb-health-warnings.test.mjs` | `scripts/triplydb-health-warnings.mjs`, the deploys' *Warn about TriplyDB endpoints that are down* step: one warning and one job-summary line per endpoint `/v1/health` reports down | **No** — the backend deploy workflows run the script, not its test | prints `ok`, no count |
| `check-lockfile-complete.test.mjs` | `scripts/check-lockfile-complete.mjs`, which refuses a lockfile in which a declared dependency resolves to no entry; also checks the script and itself against `check-lockfile-complete.fingerprint.json`, shared byte for byte with the CPSV Editor and the RONL Business API | **Yes** — `zizmor.yml` runs it in its `lockfile-review` job | 34 |
| `image-tags.test.mjs` | `scripts/image-tags.mjs`, the container images' tags: `sha-<commit>`, `acc` or `stable`, and a version tag only on `main` and only when it does not exist yet | **Yes** — `images.yml` runs it before building the images | 22 |
| `lockfile-diff.test.mjs` | `scripts/lockfile-diff.mjs`, the lockfile review of a pull request: parsing, the diff by package name, downgrades, the blocking rules (a non-npmjs origin, a missing integrity hash), licence changes against the allow-list in `lockfile-review.json`, install scripts, and since v2026.12.8 the registry-tarball address and the registry's integrity hash of every entry, bundled packages, links and aliases, and every `package.json` against the lockfile's copy, new direct dependencies, read from every manifest and since v2026.11.4 including `peerDependencies` (the report now points each to the register instead of giving it a checklist), the `minReleaseAgeDays` setting in `lockfile-review.json`, the report and its truncation, and the command line's exit codes | **Yes** — `zizmor.yml` runs it in its `lockfile-review` job, before the script it tests compares the lockfile | 146 |
| `dependency-gate.test.mjs` | `scripts/dependency-gate.mjs`, the dependency register gate: parsing the register, the signals the registry and GitHub evidence give, an entry that claims a criterion the evidence contradicts, reasons under 40 characters or repeated, the deprecated and archived signals against a replace outcome, the 14-day cooldown and its exceptions, recognising a Renovate security pull request from the API, gathering the evidence with a fake registry and GitHub, the combined report, and the command line | **Yes** — `zizmor.yml` runs it in its `lockfile-review` job, then `--check-register`, before the comparison, on every pull request | 143 |
| `check-regular-files.test.mjs` | `scripts/check-regular-files.sh`, which fails when a reviewed file is not a regular file in git — a symbolic link, a directory, a missing file — names it, and treats a name as a name, not a pattern; `node:test` | **Yes** — `zizmor.yml` runs it with `node --test` in its `lockfile-review` job, before the regular-file step | 8 tests |
| `write-sbom.test.mjs` | `scripts/write-sbom.mjs`'s production filter: the production set read from the lockfile — every package it does not mark `dev`, `devOptional` included, plus the workspace packages — the dependency graph pruned to match, a production package npm did not list reported rather than left out, and the version in the output path; and, since v2026.11.3, that `--check` compares content: another npm, serial number or timestamp compares equal, and a different component list or dependency graph does not | **Yes** — `sbom.yml` runs it in its `release-sbom` job, before the SBOM checks and the generation | 12 |
| `dependency-review.test.mjs` | `scripts/dependency-review.mjs`, the evidence for the quarterly review of every direct dependency: the quarter, the direct dependencies read from the lockfile, the registry and GitHub evidence, the assessment and the report — with the registry's and GitHub's answers as fixtures; since v2026.11.4 also what the dependency register holds open, the previous quarter's Renovate security exceptions, and the retry of a 429 or 5xx answer | **Yes** — `dependency-review.yml` runs it before gathering the evidence | 50 |

So the promotion, lockfile, lockfile-completeness, dependency-gate and regular-files harnesses are
gates: a promotion whose decision script fails its own test deploys nothing, and a pull
request whose lockfile review, completeness check or gate script fails its test, or
whose register does not parse, fails `lockfile-review`, a required check on `acc`.
The SBOM, dependency-review and image-tags harnesses stop their own run — a failing SBOM
test means no SBOM is checked, generated or uploaded, a failing review test means no
evidence is gathered and no issue opened, and a failing tag test means no image is
built — but none of those workflows is a required check. The dossier, boundaries, wake,
fixtures-wait and TriplyDB-warning harnesses protect their scripts only when someone runs
them — by hand, or through `test:scripts`.

The eight in `test:scripts` were run for the 19 December measurement, and four of the
five CI-only ones on 25 December (`write-sbom` on 4 December), and all passed. Most are hand-rolled ESM
harnesses, not `node:test`, that count passing checks, print `PASS: <n> checks`, and
call `process.exit(1)` naming any check that failed.

`test:scripts` runs on Windows since v2026.10.0. Until then the
promotion harness located its script with `new URL(...).pathname`, which on Windows yields `/C:/…`, a
path Node cannot run, so its command-line checks failed there — and because
`test:scripts` joins the two with `&&`, the dossier harness never ran. It now
uses `fileURLToPath`, and stops with a named failure if the resolved path does
not exist, so a regression reports its cause instead of four unexplained
command-line failures.

**Their checks are deliberately excluded from the 4262.** They are not
comparable to a Jest or Vitest test: they have no per-case isolation, no setup or
teardown, no reporter and no coverage instrumentation. Folding them into the
headline would inflate it with a different unit of measurement. Counted as files
rather than tests, the repository has **238** executable test files — 95 in the
backend, 98 Vitest files and 2 Node harnesses in the frontend, 8 in the DSO map site,
13 in `scripts/`, and in `packages/e2e` 13 journeys and 9 support checks — of which
`npm test` runs 203: the 201 counted above and the frontend's two Node harnesses.

### Linting and formatting

| Command | Backend | Frontend | DSO map site |
|---|---|---|---|
| `npm run lint` | ✅ runs | ✅ runs | ✅ runs |
| `npm run typecheck` | ✅ runs | ✅ runs | ✅ runs |
| `npm run check-format` | ✅ runs | ✅ runs | ✅ runs |
| `npm run lint:openapi` | ✅ runs | – | – |

`lint:openapi` builds both OpenAPI documents — `openapi/openapi.json` from
`openapi/openapi.yaml` and `openapi/openapi.v2.json` from
`openapi/openapi.v2.yaml` — and lints the two with Spectral against the NL API
Design Rules 2.2.1. In the v2026.11.3 measurement at `4e80c74`, `lint`,
`typecheck`, `check-format` and `lint:openapi` exited 0, Spectral finding no
result of severity `error`, and so did `test:openapi-coverage` (4 files, 47
tests). The repository-level checks `check-supply-chain` and `check-rip-bpmn`
exited 0 in the same pass — the first reporting 35 pinned references across 6
actions in agreement, the second *12 RIP phase models and 2
declared-phase models fingerprinted, 2 e2e-fixtures copies identical to
source* — and `sbom:check` found the committed SBOM in step with the lockfile.
`audit:signatures` and `deps:check` were not part of this pass.

On 12 December 2026, against v2026.12.3, `lint` and `check-format` were clean in
every workspace. On 4 December 2026, against v2026.12.1, `lint`, `typecheck`,
`check-format`, `lint:openapi`, `check-supply-chain`, `check-rip-bpmn`, `sbom:check`
and `deps:check` all exited 0; those not named for 12 December were not run again.

The root commands fan out over the three packages. The backend checks
`src/**/*.ts`; the other two check the whole package.

!!! note "`check-format` skipped the backend until 19 August 2026"
    The two packages used to name their Prettier check differently — the backend
    `format:check`, the frontend `check-format`. The root script runs
    `npm run check-format --workspaces --if-present`, so `--if-present` quietly
    skipped the backend rather than failing, and since `pre-push` runs exactly
    that script, **backend formatting was never gated on push**.

    The backend now defines `check-format` as its canonical name, with
    `format:check` retained as an alias so existing muscle memory and tooling
    references keep working. On a checkout from before this change, check the
    backend explicitly with `npm run format:check -w packages/backend`.

    `lint-staged` had the same blind spot at `pre-commit` — it was configured for
    `packages/frontend/**` only — and was extended to the backend at the same
    time. Neither change had formatting fallout: the backend already passed both
    its lint and its format check.

### Git hooks

| Hook | Runs | Scope |
|---|---|---|
| `pre-commit` | `npx lint-staged` | Staged files only — Prettier `--write` then ESLint `--fix`, per package with that package's own config |
| `pre-push` | `npm run deps:check`, then `npm run check-rip-bpmn`, then `npm run lint`, then `npm run check-format` | Both packages in full, plus the RIP BPMN copies |

`deps:check` runs first, since v2026.09.5, so a clone whose install has fallen
behind the lockfile stops there with `npm ci` named — instead of failing lint or
the format check on the wrong tool versions, with nothing in the output saying
why.

`check-rip-bpmn` runs second. The twelve RIP phase models exist three times:
the source under `examples/organizations/flevoland/`, the copies in
`e2e-fixtures/flevoland/`, and the RONL Business API's parser fixtures. The
check compares the `e2e-fixtures` copies byte for byte with their source, and
the source against the sha256 fingerprints in `rip-bpmn-fingerprints.json`,
which is committed identically in both repositories. Since v2026.10.1 it also
fingerprints two **declared-phase models** that are RONL Business API parser
fixtures without being RIP phase models — `GedelegeerdBesluitProcess.bpmn` under
`packages/frontend/public/examples/flevoland/besluitvorming-gedelegeerd/` and
`ManagementCapacityClaimProcess.bpmn` under
`examples/organizations/flevoland/HR-capacity/` — so an edit to either needs
`--write` too. `--write` regenerates the fingerprints and refreshes the
`e2e-fixtures` copies. On 25 December 2026, on an export of `main` (`34e7ce7`), it reported
`12 RIP phase models and 2 declared-phase models fingerprinted, 12 e2e-fixtures
copies identical to source`.

The hook is no longer the only place it gates. Since v2026.10.1 the required
`audit` job in `zizmor.yml` runs it on every pull request and on every push to
`acc` and `main`, so a push made around the hook, or an edit made in the GitHub
interface, is caught before it merges.

`lint-staged` matches `packages/frontend/**/*.{js,jsx,ts,tsx,json,css,md}` and
`packages/backend/src/**/*.ts`. The backend glob mirrors exactly what its
`check-format` gates, so the pre-commit and pre-push scopes agree rather than one
rewriting files the other never checks.

!!! important "The hooks do not run the tests"
    Neither hook invokes a test script, so nothing *client-side* stops a push
    that breaks the suite — run `npm test` yourself before pushing. What has
    changed is what happens next: since 20 August 2026 the deploy pipelines run
    the suites and a failure blocks the deploy, so a broken push no longer
    reaches acceptance. See [CI](#ci-the-test-gate).

---

## CI — the test gate

Six of the eight Azure workflows run the suites, and a failure blocks the deploy:

| Workflow | Lint | Typecheck | OpenAPI lint | **Tests** | Build | Deploy |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| `azure-backend-acc` / `-production` | ✅ | ✅ | ✅ | **✅** | ✅ | ✅ |
| `azure-frontend-acc` / `-production` | ✅ | ✅ | – | **✅** | ✅ | ✅ |
| `azure-dso-map-site-acc` / `-prod` | ✅ | ✅ | – | **✅** | ✅ | ✅ |
| `azure-ropa-site-acc` / `-prod` | – | – | – | – | – | ✅ |

The production workflows in the table are no longer started by a push to `main`:
`promote-to-production.yml` calls them, and runs one test of its own first —
`scripts/promotion-targets.test.mjs`, in its `changes` job, before the decision
that test covers. See
[How a promotion reaches production](deployment.md#how-a-promotion-reaches-production).

Outside the Azure workflows, five more workflows run test code or a test-like
gate. `zizmor.yml` has no path filter and so runs on every pull request; so does
`e2e.yml` on every pull request into `acc`; `images.yml` runs on every pull request
and every push to `acc` and `main`; `sbom.yml` and `dependency-review.yml` run their
script's harness first, on their own triggers:

| Workflow · job | Runs | Required on `acc` |
|---|---|:---:|
| `zizmor.yml` · `audit` | Among its steps, `npm run audit:signatures` (since v2026.10.2) — the registry signature of every installed package, and the provenance attestation of those that have one — and `npm run check-rip-bpmn` (since v2026.10.1) | ✅ |
| `zizmor.yml` · `lockfile-review` | `node scripts/lockfile-diff.test.mjs`, then `node scripts/dependency-gate.test.mjs` and `dependency-gate.mjs --check-register` (since v2026.11.4) and `node scripts/check-lockfile-complete.test.mjs` (since v2026.12.5), then the lockfile review, the completeness check and the dependency gate — it blocks on a package from a non-npmjs origin or without an integrity hash, a lockfile it cannot read, a new direct dependency without a valid register entry, or a version younger than 14 days without a logged exception, and succeeds at once when the lockfile is unchanged and the register parses. Since v2026.12.8 also `node --test scripts/check-regular-files.test.mjs`, then two steps — the root `package-lock.json` is the only npm lockfile, and every reviewed file is a regular file — and it blocks too on an entry that is not the registry's own tarball or whose hash differs from the registry's, and on a `package.json` that differs from the lockfile's copy; a change to any `package.json` alone starts the comparison | ✅ |
| `e2e.yml` · `E2E` | `npm run test:support`, then the [browser journeys](#end-to-end-journeys) against the job's own Operaton, Keycloak and Postgres (since v2026.12.4) | ✅ |
| `e2e.yml` · `TTL editor journeys` | The CPSV Editor's own journeys, at a pinned commit of its repository, against a backend built from the pull request (since v2026.12.7) | ✅ |
| `e2e.yml` · `Stack action (backend)` | The stack action with the released backend image, then an author's deploy and evaluate of a DMN against it (since v2026.12.4) | – |
| `images.yml` · `build (lde-backend)`, `build (lde-frontend)` | `node scripts/image-tags.test.mjs` and the frontend's `serve.test.mjs`, then a smoke test of each image (since v2026.12.6) | – |
| `sbom.yml` · `release-sbom` | `node scripts/write-sbom.test.mjs` (since v2026.10.2), before the SBOM checks and the generation — on a push to `main`, by hand, and on a pull request touching the SBOM tooling or `docs/sbom/` | – |
| `dependency-review.yml` · `dependency-review` | `node scripts/dependency-review.test.mjs` (since v2026.10.2), before the review gathers its evidence — once a quarter, by hand, and on a pull request touching the workflow, `dependency-review.mjs`, `lockfile-diff.mjs`, `dependency-gate.mjs` or `dependency-register.json` | – |

The `acc supply-chain gate` ruleset requires `audit`, `scan`, `deploy`,
`Build and Deploy Frontend`, `Build and Deploy ROPA Site`, `Build and Deploy DSO Map
Site`, `lockfile-review`, `E2E` since 14 December 2026 and `TTL editor journeys` since
17 December 2026; `main` requires `audit`
and `scan`. See [Deployment — the rulesets](deployment.md#the-rulesets).

!!! note "Fixture-only and example-only pull requests run the backend suite"
    `azure-backend-acc.yml` triggers on every pull request into `acc`, and its
    `changes` job then matches the changed files against one pattern:

    ```
    ^(\.nvmrc$|packages/backend/|\.github/workflows/azure-backend-acc\.yml$|package-lock\.json$|package\.json$|examples/|e2e-fixtures/|packages/frontend/public/examples/)
    ```

    When nothing matches, the `deploy` job — which holds the lint, typecheck
    and test steps — is skipped and reports success. Until v2026.10.1 the
    pattern stopped at `package\.json$`, so a pull request that changed only
    `e2e-fixtures/`, `examples/` or `packages/frontend/public/examples/` merged
    without running the backend tests that read exactly those directories: the
    four fixture-integrity and parity files and
    `besluitvorming-gedelegeerd-bundle.test.ts`. The three directories are now
    in the pattern and in the `push` paths, so such a change runs the full
    backend suite on its pull request, and its merge redeploys the unchanged
    backend to acceptance, which is harmless. The production workflow has no
    path filter of its own; `scripts/promotion-targets.mjs` decides which
    production deploys a promotion needs.

The two `ropa-site` workflows run nothing, correctly: `packages/ropa-site` is a
static `index.html` plus a `staticwebapp.config.json`, with no build and no test
script to run.

The backend workflows already installed and linted, so the test step slots in
beside the existing `npm run lint`. The frontend workflows had no npm steps at
all — the Static Web Apps action builds inside its own container and runs none of
the repository's scripts — so they gained an explicit install, lint and test
sequence ahead of the deploy action, installing from the workspace root since
that is where the only lockfile lives.

!!! note "Why this was deferred, and what changed"
    There was no test step anywhere until 20 August 2026. That was a deliberate
    P7 decision taken when coverage was first measured: 109 backend tests at
    13.82% statements against 557 frontend tests at 74.03%. The reasoning was
    that the backend gap was **breadth** — whole route and service files never
    touched — rather than depth, and gating on a number that low would be
    theatre. The same call the RONL Business API made at 83.39%.

    The condition recorded for revisiting it was *"once backend breadth
    improves"*. v2026.08.2 took the backend from 16.79% to 98.06% statements,
    which met it.

---

## Backend suite (Jest)

`packages/backend`, `jest.config.js` with the `ts-jest` preset.
`collectCoverageFrom` spans all of `src/**/*.ts`, so untested files report as 0%
rather than being omitted from the report — a deliberate choice that keeps the
headline number honest. A coverage tool that only reports files a test happened
to import will show a clean table for a feature nobody tested at all; this one
makes that feature appear as a 0% row. Four things are excluded, each for a
stated reason: `*.test.ts`, `src/types/**` (declarations, no runtime), `index.ts`
(the boot script) and `db/seed-ropa.ts` (a self-executing CLI, not an importable
module). `db/migrate.ts` is pointedly **not** excluded — it exports a plain
`migrate()` that a mocked pool can drive, so it stays visible rather than being
written off. The table instruments **76 backend files**: the 58 of v2026.09.6
to v2026.10.0, the three v2026.10.1 added — `routes/norms.v2.routes.ts`,
`routes/norms.shared.ts` and `utils/amsterdamDate.ts` — and the two v2026.11.1
added, `utils/engine-segment.ts` and `utils/operaton-auth.ts`, and the two v2026.11.2
added, `middleware/auth.middleware.ts` and `services/testDeploy.service.ts`, and the nine of
the DSO map in v2026.12.0 and v2026.12.1: two route files, five services and two utilities.
v2026.12.3 added three services — `e2eFixtures.sync.ts`, `e2eFixtures.units.ts` and
`processBundleDeploy.ts` — and removed one, `externalTaskWorker.service.ts`.

The table below is of v2026.12.7, from the 19 December run, and summed to 2504 in 95
files; with the two rows v2026.12.8 changed, `e2e-fixtures.test.ts` and
`example-fixture-parity.test.ts`, it sums to the 2523 of 25 December. The coverage table of that run instruments **81 backend files**;
`services/triplydb.service.ts`, which v2026.12.7 changed, reads 92.98% of its branches.

| Area | Files | Tests | Covers |
|---|---:|---:|---|
| `src/services` | 29 | 1049 | Every service: operaton, sparql, dso (103), the DSO map — mapCell 48, dsoMap 28, its store 19 and its timer 11 — dossier, quality, ozon, norms, edocs, ropa, vendor, assets, template, triplydb, orchestration, shacl-validation, dmn-validation, testDeploy, and the e2e-fixtures sync — `e2eFixtures.sync` 23, `e2eFixtures.units` 20, `processBundleDeploy` 4. `operaton.service` is 90, `sparql.service` 81, `norms.service` 62, `triplydb.service` 69, `triplydb.replaceGraph` 19, `assets.service` 31, `testDeploy.service` 24 |
| `src/routes` | 31 | 899 | Every route module plus `routes/index` and `routes/registry`, each mounted in isolation (a fresh `express()` app per file, not the full `index.ts`) with the service layer mocked and supertest driving requests — and each response validated against the OpenAPI document of its major version. `dmn.routes` 115, `triplydb.routes` 90, `assets.routes` 85, `norms.routes` 37, `norms.v2.routes` 35, `dsoMap.public.routes` 26, `dsoMap.routes` 17. `write-auth` (32) checks every state-changing route on every mount for its sign-in, `dmn.testdeploy.routes` (19) the anonymous test deploy and its cap of 25 decisions, `health.routes` (34) the health document with its `e2eFixtures` block, and `triplydb.publish.transport` (2) that a real error keeps the TriplyDB token out of every answer and log line |
| `src/utils` | 17 | 360 | `config` 69, `outboundUrl` 62, `triplydbAssets` 15, `amsterdamDate` 23, `outboundHttp` 23, `errors` 23, `dsoMapConfig` 22, `publicPaths` 18, `dsoPace` 17, `etag` 15, `ttl-cache` 13, `rootViews` 13, `buildInfo` 13, `logger` 11, `problem` 10, `engine-segment` 8, `operaton-auth` 5 |
| `src/openapi` | 5 | 61 | The server each document lists (14), the conformance helpers routes are checked with (16), route-to-operation matching per major version (13), the two served documents (12), and the coverage rule that fails when a `/v1` or `/v2` route is undocumented, or a documented operation is not served (6) |
| `src/middleware` | 4 | 53 | `error.middleware` 22, `auth.middleware` 19, `cors.middleware` 8, `version.middleware` 4 |
| `src/db` | 4 | 37 | `mappers` 15, `migrate` 13, `migrateOrExit` 6, `pool` 3 |
| `src/e2e-fixtures.test.ts` | 1 | 6 | The `e2e-fixtures/` bundle consumed by the RONL Business API's E2E suite — manifest parses, every declared file exists, each BPMN's process id matches its `processDefinitionKey`, each shell's `calledElement` references resolve, every process keeps its artifacts after its flow elements, and the manifest lists all twelve RIP phases, each with every form and document its model names |
| `src/e2e-fixture-decisions.test.ts` | 1 | 5 | The bundle's **DMN dependencies**, which the manifest used to omit entirely: every declared decision file ships, each provides exactly the decisions it claims, those match the `decisionRef`s in its BPMN, every decision any fixture calls is shipped or declared external, and every `businessRuleTask` resolves the untenanted decision |
| `src/example-fixture-parity.test.ts` | 1 | 29 | Every file in a mirrored bundle is byte-identical to its twin in `e2e-fixtures/` — all twelve RIP bundles under `examples/organizations/flevoland/` against `e2e-fixtures/flevoland/`, and since v2026.10.2 the Heusden swimlane bundle and three Heusden DMNs against `e2e-fixtures/heusden/`. Bundles opt in through `src/__fixtures__/mirrored-bundles.json`, which the looser parity test reads too; an entry with `files` mirrors only those files. A second `describe`, new in v2026.10.2, requires every file under `packages/frontend/public/examples/flevoland/` to have exactly one authored copy under `examples/organizations/flevoland/`, byte-identical — matched by file name, since the authored tree groups bundles in folders the public tree keeps flat |
| `src/public-example-fixture-parity.test.ts` | 1 | 4 | The *looser* parity rule for the pair the Modeler serves against the one LDE deploys — `packages/frontend/public/examples/` against `e2e-fixtures/` — which must match once four sanctioned labels are stripped, and where the fixtures copy must actually carry the labels it is allowed to carry. Since v2026.10.1 also that every subprocess a fixture calls has an E2E key no example uses — a rule from which v2026.10.2 exempts the bundles in `mirrored-bundles.json`, whose copies cannot differ |
| `src/besluitvorming-gedelegeerd-bundle.test.ts` | 1 | 20 | The hand-written Besluitvorming bundle under `packages/frontend/public/examples/flevoland/besluitvorming-gedelegeerd/` agrees with itself: the FIRST-hit `GedelegeerdBesluitRoute` decision and its five inputs, the twelve forms, the six lanes and six declared phases, the untenanted DMN call, the signed besluit document and its bindings, the escalation of a declined signature, and schema element order — and, since v2026.10.2, the bestuur besluit `besluit-gb-besluit-bestuur` that Neem besluit attaches: the same process, the besluitnemer rather than the gemachtigde ondertekenaar, and only variables a form writes |

Techniques worth knowing before adding tests here:

- **Module-level singletons** (`db/pool`, `utils/logger`, `utils/config`) are
  re-imported per test case via `jest.isolateModules` with a patched
  environment, since their behaviour is fixed at import time.
- **"Pool is null" branches** — the database-not-configured path for the ropa and
  assets services — live in their own `*.no-pool.test.ts` files with a single
  static mock. `jest.doMock` inside `isolateModulesAsync` did not reliably
  override a file's top-level `jest.mock('../db/pool')`.
- **ESM-only dependencies** (`@rdfjs/dataset`, `rdf-validate-shacl`) are stubbed,
  so the SHACL suite exercises layer loading and issue mapping rather than the
  RDF libraries themselves. The real shapes and validator are exercised by
  `npm run test:shacl-smoke -w packages/backend`, which runs the four smoke
  scripts in `packages/backend/scripts/` with `tsx`: the merged Flevoland
  fixture, the rule fixtures, merge mode, and since v2026.11.3 `dct:requires` to
  a service in another graph (a warning) against one described with the wrong
  type (an error). All four passed on 22 November. No workflow runs them yet
  ([#352](https://github.com/open-regels/linked-data-explorer/issues/352)).
- A few defensive outermost `catch` blocks are left deliberately uncovered.
  `health.routes.ts`, the example this page used to give at 89.74%, now reads
  100% statements.
- **The outbound-guard tests pin their own environment.** `scripts/jest-env.cjs`
  sets `ALLOW_LOCAL_ENDPOINTS=false` and `TRIPLYDB_ALLOWED_HOSTS` before any
  module reads `.env`; dotenv never overrides a variable that is already set.
  Without that, a developer configured for local Jena saw 46 of them fail.

---

## Frontend suite (Vitest)

`packages/frontend`. `vite.config.ts`'s `defineConfig` comes from
`vitest/config`; `test.environment` defaults to `node` with a per-file
`// @vitest-environment jsdom` opt-in, so the many pure-logic tests never pay for
a DOM. Uses `@testing-library/react`, `jest-dom`, `user-event`, `jsdom` and
`msw`.

The table below is of v2026.12.3, from the 12 December run, and sums to 1596 in 93
files. Since v2026.12.6 the frontend holds 98 files and 1675 tests: the five new files are
`src/config.readers.test.ts` (23), `src/readTarget.test.ts` (12), `src/config.test.ts`
(8), `src/startApp.test.tsx` (6) and `vite/renamedSettings.test.ts` (3), and the other
27 tests grew existing files. Since v2026.12.8 it holds 1677: `config.readers.test.ts`
has 24 and `ChainComposer.test.tsx` one more. The coverage figures run in the same direction as the
top of this page.

| Area | Files | Tests | Notes |
|---|---:|---:|---|
| `components/BpmnModeler` | 12 | 244 | `bpmn-js` and the properties panel mocked outright via a small fake modeler class built in a `vi.hoisted` block. `BpmnCanvas` 76, `BpmnModeler` 55, `ProcessPhasesEditor` 24, `PhaseMarkerSelector` 12; `ronlModdleDescriptor` 19 pins `documentRef`, `signatureRef` and the four linked-document attributes on a user task, registers the four phase attributes, round-trips them through three examples, and round-trips the RIP models R2.1 to R2.4 with every linked-document attribute intact |
| `src/utils` | 19 | 219 | Pure logic: `exportService` 38, the phase engine under `utils/phases/` — `assignPhases` 20, `phaseCommands` 16, `phaseSet` 12, `phaseChecks` 11 — `ronlAttributes` 17, `logoResolver` 14, `processIdentity` 13, `testData` 11, `dsoDeepLink` 12, `exampleVersions` 10, `ropaGrouping` 9, `buildInfo` 8, `documentRefs` 7, `exportFormats` 6, `deployBundle` 5, `problem` 5, `authProblem` 3, `constants` 2 |
| `components/DocumentComposer` | 10 | 194 | The heaviest area, coupling `@tiptap/react` and `@dnd-kit`. Real ProseMirror runs under jsdom once `Range.getClientRects`/`getBoundingClientRect` and `document.elementFromPoint` are polyfilled |
| `components/ChainBuilder` | 13 | 190 | First `@dnd-kit`-coupled area. The hooks render fine with no `DndContext` wrapper — dnd-kit's context hooks fall back to sane defaults |
| `src/services` | 13 | 227 | All 13 service modules — `msw` for the network-calling ones, jsdom `localStorage` for the two storage modules. `dsoService` is the largest at 53. `sparqlService` is tested against the backend route only; its browser-direct path and CORS-proxy fallback were removed in v2026.09.5 |
| `src/components` (top level) | 7 | 153 | `ShaclValidator` 40, `DmnValidator` 30, `ResultsTable` 26, `GraphView` 23, `OrganizationCard` 12, `Changelog` 11, `OrganizationsView` 11 |
| `components/DsoExplorer` | 2 | 133 | `DsoExplorer` 90 and `QualityProfileTab` 43. `dsoService` is mocked via `vi.mock` + `vi.importActual` so the pure URL/URN helpers stay real |
| `components/FormEditor` | 3 | 62 | `@bpmn-io/form-js` mocked — exercising the real library would mean mounting a full canvas editor |
| `components/RopaEditor` | 3 | 50 | Record fields, legal-basis SPARQL lookup, hydrate-from-linked-forms, the BPMN `ronl:ropaRef` tab, confirm-gated status transitions, and the list nesting each subprocess record under the shell that calls it |
| `src/App.test.tsx` | 1 | 40 | `App.tsx` renders 11 feature components as inspectable stubs, isolating the orchestrator's own state machine. Includes the regression test for the error overlay, which is asserted on the view that raises it |
| `components/common` | 7 | 40 | Toolbar, language and organisation selectors, and since v2026.11.2 the sign-in menu (6), the locked action button (4) and the local-only badge and notice (4) |
| `src/data` | 1 | 21 | `dsoAuthorities` — the authority list generated from the government organisations register: levels, OINs, and type-ahead-friendly names |
| `vite/cspPlugin.test.ts` | 1 | 12 | The build-time Content-Security-Policy generator, including the build failing on a missing or invalid API or Keycloak URL, and the Keycloak origin in `connect-src` and `frame-src` |
| `components/ServiceLinks` | 1 | 11 | The *Requires* / *Required by* lines and the name each linked service is shown by: DMN identifier, title, the fragment of a hash IRI, last part of the URI |

!!! note "These are the runner's own per-file counts, summed"
    Every row above was derived from **Vitest's own JSON reporter**, grouped by
    directory — never from counting `it(` with grep, which miscounts every
    `test.each`, every commented-out case and every string containing the word.
    The rows therefore sum to exactly 1596, and their file column to 93. The
    backend table is the same, from Jest's `--json` report, and sums to 2380
    across 89 files — 2337 in the six directory areas, plus five files at the
    root of `src/`: the four fixture-integrity files (23) and the Besluitvorming
    bundle test (20).

    The rows that moved in v2026.12.3 were updated from the per-file counts of the
    12 December 2026 runs, those that moved in v2026.12.0 and v2026.12.1 from the
    JSON reports of the 4 December 2026 runs; the rest are unchanged since v2026.11.3.

    **The previous revision of this table did not.** Its rows summed to 573
    against a stated total of 1020, because they had been gathered per area at
    different times rather than from one run, and the top-level
    `src/components` files were never a row at all. A per-area table that does
    not reconcile with the headline is worth less than no table, so this one is
    generated rather than maintained.

`components/Tutorial` was a row here until v2026.09.2, which
[removed the Tutorial view outright](changelog-roadmap.md) — the
component, its nine tests and the 596 lines of `tutorial.json` behind it.

The component strategy throughout is **critical interactions, not exhaustive
branch coverage**: orchestrators mock their already-tested children as clickable
stubs and assert on their own state machine.

### Deliberately not covered

Documented rather than silently skipped:

- **`bpmnTemplates.ts`** (0%) — confirmed to be pure static XML template data.
- **The actual `@dnd-kit` pointer-drag gesture** — `handleDragEnd`'s logic is
  exercised directly instead, by constructing `DragEndEvent` objects.
- **Three submit-guard branches**, each sitting behind a button that is already
  disabled on the same condition. Reaching them means driving the component into
  a state the interface does not offer.

Two entries left this list. **`exportService.ts` was 0%** — only 2 of its 6
functions are exported, the rest reachable only through real DOM manipulation and
JSZip archive building — and now reads 100% statements, 94.80% branches.
**`DsoExplorer.tsx` was the largest genuine gap at 72% statements** and now sits
at 94.40%, over 358 branches — the most branching file in the frontend, and
still 89.38% of them covered after v2026.09.6 grew it again.

---

## DSO map site suite (Vitest)

`packages/dso-map-site`, new in v2026.12.0. Vitest with `jsdom`, without a component
library, since the site has none.

| File | Tests | Covers |
|---|---:|---|
| `app.test.ts` | 21 | The page: loading, choosing, redrawing, the search field, the contact address |
| `model.test.ts` | 14 | States, percentages, the colour scale, sorting and searching |
| `api.test.ts` | 7 | Reading the backend's answers |
| `buildInfo.test.ts` | 6 | The build line, *local build* included |
| `mapStyle.test.ts` | 5 | A solid or pattern of its own for every state |
| `socialCard.test.ts` | 4 | The card per environment |
| `urlState.test.ts` | 3 | The pickers in the query string |
| `dom.test.ts` | 2 | The helpers that build the page |

---

## The per-file branch floor

Since v2026.09.2 both runners enforce **80% branch coverage per file**, natively:
`jest.config.js` takes a glob key it applies to each matching file individually,
`vite.config.ts` takes `thresholds: { branches: 80, perFile: true }`.

`perFile` is the mechanism, not a detail. Against a package *average* the
threshold is inert — the frontend sits at 92.94% and the backend at 91.99%, so a
single file dropping to 40% would barely move either. Branches specifically,
because statement and line coverage largely restate *"was this file imported"*,
while an uncovered branch is a decision no test has ever checked.

**Branches only.** A functions floor would fail today, and is not a companion
setting to add without measuring first.

**Every file meets it.** At v2026.11.3, measured with the thresholds live,
**zero files are below 80% branches in either package** — 65 instrumented files
in the backend, 104 in the frontend. Both runs enforced the floor and neither
reported a threshold failure,
which is the only claim worth making here: a threshold that is never exercised is
a comment, not a gate.

### The floor at work: v2026.11.2

The floor has stopped a deploy. The sign-in work ([#163](https://github.com/open-regels/linked-data-explorer/issues/163)) reached `acc` with three new files under 80% branches: `services/testDeploy.service.ts` at 66.7% in the backend, and `services/auth.ts` at 76.5% and `components/common/LocalOnly.tsx` at 75% in the frontend. The ACC deploy checks failed on them, and the answer was tests, not a lower floor. `9112835` covers the hourly cleanup, the token name fallback, a refresh without a token, a browser without `BroadcastChannel` or storage, and both variants of the local-save notice. At the 12 November measurement the
three read 88.88% of 27, 94.11% of 34 and 100% of 4; at the 22 November
measurement, 88.88% of 27, 94.44% of 36 and 100% of 4.

### The margin, and why it needed widening

The floor landed measured-clean but with none to spare:
`ChainBuilder/TestCasePanel.tsx` sat at **exactly 80.00%**, with thirteen more
files between 80 and 85. The first uncovered branch added to any of them would
have turned CI red on an unrelated change — which is how a floor stops being read
as a floor and starts being read as an obstacle.

v2026.09.2 raised twelve files. Of the frontend files carrying at least one
branch — **93 of 104** at v2026.11.3 — **three are below 85%**: `GraphView.tsx` at
82.25%; `common/LockedAction.tsx` at 83.33% of 6, one uncovered branch, new in
v2026.11.2; and `BpmnModeler/BpmnCanvas.tsx` at 84.27%, which v2026.10.2 took below
85% (see below). `GraphView.tsx`'s eleven remaining uncovered branches are all inside
d3's force-simulation tick and drag handlers — `d.x || 0` position fallbacks,
`if (!event.active)` drag guards — which need a running simulation and
synthesised drag events to reach. That is a d3 harness, not a test of this
component. The config comment says so, so that whoever next turns this red knows
the answer is to test their new branch rather than lower the floor.

**The backend's margin.** Of its **65 instrumented files, 59** carry a branch,
and **one** sits between the floor and 85%: `services/dmn-validation.service.ts`
at 84.97%. `middleware/auth.middleware.ts`, new in v2026.11.2 at 82.75% of 29,
gained eleven branches in v2026.11.3, all covered, and reads 87.50% of 40.
`services/sparql.service.ts`, at 82.85% of 70 branches the tightest backend file
until v2026.11.0, gained 26 branches with the `dct:requires` query and seven
more in v2026.11.3, and reads 86.40% of 103. `utils/outboundHttp.ts`, flagged here at v2026.09.5 as the likeliest
place for the next uncovered branch to land, was given margin in v2026.09.6 and
now reads 85.71%; `utils/outboundUrl.ts` sits just above it at 85.48%.

The per-file figures in this section are **from the v2026.11.3 measurement**
of 22 November 2026. They are taken from the coverage map in each runner's JSON
report and truncated to two decimals, as Istanbul prints them. Against v2026.11.2
two rows changed in the backend list and none in the frontend list.
`middleware/auth.middleware.ts` (now 87.50% of 40) and `services/sparql.service.ts`
(now 86.40% of 103) leave the backend list; `utils/outboundHttp.ts` (85.71% of 21)
and `services/operaton.service.ts` (85.92% of 135) enter it. `BpmnCanvas.tsx` reads
**84.27% of 248**: it counts two more branches, one of them covered, so it has 39
uncovered. The modules v2026.11.2 added read 88.88% or more:
`services/testDeploy.service.ts` 88.88% of 27, `services/auth.ts` 94.44% of 36,
and `common/LocalOnly.tsx`, `common/SignInMenu.tsx`, `hooks/useAuth.ts` and
`utils/authProblem.ts` 100%.

The tightest files in each package, for anyone about to add a branch to one:

| Package | File | Branches | Of |
|---|---|---:|---:|
| backend | `services/dmn-validation.service.ts` | 84.97% | 233 |
| backend | `routes/dso.routes.ts` | 85.04% | 107 |
| backend | `utils/outboundUrl.ts` | 85.48% | 62 |
| backend | `utils/outboundHttp.ts` | 85.71% | 21 |
| backend | `services/operaton.service.ts` | 85.92% | 135 |
| frontend | `components/GraphView.tsx` | 82.25% | 62 |
| frontend | `common/LockedAction.tsx` | 83.33% | 6 |
| frontend | `BpmnModeler/BpmnCanvas.tsx` | 84.27% | 248 |
| frontend | `DocumentComposer/AssetLibrary.tsx` | 85.71% | 21 |
| frontend | `DocumentComposer/DocumentComposer.tsx` | 86.25% | 80 |

Note the branch *counts* beside the percentages. `AssetLibrary.tsx` at 85.71% of
21 branches is three uncovered decisions and one new `if` away from red;
`dmn-validation.service.ts` at 84.97% of 233 has thirty-five uncovered and far
more room to absorb a change. A percentage alone does not tell you which files
are actually fragile.

### Every new test was mutation-checked

A test written against code that already exists **passes on its first run**,
which proves nothing about whether it can fail. Each of the 31 tests written for
the floor had the branch it targets deliberately broken and had to fail before it
was kept.

That caught **five tests asserting nothing**. Four share a shape worth knowing on
any React codebase: an assertion that *"nothing happened"* stays true when the
handler **throws** partway through, because React surfaces an error thrown inside
a click handler on `window`'s `error` event rather than rejecting the click. The
test sees no state change and passes — for the wrong reason. See
[Raising coverage without writing hollow tests](../../contributing/coverage-floor.md#raising-coverage-without-writing-hollow-tests).

---

## When the frontend suite fails only in parallel

Vitest runs test files in parallel by default, and on a loaded machine that can
produce failures that are not defects. This happened during the v2026.09.6
measurement and is documented here because the diagnosis is reusable, not because
anything was wrong with the code.

**What was seen.** The first `npm test -w packages/frontend` run reported
`Test Files 1 failed | 74 passed (75)` and `Tests 2 failed | 1257 passed (1259)`.
Both failures were in `components/DsoExplorer/DsoExplorer.test.tsx`, both with
the same message, `Error: Test timed out in 5000ms`:

- *Authority option labels carry no level prefix, so native type-ahead works on
  the short name*
- *switching Activities → Quality Profile → Activities preserves the selected
  authority and its filtered list*

**What establishes it as contention.** A failure inside a full parallel run is
not a finding until it has been reproduced on its own, so three runs were done
before any conclusion was drawn — and the failing run itself took **201.5 s**,
more than three times its normal 64.6:

| Run | Result |
|---|---|
| The file alone — `npx vitest run src/components/DsoExplorer/DsoExplorer.test.tsx` | **88 passed, 0 failed**, 64.55 s. The two named tests took **1632 ms** and **676 ms** |
| The whole suite serially — `npx vitest run --no-file-parallelism --coverage` | **75 files, 1259 tests, all passed**, 375.0 s |
| The same parallel command again, unchanged | **75 files, 1259 tests, all passed**, 64.58 s |

(The first and third rows landing within 0.03 s of each other is coincidence, not
a transcription slip — one file under no contention happens to cost about what
all seventy-five cost when the pool is healthy.)

Two tests that need 1.6 s and 0.7 s do not fail a 5000 ms budget because of
anything in the component. And the retry passing outright settles it: this was
not even a reproducible ordering problem, it was one starved run.

**The diagnostic that makes it legible** is in Vitest's own summary line. Compare
the `environment` figure across the three runs:

| Run | `environment` |
|---|---:|
| The failing parallel run | **862 s** |
| Serial | 121 s |
| The single file alone | 2.95 s |

862 seconds spent constructing test environments, against 121 for the same work
done one file at a time, is a worker pool contending for a machine that had
nothing left to give. When environment setup alone eats that much wall clock, a
5000 ms `findBy*` budget that normally resolves in 1.6 s expires — and the test
that reports the timeout is simply whichever one was waiting when the machine
stalled, not the one at fault.

!!! warning "Do not answer this with a standing `--no-file-parallelism`"
    Serial execution makes the symptom go away and costs more than it saves.
    It is **5.8× slower here** — 375 s against 64.6 s — on every run, forever.
    It diverges local runs from CI, where the Azure workflows still run the
    suite in parallel, so the configuration that is green locally is not the
    one being gated. And flakiness under parallelism is usually a real defect
    — shared module state, an unisolated temp directory, a port collision — so
    switching it off converts a signal into silence.

    `--no-file-parallelism` belongs in the diagnosis, as above, and not in a
    config file.

**If it recurs**, the fix belongs at that file's own boundary: a per-file
`testTimeout` on `DsoExplorer.test.tsx` with a comment naming the contention it
is sized to survive, so the next reader knows the number is deliberate rather
than arbitrary. Not a global timeout, and not a global parallelism setting.

**The v2026.09.6 figures were the clean runs.** Its 75 files and 1259 tests were
confirmed by both the serial run and the second parallel run, which agree
exactly; the 64.6 s quoted above was the parallel run's time, since parallel is
what `npm test` and CI actually do. The v2026.11.1 figures came from a parallel
run in which all 1464 passed.

**It recurred at v2026.11.2.** The 12 November parallel run reported
`Test Files 1 failed | 91 passed (92)` and `Tests 1 failed | 1564 passed (1565)`.
The failure was the first of the two tests named above, *Authority option labels
carry no level prefix…*, timed out at 5000 ms in the same file, and the run's
`environment` figure was **1009 s**. Run alone,
`npx vitest run src/components/DsoExplorer/DsoExplorer.test.tsx` passed 88 of 88.
So the v2026.11.2 figures were 1565 tests; one failed in
the parallel run under load and passed in isolation (88/88 for that file). The
coverage figures come from that same parallel run. The per-file `testTimeout`
proposed above has not been added.

**v2026.11.3 was measured serially.** The 22 November frontend run used
`--no-file-parallelism`, and all 1568 tests passed, so it neither confirms nor
rules out a recurrence under parallel load.

**It recurred at v2026.11.4.** The 28 November `npm test` run reported
`Test Files 1 failed | 91 passed (92)` and `Tests 1 failed | 1567 passed (1568)`.
The failure was again *Authority option labels carry no level prefix…*, timed
out at 5000 ms in `DsoExplorer.test.tsx`, and the run's `environment` figure was
**920.94 s**. Run alone, the file passed 88 of 88, so the v2026.11.4 figures
were 1568 tests, all passing, and the timeout is not a defect.
No test file changed in that release.

**v2026.12.1 was measured serially.** All 1586 tests passed on 4 December with
`--no-file-parallelism`, which says nothing about a recurrence under parallel load.

**v2026.12.3 was measured with the runner's default parallelism**, the package on its
own. All 1596 tests passed on 12 December.

**It recurred at v2026.12.6, in another file.** The first 17 December run of the
package reported `Test Files 1 failed | 97 passed (98)` and
`Tests 1 failed | 1674 passed (1675)`. The failure was
`src/config.readers.test.ts > importing a former reader without config.js > ./App.tsx imports without throwing`,
timed out at 30 s, and the run's `environment` figure was **434.19 s**, against
194.29 s in the clean run. Run alone, the file passed 23 of 23, and a second full run
passed 98 of 98 files and 1675 tests. So the v2026.12.6 figures are 98/98 on a clean
run; one 30 s import timeout under load in the first full run, 23/23 in isolation.
Load contention, not a defect.

**It recurred twice at v2026.12.7, once in each file.** On 19 December the first full run
timed out on the same `./App.tsx` import, and the second, run beside another suite, on
*Authority option labels carry no level prefix…* in `DsoExplorer.test.tsx` at 5000 ms.
Run alone, the files passed 23 of 23 and 91 of 91, and a third full run with nothing
beside it passed 98 of 98 files and 1675 tests.

---

## Defects the tests found

Six real problems surfaced from writing tests rather than from use. The two at
the end are the reverse case — one a test locked in, and one the suite was well
placed to catch and did not.

**`tsconfig.eslint.json` excluded every test file from linting.** It extended
`tsconfig.json` without overriding its `exclude` of `**/*.test.ts`, so ESLint's
type-aware parser could not see a single test file. Latent only because the
repository had no test files until P0.

**`.gitignore`'s blanket `*.js` rule blocked `jest.config.js`.** The rule existed
for compiled TypeScript output, but silently prevented the hand-authored Jest
config from ever being tracked.

**Ten CPRMV validation rules were dead code.** The backend coverage campaign in
v2026.08.2 documented — as a testing-scope decision, then fixed two commits later
— that `cprmvAttr()` called libxmljs2's attribute *setter* rather than a
namespaced getter, threw, and had its throw swallowed by its own `catch`.
`EXEC-002`–`EXEC-010` and `CON-001`–`CON-003` had therefore never fired for any
DMN while the validator reported clean results. See
[DMN Validation Reference](../reference/dmn-validation-reference.md).

**`assetService.ts` had a cross-test-polluting module-level cache**, found in P5
and fixed by giving each test a distinct dataset name.

The last two were first written up as *documented quirks* — pre-existing,
unrelated to the test that found them, and left alone on purpose. Both were
fixed on 20 August 2026 once the CI gate made an unexplained red run expensive.

**The error overlay was unreachable from the Orchestration view.** It lived
inside `App`'s right panel, which is itself hidden whenever `viewMode` is
Orchestration — so a failed cache refresh, triggerable only from that view, set
the error state correctly and had nowhere to render until the user happened to
navigate elsewhere. Documented as a quirk when first found, fixed on 20 August
2026 by lifting the overlay to be a direct child of the workspace container, so
it renders in every view. `App.test.tsx` now asserts the error appears on the
view that caused it, and is dismissible there.

**The deploy modal's process key was always the literal string `"process"`.**
`doc.querySelector('process')` is a CSS *type* selector, which matches only the
null namespace and so never found the `<bpmn:process>` element that real
`bpmn-js` output always emits; `BpmnCanvas` fell through to its own fallback
every time. Sub-process lookups by `calledElement` failed the same way. Also
documented as a jsdom quirk when first found — the fixture behind that reading
declared none of the prefixes it used, so `DOMParser` rejected it outright and
returned a `<parsererror>` document in which nothing was findable under any
lookup, masking the real defect underneath. Fixed on 20 August 2026 with a
`findProcessElement` helper matching on local name across namespaces, and the
fixture made well-formed.

### The one a test locked in

**The SHACL validator passed every file it had not checked, and a unit test
required it to.** Production reported every file *Valid · All checks passed* with
all three shape layers *Not loaded*, while acceptance found the same file invalid
with 25 errors. The production deploy workflow had never copied the shapes into
the package, and the service computed `valid` from errors alone — so a layer that
never loaded, and therefore reported no errors, counted as a pass. A test
asserted exactly that: missing shapes, zero errors, `valid: true`. It was green
for the wrong reason, and it would have stayed green through any fix that kept
the behaviour. v2026.09.5 made `valid` require every layer to have loaded, and
the test now asserts the opposite.

A test that pins today's behaviour is worth only as much as the behaviour. Before
locking one in, ask what the output *should* be when the input is missing — not
what it happens to be.

### The one the tests missed

**Four of the five E2E fixture BPMNs were undeployable for weeks.** BPMN 2.0's
`tProcess` is an ordered sequence — `laneSet*`, `flowElement*`, `artifact*`,
`resourceRole*`, `correlationSubscription*`, `supports*` — so once an artifact
appears, no further flow element may follow it. The commit that added the
on-canvas "E2E FIXTURE" warning inserted its `textAnnotation` and `association`
directly after the first flow element in each file, and Operaton's XSD
validation rejects the whole deployment on sight:

```
cvc-complex-type.2.4.a: Invalid content was found starting with element
'{http://www.omg.org/spec/BPMN/20100524/MODEL}scriptTask'. One of
'{…}artifact, {…}resourceRole, {…}correlationSubscription, {…}supports'
is expected.
```

`TreeFellingPermitSubProcessE2E` was the one file with its banner correctly at
the end of the process, and the only one that deployed.

This is worth recording precisely because the suite had every opportunity. The
manifest integrity test read each BPMN, checked that the file existed, that its
process id matched the declared `processDefinitionKey`, and that a shell's
`calledElement` references resolved to its nested sub-processes — but never that
the document would survive the validator it was written for. These fixtures are
hand-edited and never round-trip through bpmn-js, which would have re-serialised
them into schema order and silently repaired the mistake, so nothing else stood
between the edit and a failed deploy.

The fix was a pure move of each banner to just before `</bpmn:process>`; all five
now validate against `bpmn-moddle`'s `BPMN20.xsd`. The integrity test gained a
fifth case asserting the ordering rule directly, confirmed failing against the
broken fixtures before it was allowed to pass.

---

## End-to-end journeys

Since v2026.12.4 the repository has its own browser suite
([#423](https://github.com/open-regels/linked-data-explorer/issues/423),
[#424](https://github.com/open-regels/linked-data-explorer/issues/424)). The workspace
`packages/e2e` holds Playwright journeys that run against the **built** frontend and
backend: Chromium only, one worker, no retries, and `forbidOnly` in CI.
`npm run test:e2e -w @linked-data-explorer/e2e` builds both packages
(`scripts/build-apps.mjs`), then Playwright starts them and stops them when the run
ends:

| Server | Address | Notes |
|---|---|---|
| Backend | `http://127.0.0.1:3101` | `node ../backend/dist/index.js`, started from `packages/e2e`, where no `.env` can load, with the settings in `BACKEND_ENV` (`playwright.config.ts`); Playwright waits for `/v1/health/ready` |
| Frontend | `http://127.0.0.1:4173` | `vite preview` of a build whose `config.js` names only the backend above |

**It never reuses a running server.** Both servers have `reuseExistingServer: false`,
so a port already in use fails the run, and the ports stay clear of the dev servers on
3000 and 3001. The backend gets a made-up TriplyDB on a `.invalid` host, which never
resolves, so the run never reaches a real TriplyDB.

### The journeys

20 tests in 13 files under `packages/e2e/journeys`:

| File | Tests | What it proves |
|---|---:|---|
| `triplydb-read-target.spec.ts` | 4 | The read target is built from the backend's settings; the explorer offers its endpoints in the header and the settings panel; Reset Defaults brings them back; with the read target answering `503` the explorer still starts, with the notice and no presets |
| `assets-api.spec.ts` | 2 | An author saves, lists and deletes forms and document templates through the API; without a token the save is refused |
| `dmn-validation.spec.ts` | 2 | A valid DMN shows as valid; one with an unknown hit policy shows its finding |
| `shacl-validation.spec.ts` | 2 | A conforming TTL passes in file mode; a non-conforming one shows its violation |
| `harness.spec.ts` | 2 | The backend starts where no `.env` can load, and no running server is reused |
| `assets-bpmn.spec.ts` | 1 | Signed in, a process is saved to the shared library, loads in a second browser and is deleted there |
| `author-deploy.spec.ts` | 1 | As an author, a DMN deploys untenanted and evaluates, exactly at its boundary |
| `bpmn-local-save.spec.ts` | 1 | A change to a process survives a reload |
| `bundle.spec.ts` | 1 | The built frontend calls no production host: `config.js` names the run's backend, Keycloak, CPSV Editor and Operaton stand-in, and the bundle inlines none of them |
| `changelog.spec.ts` | 1 | The changelog shows the first entry of `changelog.json` |
| `deploy-fixtures.spec.ts` | 1 | The e2e fixture bundle deploys to the run's engine through the run's backend, signed in as `lde-e2e` |
| `sign-in.spec.ts` | 1 | Signed in through *Medewerker* in the popup, the app shows an author, and signs out again |
| `test-deploy.spec.ts` | 1 | Signed out, a DMN deploys to `TestOnly` and evaluates there, and without the tenant it does not answer |

### In CI

`e2e.yml` runs on every pull request into `acc`, with no path filter, a 30-minute
limit and read-only permissions; its job, **`E2E`**, is a required check on `acc`.
The job starts its services with the reusable stack action
`.github/actions/lde-stack`: Operaton 2.1.5 on port 8081 with authentication off,
Keycloak 23.0 on 8080 with the committed CI realm (`packages/e2e/keycloak/ronl-ci-realm.json`:
realm `ronl`, role `lde-author`, and a throwaway `lde-e2e` user and client, CI-only),
and Postgres 16 with the database `lde_e2e` and a throwaway password, all pinned by
digest. The harness still builds and starts the backend from the pull request's own
code. The job also checks out the CPSV Editor's repository read-only at a pinned
commit, because the fixture bundle reads one decision from it. It runs
`npm run test:support` first, installs Chromium through the workspace's
`install:browser` script, never `npx`, runs the journeys, and uploads the report on
failure.

A second job, **`Stack action (backend)`**, runs the stack action as the CPSV Editor
and the RONL Business API use it, with the released `lde-backend` image, pinned by
version and digest, and then deploys and evaluates a DMN as an author against that
backend. It guards the action for its consumers and is not a required check.

A third job, **`TTL editor journeys`**, runs the CPSV Editor's own journeys, at a pinned
commit of its repository, against a backend built from the pull request. It stops a
backend change that would break the editor before it merges, and is a required check on
`acc` since 17 December 2026.

**Measured.** The E2E run on the v2026.12.8 release pull request
([#498](https://github.com/open-regels/linked-data-explorer/pull/498), run 51781096619,
25 December 2026): Playwright reported 20 passed (19.6s) in `E2E` and 3 passed (10.7s)
in `TTL editor journeys`. The journeys were not run
locally for this page.

### Locally

Locally the run uses the RONL Business API stack: `ronl-operaton`, its Keycloak with
realm `ronl`, and a throwaway database `lde_e2e` in `ronl-postgres`. Every service must
be on this machine; a shared engine, a Keycloak elsewhere, or a database other than
`lde_e2e` is refused before any server starts, so the development library
`lde_assets` is never touched. Credentials come from the shell only, never a `.env`:
`E2E_OPERATON_USERNAME`, `E2E_OPERATON_PASSWORD`, `E2E_KEYCLOAK_PASSWORD`,
`E2E_KEYCLOAK_CLIENT_SECRET` and `E2E_DATABASE_URL`. Before any journey the global
setup asks the engine for `/version`, checks that Keycloak is up, that realm `ronl`
exists, that the `lde-e2e` sign-in is accepted and that the client accepts this run's
redirect, and names what to fix when one is not. The journeys that sign in keep no
Playwright trace outside CI, since locally a trace would hold real credentials. The
one-time setup is in `packages/e2e/README.md`; see also
[Local Development](local-development.md#browser-journeys).

**`npm run test:support`** runs the harness's own checks with `node --test`, no
browser: the database, Keycloak, Operaton, realm, stack-action, trace and wait rules,
63 tests in 9 files. On 19 December 2026 all 63 passed.

### `e2e-fixtures/` is not this suite

**`e2e-fixtures/` is a deployable bundle, not a test suite.** It holds **335 files** —
224 `.form`, 80 `.document`, 20 `.bpmn`, 9 `.dmn`, `manifest.json` and a `README.md` — and
no spec of any kind. The directory name describes *what the fixtures represent*, a
deployable end-to-end bundle, not a runner that lives there.

Four **backend Jest tests** parse and cross-check the bundle as data —
`e2e-fixtures.test.ts`, `e2e-fixture-decisions.test.ts`,
`example-fixture-parity.test.ts` and `public-example-fixture-parity.test.ts`, 44
tests between them. The bundle is *executed* by the RONL Business API's E2E suite, in
that repository, and since v2026.12.4 also by this repository's own
`deploy-fixtures.spec.ts`, which deploys it to the run's engine through the run's
backend. See [The one the tests missed](#the-one-the-tests-missed) for what deploying
it only elsewhere cost once.

The root script `npm run e2e:deploy-fixtures` (`scripts/deploy-e2e-fixtures.mjs`), new
in v2026.10.0, is the **deploy helper** that journey and the RONL Business API use: it
puts the `e2e-fixtures/` bundle on an Operaton on this machine through an LDE backend —
the shared decisions without a tenant, then each manifest process with its
sub-processes, forms and documents under its tenant — and refuses an LDE backend whose
Operaton is not on this machine. Since v2026.11.2 it signs in first: it gets a token
for the `lde-e2e` account (realm role `lde-author`) from Keycloak through the
confidential client `lde-e2e` and sends it on every write, so the bundle deploys
untenanted rather than as anonymous `TestOnly` test deploys. It needs
`LDE_E2E_PASSWORD` and `LDE_E2E_CLIENT_SECRET`, and reads `KEYCLOAK_URL` (default
`http://localhost:8080`) and `LDE_E2E_USERNAME` (default `lde-e2e`). It renews the
token when less than 30 seconds of it remain, and retries a write once with a fresh
token on a `401`. Its preflight treats an Operaton that answers `401` or `403` as up;
given `OPERATON_USERNAME` and `OPERATON_PASSWORD`, it logs in to show the engine's
version.

---

## What this page does not measure

Three gaps, named so that nobody reads a figure here as covering them:

**Runner times that carry across.** The 25 December runs took the packages
on a workstation, so its 52.88 s and 32.24 s say nothing about how long the CI
step takes. The counts and coverage are unaffected.

**The browser journeys on a workstation.** Their 20 tests and 19.6 s are CI's, on the
job's own services; this page did not run them locally.

**Per-test-file coverage attribution on the frontend.** Vitest's v8 coverage is
whole-run: it reports what the suite as a whole covered, not what each test file
contributed. Where the v2026.09.6 table near the top of this page pairs a new
test file with a coverage figure, it is pairing a file with *its obvious
subject*, which is an editorial judgement, not a measurement. Two test files
touching the same module cannot be told apart by these numbers.

**Deltas before v2026.10.1.** The v2026.12.7 delta compares the totals and the new file of 19 December with those of 17 December, and the changed file with the count this page gave before. The v2026.12.6 delta compares the 17 December totals and the new files' counts with the per-file counts this page gave at v2026.12.3; growth inside existing files is given only as a remainder. The v2026.12.3 delta compares the 12 December
runner reports with the per-file counts this page gave at v2026.12.2. The v2026.12.0
and v2026.12.1 delta compares the 4 December runner reports with the per-file and
per-area counts this page gave at v2026.11.4.
The v2026.11.4 delta compared the 28 November totals with the 22 November ones; no
test file changed in between. The v2026.11.3 delta compares the
22 November runner reports with the per-file counts this page gave at
v2026.11.2, completing them from the diff where the page gave none. The
v2026.11.2 delta compared two runner reports test file by test file, the
7 November run and the 12 November run. v2026.11.1's compared the 10 October run and the 7 November run per area,
with the split inside an area read from the diff. v2026.10.2's compared the 6 October
run at v2026.10.1 with the 10 October run. v2026.10.1's compared the 3 October run at v2026.10.0 with the 6 October
run. Earlier releases' deltas, v2026.10.0's +2 files and +40 tests among them,
were arithmetic against the **previously published** figures of the release
before, not a fresh measurement of the older commit. If those figures were
wrong, the deltas inherit the error.

Until v2026.11.3, the three CI-only harnesses' checks — 77, 12 and 24 — were
the figures on this page that no run produced: they were counted from their
source. Since the 28 November measurement every harness figure here is a `PASS`
count a run printed, except the one harness that prints no count.

---

## Adding tests

- **Colocate** — `foo.ts` → `foo.test.ts`, beside the source.
- **Backend**: mock the service layer and mount routes in isolation rather than
  booting `index.ts`. Reach for `jest.isolateModules` when a module captures
  state at import time.
- **Frontend**: default to the `node` environment and opt into jsdom per file
  with `// @vitest-environment jsdom`. Use `msw` for network-calling services;
  mock heavyweight editor libraries outright, but prefer the real library when
  it works under jsdom with a small polyfill, as ProseMirror does.
- **Scope components to critical interactions.** Mock already-tested children as
  stubs and test the orchestrator's own state machine.
- **Document what you skip.** Every deliberate omission above is written down
  with its reason; silent gaps are what this suite was built to remove.
- **Update the figures on this page** when a phase lands, from a real run rather
  than an estimate.

---

## Roadmap

**Close the remaining frontend gaps.** Both items that stood here are done —
`DsoExplorer.tsx` went from 72% to 94.40% statements, and `exportService.ts` got
its DOM/JSZip harness and reads 100%. What is left is `GraphView.tsx` at 82.25%
branches, which is a deliberate hold rather than a gap, and `BpmnCanvas.tsx`,
which v2026.10.2 took to 84.03% of a larger branch count and which reads 84.27% at v2026.11.3: see
[The per-file branch floor](#the-per-file-branch-floor).

**Put the dossier harness in CI.** The root has a script for eight of the thirteen
harnesses, `npm run test:scripts`; the promotion, lockfile, lockfile-completeness,
dependency-gate, regular-files, SBOM, dependency-review and image-tags harnesses run in CI, and since v2026.10.0 `test:scripts` runs
on Windows too. One thing remains: `scripts/dso-dossier.test.mjs` still runs in
no workflow and no hook, so its 24 checks protect the dossier renderer only as
long as someone remembers. The same holds for the boundaries, wake, fixtures-wait and TriplyDB-warning
harnesses of v2026.12. See
[Script harnesses outside `npm test`](#script-harnesses-outside-npm-test).

**Deliberately out of scope for now:** visual regression and a cross-browser matrix.
The browser journeys run in Chromium only; see
[End-to-end journeys](#end-to-end-journeys), which also says what does and does not
live under `e2e-fixtures/`. They do not exercise the Content-Security-Policy, which
only Azure Static Web Apps and the container image serve.

**Run the SHACL smoke checks in CI.** `npm run test:shacl-smoke -w packages/backend`
runs the four checks against the real shapes, which the stubbed Jest suite cannot
load; until a workflow runs it, a shape or validator change that alters what they
pin is noticed only by hand ([#352](https://github.com/open-regels/linked-data-explorer/issues/352)).
