---
scope: cross-cutting
verified:
  date: 2026-12-20
  against:
    CPSV Editor: "d8d97d4"
    Linked Data Explorer: "5867e47"
    RONL Business API: "baa600e"
    CPRMV: "ba31b3b"
---

# ICTU Dependency Guideline

ICTU publishes eleven recommendations for managing dependencies: everything a build pulls in, direct and indirect,
including images, hooks and pipeline definitions. The three applications and CPRMV are scored against them every
Sunday, on a 0–5 scale per recommendation; the Norm Editor joins on 27 December 2026, its first reading in that
week's pass. This page owns those scores; the mechanisms behind them are on the control pages, mapped
in [Controls at a Glance](controls.md).

!!! info "Sources and scope"
    The guideline and the assessment of record live in the Linked Data Explorer repository, on `acc`:
    [`ICTU-dependencies-guideline.md`](https://github.com/open-regels/linked-data-explorer/blob/acc/docs/ICTU-dependencies-guideline.md)
    and
    [`ICTU-dependencies-assessment.md`](https://github.com/open-regels/linked-data-explorer/blob/acc/docs/ICTU-dependencies-assessment.md),
    which holds the rubric and the evidence each recommendation asks for. The weekly scores are kept in this
    repository, in `docs/data/ictu-assessments.yml`. CPRMV is scored from 6 December 2026, each recommendation read for its Python toolchain. The Norm Editor is
    scored from 27 December 2026, its first reading in that week's pass, each recommendation read for its npm and
    Python toolchains. This documentation site is not scored.

## The eleven recommendations

| ID | Group | What it asks |
|---|---|---|
| R1 | Adding | Vet a dependency before adding it: licence, maintainers, release policy, activity, open security issues |
| R2 | Specifying | No unpinned tags: no `latest`, no tag that does not name a version |
| R3 | Specifying | Pin at the highest precision (`3.14.5`, not `3.14`); no ranges unless the software is a library |
| R4 | Specifying | Pin by hash: digests, and a committed lockfile installed with `npm ci` |
| R5 | Specifying | Install through an internal registry or proxy, and verify origin (signatures, provenance) |
| R6 | Updating | A cooldown of at least 7 days, configured in the tools; skippable for critical security fixes |
| R7 | Updating | Assess a major before taking it; wait for its first or second patch release when it is risky |
| R8 | Updating | Update periodically, driven by tooling |
| R9 | Updating | Treat an update like any change: a reviewed pull request, the whole pipeline green, transitive changes reviewed, no automerge |
| R10 | Monitoring | Audit daily, including released versions; mitigate each finding or explicitly accept it |
| R11 | Monitoring | Re-check quarterly that dependencies are still maintained (the same points as R1) |

The guideline permits deviations for valid reasons, so a written reason counts towards meeting it.

## How a week is scored

```mermaid
flowchart LR
    A["Sunday: take the acc head of each component"] --> B["Score R1 to R11 against the rubric, 0 to 5"]
    B --> C["Draft one entry: heads, note, scores, changes with why"]
    C --> D{"User approves?"}
    D -- "no" --> B
    D -- "yes" --> E["Append the entry to ictu-assessments.yml"]
    E --> F["Build: kpi_charts.py renders tables and charts"]
    E --> G["Roll the two-week window on this page"]
```

- **Cadence.** One assessment per week, on Sunday, as part of the weekly pass. It reads each component's `acc`, the
  branch of record, so work counts once it reaches `acc`, before promotion to `main`.
- **Evidence.** The repositories at those heads, their workflow runs and the GitHub API (rulesets, Renovate pull
  requests, Dependabot alerts), read the way the assessment of record describes.
- **Record.** One entry per week in `docs/data/ictu-assessments.yml`: the date, `kind` (`measured`, or
  `reconstructed` for a week scored afterwards), the `heads`, a `note`, eleven scores per component, and for
  every cell that moved, `from`, `to` and `why`. The same file holds the weekly test figures under `tests`.
- **Approval.** The scores are proposed, not self-certified: the user approves them before the entry is written.
- **Rendering.** `hooks/kpi_charts.py` replaces each `ictu:` placeholder on this page with a table or inline SVG
  chart built from the data file. A score is corrected in the data file, nowhere else.

**How to read the scores.** 0 absent or contradicted · 1 incidental only · 2 partly met, large gaps · 3 mostly met, a
clear gap · 4 met, a small gap · 5 fully met, and enforced rather than intended. Where a recommendation concerns a human
practice that leaves no trace (reading release notes, checking maintenance), only what a repository records counts.

## Current scores

The current scores are those of the assessment of 20 December 2026, read at `d8d97d4` (CPSV Editor), `5867e47`
(Linked Data Explorer), `baa600e` (RONL Business API) and `ba31b3b` (CPRMV). The
superscript in the table is the change since the previous week.

<!-- ictu:scores -->

<!-- ictu:heatmap -->

All three are strongest where tooling does the work (digest-pinned actions, a 14-day cooldown that the required
`lockfile-review` enforces, a build that ships what the tests ran on) and weakest where it does not reach: R5 asks for
a registry that does not exist here. CPRMV has the same gates in Python, and is weakest where they are youngest:
updating and the quarterly review.

### Over time

Both charts show the last 16 weeks; the data file keeps every week since 16 August. CPRMV's line, dashed, starts on
6 December.

<!-- ictu:totals -->

A filled marker is a week scored on the day; a hollow marker is a week scored afterwards from the commits on `acc`
that Sunday, worth about ±1 per cell.

<!-- ictu:movement -->

## Why each score

One line per recommendation, as the 20 December assessment reads each component.

### CPSV Editor — 45 of 55

| | Score | Why |
|---|:-:|---|
| R1 | 4 | A new direct dependency fails the required `lockfile-review` until `dependency-register.json` holds an assessment that the registry and GitHub evidence do not contradict; the gate cannot judge whether a reason is true, and no ruleset requires an approval. |
| R2 | 4 | Every job runs on `ubuntu-24.04`, actions and the image's base are pinned by digest and Node is pinned to `24.23.0`; the Static Web Apps upload container still floats, though it builds nothing. |
| R3 | 3 | No deploy path re-resolves a range, since the bundle comes from the runner's `npm ci`; the manifest still holds caret ranges. |
| R4 | 4 | Action digests, a committed lockfile and `npm ci` for what ships; Semgrep's `pip install semgrep==1.176.1` has no `--require-hashes`. |
| R5 | 2 | `npm audit signatures` runs in the required `audit` job and `lockfile-review` fails on a foreign origin or a missing `integrity`; there is no internal registry or proxy. |
| R6 | 5 | Renovate's `minimumReleaseAge` and `.npmrc`'s `min-release-age` are 14 days, and the required `lockfile-review` fails any lockfile version younger than that, logging only Renovate security updates and committed overrides. |
| R7 | 5 | Renovate never proposes an npm `X.0.0`, majors wait for Dependency Dashboard approval, and deferred majors carry written reasons in `renovate.json`. |
| R8 | 5 | Renovate updates merge in weekly batches, lock-file maintenance included: thirteen merged in the week to 20 December, the lock-file refresh among them on 18 December, and none was open on the Sunday. |
| R9 | 4 | Every update is a pull request with no automerge, `Build and deploy ACC` and `lockfile-review` are required on `acc`, and `Build and deploy PROD` on `main`, each with the suites and the end-to-end journeys; no ruleset requires an up-to-date branch or an approving review. |
| R10 | 5 | `dependency-audit.yml` audits `acc` and `main` daily, green all week, every release commits an SBOM, and no Dependabot alert is open: the five development-only ones of last week are fixed. A stricter reading gives 4: the audit fails only on a production high or critical advisory, it reports rather than blocks, and releases older than `main` are not scanned. |
| R11 | 4 | `dependency-review.yml` runs quarterly and opens an issue with an outcome per flagged package; it has run once, by hand, and its first scheduled run is 2 January 2027. |

### Linked Data Explorer — 44 of 55

| | Score | Why |
|---|:-:|---|
| R1 | 4 | The same register gate, which blocked a demonstration pull request; the dependencies that once passed the checklist unticked are now assessed. No reason is verified, and no approval is required. |
| R2 | 4 | Jobs on `ubuntu-24.04`, actions and images by digest, Node `24.23.0` in `.nvmrc`; the App Service runtime `NODE\|24-lts` names a major only, a recorded deviation. |
| R3 | 3 | The backend deploys with `npm ci --omit=dev` and the frontends are built on the runner, so no install re-resolves a range; the manifests still hold caret ranges. |
| R4 | 4 | Lockfile integrity hashes reach every deployable; Semgrep's `pip install` has no `--require-hashes`. |
| R5 | 2 | Signature and provenance check in the required `audit` job and the `lockfile-review` origin check; the registry question is open in [linked-data-explorer#249](https://github.com/open-regels/linked-data-explorer/issues/249). |
| R6 | 5 | The same Renovate and `.npmrc` cooldowns, enforced at merge by the gate's 14-day check; `engines.npm` still admits an npm that ignores `.npmrc`. |
| R7 | 5 | npm `X.0.0` excluded by `allowedVersions`, majors behind approval, deferrals with reasons. |
| R8 | 5 | Renovate updates merge in weekly batches: nine in the week to 20 December. The lock-file refresh last merged on 4 December; the next has been open since 14 December. |
| R9 | 4 | The deploy and build checks and `lockfile-review` are required on `acc` and run on a lockfile-only change; the DSO map site's build and two end-to-end checks among them; there is no up-to-date or review requirement. |
| R10 | 4 | The daily audit and release SBOMs are in place; `dompurify` 3.5.0 fixed the high that had kept it red, and every scheduled run since 9 December passed. Two development-only alerts, `glob` and `minimatch`, are neither fixed nor dismissed. |
| R11 | 4 | The quarterly review ran once, by hand, with an outcome for every flagged package; the schedule has not yet fired. |

### RONL Business API — 42 of 55

| | Score | Why |
|---|:-:|---|
| R1 | 4 | The same register gate; `stylelint` and `@axe-core/playwright` are now assessed. No reason is verified, and no approval is required. |
| R2 | 4 | Jobs on `ubuntu-24.04`, actions by digest, both App Services on `NODE\|24-lts` (major only, as Azure allows); Skosmos on the VM is spelled `:latest` (digest-pinned) and Keycloak `23.0` names no patch. |
| R3 | 3 | The backend deploys only from CI with `npm ci --omit=dev`, so no install re-resolves a range; the manifests still hold caret ranges. |
| R4 | 4 | Lockfile integrity hashes for every deployable and digests on the local stack's images; the VM's Keycloak images and the test harness's Operaton `1.0.0` carry no digest. |
| R5 | 2 | The same signature, provenance and origin checks; no internal registry or proxy. |
| R6 | 5 | Node `24.23.0`'s npm 11.19 honours the `.npmrc` cooldown, a daily proof shows it refusing a young version, and the gate fails any lockfile version younger than 14 days at merge. |
| R7 | 4 | npm `X.0.0` excluded and Ubuntu majors deferred with a reason; fifteen majors wait for approval without a written assessment. |
| R8 | 4 | Four Renovate updates merged in the week to 20 December, but the lock-file refresh has been open since 30 November and the last one merged on 28 November; a `0.x` update waits for Dashboard approval. A stricter reading gives 3 until the refresh merges. |
| R9 | 4 | `build`, the three ACC deploy checks, `E2E` and `lockfile-review` are required on `acc` and run on a lockfile-only change; no up-to-date or review requirement. |
| R10 | 4 | React Router 7 replaced `react-router-dom` 6 in all four apps and `cross-spawn` 7.1.1 and `dompurify` 3.5.0 followed, so no production advisory is open, and every scheduled audit from 13 December passed. Three development-only alerts are open, one of them high since 29 August. |
| R11 | 4 | The quarterly review ran once, by hand, with an outcome for every flagged package; the schedule has not yet fired. |

### CPRMV — 38 of 55

Python, not JavaScript: a hash-locked `requirements.txt` compiled with `pip-compile`, installed with
`pip install --require-hashes --no-deps`, and a container image. Each recommendation is read for that toolchain.

| | Score | Why |
|---|:-:|---|
| R1 | 4 | `requirements-review` (required on `acc` and `main`) runs `scripts/dependency_gate.py` against `serve_api/dependency-register.json`, which assesses all 15 direct dependencies; eight are marked to be replaced ([open-regels/cprmv#48](https://github.com/open-regels/cprmv/issues/48)), the npm toolchain of the specification build has no register, and no approval is required. |
| R2 | 4 | Actions by digest, base images by tag and digest, runners on `ubuntu-24.04`; `python-version` names a minor (`3.14`), and the Debian packages in the images are not pinned. |
| R3 | 3 | Every install comes from the compiled, exactly pinned requirements; `pyproject.toml` names its dependencies without a version. |
| R4 | 4 | Every requirement carries `--hash`, the image installs with `--require-hashes --no-deps`, and the `audit` job fails on an unhashed or drifted pin; the CI tools are installed by version without hashes. |
| R5 | 2 | The review refuses a pin from anywhere but PyPI and reads PyPI attestations as evidence; there is no internal registry or proxy. |
| R6 | 4 | Renovate waits 14 days and a recompile uses `PIP_UPLOADED_PRIOR_TO=P14D`; the gate blocks a younger pin on a person's pull request but only logs it on Renovate's, and the specification build's npm lockfile has no check at merge. |
| R7 | 4 | Majors wait for Dashboard approval, a PyPI `X.0.0` is excluded, and the gate blocks a major past the assessed version; the exclusion does not cover npm or Docker, and FastAPI's `0.x` minors arrive as ordinary updates. |
| R8 | 3 | Renovate is configured and merged eleven updates in its first weeks, but none since 8 December; two are open, dozens wait behind `prConcurrentLimit: 2`, and the weekly lock-file refresh has never opened. A stricter reading gives 2. |
| R9 | 4 | `audit`, `scan`, `test`, `build` and `requirements-review` are required on `acc` and `main`, and `e2e` on `acc`, the review comments the transitive changes, and nothing automerges; no up-to-date or review requirement. |
| R10 | 3 | `pip-audit` and an npm audit of the specification build run daily on `acc` and `main`, and every release commits an SBOM; no Dependabot alert is open, but the audit has failed every day since 6 December, now on high advisories in `main`'s specification toolchain, fixed on `acc` and not yet promoted ([open-regels/cprmv#65](https://github.com/open-regels/cprmv/issues/65)). A stricter reading gives 2. |
| R11 | 3 | `dependency-review.yml` is scheduled quarterly from 2 January 2027 and has never run on its schedule or by hand; the register's assessments of 28 November are the baseline it will start from. |

<!-- Two-week window: the weekly pass adds the newest week and drops the oldest. -->

## What moved in the last two weeks

### Week to 13 December: two audits green again

Totals 44, 44 and 42, and CPRMV 38. The three applications moved to the `open-regels` GitHub organisation on
12 December with their rulesets unchanged. The Linked Data Explorer's R10 moved from 3 to 4: `dompurify` 3.5.0 fixed
the high that had kept its daily audit red, and every scheduled run from 9 December passed. The RONL Business API's
R10 moved from 3 to 4: React Router 7 replaced `react-router-dom` 6 in all four apps, `cross-spawn` 7.1.1 and
`dompurify` 3.5.0 followed, and an audit run started by hand closed
[ronl-business-api#516](https://github.com/open-regels/ronl-business-api/issues/516); a stricter reading waits for a
scheduled run to pass. The CPSV Editor holds its 4 and 5 on R10 and R8, though four development-only alerts opened on
7 December and its lock-file refresh has been open since 30 November. CPRMV's `acc` gained a per-file branch-coverage
floor and an `e2e` check; its daily audit is still red on `main`'s specification toolchain, fixed on `acc` and waiting
for the promotion.

### Week to 20 December: end-to-end tests become a gate

Totals 45, 44 and 42, and CPRMV 38. One cell moved: the CPSV Editor's R10 from 4 to 5, because its last five alerts, all
in development dependencies, are fixed and its daily audit passed all week. The larger changes barely touch the
guideline. End-to-end journeys now run in CI on a stack of their own, as a required check on `acc` in the Linked Data
Explorer and the RONL Business API and inside the CPSV Editor's deploy jobs, and the CPSV Editor's `main` requires its
full production build. All three applications publish container images with an SBOM and signed provenance, and refuse a
lockfile that misses an entry. The RONL Business API's lock-file refresh has been open for almost three weeks. CPRMV
merged no update in the week, and its daily audit stays red until `acc` is promoted.

The reasons for every cell that moved in the last three passes:

<!-- ictu:changes -->

## What the guideline does not measure

The guideline scores how dependencies are managed, not whether the code works. Test work barely registers in the
scores, so it is charted separately, from the `tests` series in the same data file. Each line counts the test files
added since the component's first week: 16 August for the three applications, 6 December for CPRMV, whose first point
is therefore +0. CPRMV's `acc` carries the test foundation of
[open-regels/cprmv#29](https://github.com/open-regels/cprmv/pull/29): unit tests against recorded responses, a 90%
per-file branch floor with a ratchet, and end-to-end tests on the built image; its `main` does not yet.

<!-- ictu:tests -->

<!-- ictu:testgates -->

Read the columns as: test files · end-to-end specs · workflows running a suite, of the workflows in the repository · a
per-file coverage floor in the runner configuration. Counted from the tree at each weekly commit: files ending in
`.test.*` or `.spec.*` (for CPRMV also `test_*.py` and `*.bats`), end-to-end specs under an `e2e/` directory, workflows that run a suite (tooling tests such as
`lockfile-review`'s included), and runner configurations with a per-file floor. Test-case counts and coverage
percentages are on each application's testing page; the gates themselves are on
[Tests & Coverage Gates](coverage-floor.md).

## Where it lives

| What | Where |
|---|---|
| The guideline | [`docs/ICTU-dependencies-guideline.md`](https://github.com/open-regels/linked-data-explorer/blob/acc/docs/ICTU-dependencies-guideline.md), Linked Data Explorer `acc` |
| The rubric and the assessment of record | [`docs/ICTU-dependencies-assessment.md`](https://github.com/open-regels/linked-data-explorer/blob/acc/docs/ICTU-dependencies-assessment.md), Linked Data Explorer `acc` |
| The criteria for R1 and R11 | [`docs/dependency-criteria.md`](https://github.com/open-regels/linked-data-explorer/blob/acc/docs/dependency-criteria.md), Linked Data Explorer `acc` |
| The weekly scores and test figures | `docs/data/ictu-assessments.yml`, this repository |
| The renderer of every table and chart here | `hooks/kpi_charts.py`, this repository; chart colours in `docs/stylesheets/extra.css` |
