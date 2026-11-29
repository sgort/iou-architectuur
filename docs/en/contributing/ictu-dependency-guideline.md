---
scope: cross-cutting
verified:
  date: 2026-11-29
  against:
    CPSV Editor: "4ec37df"
    Linked Data Explorer: "6ce7df8"
    RONL Business API: "f267d7a"
---

# ICTU Dependency Guideline

ICTU publishes eleven recommendations for managing dependencies: everything a build pulls in, direct and indirect,
including images, hooks and pipeline definitions. The three applications are scored against them every Sunday, on a
0–5 scale per recommendation. This page owns those scores; the mechanisms behind them are on the control pages, mapped
in [Controls at a Glance](controls.md).

!!! info "Sources and scope"
    The guideline and the assessment of record live in the Linked Data Explorer repository, on `acc`:
    [`ICTU-dependencies-guideline.md`](https://github.com/sgort/linked-data-explorer/blob/acc/docs/ICTU-dependencies-guideline.md)
    and
    [`ICTU-dependencies-assessment.md`](https://github.com/sgort/linked-data-explorer/blob/acc/docs/ICTU-dependencies-assessment.md),
    which holds the rubric and the evidence each recommendation asks for. The weekly scores are kept in this
    repository, in `docs/data/ictu-assessments.yml`. CPRMV, the Norm Editor and this documentation site are not scored.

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
    A["Sunday: take the acc head of each application"] --> B["Score R1 to R11 against the rubric, 0 to 5"]
    B --> C["Draft one entry: heads, note, scores, changes with why"]
    C --> D{"User approves?"}
    D -- "no" --> B
    D -- "yes" --> E["Append the entry to ictu-assessments.yml"]
    E --> F["Build: kpi_charts.py renders tables and charts"]
    E --> G["Roll the two-week window on this page"]
```

- **Cadence.** One assessment per week, on Sunday, as part of the weekly pass. It reads each application's `acc`, the
  branch of record, so work counts once it reaches `acc`, before promotion to `main`.
- **Evidence.** The repositories at those heads, their workflow runs and the GitHub API (rulesets, Renovate pull
  requests, Dependabot alerts), read the way the assessment of record describes.
- **Record.** One entry per week in `docs/data/ictu-assessments.yml`: the date, `kind` (`measured`, or
  `reconstructed` for a week scored afterwards), the three `heads`, a `note`, eleven scores per application, and for
  every cell that moved, `from`, `to` and `why`. The same file holds the weekly test figures under `tests`.
- **Approval.** The scores are proposed, not self-certified: the user approves them before the entry is written.
- **Rendering.** `hooks/kpi_charts.py` replaces each `ictu:` placeholder on this page with a table or inline SVG
  chart built from the data file. A score is corrected in the data file, nowhere else.

**How to read the scores.** 0 absent or contradicted · 1 incidental only · 2 partly met, large gaps · 3 mostly met, a
clear gap · 4 met, a small gap · 5 fully met, and enforced rather than intended. Where a recommendation concerns a human
practice that leaves no trace (reading release notes, checking maintenance), only what a repository records counts.

## Current scores

The current scores are those of the assessment of 29 November 2026, read at `4ec37df` (CPSV Editor), `6ce7df8`
(Linked Data Explorer) and `f267d7a` (RONL Business API). The next assessment, on Sunday 6 December, reads the `acc`
heads of that day, and from then on CPRMV is scored as a fourth component. The superscript in the table is the change
since the previous week.

<!-- ictu:scores -->

<!-- ictu:heatmap -->

All three are strongest where tooling does the work (digest-pinned actions, a 14-day cooldown that the required
`lockfile-review` enforces, a build that ships what the tests ran on) and weakest where it does not reach: R5 asks for
a registry that does not exist here.

### Over time

<!-- ictu:totals -->

A filled marker is a week scored on the day; a hollow marker is a week scored afterwards from the commits on `acc`
that Sunday, worth about ±1 per cell.

<!-- ictu:movement -->

## Why each score

One line per recommendation, as the 29 November assessment reads each application.

### CPSV Editor — 44 of 55

| | Score | Why |
|---|:-:|---|
| R1 | 4 | A new direct dependency fails the required `lockfile-review` until `dependency-register.json` holds an assessment that the registry and GitHub evidence do not contradict; the gate cannot judge whether a reason is true, and no ruleset requires an approval. |
| R2 | 4 | Every job runs on `ubuntu-24.04`, actions are pinned by digest and Node is pinned to `24.22.3`; the Static Web Apps upload container still floats, though it builds nothing. |
| R3 | 3 | No deploy path re-resolves a range, since the bundle comes from the runner's `npm ci`; the manifest still holds caret ranges. |
| R4 | 4 | Action digests, a committed lockfile and `npm ci` for what ships; Semgrep's `pip install semgrep==1.176.1` has no `--require-hashes`. |
| R5 | 2 | `npm audit signatures` runs in the required `audit` job and `lockfile-review` fails on a foreign origin or a missing `integrity`; there is no internal registry or proxy. |
| R6 | 5 | Renovate's `minimumReleaseAge` and `.npmrc`'s `min-release-age` are 14 days, and the required `lockfile-review` fails any lockfile version younger than that, logging only Renovate security updates and committed overrides. |
| R7 | 5 | Renovate never proposes an npm `X.0.0`, majors wait for Dependency Dashboard approval, and deferred majors carry written reasons in `renovate.json`. |
| R8 | 5 | Renovate updates merge in weekly batches, lock-file maintenance included; none was open on the Sunday. |
| R9 | 4 | Every update is a pull request with no automerge, `Build and deploy ACC` and `lockfile-review` are required on `acc`; no ruleset requires an up-to-date branch or an approving review. |
| R10 | 4 | `dependency-audit.yml` audits `acc` and `main` daily and every release commits an SBOM; one development `minimatch` medium is neither fixed nor dismissed. |
| R11 | 4 | `dependency-review.yml` runs quarterly and opens an issue with an outcome per flagged package; it has run once, by hand, and its first scheduled run is 2 January 2027. |

### Linked Data Explorer — 43 of 55

| | Score | Why |
|---|:-:|---|
| R1 | 4 | The same register gate, which blocked a demonstration pull request; the dependencies that once passed the checklist unticked are now assessed. No reason is verified, and no approval is required. |
| R2 | 4 | Jobs on `ubuntu-24.04`, actions by digest, Node `24.22.3` in `.nvmrc`; the App Service runtime `NODE\|24-lts` names a major only, a recorded deviation. |
| R3 | 3 | The backend deploys with `npm ci --omit=dev` and the frontends are built on the runner, so no install re-resolves a range; the manifests still hold caret ranges. |
| R4 | 4 | Lockfile integrity hashes reach every deployable; Semgrep's `pip install` has no `--require-hashes`. |
| R5 | 2 | Signature and provenance check in the required `audit` job and the `lockfile-review` origin check; the registry question is open in [linked-data-explorer#249](https://github.com/sgort/linked-data-explorer/issues/249). |
| R6 | 5 | The same Renovate and `.npmrc` cooldowns, enforced at merge by the gate's 14-day check; `engines.npm` still admits an npm that ignores `.npmrc`. |
| R7 | 5 | npm `X.0.0` excluded by `allowedVersions`, majors behind approval, deferrals with reasons. |
| R8 | 5 | Renovate updates merge in weekly batches, and the lock-file refresh merged twice in a month; none was open on the Sunday. |
| R9 | 4 | The deploy and build checks and `lockfile-review` are required on `acc` and run on a lockfile-only change; no up-to-date or review requirement. |
| R10 | 3 | The daily audit and release SBOMs are in place, but its two open Dependabot alerts are neither dismissed nor accepted in writing. |
| R11 | 4 | The quarterly review ran once, by hand, with an outcome for every flagged package; the schedule has not yet fired. |

### RONL Business API — 42 of 55

| | Score | Why |
|---|:-:|---|
| R1 | 4 | The same register gate; `stylelint` and `@axe-core/playwright` are now assessed. No reason is verified, and no approval is required. |
| R2 | 4 | Jobs on `ubuntu-24.04`, actions by digest, both App Services on `NODE\|24-lts` (major only, as Azure allows); Skosmos on the VM is spelled `:latest` (digest-pinned) and Keycloak `23.0` names no patch. |
| R3 | 3 | The backend deploys only from CI with `npm ci --omit=dev`, so no install re-resolves a range; the manifests still hold caret ranges. |
| R4 | 4 | Lockfile integrity hashes for every deployable and digests on the local stack's images; the VM's Keycloak images and the test harness's Operaton `1.0.0` carry no digest. |
| R5 | 2 | The same signature, provenance and origin checks; no internal registry or proxy. |
| R6 | 5 | Node `24.22.3`'s npm 11.19 honours the `.npmrc` cooldown, a daily proof shows it refusing a young version, and the gate fails any lockfile version younger than 14 days at merge. |
| R7 | 4 | npm `X.0.0` excluded and Ubuntu majors deferred with a reason; fifteen majors wait for approval without a written assessment. |
| R8 | 4 | Lock-file maintenance and ten Renovate updates merged in the week, none was open on the Sunday, but the four workspace groups wait for Dashboard approval because each holds a `0.x` member. |
| R9 | 4 | `build`, the three ACC deploy checks and `lockfile-review` are required on `acc` and run on a lockfile-only change; no up-to-date or review requirement. |
| R10 | 4 | Each alert is fixed, dismissed with a reason on the alert, or accepted in writing in `SECURITY-PIPELINE.md` with a revisit trigger; three stay open on purpose, and nothing checks the register against the open alerts. |
| R11 | 4 | The quarterly review ran once, by hand, with an outcome for every flagged package; the schedule has not yet fired. |

<!-- Two-week window: the weekly pass adds the newest week and drops the oldest. -->

## What moved in the last two weeks

### Week to 22 November: no cell moved

Totals hold at 42, 40 and 40. The lock-file refreshes Renovate opened on 16 November were still open in all three on
the Sunday, green apart from Renovate's own pending stability check, so the catch-up of 12 November is not yet a
cadence. The CPSV Editor merged a weekly batch of six other updates and the Linked Data Explorer four; the RONL
Business API merged none, which makes its R8 the cell to watch. The RONL Business API fixed eight Dependabot alerts
([ronl-business-api#469](https://github.com/sgort/ronl-business-api/pull/469)), dismissed two development mediums
with a reason, and recorded a reason and a revisit trigger for each of the three it keeps open
([ronl-business-api#470](https://github.com/sgort/ronl-business-api/pull/470)); its R10 stays 4 because that
acceptance is written, not enforced. `tsx` entered the Linked Data Explorer's backend with no checklist box ticked.
The Linked Data Explorer's audit went red once, on 18 November, on a `picomatch` advisory GitHub withdrew that day
([linked-data-explorer#345](https://github.com/sgort/linked-data-explorer/issues/345), closed by the next run).

### Week to 29 November: a dependency gate in all three

Totals 44, 43 and 42, from 42, 40 and 40. The new-dependency checklist became a gate: the required `lockfile-review`
now runs `scripts/dependency-gate.mjs`, which fails a pull request that adds a direct dependency without an entry in
`dependency-register.json`, or with one the npm registry or GitHub evidence contradicts. It demonstrated this on a
throwaway pull request ([linked-data-explorer#369](https://github.com/sgort/linked-data-explorer/pull/369)), and the
dependencies that had arrived with no box ticked (`keycloak-js`, `tsx`, `stylelint` among them) are now assessed. R1
moved from 3 to 4 in all three. It is not 5, because the gate cannot judge whether a reason is true and no ruleset
requires an approval. The same check fails any lockfile version younger than 14 days. The RONL Business API moved to
Node 24.22.3, whose npm honours the `.npmrc` cooldown, and a daily proof in its audit shows npm refusing a young
version. R6 moved from 4 to 5 in all three. Lock-file maintenance merged in all three on 28 November, twelve days after
it opened, together with every waiting Renovate pull request: twenty passed the new gate, and none was open on the
Sunday. That gives the Linked Data Explorer's R8 its 5. The RONL Business API's R8 stays 4: its four workspace update
groups wait for Dashboard approval.

The reasons for every cell that moved in the last three passes:

<!-- ictu:changes -->

## What the guideline does not measure

The guideline scores how dependencies are managed, not whether the code works. Test work barely registers in the
scores, so it is charted separately, from the `tests` series in the same data file.

<!-- ictu:tests -->

<!-- ictu:testgates -->

Read the columns as: test files · end-to-end specs · workflows running a suite, of the workflows in the repository · a
per-file coverage floor in the runner configuration. Counted from the tree at each weekly commit: files ending in
`.test.*` or `.spec.*`, end-to-end specs under an `e2e/` directory, workflows that run a suite (tooling tests such as
`lockfile-review`'s included), and runner configurations with a per-file floor. Test-case counts and coverage
percentages are on each application's testing page; the gates themselves are on
[Tests & Coverage Gates](coverage-floor.md).

## Where it lives

| What | Where |
|---|---|
| The guideline | [`docs/ICTU-dependencies-guideline.md`](https://github.com/sgort/linked-data-explorer/blob/acc/docs/ICTU-dependencies-guideline.md), Linked Data Explorer `acc` |
| The rubric and the assessment of record | [`docs/ICTU-dependencies-assessment.md`](https://github.com/sgort/linked-data-explorer/blob/acc/docs/ICTU-dependencies-assessment.md), Linked Data Explorer `acc` |
| The criteria for R1 and R11 | [`docs/dependency-criteria.md`](https://github.com/sgort/linked-data-explorer/blob/acc/docs/dependency-criteria.md), Linked Data Explorer `acc` |
| The weekly scores and test figures | `docs/data/ictu-assessments.yml`, this repository |
| The renderer of every table and chart here | `hooks/kpi_charts.py`, this repository; chart colours in `docs/stylesheets/extra.css` |
