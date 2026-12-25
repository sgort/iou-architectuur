---
component: CPSV Editor
---

# Testing

The CPSV Editor's automated test suite runs on **Vitest**, and covers the
pure-logic core the editor depends on — TTL generation and parsing, DMN XML
handling, validators, the iKnow import mapping — plus the state hooks, the
network-boundary utilities, every tab component, and five Playwright journey specs,
which both deploy jobs run before every deploy.

The testing roadmap that ran from P0 to P7 is **complete**: every phase has
landed, and the per-file 80% branch floor is enforced natively by the runner.

!!! info "Figures on this page are measured, not estimated"
    The unit-suite totals below were re-measured against **v2026.12.6** on
    **25 December 2026**, on a tree equal to `main` (`d05e69d`) for the suite, on
    Vitest 5 and Node 24.24.0, the version `.nvmrc` names and CI runs. The
    full run with coverage (`npm run test:ci`) reported **82 files and 1,006
    tests, all passing, in 65.67 s** (Vitest's own duration; 84 s wall clock).
    v2026.12.6 changed no test file and no file under `src/` besides the
    changelog, so the counts per file are those of v2026.12.5. The **per-file
    and per-directory coverage rows are from the 19 December 2026 measurement**
    of v2026.12.5 at `f0aea8a`; only the overall totals are from this one. The
    scripts outside Vitest have their own self-tests, all passing on
    19 December: `test:runtime-config` (121 checks), `test:serve` (74; its
    SIGTERM check skips on Windows), `scripts/image-tags.test.mjs` (22),
    `scripts/check-lockfile-complete.test.mjs` (34),
    `scripts/check-supply-chain.test.mjs` (13) and `e2e/localGuard.check.mjs`
    (13). v2026.12.6 added `scripts/check-regular-files.test.mjs` (eight tests, run by the `lockfile-review` job;
    `node --test` passed all eight locally on 25 December 2026). The release's
    SBOM is committed as `docs/sbom/ttl-editor-2026.12.6.cdx.json`.
    The **end-to-end journeys were not run locally**. Their figures come from CI:
    the production deploy of v2026.12.6 (*Deploy PROD (white-sky)* run #132, head
    `d05e69d`, 25 December 2026) ran the stack-free journeys, **4 passed in
    5.3 s**, and then the whole suite against the job's own LDE stack, **7 passed
    in 15.2 s**. The same run's unit suites reported 82 files and 1,006 tests, all
    passing. Rerun the commands in
    [Running the tests](#running-the-tests) to reproduce the unit figures.

**At a glance:** 82 files · **1,006 tests** · all passing · 65.67 s for a full run
with coverage on this measurement (v2026.12.6, 25 December 2026), plus **five
journey specs, seven tests**, which both deploy jobs run before Deploy.

Coverage: **92.60% statements · 90.24% branches · 84.09% functions · 93.31%
lines**, with every file at or above the 80% branch floor.

!!! danger "Measure after `npm ci`, never after `npm install`"
    `npm install` has reported *"up to date"* here while `node_modules` still
    held the **old** versions of a just-bumped dependency — npm had written the
    new ones into its hidden lockfile without replacing the package directories.
    A run against that tree reports a green suite measured on the wrong
    instrument. CI is immune because it installs with `npm ci` on a clean
    runner; a local run is not.

---

## Running the tests

All tests run on **Vitest** 5. `react-scripts` and Create React App are gone as
of v2026.09.1 — see [The Vite migration](#the-vite-migration). Run everything
from the repository root after `npm ci`.

| Command | Scope | Suites | Tests |
|---|---|---:|---:|
| `npm run test:ci` | Everything, once, with coverage | 82 | 1,006 |
| `npm test` | Everything, interactive watch mode | 82 | 1,006 |
| `npm run test:generator` | TTL generator regression tests | 10 | 147 |
| `npm run test:roundtrip` | TTL round-trip, parser and import tests (P1) | 5 | 63 |
| `npm run test:app` | The `src/App.*` suites and `src/startApp` | 8 | 48 |
| `npm run test:p2` | Pure-logic utilities, the vendor-logo scaler, `src/config.js`, and the versions of the rules, and the phase-script guard (P2) | 15 | 264 |
| `npm run test:p3` | State hooks (P3) | 3 | 40 |
| `npm run test:p4` | Network-touching utilities and sign-in state (P4) | 7 | 96 |
| `npm run test:p5` | Tab components, PreviewPanel, PublishDialog, sign-in controls (P5) | 29 | 247 |
| `npm run test:p6` | `DMNTab`'s full lifecycle (P6) | 7 | 116 |
| `npm run test:e2e` | Playwright journeys (P7) — **needs a live stack** | 5 specs | 7 |
| `npm run test:e2e:stack-free` | The journeys tagged `@stack-free`, against the built `dist/` | 2 specs | 4 |
| `npm run test:runtime-config` | The runtime-config generator and dist check, outside Vitest | — | 121 checks |
| `npm run test:serve` | The container image's static server, outside Vitest | — | 74 checks |

Each scoped script has a `:watch` counterpart. Every test file belongs to at
least one phase script: `src/testing/phaseScripts.test.js` (3 tests, run by
`test:p2`) reads the scripts from `package.json`, walks `src/` and fails, naming
the file, when a test file matches no phase script's filter, or when a `:watch`
script selects other files than its run script. The filters are path substrings
and may overlap, and since v2026.12.5 two files run twice: `test:p2`'s filter
`ruleVersions` also selects `App.ruleVersions.test.jsx` (10 tests, in `test:app`)
and, on Windows, where the filter ignores case, `RuleVersionSection.test.jsx` (5, in
`test:p5`). So the eight counts above add up to 84 files and 1,021 tests, against the
full run's 82 and 1,006.

### End-to-end journeys need a live stack

`test:e2e` drives the real application against a real backend and a real engine,
with nothing mocked between the browser and Operaton. Three of the seven tests —
the authoring, round-trip and normbedragen journeys — need the Linked Data Explorer
backend, Keycloak and an Operaton engine. The other four need none of them and are
tagged `@stack-free` in their titles: the Amsterdam re-import journey and the three
preview-header tests. The preflight below is a fixture that only the three stack
journeys use.

**Both deploy jobs run the journeys before Deploy** (since v2026.12.1). After the
build and the *Shipped configuration* check, the job installs Chromium and runs
`npm run test:e2e:stack-free`, which serves the `dist/` about to ship with
`vite preview` on `:4174` — it never builds it — and runs only the `@stack-free`
tests. It then starts an LDE stack of its own with linked-data-explorer's
`lde-stack` action, pinned by a commit on LDE's `acc`: since v2026.12.4 the backend
is LDE's released image, `ghcr.io/open-regels/lde-backend`, pinned by version and
digest, with Keycloak and its CI realm, and Operaton and Postgres from copies on
GHCR. The job runs `npm run test:e2e` against the dev server on `:3000` and that
stack, signing in with the CI realm's throwaway user, so no secret is involved. The
stack is never ACC or PROD: each has its own engine with real deployments (separate
since v2026.12.6). A
failing journey stops the job before Deploy and uploads its report; *Stop the LDE
stack* then removes every LDE container, and fails, so Deploy does not run, if one
survives. A new journey that needs no service joins the stack-free run by carrying
the tag; a stack journey tagged by mistake fails there on its preflight.

In CI Playwright refuses a `test.only` (`forbidOnly`), which would otherwise narrow
the run to one test and still pass. And before the stack journeys run,
`e2e/localGuard.check.mjs` refuses, by name, a backend, Operaton or Keycloak that is
not on the runner, and any `E2E_BASE_URL`; it also checks the URLs the dev server is
served with, `VITE_BACKEND_URL` and `VITE_KEYCLOAK_URL`, resolved as Vite's
development mode resolves them. Run by hand, outside CI, the guard says nothing, so a
run against acceptance stays possible.

**Since v2026.11.1 the three stack journeys sign in first** (noted 12 November 2026).
Deploying needs the `lde-author` role, so each opens the header's **Sign in →
Medewerker** popup and signs in as `lde-e2e` — or `LDE_E2E_USERNAME` — with the password
from `LDE_E2E_PASSWORD`. Set it in the shell that runs the journeys; Playwright loads no
`.env` file:

```bash
LDE_E2E_PASSWORD='<password>' npm run test:e2e
```

That makes Keycloak a third service of the stack: `http://localhost:8080`, realm `ronl`,
with the account that ronl-business-api's `scripts/keycloak-add-lde-clients.sh --with-e2e`
creates and a `ttl-editor` client registered for `http://localhost:3000`, the port
Playwright's `webServer` uses. The preflight below checks Keycloak too: realm `ronl` has
to answer its OpenID configuration, so a Keycloak that is down, or one without the realm,
is named before a journey starts instead of surfacing as a 30-second wait for **Sign out**
in `e2e/signIn.js`. An account without the role fails at sign-in, with that reason.

| Command | What it does |
|---|---|
| `npm run test:e2e` | Headless, and opens the HTML report when it finishes |
| `npm run test:e2e:stack-free` | Only the `@stack-free` tests, against the built `dist/` on `:4174`; run `npm run build` first |
| `npm run test:e2e:headed` | A real browser window, actions slowed to 400 ms |
| `npm run test:e2e:ui` | Playwright UI mode |

A **preflight fixture checks all three services first and names what is missing** —
the backend, Operaton and Keycloak's realm `ronl`, once per run, for the three journeys
that use them — because
the failure otherwise arrives disguised: a connection refused surfaced as an
amber validation banner, or as a deploy that quietly never enabled the Evaluate
button, with the runner then reporting a timeout on a button several steps from
the cause. The backend and Keycloak URLs are read from `.env.development`
(`VITE_BACKEND_URL`, `VITE_KEYCLOAK_URL`) rather than hardcoded, unless
`E2E_BACKEND_URL` or `E2E_KEYCLOAK_URL` overrides them, so the preflight checks the
same hosts the application will call. For Keycloak an answer is not enough: it must
succeed, because a Keycloak without the realm answers 404.

In the stack-free run nothing answers the editor's calls to the backend, so the
run logs failed fetches: the Service tab's
`[RequiredServices] Could not load published services` warning and its amber
"you can still paste a URI" note, and the backend's read target unanswered. That
is expected, not a failure; the stack-free tests assert nothing that needs the
backend.

!!! note "UI mode waits for you to press play"
    An idle UI-mode window with an empty trace pane reads as a hang. It is not:
    the runner discovers the tests and then waits, so no dev server starts and
    nothing reaches the backend until play is pressed.

```bash
# Full suite, non-interactive, with a coverage report
npm run test:ci

# Day-to-day watch mode
npm test

# One layer in isolation
npm run test:p2
```

!!! warning "`npm test` is watch mode — it does not exit"
    Use `npm run test:ci` in CI, scripts, or anywhere a process must terminate.
    `--coverage` lives on `test:ci` and not on `npm test`, so a watch run
    reports no coverage figures.

Under heavy machine load Vitest's fork workers can time out while starting, which
reports files as failed to start although no test failed; rerun the suite on a
quieter machine before reading anything into it.

### Linting and formatting

Not tests, but part of the same pre-push gate:

| Command | What it does |
|---|---|
| `npm run lint` | `eslint .` — the flat config lints `src/**`, `e2e/**`, the root config files and `scripts/**/*.{js,mjs}` |
| `npm run lint:fix` | The same, applying fixable corrections |
| `npm run check-format` | Prettier in check mode over the whole tree |
| `npm run format` | Prettier in write mode over the whole tree |

### Git hooks

Husky installs two hooks:

| Hook | Runs |
|---|---|
| `pre-commit` | `npx lint-staged` |
| `pre-push` | `npm run deps:check`, then `npm run lint`, then `npm run check-format` |

`deps:check` runs first since v2026.09.5: a clone whose install has fallen behind
the lockfile stops there with `npm ci` named, instead of failing lint or the
format check on the wrong tool versions. `npm start` runs the same check before
Vite starts. It also warns when the machine's npm is older than 11.10, which
ignores the 14-day cooldown in `.npmrc` without a word.

!!! important "The hooks do not run the tests"
    `pre-push` gates on the install, lint and formatting only, so nothing client-side stops
    a push that breaks the suite — run `npm run test:ci` yourself before
    pushing. The deploy pipelines do run it, and `Build and deploy ACC` is a
    required check on `acc`, so a pull request that fails the suite cannot be
    merged there; see [CI](#ci).
    Note that `check-format` runs across the **whole tree**, not just staged
    files — a Prettier violation in a Markdown file fails the push just as a
    source file would.

    **Since v2026.09.2 formatting is also checked in CI**, in the `audit` job
    rather than the deploy workflows. Those skip changes confined to `docs/**`,
    `.claude/**` and `**/*.md`, so a check placed there would never see markdown — precisely
    what drifts, since `lint-staged` only formats `src/**` and `package.json` on
    commit.

### CI

Nine workflows run in this repository. Every job runs on `ubuntu-24.04`.

| Workflow | Job | Runs |
|---|---|---|
| **Deploy ACC (orange-beach)** | `changes`, then `Build and deploy ACC` | `changes` decides whether a pull request touches anything outside `docs/**`, `.claude/**` and `**/*.md`; then Node from `.nvmrc` → `npm ci` → `npm run lint` → `npm run test:ci` and `scripts/runtime-config.test.mjs` → `npm run build` → *Shipped configuration* → the stack-free journeys → the LDE stack and the stack journeys → *Stop the LDE stack* → upload `dist/` to acceptance |
| **Deploy PROD (white-sky)** | `changes`, then `Build and deploy PROD` | The same sequence, deploying production; since v2026.12.4 with its own `changes` job |
| **Container image** (`images.yml`) | `build`, `publish` | On every pull request into `acc` or `main`: the server's and the tag rules' self-tests, an image build and its smoke test. On a push to `acc` or `main` it also publishes the image to GHCR — see [Deployment](deployment.md#container-image) |
| **Supply-chain audit** (`zizmor.yml`) | `audit` | On Node 24.24.0: zizmor 1.29.0, `renovate-config-validator --strict`, *Lockfile matches package.json* (`npm ci --dry-run --ignore-scripts`), `npm run check-format`, `npm run check-supply-chain`, and *Verify registry signatures* (`npm run audit:signatures`) |
| **Supply-chain audit** (`zizmor.yml`) | `lockfile-review`, `lockfile-review-comment` | On every pull request: a read-only job runs the self-tests of the lockfile diff, the dependency gate, the lockfile completeness check and the regular-file check (v2026.12.6) and checks `dependency-register.json`, so a malformed register fails even with the lockfile unchanged; it refuses a second npm lockfile or an `npm-shrinkwrap.json`, and a reviewed file that is not a regular file in git (v2026.12.6); when `package-lock.json` or `package.json` changed it then runs the lockfile diff, which compares every locked package with the npm registry, and the dependency gate (v2026.11.3), and refuses a lockfile that lacks a dependency (*Lockfile is complete*, v2026.12.2); a separate job holding the write token posts the one review comment — no unit suites |
| **Semgrep** (`semgrep.yml`) | `scan` | Semgrep Code and Supply Chain — see [Dependency Scanning](../../contributing/dependency-scanning.md) |
| **Close preview environments** | `Close ACC staging environment`, `Close PROD staging environment` | Deletes a pull request's Static Web Apps preview when it closes — no tests, but see below |
| **Dependency audit** (`dependency-audit.yml`) | `dependency-audit` | Daily at 05:17 UTC: `npm audit --package-lock-only` on both `acc` and `main`, failing on a high or critical production advisory — no tests |
| **Release SBOM** (`sbom.yml`) | `release-sbom` | Checks the committed CycloneDX SBOM before regenerating it — strictly on the release pull request, existence only on a push to `main` — no tests |
| **Dependency review** (`dependency-review.yml`) | `dependency-review` | Quarterly, on the second day of January, April, July and October: opens the quarter's review issue for every direct dependency, and since v2026.11.3 lists the register's open overrides and the previous quarter's Renovate security exceptions — no tests |

**Preview environments close from a workflow with no path filter** (v2026.09.6). The
close jobs used to live in the deploy workflows, whose `paths-ignore` applies to the
close event too, so a pull request that changed only documentation never started the
workflow holding its close job, and its preview kept running. Four previews on ACC and
four on PROD had been left that way, each serving a public URL with old code and
holding one of the ten slots the Static Web Apps Standard plan allows. The close jobs
now trigger on every pull-request close for `acc` and `main`; closing an environment
that was never created succeeds and does nothing. GitHub starts no workflow at all for
a pull request with a merge conflict, so the release procedure also runs
`npm run check-previews`, which lists orphaned previews and prints the exact delete
command without running it.

The two deploy workflows run lint and then the full suite, then build the bundle
on the runner, check the `config.js` it is about to ship, and run the journeys; a
failure anywhere blocks the deploy. The deploy action only
uploads `dist/` (`skip_app_build: true`), so the tree the tests ran against is
the tree that ships, on the Node `.nvmrc` names. Until 20 August 2026 the
workflows ran nothing of ours at all: they went from checkout straight to the
Static Web Apps action, which built inside its own container.

Documentation-only changes get **no test run and no preview environment** — if
you changed only Markdown and expected a green tick from the suite, that is why.
On a pull request into `acc` or `main`, the `changes` job decides this and the
deploy job is *skipped*, which reports as a pass; a failed lookup builds in
full. Pushes filter at the trigger with `paths-ignore`. The `audit` workflow goes the opposite way: it has no `branches`
filter and runs on *every* pull request, including one based on another feature
branch. While it had one, a stacked pull request accumulated no audit and GitHub
reported it as clean with zero checks, then blocked it permanently once the base
was retargeted to `acc`.

The `acc supply-chain gate` ruleset makes this *enforcement* rather than
reporting: `acc` requires a pull request, and `audit`, `scan`, `Build and
deploy ACC` and `lockfile-review` are required status checks. A workflow that runs but cannot block is
advice — and requiring the checks without also requiring a pull request would
still let a direct push past them. There are no bypass actors, so this applies to
releases and to the repository owner alike. Since 30 September 2026 the
`main promotion gate` ruleset does the same for `main`: a pull request,
merged with a merge commit, and `audit`, `scan` and, since the v2026.12.4
promotion, `Build and deploy PROD` as required status checks, again with no bypass
actors. A promotion whose lint, tests, build or journeys fail can no longer merge. Neither branch has classic branch protection any more; the
two rulesets are the whole gate. The mechanics are covered in
[Supply-Chain Pinning](../../contributing/supply-chain.md).

!!! note "`audit` does not run the tests, and the deploy job does not run the audit"
    They are separate gates on the same pull request. `audit` reasons about the
    pipeline's own supply chain; `Build and deploy ACC` reasons about the code.
    A pull request into `acc` needs both, and `scan`, to be green before it can
    merge — and because the deploy job skips a documentation-only pull request
    while the audit does not, such a pull request is in practice gated by
    `audit` and `scan` alone.

---

## Test inventory

Test files are colocated with the source they cover (`foo.js` →
`foo.test.js`). Counts are per file, as reported by Vitest.

### Core: TTL generation and parsing

| File | Tests | Style | Covers |
|---|---:|---|---|
| `src/parseTTL.requires.test.js` | 8 | Pure unit, inline Turtle | `dct:requires` read back one per line, as a comma list and as an object list continued onto the next lines; a URI containing field names leaks into none of them; bare `a cpsv:PublicService .` stubs before or after the service never become the service; and a round trip keeps the list (v2026.11.0) |
| `src/parseTTL.predicates.test.js` | 8 | Pure unit, inline Turtle | Bare-named fields read only from their predicate: a sector URI containing "sector" read whole, a description mentioning sector, thematic area, `validFrom` or `validUntil` leaving the field alone, a sector URI inside a required service not leaking into the sector, and the legacy `ronl:` and `cprmv:extends`/`cprmv:confidence` forms still read (v2026.11.2) |
| `src/parseTTL.statementEnd.test.js` | 7 | Pure unit, inline Turtle | A statement ends at its full stop outside literals and IRIs: a closing literal containing ";" still ends a temporal rule, parameter, concept or CPRMV rule; a "." mid-text or only inside an IRI does not; a full stop on its own line, after a typed literal or before a comment still does (v2026.11.2) |
| `src/parseTTL.roundtrip.test.js` | 14 | Real fixtures, no mocks | Parses a real reference export, regenerates TTL from the parsed state, then parses again — comparing business fields between the two parses rather than diffing against the original file's formatting |
| `src/utils/ttlGenerator.sections.test.js` | 29 | Pure unit | The skeleton the others sit in: `generate()` assembles a dozen optional sections, each behind its own condition — service identifier and sector, organisation logo, legal resource, temporal rules |
| `src/utils/ttlGenerator.uris.test.js` | 26 | Pure unit | The URI and date helpers every emitter shares — legal-resource and ruleset URIs, `cprmvValidFrom`, rules-derived dates, CPRMV rule subject URIs. A wrong one does not throw; it publishes a graph that parses and points at the wrong resources |
| `src/utils/ttlGenerator.entities.test.js` | 23 | Pure unit | Parameters, cost, output and the vendor service — above all that an empty field produces **no triple**, never a triple with an empty literal |
| `src/utils/ttlGenerator.versions.test.js` | 12 | Pure unit | The [version list](../reference/namespace-property-reference.md#versions-of-a-services-rules) (v2026.12.5): the `adms` prefix bound once and only when needed, every version named by the service, each version's properties, and the list read back as it was written, with quotes, line breaks and Windows line endings, and kept out of the preserved DMN |
| `src/utils/ttlGenerator.dmn.test.js` | 15 | Pure unit | The DMN section for a model uploaded in this editor — deployment, test and validation history, each optional and each its own predicate; since v2026.12.5 also that an object or a list is written as a JSON string |
| `src/utils/ttlGenerator.cellGrounding.test.js` | 18 | Pure unit | Per-cell `cprmv:Rule` emission, concept dedup, nested `hasPart` for compound cells, and the SHACL-conformance rules — see [Cell-Level Legislative Grounding](cell-level-grounding.md) |
| `src/utils/ttlGenerator.versionTarget.test.js` | 7 | Pure unit | The CPRMV version selector — namespace and shape differences between the `0.4.1` and `0.3.2` targets |
| `src/utils/ttlGenerator.dateAxis.test.js` | 3 | Pure unit | Rules-derived consolidation dates and duplicate-path rule URIs |
| `src/utils/ttlGenerator.requires.test.js` | 6 | Pure unit | One `dct:requires` line per entry inside the service block, **no** `cpsv:PublicService` stub for a required service, byte-identical output when nothing is required, never the service requiring itself, and a valid closing line when `dct:requires` is the last property (v2026.11.0) |
| `src/utils/ttlGenerator.citationStub.test.js` | 8 | Pure unit + the real export | The typed stub minted for a `cprmv:isBasedOn` citation — and **no** stub for a rule the same document already publishes, which asserted a second, contradictory `cprmv:id`. Half the file regenerates the real SZW normenbrief export and checks no subject carries two ids |
| `src/utils/ttlHelpers.test.js` | 32 | Pure unit | All ten TTL string/URI helpers — escaping, sanitising (filenames, `ruleIdPath`, IRIs), formatting. `sanitizeIri` is checked for idempotence and for leaving structural URI characters (`/`, `:`, `#`, `?`) intact |

Round-trip fixtures are the real reference exports in `examples/` —
`full-test.ttl`, `full-test-import-export.ttl`, the DMN-free
`organizations/svb/Bepaling-leeftijd-AOW.ttl`, and, since v2026.10.0, the
published `organizations/amsterdam/Digital-Twin-Inkomensregelingen.ttl`, which
carries the whole cell-level grounding layer. `dmnData` is derived from each
fixture's own `hasDmnData`/`importedDmnBlocks` the way `importHandler.js`
really does it, so the tests exercise a shape the app actually produces.

An equality check between two parses cannot see a defect both parses share, so
three tests assert **values** instead. A published export types four different
things `a cprmv:Rule` — Norms & Standards rules, and the grounding layer's cell
resources, minted concepts and citation stubs — and on
`full-test-import-export.ttl` the tests check that only the six subjects under
the policy-rule base become rules, that the grounding resources stay in the
preserved DMN block, and that regenerating invents no policy rule for any of
them. Until v2026.10.0 the importer took all four for policy rules.
`examples/ronl.ttl` is deliberately excluded — it is the RONL SKOS vocabulary
file, not a CPSV-AP service export, and `parseTTLEnhanced` correctly throws on
it.

### Pure-logic utilities (P2)

| File | Tests | Style | Covers |
|---|---:|---|---|
| `src/utils/dmnHelpers.test.js` | 55 | Real DOM parsing (jsdom `DOMParser`) | Primary-decision-key extraction (root detection, `p_*` constant skipping, multi-root tie-breaking), rule and cell extraction, `validateDMNData`, concept generation, `evaluateTestCaseExpectation`, `extractOutputsFromDMN` |
| `src/utils/validators.test.js` | 29 | Pure unit | All eight exports: the six per-section validators, the `validateForm` aggregation across every section including array fields, and the `isValidDate` helper |
| `src/utils/iknowParser.test.js` | 31 | Real DOM parsing | Both iKnow XML export formats, format auto-detection, the field-map helper, the dot-path value extractor, and `applyMapping` including filters and transforms — plus the two guards: prototype path segments are neither read nor written, and a nested-quantifier or over-long transform pattern throws |
| `src/utils/cprmvImport.test.js` | 13 | Pure unit | `flattenCprmvRules` — sub-clause folding, namespace variants (0.4.1 slash, 0.3.0 `contains`, legacy flat arrays), multi-entry input, malformed input tolerance, id uniqueness |
| `src/utils/ruleVersions.test.js` | 33 | Pure unit + `global.fetch` mock | The version list (v2026.12.5): the tag read from the entry decision only, what makes a version this file's own, merging it into the published list, every refusal, and reading the published list, with a damaged or double one refused |
| `src/utils/logoImage.test.js` | 8 | Pure unit, with a stubbed `Image` | `fitWithin`, the size a vendor logo is scaled to (v2026.11.3): an image that fits is left alone, a wide or a tall one is scaled to 512 px on its longer side with its proportions kept, no side is rounded down to 0, and the maximum is 512. `readScaledImage` rejects an image that decodes as 0 × 0, 0 × 40 or 40 × 0 — as an SVG with only a `viewBox` can — with *no size*, instead of storing an empty logo (v2026.12.0). Scaling and drawing a logo that has a size is tested through the Vendor tab (P5) |
| `src/utils/ronlHelper.test.js` | 5 | `global.fetch` mock | The two SPARQL functions that query the RONL vocabulary through the shared backend proxy |
| `src/config.test.js` | 8 | Pure unit | `getConfig()` reads `window.__TTL_CONFIG__` on every call and throws `ConfigMissingError` naming the settings that are absent or empty; `notConfiguredMessage()` says *config.js was not loaded* when the global is absent and names the missing settings otherwise (v2026.12.2) |

### State hooks (P3)

| File | Tests | Style | Covers |
|---|---:|---|---|
| `src/hooks/useArrayHandlers.test.js` | 15 | `renderHook` + a `useState` harness | Array CRUD handlers, the four default-item factories, and the pre-configured wrapper hooks. New ids continue from the highest existing id, not the array length |
| `src/hooks/useDsoImport.test.js` | 9 | `renderHook` + fetch mock + real `window.history` | The DSO → DMN deep-link import: no-op paths, params stripped before the fetch resolves, error branches, and the full success path prefilling three tabs |
| `src/hooks/useEditorState.test.js` | 16 | `renderHook` + mocked `ronlHelper` | Initial defaults, the mount effects — since v2026.11.1 including the publish target the required-services picker is built from, and since v2026.12.2 the read target the RONL concepts are loaded from, with no concepts request when the backend has none — and `clearAllData`, including its documented exception that TriplyDB config is *not* cleared, and that each reset gets its own `requires` list rather than the shared default (v2026.11.2) |

### Network-boundary utilities (P4)

| File | Tests | Style | Covers |
|---|---:|---|---|
| `src/utils/triplydbHelper.test.js` | 40 | `global.fetch` mock + the `utils/auth` test double | Graph-IRI construction, the dataset-name check, the one publish call to the backend with the author's token (its warning, 401/403, problem-detail, bare-status and network-failure branches, and since v2026.11.3 a 200 whose body is not JSON, returned as `answerUnreadable` rather than thrown), the dataset check through the backend, the publish target, since v2026.12.2 the read target (`null` for no target, an error, an incomplete answer or no answer within 5 seconds), and the `localStorage` config that keeps only the dataset and removes an older version's token |
| `src/utils/shaclHelper.test.js` | 4 | `global.fetch` mock | `validateTtl` — success, a parsed-but-invalid backend response, and the distinct `unavailable` shape on network failure. SHACL validation is advisory and must never block publishing |

`src/utils/serviceCatalogHelper.test.js` (11 tests, v2026.11.0) is the same kind of
test — a plain `global.fetch` mock — for the published-services list behind the Service
tab's required services: the dataset's SPARQL URL, a `null` for each missing config
field, the query posted through the backend proxy without credentials, one entry per
service when it has several titles, and an error on a non-ok or unsuccessful response.
`test:p4` selects it, with `problem`, the sign-in modules (`utils/auth`, `authState`)
and `deployOptions`. `src/utils/deployOptions.test.js` (3 tests, v2026.11.2) covers
the test-deploy offer: returned when enabled, and `null` when disabled, on an HTTP
error, a malformed body or a network failure.

`src/utils/problem.test.js` (7 tests, v2026.09.6) belongs with these, and `test:p4`
runs it: it pins `getProblemDetail`, which reads the backend's RFC 9457 `detail`
first and still understands the older `error.message` and bare-string `error` shapes.
`src/App.lazyTabs.test.jsx` (6 tests) covers the lazy tabs, including the DSO deep link
that used to leave the DMN tab highlighted over an empty panel, and since v2026.11.1 that
Clear All remounts the DMN tab empty; `test:app` runs it with the other six `src/App.*`
suites. `src/App.ruleVersions.test.jsx` (10 tests, v2026.12.5) publishes a version through
the whole app: the published versions are sent along, and each case in which the publish
stops sends nothing.

**Sign-in (v2026.11.1).** `src/utils/auth.test.js` (28 tests) is the one suite that
unmocks `utils/auth` and drives the real module against a mocked `keycloak-js`: the
silent check only after an earlier sign-in, the popup and its redirect fallback, the
popup reporting back or being closed — since v2026.11.2 including a late report from the
tab's own popup starting no second check — sign-out, the `lde-author` role, and
`authHeaders()` refreshing a token or falling back to signed out; since v2026.12.2 the
Keycloak instance is created on first use, from the realm and client id in `config.js`.
`src/testing/authState.test.js` (3) pins the test double every other suite runs
against: `setupTests.js` mocks `utils/auth` with it, so each test starts signed in as an
author and a test about the signed-out states sets that state itself.
`src/components/SignInMenu.test.jsx` (11) covers the two routes, the name and **Sign
out**, the dismissible *View only* note, and the note's wording with and without a
test-deploy offer, which an author never asks for; `src/components/LockedAction.test.jsx` (4)
the locked button and its two hints.

These use a plain `global.fetch` mock rather than `msw`. Every function here
is a single self-contained fetch call rather than a multi-request flow, so the
lighter approach stays proportionate; `msw` is worth revisiting if a future
phase needs to model a multi-endpoint flow or share fixtures across many
tests.

### Smoke test (P0)

| File | Tests | Covers |
|---|---:|---|
| `src/App.test.jsx` | 1 | Renders `<App />` and asserts on the real header. Replaces CRA's stock "learn react link" stub, which asserted text this app never rendered and had kept `test:ci` red since the project was scaffolded |
| `src/startApp.test.jsx` | 4 | Rendering, with `initAuth` mocked | Without the global, or with a setting missing, the page shows the one *The editor is not configured* sentence instead of the editor and no sign-in is attempted; with a complete global it signs in once and renders the editor; an error other than missing configuration is not swallowed (v2026.12.2) |

---

### Tab components and dialogs (P5)

Twenty-nine files, 247 tests. Deliberately thin and even: every component
renders with realistic props, and one representative interaction proves the
controlled-component contract. No component is left at zero, and `src/components`
moved from 3.9% to 41% statements in this phase alone.

These tests found a latent crash in `IKnowMappingTab`, which reads
`mappingConfig.mappings` unguarded inside an expression short-circuited by an
empty configuration name — so a config without that key renders fine and throws
the moment someone types a name.

They also pinned something that was invisible: **`VendorTab` switches on the
vendor URI rather than a capability flag**, so iKnow gets integration tooling,
Blueriq gets the contact form, and every other vendor gets an "under development"
placeholder. Adding a vendor to the concept list gives it a dropdown entry and
nothing else.

`LegalTab.test.jsx` and `VendorTab.test.jsx` each gained a test in v2026.12.2 for the
message a tab shows when the backend has no TriplyDB configured.

`VendorTab.logo.test.jsx` (2 tests, v2026.11.3) uploads a logo through the Vendor tab,
with the browser's image decoding and canvas stubbed because jsdom has neither: a
2048 × 1024 logo is drawn at 512 × 256 and stored as the PNG the canvas returns, and a
300 × 120 logo keeps its size. No test yet feeds it a file that cannot be decoded.

`ServiceTab.test.jsx` gained eleven tests in v2026.11.0, for the *Required services*
section: the published list without the service itself,
adding from it and from a pasted URI (trimmed, de-duplicated, angle brackets
stripped), every rejection — the service's own URI, a non-http(s) value, characters
Turtle does not allow in an IRI — removal by title, pasting after the list failed
to load, no fetch without a config, and **Refresh list** fetching again. v2026.11.2
added the picker's states, for 24 tests in all: **Refresh list** disabled without a
dataset, **Add** disabled until a service is chosen, a rejection clearing on **Remove**
and on typing, the previous dataset's list hidden while a new one loads, and no refetch
when only the token changes. `RequiredServicesSection.jsx` has no test file of its own
and reaches 98.48% statements, 95.74% branches and 100% functions and lines through
these.

`RuleVersionSection.test.jsx` (5 tests, v2026.12.5) covers the version section of the DMN
tab: nothing without a DMN, the line on how to add a missing number, what the user fills
in, and the read-only list of other versions.

### `DMNTab` lifecycle (P6)

Seven files, 116 tests, covering validate → deploy → evaluate. `DMNTab.signin.test.jsx`
(12 tests, v2026.11.1) adds the three Deploy states — an author's deploy with a token, the
test deploy to `TestOnly` with evaluations sent to that tenant, and the locked button
where the backend offers no test deploy — and a refused deploy shown under the button,
and, since v2026.11.2, an author whose session lapsed at click time asked to sign in
again rather than test-deployed. Since v2026.12.5 it also checks that a test deployment
keeps its tenant, so it is never published as a version. The suite walks the
real lifecycle rather than testing each call in isolation, **because the interface
enforces that order**: the Evaluate button stays disabled until a deployment has
succeeded.

Two findings worth keeping. The unreachable-backend path is a deliberate *third*
outcome — not valid, not invalid, but skipped — and is now pinned as one. And
`handleDeployDMN`'s opening guard is unreachable: the Deploy button renders inside
the branch that requires an uploaded file, so the error it raises can never fire.

### End-to-end journeys (P7)

Five Playwright specs, seven tests. Three tests run against a live stack rather than
mocks; four are `@stack-free`. Both deploy jobs run them before Deploy (see
[above](#end-to-end-journeys-need-a-live-stack)). The figures are from CI, from the
production deploy of v2026.12.6 (*Deploy PROD (white-sky)* run #132, head `d05e69d`,
25 December 2026); the journeys were not run locally for this measurement:

```
Stack-free journeys:  Running 4 tests … 4 passed (5.3s)
Stack journeys:       Running 7 tests … 7 passed (15.2s)
```

The stack run is a plain `npm run test:e2e`, so it runs the four stack-free tests
again, against the dev server, besides the three that need the stack.

By hand, use `npx playwright test --reporter=list` rather than `npm run test:e2e`,
which opens the HTML report when it finishes — fine at a desk, a hang in anything
scripted. Outside CI the report opens after every run; in CI it is never served, and
is uploaded as an artifact on failure instead.

| Spec | What it proves |
|---|---|
| `e2e/authoring-journey.spec.js` | The application can create a service: empty form → real deploy → real evaluation → exported TTL |
| `e2e/round-trip-journey.spec.js` | It can read an existing one back: import a full TTL, swap its decision model, deploy, evaluate, download and check what was written |
| `e2e/normbedragen-journey.spec.js` | One deployment answers repeatedly: a chained DRD deployed once, evaluated with four request bodies that differ only in the peildatum, then exported. Added in v2026.09.3 with the 2026-H2 bijstandsnormen |
| `e2e/amsterdam-reimport-journey.spec.js` | Reading a published file and writing it straight back changes nothing: imports the published Amsterdam export `Digital-Twin-Inkomensregelingen.ttl`, downloads it, imports that download and downloads again. Asserts the Policy tab stays empty, no `rules/incomplete_` or other fabricated rule subject appears, the cell grounding (a `cprmv:sourceQuote`, a concept's `skos:prefLabel`, a cell resource) survives both exports, and the second export equals the first once export timestamps are blanked. Calls neither Operaton nor the backend; `@stack-free`. Added in v2026.10.0 |
| `e2e/preview-header-journey.spec.js` | With the preview open, the header stays usable: at 1280, 1440 and 1600 px, every header control takes a real click and lies wholly left of the preview panel, and **Hide Preview** closes it. Three tests, `@stack-free`. Added in v2026.12.1 |

!!! danger "`E2E_BASE_URL` points the journeys at a deployed build — and at that tier's engine"
    Since v2026.09.3 `E2E_BASE_URL` drives the journeys against an already-deployed
    app instead of a local dev server, and drops the `webServer` block so none is
    started. **The journeys are not read-only**: each clicks *Deploy to Operaton*
    and leaves a deployment behind, and the fixtures use real decision keys.
    Since v2026.12.6 each tier has its own engine, so a run against acceptance
    deploys real versions of those keys into **ACC's engine**,
    `https://acc.operaton.open-regels.nl`, which everyone on ACC uses — and
    Operaton versions a duplicate key rather than rejecting it, so a consumer that
    evaluates *by key* on ACC then answers from the test fixture. Only a local
    stack, `.env.development`'s `localhost:8081`, is free of that.

    The app also calls the backend and the Keycloak it was **built** against:
    `E2E_BACKEND_URL` and `E2E_KEYCLOAK_URL` redirect the preflight probes, not the
    application, and without them the preflight still checks the hosts in
    `.env.development`. Driving a deployed build means driving its stack.

    Since v2026.11.1 the stack journeys sign in as `lde-e2e` before they deploy.
    ronl-business-api's `keycloak-add-lde-clients.sh` refuses to create that account
    on production, so against production the sign-in fails before anything is
    deployed. Against acceptance, where the account can exist, the warning above holds.

The journeys that evaluate assert **values rather than status codes** — the
round-trip journey zorgtoeslag 1150 and a specific annotation string — because a
decision table that stopped matching would still answer 200 with an empty result
set. That assertion was verified to bite by
setting the expected value wrong and watching the test fail. The export assertion
reads the downloaded file rather than trusting the filename, since a filename
check passes on an empty file.

Fixtures live in `e2e-fixtures/` with a manifest recording each one's provenance,
so editing an example cannot silently change what a test asserts.

The authoring journey **found a defect no unit test could reach**: below 1600 px,
with the preview open, the panel covered the header controls, and at 1280 px there was
no way to close it. The page grid reserved a 500 px column for the panel, but the
editor column was `1fr`, which never shrinks below its content, so with the preview
open the grid needed 1603 px. v2026.12.1 fixed it: the editor column is now
`minmax(0, 1fr)`, and the header wraps, title and controls each on their own row when
they do not fit. The preview-header journey guards the fix, and the suite runs at
Playwright's Desktop Chrome default of 1280 × 720 again; the 1600 × 900 workaround is
gone.

## Coverage

Measured with Vitest's `--coverage` (`npx vitest run --coverage`, what
`npm run test:ci` runs). The overall line is from v2026.12.6, 25 December 2026, on a
tree equal to `main` (`d05e69d`) for the suite; the per-directory table below is from
v2026.12.5 on 19 December 2026, at `f0aea8a`. The 25 December run used Node 24.24.0.

**Overall: 92.60% statements · 90.24% branches · 84.09% functions · 93.31%
lines** (v2026.12.6, 25 December 2026) — against 54.75% / 40.88% / 38.68% / 55.57% at v2026.09.0. The jump is
P5, P6 and the branch-floor work landing together; v2026.09.3's two parser guards
moved `src/utils` a little further. At v2026.10.0 `src/utils` rose again and
`src/config` fell, to 81.13% branches. v2026.10.1 changed no source file; the
small moves since v2026.10.0, `src/components` branches among them, come from
Vitest 5's coverage provider counting the same code slightly differently.
v2026.11.0's two new source files arrived fully tested — `RequiredServicesSection.jsx`
at 100% on every measure and `serviceCatalogHelper.js` at 100% statements and 95.65%
branches — which is what moved `src/utils` and `src/components/tabs` up; `src` rose
with the parser's new `dct:requires` branches. v2026.11.1 moved every measure up again:
`App.jsx` lost most of its publish handler to the backend, which lifted `src` to
68.33% functions, and the sign-in files arrived tested — `LockedAction.jsx`,
`SignInMenu.jsx` and `useAuth.js` at 100% on every measure, `auth.js` at 98.87%
statements and 94.11% branches — taking `src/components` to 100% functions.
v2026.11.2 moved the totals by less than a fifth of a point either way. Branches rose,
to 89.46%: `PublishDialog.jsx`'s three-step list took `src/components` to 94.55%
branches, and the parser's two new helpers arrived covered. Functions fell, to 81.97%:
`App.jsx` stands at 61.40% (35 of 57), from 65.45% — the logo warning's two new
callbacks are covered, but no test reaches the timers that close the dialog and clear
the message after a warning, or clear it after a success — which took `src` down on
every measure. `RequiredServicesSection.jsx`, reworked for its loading states, stands
at 98.48% statements and 95.74% branches.
v2026.11.3 moved every total up, functions the most, to 82.43%. `App.jsx` rose to
80.49% statements, 84.70% branches and 64.91% functions with the unreadable-answer
test, lifting `src` on every measure, and the Vendor tab's logo tests lifted
`src/components/tabs`. The new `logoImage.js` arrives at 84.61% statements, 85.71%
branches and 71.42% functions: no test reaches its two error callbacks, for a file
that cannot be read or decoded, or the branch for a browser without a canvas, so
`src/utils` fell slightly on every measure, most on functions.
v2026.12.0 moved every total down by at most a quarter of a point, all of it in `src`.
`App.jsx` gained the *Publish not confirmed* branch, whose dialog and message timers no
test reaches, and stands at 79.84% statements, 84.11% branches and 62.71% functions
(37 of 59). `logoImage.js` rose to 86.20% statements and 90.90% branches with the
size-less-image tests, lifting `src/utils` slightly; its two error callbacks and the
no-canvas branch are still unreached, so its functions stay at 71.42%.
v2026.12.1 to v2026.12.4 moved every total by less than a tenth of a point.
Statements, branches and lines rose, to 91.53%, 89.55% and 92.23%, and functions
fell, to 82.15%. `App.jsx` stands at 78.26% statements, 84.11% branches and 59.32%
functions. The new `src/config.js` and `src/startApp.jsx` do not appear in the
report's table, which leaves out files covered in full. `src/utils` rose slightly,
and `src/hooks` to 94.36% branches.
v2026.12.5 moved every total up, functions the most, to 84.23%. The new files arrived
tested: `ruleVersions.js` at 100% statements and 96.55% branches,
`publishRuleVersions.js` and `RuleVersionSection.jsx` in full. The publish tests through
the whole app took `App.jsx` to 82.70% statements, 85.31% branches and 69.35% functions
(43 of 62).
v2026.12.6 changed no source or test file. Against v2026.12.5's measurement the totals
moved by at most a seventh of a point: branches stayed at 90.24%, statements and lines
fell by 0.05 points, functions by 0.14 points to 84.09%. The per-directory rows were not
re-derived for this release.

| Area | Statements | Branches | Functions | Lines |
|---|---:|---:|---:|---:|
| `src/hooks` | 100% | 94.36% | 100% | 100% |
| `src/utils` | 96.79% | 91.18% | 98.56% | 97.73% |
| `src/testing` (the `utils/auth` test double) | 93.75% | 100% | 90.00% | 92.85% |
| `src/config` | 90.56% | 81.13% | 75.00% | 90.19% |
| `src/components` | 93.63% | 94.55% | 100% | 96.03% |
| `src/components/tabs` | 86.21% | **92.75%** | 69.86% | 86.44% |
| `src` (App, index, config, startApp, parser) | 89.85% | 83.02% | 74.32% | 90.92% |

The rows are the runner's own per-directory figures, so `src/components` counts only the
files directly in that folder — the dialogs and panels — and the tabs have a row of their
own. That split is where the functions gap is: the tabs are well branched and thinly
exercised as whole handlers.

`src/components` was at **4.05% branches** before the P5 and P6 work landed.

### Every file clears the 80% branch floor

The floor is enforced natively — `thresholds: { branches: 80, perFile: true }` —
so this is a gate rather than a report. See
[The Coverage Floor](../../contributing/coverage-floor.md) for how the three
repositories reached it.

`DMNTab.jsx`, the largest file in the repository, is the **best-covered component**
at 98% branches, from 45.73% at v2026.09.1.

!!! warning "Three files sit one branch above the floor"
    `ConceptsTab.jsx` 80.55% (29 of 36 branches), `ChangelogTab.jsx` 80.70%
    (46 of 57) and `vocabularies.config.js` 81.13% (43 of 53) — each passes by
    exactly one covered branch. Thresholds pass at `>= 80`, and the ratchet that
    used to absorb a slip is gone, so **a single added `?.` or `||` default in
    any of them turns CI red** on an otherwise unrelated change.
    `useDsoImport.js` was in the same position until v2026.09.6, when the
    deep-link fix's tests took it from 80.39% to 92.15%.

!!! note "What the branch column does not see"
    A branch floor steps straight over branch-free code. `ConceptsTab.jsx` reads
    80.55% on branches but **71.62% statements and 63.33% functions**;
    `App.jsx` reads 85.31% / 82.70% / **69.35%**. The uncovered code there is
    largely whole handlers no test calls. That asymmetry is why a functions floor
    is [a separate decision](../../contributing/coverage-floor.md#coverage-floors)
    rather than a free companion setting.

---

## Defects the tests found

Both were discovered by writing the tests, not known beforehand.

### `cprmv:isBasedOn` was silently dropped on re-import

A past release renamed the generator's `cprmv:extends` predicate to
`cprmv:isBasedOn`, but the read side in `parseTTL.enhanced.js` was never
updated to match. From that rename until v2026.07.0, **every
export-then-reimport of a temporal rule silently lost its
`extends`/`isBasedOn` relationship** — no error, just an empty field. The
round-trip test caught it on the first run. The parser now accepts both
spellings: `isBasedOn` first, `extends` for historical exports.

### `flattenCprmvRules` minted colliding ids

Ids were built as `Date.now()` plus a sequence counter, and *both* were reset
on every call. Two calls landing in the same millisecond — plausible in a fast
import flow — produced identical ids, which collide as React keys if both
results end up in the same list. A module-level counter now keeps ids unique
for the life of the page regardless of call timing.

---

## Documented behaviour

Not a bug, but a coupling worth knowing about before you change either side.

**NL-SBB concepts only regenerate when a DMN model is attached in session
state.** `generateConceptsSection()` is gated behind `hasDMN()` — that is,
`dmnData.isImported && dmnData.importedDmnBlocks`, or `dmnData.fileName &&
dmnData.content` — and *not* on `concepts.length > 0`. End to end this works
correctly, because `importHandler.js` derives `dmnData` from the imported
file. But a caller that skips that mapping and calls `generateTTL` with an
empty `dmnData` will see concepts silently vanish even though `concepts` still
has entries. `parseTTL.roundtrip.test.js` asserts both cases explicitly, so
the coupling is locked in and visible rather than a silent trap. Whether
concepts *should* be exportable independent of an attached DMN is a product
question, deliberately left open.

---

## Adding tests

- **Colocate.** `foo.js` → `foo.test.js`, next to the source.
- **Split by concern, not by file size.** `ttlGenerator.js` has ten separate
  test files — `sections`, `uris`, `entities`, `dmn`, `cellGrounding`,
  `versionTarget`, `versions`, `dateAxis`, `citationStub`, `requires` — rather than one large one:
  easier to review, and easier to see what is covered at a glance.
- **Add a script pair per phase.** Each new phase gets
  `test:<phase>` and `test:<phase>:watch` in `package.json`, passing Vitest
  the file-name filters of the files it covers, mirroring the existing
  `test:p2` / `test:p3` / `test:p4` entries. A new test file must match a phase
  script's filter: `src/testing/phaseScripts.test.js` fails, naming it, when it
  matches none, and when a `:watch` script differs from its run script.
- **Mock at the network boundary.** The unit suite has no backend to run
  against — the editor depends on the Linked Data Explorer's shared Express
  backend for the SPARQL proxy, TriplyDB publishing, and DMN validation, deploy
  and evaluate. Anything touching those needs a `fetch` mock, not an integration
  target. Every test starts with no read target and no publish target, so no
  test asks a real backend on `localhost`; a test that needs one sets its own.
  Under Vitest no `config.js` is loaded: `src/setupTests.js` sets
  `window.__TTL_CONFIG__` itself.
- **Update the counts on this page** when a phase lands, and rerun
  `npm run test:ci` to get real figures rather than estimating.

---

## The Vite migration

Create React App is gone as of v2026.09.1, migrated in **four phases, each
independently revertable**, in an order chosen so a working test suite exists at
every point. `react-scripts` provided both the build and the test runner, so
swapping the build first would have removed the regression net and the thing being
tested at the same moment — leaving no way to tell a migration defect from a
configuration defect.

| Phase | What landed | What it proved |
|---|---|---|
| **1** | Vitest alongside Jest | Both runners reported the same 16 suites and 257 tests |
| **2** | Vite builds alongside CRA | Same eleven public assets, main chunks within a kilobyte |
| **3** | The atomic cutover | `build/` → `dist/`; `npm audit` 52 → 10; builds ~30 s → under 2 s |
| **4** | The shims removed | 45 `jest` call sites migrated, not the 43 the plan counted |

Two things the plan did not cover would have **deployed green and broken**: Vite
only exposed `VITE_`-prefixed variables to the bundle, so renaming the env call
sites alone would have left both environments talking to `localhost` (since
v2026.12.2 the URLs are read from `config.js` at start-up instead — see
[Local Development](local-development.md#environment-variables)); and `react-scripts` was
where ESLint itself came from, so removing it would have broken the lint step that
runs before the tests.

---

## Roadmap

**The P0–P7 roadmap is complete.** Every phase has landed:

| Phase | Scope | Landed |
|---|---|---|
| P0 | Smoke test | v2026.07.0 |
| P1 | TTL round-trip against real fixtures | v2026.07.0 |
| P2 | Pure-logic utilities | v2026.07.0 |
| P3 | State hooks | v2026.07.0 |
| P4 | Network-boundary utilities | v2026.07.0 |
| P5 | Tab components, `PreviewPanel`, `PublishDialog` | v2026.09.1 |
| P6 | `DMNTab`'s validate → deploy → evaluate lifecycle | v2026.09.1 |
| P7 | Playwright journeys against a live stack | v2026.09.1 |

The DOM-heavy phases were sequenced deliberately *after* the migration, so that
bundler-sensitive work — Tailwind/CSS processing, the JSX transform,
`process.env` versus `import.meta.env` — was written once against the final
toolchain instead of twice.

### What remains

Not phases, but the honest remaining edges:

- **Eight uncovered branches in `DMNTab.jsx`** (443 of 451 covered), all guards
  and fallbacks the UI does not reach — `if (!uploadedFile)` under a button that
  only renders once a file exists, three early returns of the same shape, and four
  `||`/`??` defaults. Chasing them would mean testing through the component's
  internals; the file documents them as defensive dead code.
- **Three files one branch above the floor**, with no ratchet left to absorb a
  regression.
- **A functions floor**, which is a separate decision needing its own
  measurement — `App.jsx` sits at 69.35% functions against 85.31% branches.

**Deliberately out of scope for now:** swapping in an RDF library (the
round-trip tests are the data that should decide whether the hand-rolled
parser is fragile enough to justify the migration cost); authorisation per
organisation, the part of the publishing-auth workstream that remains after
v2026.11.1 — see [Due Diligence](due-diligence.md); and visual regression and cross-browser
matrices, which are worth revisiting once the phases above are stable locally.
CI wiring was on this list too: the unit suite came off it on 20 August 2026, and
the journeys in v2026.12.1 — see [CI](#ci).

Since v2026.11.1 there is a Keycloak sign-in, one role (`lde-author`) and one
tenant (`TestOnly`), and the stack journeys sign in before they deploy — in CI as the
CI realm's throwaway user, against the job's own stack. No journey
drives the signed-out or view-only paths; `SignInMenu.test.jsx`, `LockedAction.test.jsx`
and `DMNTab.signin.test.jsx` cover those, against the `utils/auth` test double. Publishing
to TriplyDB and deploying to Operaton are real side effects against shared
infrastructure; the stack journeys therefore deploy only to a local or a CI stack,
never to the shared instances.
