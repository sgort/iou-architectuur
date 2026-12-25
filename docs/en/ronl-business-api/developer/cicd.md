---
component: RONL Business API
---

# CI/CD

RONL Business API runs **twenty-two GitHub Actions workflows**: an
acceptance/production pair for each of four packages; the `E2E` gate and the
container images (`images.yml`); two scanning workflows —
the supply-chain `audit` gate and a Semgrep `scan`; three that watch dependencies
rather than a commit — the daily `dependency-audit`, the quarterly
`dependency-review` and the release SBOM; two that watch what the platform
publishes beyond its own code — the daily `upstream-certs`, for an upstream's TLS
certificate, and the daily `security-txt`, for the platform VM's `security.txt`
files; four for the services on the ACC VM — a site check and a status check
each for ACC Keycloak and ACC's process engine; and the **promotion workflow**
that orchestrates the four production deploys. They hold **thirty-eight jobs**.
Thirty-four of them choose a runner, and
every one of those names `ubuntu-24.04`, never `ubuntu-latest`; the other four are
the promotion's calls into the production workflows, whose own jobs are among the
thirty-four. That
label is one GitHub moves to a new Ubuntu release on its own schedule, so
pinning it means a change of OS release arrives as a diff here rather than
silently. The label pins the *release*, not the image — GitHub
rebuilds the image about weekly, and a hosted runner cannot pin it by digest.

!!! info "`acc` and `main` carry the same twenty-two files, and deliberately different shapes"
    Re-verified on 25 December 2026 (v2026.12.5): `origin/main` at `cb8e115`
    carries all of `origin/acc` (`4360065`), `.github/workflows/` included.
    `main` was once four workflows behind and carried none of the pinning or
    gating described below — closing that gap was a CI-alignment programme that
    finished in v2026.09.7, and `main` has its own `main promotion gate` ruleset.

    The two branches now differ in **how deployment is triggered**, not in which
    files exist. On `main` a single promotion workflow runs and calls the four
    production deploys in order; on `acc` the four acceptance workflows still
    fire independently on a push and on a pull request. That asymmetry is a
    decision, not drift — see [How a promotion reaches
    production](#how-a-promotion-reaches-production).

---

## Workflow overview

| File | Trigger | Target | Deploys? |
|---|---|---|---|
| `zizmor.yml` | PR, push to `acc`/`main` | — | No — the `audit` gate, and `lockfile-review` on pull requests |
| `semgrep.yml` | PR, push to `acc`/`main` | — | No — the `scan` job |
| `dependency-audit.yml` | schedule (05:17 UTC daily), `workflow_dispatch`, PR touching its own files | — | No — the `dependency-audit` job |
| `dependency-review.yml` | schedule (06:23 UTC on day 2 of each quarter), `workflow_dispatch`, PR touching the workflow, `dependency-review.mjs`, `lockfile-diff.mjs`, `dependency-gate.mjs` or `dependency-register.json` | — | No — the `dependency-review` job |
| `sbom.yml` | push to `main`, `workflow_dispatch`, PR touching the SBOM tooling | — | No — the `release-sbom` job |
| `upstream-certs.yml` | schedule (05:41 UTC daily), `workflow_dispatch`, PR touching the workflow, `check-upstream-certs.mjs` or its test | — | No — the `upstream-certs` job |
| `security-txt.yml` | schedule (05:53 UTC daily), `workflow_dispatch`, PR touching the workflow, `check-security-txt.mjs`, its test or a `security.txt` under `deployment/vm/caddy/static/` | — | No — the `security-txt` job |
| `keycloak-acc-site.yml` | schedule (05:41 UTC daily), `workflow_dispatch`, PR and push to `acc`/`main` touching `deployment/keycloak-acc/**`, the realm export or the workflow | — | No — `keycloak-acc-reconciler` (shellcheck and the bats tests of the reconciler) and `keycloak-acc-site` (the site file validated against CPRMV's `acc` Caddyfile and pinned Caddy, then the admin gate, sign-in and headers checked on a harness); a failing daily run opens a tracking issue |
| `keycloak-acc-status.yml` | schedule (06:17 UTC daily), `workflow_dispatch`, PR touching the workflow or its check script | — | No — `keycloak-acc-status` reads ACC Keycloak's public `deploy-status.json` and fails when its state is not `running`, the status is stale, the release `acc` defines is not running 30 minutes after `acc` changed it, or a running image digest or the installed reconciler differs from `acc`'s; one tracking issue. On a pull request only its tests decide ([#587](https://github.com/open-regels/ronl-business-api/pull/587)) |
| `operaton-acc-site.yml` | schedule (05:53 UTC daily), `workflow_dispatch`, PR and push to `acc`/`main` touching `deployment/operaton-acc/**` or the workflow | — | No — `operaton-acc-reconciler` (shellcheck and the bats tests of the reconciler, the VM scripts and the owner's script) and `operaton-acc-site` (the site file validated together with `keycloak-acc.caddy` against CPRMV's Caddy, then what is public and what needs a login checked on a harness) |
| `operaton-acc-status.yml` | schedule (06:29 UTC daily), `workflow_dispatch`, PR touching the workflow, its check script or the reconciler | — | No — `operaton-acc-status` reads the ACC engine's `deploy-status.json` and opens an issue when a deploy failed, the reconciler stopped, or the engine may be running without a login |
| `e2e.yml` | PR to `acc` (**no paths filter**) | — | No — the `E2E` job, on a stack started on the runner; see [`E2E`](#e2e-the-frontend-suite-on-every-pull-request-into-acc) |
| `images.yml` | PR and push to `acc`/`main` | `ghcr.io/open-regels` | Publishes container images on a push, not to a tier; see [Container images](#container-images-imagesyml) |
| `promote-to-production.yml` | push to `main` (**no paths filter**), `workflow_dispatch` | — | No — it *calls* the four below |
| `azure-backend-acc.yml` | push + PR to `acc` | `acc.api.open-regels.nl` | **Yes** — except on a pull request |
| `azure-backend-prod.yml` | `workflow_call`, `workflow_dispatch` | `api.open-regels.nl` | **Yes** |
| `azure-frontend-acc.yml` | push + PR to `acc` | `acc.mijn.open-regels.nl` | Yes |
| `azure-frontend-prod.yml` | `workflow_call`, `workflow_dispatch` | `mijn.open-regels.nl` | Yes |
| `azure-publicsite-acc.yml` | push + PR to `acc` | `acc.publiek.open-regels.nl` | Yes |
| `azure-publicsite-prod.yml` | `workflow_call`, `workflow_dispatch` | `publiek.open-regels.nl` | Yes |
| `azure-pa-demo-acc.yml` | push + PR to `acc` | `acc.plato.open-regels.nl` | Yes |
| `azure-pa-demo-prod.yml` | `workflow_call`, `workflow_dispatch` | `plato.open-regels.nl` | Yes |

All eight Azure workflows support `workflow_dispatch`, and for the four
production ones that is now the **only** manual route into Azure — and the
escape hatch if the promotion workflow itself is broken. Neither scanning
workflow supports it: both are meant to run from the events themselves and
nothing else. `dependency-audit.yml`, `dependency-review.yml`, `sbom.yml`,
`upstream-certs.yml`, `security-txt.yml` and the four ACC VM workflows do, so an audit, a dependency review,
an SBOM, a certificate check, a `security.txt` check or an ACC VM check can be produced on demand.

**Deploying the ACC VM's services.** No workflow deploys ACC Keycloak or ACC's engine: a reconciler on `vm-cprmv-acc` fetches `acc` and deploys what is merged (see [Keycloak](deployment/keycloak.md#acc-deployed-by-a-reconciler) and [Operaton](deployment/operaton.md#acc-deployed-by-a-reconciler)). The four workflows above test those reconcilers and check, daily, that each runs what `acc` defines. The production VM is still deployed by hand ([#196](https://github.com/open-regels/ronl-business-api/issues/196)).

!!! note "The four production workflows no longer trigger on a push"
    They carry `workflow_call:` and `workflow_dispatch:` and nothing more. A
    push to `main` starts `promote-to-production.yml`, which decides which of
    them to call and in what order. They never had a `pull_request` trigger,
    which is why `main` requires the two scanners, `audit` and `scan`, and no
    build check.

---

## How a promotion reaches production

A promotion is one thing, so since v2026.09.10 it is **one workflow run**.

```
push to main
    ↓
promote-to-production.yml        (no paths filter — it must always start)
    ↓
changes        scripts/promotion-targets.sh decides which of the four are needed
    ↓
backend        azure-backend-prod.yml, alone and first
    ↓
frontend  ·  pa-demo  ·  public-site        in parallel, once the backend is done
```

### The failure it fixes

Until v2026.09.10 a push to `main` fired four deploy workflows at once and
nothing sequenced them. The backend job is the slowest of the four — it runs the
full backend suite before it packages anything, while a Static Web App deploy is
a build and an upload — so the frontends reliably finished **first**. A frontend
calling a route the deployed backend does not serve yet gets a 404, and on the
public site that is worse than transient: its build **prerenders against the
live API**, so a prerender inside that window bakes the failure into the
deployed output.

An earlier change had removed the manual *"push, then run the deploy script"*
step without adding ordering, which shrank the window from *until someone
remembers* to *the minutes the backend needs* and made it nobody's decision to
get right.

### How the ordering is expressed

The three site jobs each `needs: [changes, backend]` and run only when
`needs.backend.result` is in `["success", "skipped"]` — a skipped backend
(nothing backend-shaped changed) and a successful one both mean the deployed
backend serves what these sites expect, while `cancelled` or `failure` means
nobody knows and the sites must not go. Every job also carries `!cancelled()`,
without which GitHub skips a job after a failed `need` regardless of what its
condition says.

The whole graph **fails safe towards deploying**. Each job runs when `changes`
said *true* **or when `changes` did not succeed at all**, so a git failure there
means a full deploy rather than a free pass.

The four calls use GitHub's self-repository syntax rather than the
workspace-relative `./` form, which resolves against the runner's filesystem and
can pick up something an earlier step wrote there — zizmor's self-repository
audit flags the latter, and `audit` is a required check.

### Secrets are named, never inherited

The backend call passes **no secrets at all**: it authenticates with OIDC
against a repository *variable*, and repository variables need no passing.
`secrets: inherit` would have handed each site workflow every secret the
repository holds — including the Keycloak VM's SSH key and the Semgrep token —
to deploy one static site. Each site call therefore names exactly its own
Static Web Apps token.

### Proving it without promoting

`workflow_dispatch` takes a `dry_run` input that **defaults to true**. The four
calls are resolved when the run is *parsed*, before any job starts, so a dry run
still fails loudly on a bad workflow reference, a missing secret or an
unsatisfiable `needs` graph — it simply deploys nothing.

!!! danger "If the promotion workflow breaks, nothing deploys — silently"
    The four production workflows are not required checks on `main`; `main`
    requires `audit` and `scan`, and neither deploys anything. So a promotion
    whose orchestrating workflow fails to
    parse, or fails at `changes`, produces a red run and no deployment, and
    nothing else reports it.

    The escape hatch is that all four keep `workflow_dispatch` and can be run
    alone from the Actions tab.

!!! warning "`acc` is deliberately not restructured"
    Acceptance keeps the same four-way shape on a push to `acc`. Its workflows
    also carry the `pull_request` trigger whose **job names** the `acc
    supply-chain gate` ruleset requires by name, and a reusable workflow's check
    renames every required context — so converting them would silently detach
    four required checks. Acceptance traffic is also us, which makes the
    ordering problem there far less costly.

---

## Scanning, audit and SBOM workflows

None of the seven deploys anything. The two scanners carry no `paths:` filter:
both must reach every pull request regardless of what it touched. The other five
run on a pull request only when it touches their own tooling.

### `audit` — the required check

`zizmor.yml` has three jobs: `audit`, and the two [`lockfile-review`](#lockfile-review-what-a-lockfile-change-contains) jobs. `audit` runs **eighteen steps, all of them blocking**:

| # | Step | What it does |
|---|---|---|
| 1 | Checkout | `persist-credentials: false` |
| 2 | Set up Node `24.23.0` | For the config validator only — see [Node runtime](#node-runtime) |
| 3 | Run zizmor | Workflow static analysis through `zizmorcore/zizmor-action` v0.9.2 (`1b4550e9`), which installs zizmor from the pip lock file it ships for that version, every wheel pinned by sha256; zizmor itself is pinned to `1.29.0` — maintained by Renovate, which maps the action to the image `ghcr.io/zizmorcore/zizmor`, not bumped by hand |
| 4 | Validate `renovate.json` | `renovate-config-validator --strict` |
| 5 | Lockfile matches `package.json` | `npm ci --dry-run --ignore-scripts` — resolves and validates without writing `node_modules` |
| 6 | `npm ci` | So the twelve steps below run *this* repository's tooling, and check its installed tree, rather than a version named in the workflow |
| 7 | `npm run check-format` | Prettier, via the root script the pre-push hook also runs |
| 8 | `npm run test:stylelint` | The tests of the custom `rba/selector-root-class` rule and the lint summary (`scripts/stylelint/*.test.mjs`). They import stylelint, so they run here, after `npm ci`, rather than in `lockfile-review`, which installs nothing (since v2026.11.4) |
| 9 | `node scripts/keycloak-add-lde-clients.test.mjs` | The production guard of `keycloak-add-lde-clients.sh`, run against the real script, which stops before any network call — see [Keycloak deployment](deployment/keycloak.md) (since v2026.11.4) |
| 10 | `node scripts/keycloak-restrict-rba-client.test.mjs` | `keycloak-restrict-rba-client.sh` refuses a wildcard or a path in its origins, run against the real script, which stops before any network call |
| 11 | `node scripts/keycloak-add-brp-raadpleger.test.mjs` | `keycloak-add-brp-raadpleger.sh` refuses a test BSN outside the reserved `99999xxxx` range, likewise before any network call |
| 12 | `node scripts/keycloak-add-entra-idp.test.mjs` | `keycloak-add-entra-idp.sh` sends `hideOnLoginPage`, the key Keycloak 23 reads, so the Entra provider stays hidden on the login form; runs the script's `--dry-run`, which stops before any network call |
| 13 | `node scripts/keycloak-compare-realms.test.mjs` | `keycloak-compare-realms.sh` finds every difference and never reports "no differences" for a side it could not read; a stub `curl` answers, no network |
| 14 | `node scripts/promotion-targets.test.mjs` | The table of cases for `promotion-targets.sh` — see [The production filters live in a script](#the-production-filters-live-in-a-script) (since v2026.11.4) |
| 15 | `npm run audit:signatures` | The registry signature of every installed package, and the provenance attestation of those that have one — see below |
| 16 | `npm run check-swimlane-fixtures` | The swimlane parser fixtures against the fingerprints `linked-data-explorer` commits identically — see [Local development](local-development.md) |
| 17 | `npm run check-shared` | [`@ronl/shared` holds declarations, not logic](shared-package.md#kept-declarations-only) |
| 18 | `npm run check-supply-chain` | Its own 13 tests first, then every digest resolved against the GitHub API, a pin by a commit on another repository's branch verified as being in that branch's history, and the register in `SECURITY-PIPELINE.md` compared against the workflows |

Steps 4 through 18 carry `if: always()`. That makes them run *after* an earlier
failure, so one run reports on every half of the policy instead of stopping at
the first — it does **not** make them non-blocking. The job still fails.

The thing that would make a step non-blocking is `continue-on-error`, and it is
the wrong tool here: it rewrites the *step's* reported conclusion as well as the
job's, and the honest outcome is not exposed by the REST API at all, so a
finding appears only in the log while every check reads *success*.
`check-supply-chain` ran that way from its adoption until v2026.09.7 promoted it
to blocking.

Steps 7, 16 and 17 are in this job rather than in a deploy workflow or a workspace
suite for one reason: `audit` has no paths filter and is the required check, so
every pull request reaches it — a documentation-only one too, and one made with
`--no-verify` or in the GitHub UI, which skips the pre-push hook that also runs
the fixture check.

Step 15, *Verify registry signatures*, is the provenance half of ICTU
recommendation 5, *verify where packages come from*
(sgort/linked-data-explorer#249). `scripts/audit-signatures.sh` runs `npm audit
signatures` over the tree step 6 installed — it adds no install of its own —
and fails in two cases:

- **An invalid or missing registry signature.** npmjs.org signs every package it
  serves, so either means a package may not be what the registry published.
- **A registry gap**: the registry metadata advertises a provenance attestation
  and the attestation URL answers 404. npm then aborts the whole check, so
  nothing after that package is verified either; the step names the package and
  the fix, which is moving it to a version whose attestation the registry serves.

A package **without** an attestation passes: most of the tree has none, and npm
verifies only the attestations that exist. The step sits in this required job
rather than in the daily dependency audit because a signature can change only
when `package-lock.json` does, and every such change comes through a pull
request, where `audit` is required. The same script is in `linked-data-explorer`
and `ttl-editor`, kept identical.

Step 5 exists because a lockfile out of step with `package.json` was already
detectable, but only as an `EUSAGE` error inside the formatter's `npm ci`, where
it does not read as a lockfile problem. On 25 September 2026 three dependency
pull requests were merged back to back without rebasing between them; each had
computed its lockfile against an older `acc`, each was green against its own
base, and together they produced a lockfile matching no `package.json` (fixed in
`05d76bd`). `--ignore-scripts` keeps the root `postinstall`, which copies the
lockfile into a `node_modules` a dry run never creates, from failing the step for
the wrong reason. Its limit is stated beside it: the check runs on the pull
request's merge commit, so it proves the lockfile consistent with *that* base,
not with a base that moves afterwards. **Merge dependency pull requests one at a
time, each rebased onto the merged `acc` first.**

### `lockfile-review` — what a lockfile change contains

A dependency pull request shows its reviewer the direct change
(`prettier ^3.9.7 → ^3.9.8`); what moves is `package-lock.json`, and nobody
reads that diff. `zizmor.yml` therefore carries two more jobs, which run on
pull requests only:

- **`lockfile-review`** runs code from the head ref — `scripts/lockfile-diff.mjs`,
  `scripts/dependency-gate.mjs`, the register and the lockfile — with a
  **read-only** token: `contents: read`, plus `issues: read` and
  `pull-requests: read` for the gate's questions to the GitHub API. It first
  runs the two scripts' own tests (`lockfile-diff.test.mjs`,
  `dependency-gate.test.mjs`) and `dependency-gate.mjs --check-register`, so a
  malformed register fails the check even when the lockfile is unchanged. It
  then compares `package-lock.json` with the base commit's as data; it never
  runs npm and never installs. When the lockfile and every `package.json` are unchanged it succeeds after
  those checks. The report, with the gate's section right under the verdict,
  goes to the job summary.
- **`lockfile-review-comment`** holds the `pull-requests: write` token and runs
  no repository code at all: it posts the report as one sticky comment on the
  pull request, updating it on every push. It runs only for branches in this
  repository — a fork's token is read-only — and not for a run a newer push
  superseded.

**The check fails on where a package comes from and what it is**
([#606](https://github.com/open-regels/ronl-business-api/pull/606)), over the whole
head lockfile however an entry arrived:

- a package whose `resolved` address is not the npm registry's own tarball of
  the name and version it is listed under, or that has no integrity hash. Only a
  package inside the tarball of another one, which lists it in
  `bundleDependencies`, may be without both, by npm's own rule; its version gets
  the cooldown check like any other;
- another address, hash or `bundleDependencies` for a version that was already
  there — a published version never changes — or a hash or
  `bundleDependencies` of a new version that differs from what the registry
  publishes;
- a link to anything but a directory of this repository that the lockfile
  describes, such as a workspace; a key that leads out of its own directory; a
  package with a lockfile of its own;
- dependencies in a `package.json` that differ from the lockfile's copy of
  them — each workspace is compared with its own;
- a second npm lockfile, or an `npm-shrinkwrap.json`, anywhere in the
  repository;
- a `package.json`, `package-lock.json`, `lockfile-review.json` or
  `dependency-register.json` that is not a regular file in git, such as a
  symbolic link.

A lockfile edited by hand fails these checks; regenerate it with npm. The
comparison runs when the lockfile **or any `package.json`** changes, since a
dependency can be added to that file alone, and the comment says so when the
review could not run. Everything else it finds is a **review
prompt** in the comment, never a failure: a licence change, a new package whose licence
is not on the allow-list in `lockfile-review.json` at the repository root, a new
install script, and a downgrade. A lockfile or configuration the script cannot
use exits 2, which never reads as clean.

**An incomplete lockfile is refused** (since v2026.12.2,
[#550](https://github.com/open-regels/ronl-business-api/pull/550)). npm can
write a lockfile that lacks a dependency and still call it up to date —
`npm install --package-lock-only`, which Renovate runs, can drop a nested entry
— and neither `npm ls` nor `npm ci` notices; linked-data-explorer lost
`node_modules/tar` that way (its #427). `scripts/check-lockfile-complete.mjs`,
ported unchanged from linked-data-explorer with its fingerprint, runs in
`lockfile-review` after the lockfile report (its 34 tests run first), and also in
`npm run deps:check` and the pre-push hook. Fix an incomplete lockfile with
`npm update <name> --package-lock-only`.

**A new direct dependency needs a register entry, and the gate blocks without
one** (since v2026.11.7, [#503](https://github.com/open-regels/ronl-business-api/pull/503),
ported from linked-data-explorer's #368). "New" means new to *that manifest*,
under any field, `peerDependencies` included. A package already direct in
another workspace still counts when it spreads to a new one; under the old rule,
which skipped it, `@axe-core/playwright` reached `packages/frontend` in #413
without a checklist. Moving a package between fields of one manifest —
`dependencies` to `devDependencies` — is not adding it. The lockfile carries its
own copy of every workspace manifest, so the job reads them without reading a
single `package.json`.

Each such dependency needs an entry in `dependency-register.json` at the
repository root: a verdict and a reason for each of the
[dependency criteria](https://github.com/open-regels/linked-data-explorer/blob/acc/docs/dependency-criteria.md)
— maintained, maintainers, licence, release policy, footprint, needed — the
version assessed, and an outcome. `scripts/dependency-gate.mjs` fails the check
when an entry is missing or malformed, or when it contradicts the evidence the
gate gathers itself from the npm registry, the GitHub API and the lockfile: an
entry may not claim a criterion holds that the evidence says does not, every
unmet criterion and `needed` need a sentence, the assessed major must be the
locked one, and a cited issue must be open (ICTU recommendation 1). The
comment's tick-box checklist is gone.

The same step **fails any package version the lockfile adds or changes that is
younger than 14 days** (`minReleaseAgeDays` in `lockfile-review.json`), however
the lockfile was written. That is the pull-request-time cover for the
[cooldown](#the-package-manager-cooldown), which `npm ci` ignores. There is no
label a person can set, and no bypass. A person's urgent fix needs a committed
override that cites an open issue: `"status": "override"` for a dependency
still to assess, or a `cooldownOverrides` entry for a version too young. A
Renovate security pull request passes when its author is `renovate[bot]` and the
GitHub API's history of the pull request shows `renovate[bot]` adding the
`security` label. The gate waits up to 60 seconds for that label, because
Renovate adds it a second or so after opening the pull request. The workflow
deliberately does not run on `labeled`: a pull request opened with labels would
start two runs on one commit, and in linked-data-explorer the cancelled first
run of the required check blocked the merge. Each exception is logged under
*Cooldown exceptions* in the comment and the job summary. Exit 0 means nothing
blocking, 1 a blocking finding, and 2 that an input, the register, the registry
or the API could not be used, which is never clean.

The register started on 28 November 2026 with three entries assessed after the
fact: `stylelint` at the root (added in #376; footprint unmet, and its
`svg-tags` has no licence recorded, #499) and `@axe-core/playwright` in
`packages/public-site` and `packages/frontend` (MPL-2.0, test-only, kept as
quarterly review #362 decided). One limit is known: the job runs the pull
request's own copy of the gate, and the rulesets require no approvals, so a pull
request can weaken the gate by editing it. It shows in the diff.

`lockfile-review` is a **required status check on `acc`**. It can be: this
workflow has no paths filter, so the check reports on every pull request, and an
unchanged lockfile passes once the script tests and the register check have. `main` does not require it — see [Required
checks and branch rules](#required-checks-and-branch-rules).

### `scan` — Semgrep, required on `acc` and `main`

`semgrep.yml` runs Semgrep Code and Supply Chain across the whole monorepo in a
single job. All six workspaces resolve through the one root `package-lock.json`,
so there is a single lockfile to read and no per-workspace fan-out to keep in
step with the workspace list.

It covers what `check-supply-chain` structurally cannot: that step verifies
GitHub Actions digest pins resolve to the versions their comments claim, and
says nothing at all about the packages in the lockfile.

A false positive in the code is suppressed inline: a comment with the reason,
then `// nosemgrep: <full rule id>` above the line. Supply Chain findings have
no such mechanism, and Semgrep's API does not return a triage comment, so
`SECURITY-PIPELINE.md` keeps the record: one row per accepted package and
advisory, with the finding ids, the decision, the reason and when to look again.
A finding fixed rather than accepted leaves the table: the four React Router 6
rows went in v2026.12.1, when React Router 7.18.7 fixed all four
([#542](https://github.com/open-regels/ronl-business-api/pull/542)).

`scan` **is** a required status check on `acc`, promoted once its baseline had
been triaged — a workflow that runs but cannot block is advice, not a gate.
Since 29 September 2026 it is required on `main` as well, beside `audit`. Both
promotions were ruleset changes, not changes to this file; see [Required checks
and branch rules](#required-checks-and-branch-rules).

Its concurrency group is the one deliberate divergence from every other workflow
here: pull-request runs cancel, pushes to `acc` and `main` do not. Those pushes
are what write the Semgrep Cloud baseline, and cancelling one mid-upload leaves
the dashboard describing a scan that never finished.

### `dependency-audit` — daily, on `acc` and `main`

Every other gate runs on a commit, so a new advisory against unchanged code was
seen by nothing, and Dependabot watches `acc`, not the `main` production deploys
from. `dependency-audit.yml` runs at 05:17 UTC daily — off the hour, because
GitHub queues scheduled runs and the top of the hour is busiest — and on
`workflow_dispatch`. It also runs on a pull request that touches the workflow,
`scripts/audit-tree.mjs` or its test, `audit-accepted.json`,
`scripts/cooldown-proof.mjs` or its test, so a change to the audit is exercised before it merges;
the issue step is skipped there.

- **Both branches, from their lockfiles.** The job fetches `acc` and `main`,
  checks out each in turn and runs `npm audit --package-lock-only` against it, so
  no install is needed.
- **It fails on a high or critical advisory in production dependencies**
  (`--omit=dev`) on either branch. Everything else — lower severities and
  dev-only advisories — is reported but does not fail it.
- **Where a package is declared decides whether it counts.** The audit follows
  `dependencies`, not what reaches the bundle. A build-time tool listed there
  drags its whole tree into production: `@tailwindcss/typography` under the
  frontend's `dependencies` made `braces` (GHSA-vfj7-8cjw-p6xm, no patched
  release) a production advisory through `tailwindcss`, `chokidar` and
  `micromatch`. The plugin is therefore a `devDependency`, like `tailwindcss`
  itself; declare any build-only package the same way.
- **An accepted advisory is reported, and fails again after a date.** A
  production high or critical advisory listed in `audit-accepted.json` — its GHSA
  id, the package, a reason, the issue that tracks the fix and an `until` date —
  is printed under its own heading with that reason and does not fail the audit
  up to and including `until`. Each entry repeats a row of the accepted-risk
  register in `SECURITY-PIPELINE.md`. The file is read from the branch being
  audited, so an acceptance counts on `main` only once it has been promoted. A
  malformed file is "could not run" (exit 2), and an entry whose advisory is no
  longer reported is named so it can be removed. `scripts/audit-tree.test.mjs`
  runs before the audit, in its own step. The first entry, the `react-router` 6
  ReDoS, was added on 8 December 2026 and left again with React Router 7
  ([#542](https://github.com/open-regels/ronl-business-api/pull/542)); the list is
  empty now, and the audit reports no production advisory since `cross-spawn`
  7.1.1 ([#543](https://github.com/open-regels/ronl-business-api/pull/543)).
- **Findings are grouped by advisory, not by package.** `npm audit` reports one
  entry per affected package, so one advisory on a widely used package reads as
  dozens of findings; `audit-tree.mjs` collapses them.
- **One tracking issue.** A scheduled failure that only fails a job reports to an
  Actions page nobody opens, so the job opens, updates and closes a single issue
  titled *Daily dependency audit: production high or critical advisory*. It
  also fails, and the issue says so, when the cooldown proof fails.
- **"Could not run" is never "clean".** The script exits 0 clean, 1 on a finding,
  2 when the audit could not run; anything higher is clamped to 2, and 2 is
  handled with the weight of a finding.
- **The script is copied to `$RUNNER_TEMP` first.** Checking out a branch replaces
  the working tree, including a script that exists on the branch under review
  before it exists on `acc` or `main`; the first run lost it at the first
  checkout and read the missing module as a finding.
- **It first proves the npm cooldown holds** (since v2026.11.7). The
  *Cooldown proof* step runs `scripts/cooldown-proof.test.mjs`, then
  `scripts/cooldown-proof.mjs`. The proof picks a version of a frequently
  published package (`@types/node`, then `typescript`, `@playwright/test`,
  `vite`) younger than the `.npmrc` cooldown and asks npm to install it in a
  temporary directory with a copy of `.npmrc`. It passes only if npm refuses
  and the same command with `--min-release-age=0` succeeds, so a network
  failure cannot pass as a refusal. Its exit codes match the audit's — 0
  refused, 1 not refused or a failing test, 2 could not run — and the job and
  the tracking issue take the worse of the two; a proof failure gets its own
  section in the issue. It runs before the audit step, which checks out other
  branches and replaces the tree. Measured on 27 November 2026: npm 10.9.9 did
  not refuse, npm 11.19.1 and 12.2.2 did.
- **Node is an exact literal**, `'24.23.0'`, not `.nvmrc`: the job reads both
  branches, which need not share an `.nvmrc`, and the tool reading a lockfile
  should not change with the tree it reads. Renovate maintains it.

!!! warning "The job is called `dependency-audit`, not `audit`"
    `audit` is `zizmor.yml`'s job and the required check. Required checks match
    by **name**, so a second job called `audit` made the required context
    ambiguous — one passing and one failing check under one name, which no
    ruleset can satisfy — and its first run blocked #206 outright.

### `dependency-review` — quarterly, on every direct dependency

Nothing else here notices an abandoned package: it raises no advisory, so the
daily audit stays silent, and it opens no Renovate pull request. So
`dependency-review.yml` runs on a clock — at 06:23 UTC on the second day of each
quarter (`23 6 2 1,4,7,10 *`), off the hour like the daily audit — and on
`workflow_dispatch`. It also runs on a pull request that touches the workflow,
`scripts/dependency-review.mjs`, `scripts/lockfile-diff.mjs` (whose lockfile
reading it shares), `scripts/dependency-gate.mjs` or `dependency-register.json`,
so a change to the review is exercised before it merges. Its one job,
`dependency-review`, runs on Node `'24.23.0'`:

1. **Test the review script** — `node scripts/dependency-review.test.mjs`.
2. **Gather the evidence.** `scripts/dependency-review.mjs` takes every direct
   dependency from `package-lock.json` and asks the npm registry and the GitHub
   API about each — its last release, a deprecation, the number of
   maintainers and whether an organisation owns the repository, an archived
   repository, the licence against `lockfile-review.json`, an install script.
   A deprecated package or an archived repository fails; no release in twelve
   months, a single maintainer or a licence off the allow-list is flagged for a
   judgement. It installs nothing, and writes the report to the job summary. It exits 0 whatever it found — a
   finding is for a person, not a red run — and 2 when the lockfile, the
   configuration or the register cannot be used. A 429 or 5xx from the
   registry or GitHub is retried after 2 s and 5 s, or after the server's
   `Retry-After` (since v2026.11.7).
3. **Open the quarter's review issue**, titled after the quarter — *Quarterly
   dependency review — 2026-Q4* — and labelled `dependencies`; this step is
   what the job's `issues: write` is for. A re-run in the same quarter leaves an existing issue's body
   alone, because the outcomes are recorded there, and adds the fresh evidence
   as a comment. The step is skipped on a pull request.

Since v2026.11.7 the report, and so the quarter's issue, also lists what the
[dependency register](#lockfile-review-what-a-lockfile-change-contains) still
holds open — overrides, replacements with a follow-up issue, cooldown
overrides — and the previous quarter's Renovate security exceptions, which the
job's `issues: write` also lets it search for.

The script flags what fails a criterion or needs a judgement; a person ticks
*keep*, *replace* or *accept* for each package and gives the reason, and a
replacement gets an issue of its own. The criteria are the ones in
`linked-data-explorer`'s
[`docs/dependency-criteria.md`](https://github.com/open-regels/linked-data-explorer/blob/acc/docs/dependency-criteria.md) —
maintained, maintainers, licence (the allow-list in `lockfile-review.json`),
release policy, footprint, and needed — shared by `linked-data-explorer`,
`ttl-editor` and this repository: ICTU recommendation 1 applies them before a
package is added, where the register gate blocks without an entry (see [`lockfile-review`](#lockfile-review-what-a-lockfile-change-contains)),
recommendation 11 again every quarter (sgort/linked-data-explorer#250).

The first review, for 2026-Q4, is issue 362: of 85 direct dependencies, 3 failed
a criterion and 19 needed a judgement, with follow-up issues 363 to 367.

### `upstream-certs` — daily

An upstream this API depends on but does not host can break without a commit
anywhere. On 13 November 2026 the BRP mock's reverse proxy served a certificate
for another host: every handshake from the backend failed with
`ERR_TLS_CERT_ALTNAME_INVALID`, the citizen timeline went blank on ACC and PROD,
and nothing here noticed. `/v1/health` now reports the upstream under
`dependencies.brp` (see [Troubleshooting](troubleshooting.md#the-citizen-timeline-is-blank)),
but only once it has broken; `upstream-certs.yml` warns before.

It runs at 05:41 UTC daily — off the hour, like the daily audit — and on
`workflow_dispatch`, and on a pull request that touches the workflow,
`scripts/check-upstream-certs.mjs` or its test. Like every scheduled workflow it
runs from the default branch, `acc`. It is not a required check on either branch.
Its one job, `upstream-certs`, runs on Node `'24.23.0'`:

1. **Test the check script** — `node scripts/check-upstream-certs.test.mjs`.
2. **Check the certificates.** `check-upstream-certs.mjs` opens a TLS connection
   to each host in its `HOSTS` list — today only `brp-api-mock.open-regels.nl` —
   and reads the certificate, sending no request. It fails when a certificate
   does not validate for its hostname or expires within 14 days. Exit 0 is clean,
   1 a finding; anything higher is clamped to 2, "could not run", which is not
   clean either. It connects with `rejectUnauthorized: false` because it has to
   finish the handshake to describe a bad certificate, and judges by
   `socket.authorized`; the line carries a `nosemgrep` with that reason.
3. **Open, update or close one tracking issue**, titled *Upstream TLS certificate
   invalid or expiring* and labelled `bug` and `prod-impact`; this step is what
   the job's `issues: write` is for. A clean run closes an open issue with a
   comment. The step is skipped on a pull request.
4. **Fail the job** on any status but 0, so the run is red as well.

The job is called `upstream-certs`, not `audit`, for the reason given under
[`dependency-audit`](#dependency-audit-daily-on-acc-and-main). Add a host to
`HOSTS` for any other upstream served from outside Azure.

### `security-txt` — daily

The platform VM's `security.txt` files expired on 21 March 2026 and nothing
noticed until 29 November
([#512](https://github.com/open-regels/ronl-business-api/issues/512)); by RFC 9116
an expired file is not valid, so for eight months the sites published no usable
security contact. `security-txt.yml` runs at 05:53 UTC daily, on
`workflow_dispatch`, and on a pull request that touches the workflow,
`scripts/check-security-txt.mjs`, its test or a `security.txt` under
`deployment/vm/caddy/static/`. It is not a required check. Its one job,
`security-txt`, runs on Node `'24.23.0'`:

1. **Test the check script** — `node scripts/check-security-txt.test.mjs`.
2. **Check the files.** `check-security-txt.mjs` reads every copy under
   `deployment/vm/caddy/static/` and the file its `Canonical` URL serves. It
   fails when a copy lacks `Contact`, `Expires` or `Canonical`, when `Expires`
   is not a date or is more than a year away, when `Expires`, in the repository
   or live, is less than 45 days away, and when the live file cannot be fetched
   or carries another `Expires` than the repository's — the VM still serving an
   older copy. Exit 0 is clean and 1 a finding; anything higher is "could not
   run", which is not clean either.
3. **Open, update or close one tracking issue**, titled *security.txt expiring,
   invalid or not deployed* and labelled `bug`; a clean run closes an open one.
   The step is skipped on a pull request.
4. **Fail the job** on any status but 0.

What the files say, and where they are served, is in
[Caddy](deployment/caddy.md#securitytxt).

### `release-sbom` — an SBOM for every release

A promotion to `main` is the release here: there are no tags and no GitHub
Releases. Each release keeps a CycloneDX SBOM of its **production** dependencies,
committed as `docs/sbom/<name>-<version>.cdx.json` and written by `npm run sbom`
(`scripts/write-sbom.mjs`). The script has npm list the whole tree — `npm sbom
--package-lock-only --sbom-format cyclonedx` — and keeps the packages the
lockfile does not mark `dev`, plus the workspace packages themselves, which the
lockfile records as links. `devOptional` counts as production: an SBOM may
overstate what ships, never understate it. A production package npm did not
list stops the generation with an error rather than going missing. The SBOM
describes the lockfile rather than whatever is in `node_modules`. `npm run sbom`
is a bump-release step, after the version bump, since the filename carries the
version. This copy answers a question about a version that shipped a year ago.

The script has four modes: writing; `--check`, strict — the file must exist and
match the lockfile, exit 1 otherwise; `--verify-release` — a missing file fails,
drift only warns; and `--print-path`. Both comparisons ignore `serialNumber`,
`metadata.timestamp` and `metadata.tools` — a fresh UUID, the moment of
generation and the npm that generated the document, all of which change when the
content does not — and compare everything else, so a different component list or
dependency graph still fails. The file keeps all three fields. `npm run
sbom:check` runs the strict check locally. `write-sbom.mjs` and its test are
`linked-data-explorer`'s, byte for byte.

`sbom.yml` runs one job, `release-sbom`, on Node `'24.23.0'` — the same literal
as the daily audit, for the same reason:

| # | Step | When |
|---|---|---|
| 1 | Checkout | Always |
| 2 | Set up Node `24.23.0` | Always |
| 3 | Test the SBOM generator — `node scripts/write-sbom.test.mjs` | Always |
| 4 | `--verify-release` | A push to `main` |
| 5 | `--check`, when the pull request changes the version's SBOM file (a release bump); skipped otherwise | A pull request touching the SBOM tooling — the workflow, `write-sbom.mjs`, its test, or `docs/sbom/**` |
| 6 | **Generate the SBOM** — `node scripts/write-sbom.mjs` | Always, after the checks |
| 7 | Upload `docs/sbom/*.cdx.json` as a workflow artifact, kept ninety days | After the steps above |

Both checks run **before** the generation, so they compare the **committed**
file with the lockfile; the generation then rewrites it in the runner's
workspace, and the artifact step 7 uploads describes this commit's lockfile —
on a promotion, what is deployed.

!!! note "Until v2026.10.2 neither check could fail in CI"
    The generation step used to run first. It rewrote
    `docs/sbom/<name>-<version>.cdx.json` from the lockfile, and both checks then
    compared that fresh file with a document generated from the same lockfile —
    the file with itself — so they always reported *matches the lockfile* (issue
    354, sgort/linked-data-explorer#274). That is how the v2026.10.1 release pull
    request passed for an SBOM npm 10.9.9 had written while CI ran npm 11.19.0.
    The same SBOM also missed production packages — `react`, `react-dom` and
    `scheduler` among them — because `npm sbom --omit=dev` drops them; the
    lockfile filter above replaced it (#368).

!!! note "The strict check compares content, not the npm that made it"
    Until v2026.12.1 `--check` compared `metadata.tools` too, so a release SBOM
    written with another npm than CI's failed `release-sbom` with identical
    components ([#481](https://github.com/open-regels/ronl-business-api/issues/481),
    [#539](https://github.com/open-regels/ronl-business-api/pull/539)), and
    `/bump-release` generated it with CI's exact npm to avoid that. It now drops
    the field before comparing, and `/bump-release` runs `npm run sbom` and
    `npm run sbom:check`. An npm that resolves the tree differently still fails
    the check on content: under Node 22.23.4's npm 10.9.9, a local
    `npm run sbom:check` exited 1 against the v2026.11.1 SBOM (measured on
    7 November 2026: 505 components generated, 487 committed). `.nvmrc` names
    Node 24.23.0, whose npm 11.21.3 is the one `sbom.yml` runs; the v2026.12.2
    SBOM records npm 11.21.3 and 470 components.

---

## `E2E` — the frontend suite on every pull request into `acc`

Since v2026.12.2 ([#265](https://github.com/open-regels/ronl-business-api/issues/265))
`e2e.yml` runs the frontend's Playwright suite on **every pull request into
`acc`**, against a stack the job starts on the runner itself. It never touches
ACC or any other shared tier, and it needs no secrets. Its one job, `E2E`, runs
on `ubuntu-24.04` with `timeout-minutes: 45`, and is a **required check on
`acc`** since its first green run — see [Required checks and branch
rules](#required-checks-and-branch-rules). The workflow has no paths filter, so
the check reports on every pull request; a pull request that changes nothing
the suite tests passes at once, starting nothing.

| # | Step | What it does |
|---|---|---|
| 1 | What to build | Runs the tests of `e2e-plan.mjs`, `e2e-stack.sh` and `e2e-gitlab-stub.mjs`, then `scripts/e2e-plan.mjs` on the files the pull request changed. The side that changed — backend or frontend — is built from the pull request; the other is its `acc` image. Both are built when shared code, the lockfile or the gate itself changes |
| 2 | Build the backend / the frontend | The changed side's image, from the same Dockerfiles `images.yml` publishes from. The build reads `images.yml`'s cache and never writes it, so a pull request cannot poison what `acc` builds from |
| 3 | The images under test | The unchanged side is pulled as `ghcr.io/open-regels/rba-<side>:acc` and **pinned by digest**; both references go to the job summary. There is no fallback: a missing `acc` image fails the job |
| 4 | Checkout linked-data-explorer and the TTL editor | Each pinned to one commit, which Renovate does not move: the LDE checkout and the stack action move together, by hand |
| 5 | Start the LDE stack | linked-data-explorer's `lde-stack` action, pinned to a commit on LDE's `acc`: Keycloak with RBA's realm (`config/keycloak/ronl-realm.json`) and its login themes (`keycloak-themes`), Operaton, Postgres and the LDE backend |
| 6 | Start RBA | `scripts/e2e-stack.sh` starts RBA's Postgres, Redis, backend and frontend on the host network, at the addresses the suite uses locally, with every external integration stubbed or pointed at an `.invalid` host. `scripts/e2e-gitlab-stub.mjs` stands in for GitLab's issues endpoint, so the Infra-board's use-case lists run their own request and mapping without reaching the real GitLab |
| 7 | Deploy the process bundle | `npm run e2e:deploy-fixtures`, through the LDE backend, as the realm's throwaway `lde-e2e` user |
| 8 | The E2E suite | `npm run test:e2e --workspace=@ronl/frontend` in Chromium |
| 9 | On failure | The stack's container logs are collected, and the HTML report, the test results and the logs are uploaded as `e2e-report`, kept for **7 days** |

The realm export the gate imports selects RBA's login theme (`loginTheme: ronl`)
and Dutch as its only and default language, as ACC has, so the three Keycloak
accessibility specs scan RBA's own login pages. That reaches only a Keycloak
that imports the realm new — the gate, or a fresh local setup; existing
Keycloaks keep their settings. `e2e-plan.mjs` counts a change to
`keycloak-themes/` or `config/postgres/init-databases.sql` as one the suite
tests, so such a pull request runs it too.

Because LDE creates no tags, the stack action is pinned by a commit on LDE's
`acc`. `check-supply-chain` verifies such a pin as being in that branch's
history — ttl-editor's ancestor-of-branch exception, ported in the same
release.

The checkout and the action are pinned to `fc75fcc` on LDE's `acc`, whose fixture bundle holds all twelve RIP phases.

The release pull request for v2026.12.5 ran it on 25 December 2026 (run
51778078884, head `8dad747`): 80 tests in 19 specs, 73 passed, 1 flaky (it
failed and passed on retry) and 6 skipped, in 3.9 minutes. See
[E2E tests](testing/e2e.md).

---

## Container images — `images.yml`

`images.yml` (since v2026.12.2, [#553](https://github.com/open-regels/ronl-business-api/issues/553))
builds the `rba-backend` and `rba-frontend` images and smoke-tests each with
`scripts/smoke-backend.sh` and `scripts/smoke-frontend.sh`, on every pull request
into `acc` and `main`, pushing nothing. On every push to `acc` or `main` its
`publish` job pushes them to `ghcr.io/open-regels` with a BuildKit SBOM and a
signed build-provenance attestation, then pulls each back by digest and
smoke-tests it again. Only `publish` holds `packages: write`, `id-token: write`
and `attestations: write`. Both jobs run on `ubuntu-24.04`. There is no paths
filter on push, so the `acc` and `stable` tags always name the branch head, and
no `workflow_dispatch`: an image comes from a commit on `acc` or `main` only.

The images are not what ACC and production deploy. See [Container
images](deployment/container-images.md) for the tags, verification and
settings.

---

## Node runtime

One source of truth. Both App Service plans run `NODE|24-lts` — since
v2026.11.7; `NODE|22-lts` before — and until v2026.09.7 eight workflows asked
for `node-version: '20'`, building the deployed artifact on a major the host did
not run.

- The **eight deploy workflows**, `e2e.yml` and `images.yml` read
  `node-version-file: .nvmrc`. The images' base, `node:24.23.0-slim`, is pinned
  by digest in both Dockerfiles.
- `.nvmrc` carries an exact `24.23.0`, which bundles npm 11.21.3 (since
  v2026.12.2, [#546](https://github.com/open-regels/ronl-business-api/pull/546)).
  Node 24 came in v2026.11.7 ([#501](https://github.com/open-regels/ronl-business-api/pull/501),
  then 24.22.3 in #502) so that npm enforces the `.npmrc` cooldown; Node
  22.23.4's npm 10.9.9 ignored it (see
  [The package-manager cooldown](#the-package-manager-cooldown)).
- The root `engines` is `"node": ">=24.22.1"`, `"npm": ">=11.10.0"`, and so is
  `packages/backend`'s. The npm floor is the cooldown's: 11.10.0 is the first
  npm that enforces `min-release-age`, and the hosted Renovate app installs its
  npm from `engines.npm`.
- `dependency-audit.yml`, `dependency-review.yml` and `sbom.yml` name an exact
  `'24.23.0'`: they read lockfiles — both branches', in the audit's case — and
  should not change Node with the tree they read. `upstream-certs.yml` and
  `security-txt.yml` name the same literal, so Renovate moves all of them
  together.
- `zizmor.yml` names the same exact `'24.23.0'` in both of its jobs. Its
  `renovate-config-validator` step needs Node 24, because `renovate` declares
  `engines.node ^24.11.0`, and npm accepts a mismatch with an `EBADENGINE`
  warning rather than refusing, which is how the validator once ran unsupported
  and green. Until v2026.11.7 this literal was deliberately on a different
  major from `.nvmrc`; now both are on 24, and today on the same version.
  Renovate maintains this pin behind the same fourteen-day cooldown as
  everything else — when v24.21.0 was adopted in v2026.09.11 it had been
  released sixteen days before, checked against the Node release index rather
  than taken from the `stability-days` status, which reads *not met* on
  lock-file maintenance branches that are in fact compliant.

!!! note "`engines` is a floor, not the runtime — and Renovate no longer raises it"
    Renovate's `rangeStrategy bump` applies to `engines` as well as to
    dependencies, and under `bump` it raised `engines.node` and `engines.npm`
    to the newest versions it saw — once to an npm floor that no Node 22
    release then bundled. `engines` now uses `rangeStrategy widen`, which
    leaves a range untouched when the new version already satisfies it, so
    the exact runtime stays where it belongs, in `.nvmrc`. The floors were
    raised by hand in v2026.11.7, to `>=24.22.1` and `>=11.10.0`, and the npm
    one is deliberate: a `packageManager` field or `constraints.npm` below it
    would turn the cooldown off for Renovate without a word.

`.nvmrc` is also in every deploy workflow's **path filter**, which it was not
until v2026.09.9 — see [Path filters](#path-filters).

### Majors that are deferred, and majors that wait

One major is held by a Renovate rule that sets `enabled: false` and carries,
in its `description`, the reason and the condition that ends it:

- **Ubuntu 26.04.** The runner pins exist to stop drift, not to be newest, and
  `ubuntu-latest` still resolves to 24.04. The rule ends when `ubuntu-latest`
  moves; then every workflow moves in one pull request, the way 24.04 arrived.

Until v2026.11.7 a second such rule held Node 24, while both App Services ran
`NODE|22-lts`. It
ended in v2026.11.7 as it said it would: the App Services moved first, and the
rule went in the change that bumped `.nvmrc`
([#501](https://github.com/open-regels/ronl-business-api/pull/501)). App Service
offers the runtime at the major only — see
[Backend deployment](deployment/backend.md#azure-app-service-configuration).

Every other major waits as a Dependency Dashboard checkbox rather than being
disabled, so a person still sees it. When one is approved, a second rule decides
**which** version may be offered: for the npm manager, `allowedVersions` is
`!/^\d+\.0\.0$/`, so the earliest a major can arrive is `X.0.1`. It is scoped
to npm because the same pattern against Docker tags or the runner datasource
would mean something else; the recorded cost is that a package publishing `X.0.0`
and never a patch is never offered that major, which takes a per-package
exception with its reason.

A Node major (26, say) is one of these, and its checkbox must not be ticked
until each App Service runs that major: ACC switched before the change merges
into `acc`, PROD before the promotion (`SECURITY-PIPELINE.md`, "The App Service
runtime"; the rule's `description` in `renovate.json`).

The local development stack in `docker-compose.yml` pins all six images by tag
**and** digest, maintained by Renovate through `docker:pinDigests` in
`renovate.json`'s `extends`. The compose files under `deployment/vm/` are
deliberately left unpinned: nothing in this repository applies them, so a digest
there would record a value no deploy consults (#196).

---

## The package-manager cooldown

Renovate holds an update for fourteen days before proposing it, but that covers
only the updates *Renovate* proposes. Lock-file maintenance hands the refresh to
npm, which is where the transitive tree actually moves, and Renovate's own
documentation says its cooldown cannot apply there.

A root `.npmrc` closes that gap:

```ini
min-release-age=14
```

npm itself will then not resolve a version published less than fourteen days
ago, from npm 11.10.0 on. Where it reaches, since the move to Node 24 in
v2026.11.7:

| Context | Behaviour |
|---|---|
| `npm install` / `npm update` on a workstation, npm **11.21.3** (Node 24.23.0, `.nvmrc`) | Honours it. `scripts/check-deps.sh` **fails** below npm 11.10, at every dev-server start and push, and names `nvm use` |
| npm **10.9.9** (Node 22.23.4, `.nvmrc` until v2026.11.7) | Ignored it *without a warning*: until v2026.11.7 the setting did nothing on a workstation that followed `.nvmrc` |
| Renovate's update pull requests and lock-file maintenance | Renovate passes no `--before` when `.npmrc` sets `min-release-age`, and leaves the cutoff to npm. The hosted app installs its npm from `engines.npm` (`>=11.10.0`), so that floor is the cooldown's |
| Renovate's security pull requests | Pass no minimum release age, by Renovate's design. npm still applies `.npmrc` to them, so a fix younger than 14 days fails with `ETARGET`, and Renovate does not retry; update that lockfile by hand (below) |
| `npm ci` | **Ignores it on purpose** and installs the lockfile as it is (npm/cli#9281). Covered at pull-request time instead: the [register gate](#lockfile-review-what-a-lockfile-change-contains) fails any lockfile version younger than 14 days |
| The backend deploy | `npm ci --omit=dev --workspace=@ronl/backend` from the root lockfile, in CI only since v2026.11.6, so the `npm ci` row applies |

Until v2026.11.7 this page said the backend deploy was not covered because it
installed in its own `deploy/` folder, and that Renovate's security pull
requests retry without the cutoff when npm answers `ETARGET`. The first stopped
being true in v2026.11.6, when the deploy scripts that installed there were
retired and the backend came to deploy only from CI; the second never happened
here, as `.npmrc` and `SECURITY-PIPELINE.md` now say.

**The proof.** `scripts/cooldown-proof.mjs` checks every day, in
[`dependency-audit`](#dependency-audit-daily-on-acc-and-main), that npm on this
toolchain really refuses a version younger than the cooldown. Run it locally
with `node scripts/cooldown-proof.mjs`; pass
`--npm "npx -y -p npm@12.2.2 npm"` to test another npm.

An urgent security fix may skip the cooldown, as the guideline allows — set the
flag to zero on that one command line, never in the file,
`npm install <package>@<version> --min-release-age=0`, and say why in the
pull request. The lockfile it writes then needs a `cooldownOverrides` entry,
citing an open issue, to pass the gate, unless it is a Renovate security pull
request.

**Install scripts, ahead of npm 12.** npm 12 runs a dependency's install
script only when the root `package.json`'s `allowScripts` approves it; npm 11
warns and runs it. The decisions are recorded already
([#500](https://github.com/open-regels/ronl-business-api/issues/500)): `esbuild`
0.28.2 and 0.25.12 approved, because their install script validates and links
the platform binary; `msw` denied, because its postinstall only copies the
service worker when `msw.workerDirectory` is set, and it is not; and
`@carbon/grid`, `@carbon/layout` and `@scarf/scarf` denied, as telemetry. The
`esbuild` approvals name exact versions, so an `esbuild` update needs approving
again before npm 12 runs its script.

---

## What each pipeline runs

Every pipeline that has something to test runs the suite **before** it builds,
and a failing test blocks the deploy.

| Workflow | Lint | Type-check | Tests | Extra gates |
|---|:---:|:---:|:---:|---|
| `azure-backend-*` | ✅ | – | ✅ | Lints the OpenAPI document; verifies `dist/index.js` exists, packages from the lockfile, then deploys and verifies the deploy took effect |
| `azure-frontend-*` | ✅ | – | ✅ | `@ronl/pa-cockpit`'s 522 tests, then a performance budget, each its own step; `check-og.mjs` on the built `index.html` and every tenant page; **Shipped configuration**: `runtime-config.mjs --check-dist` on `dist/config.js` and the bundle |
| `azure-publicsite-*` | ✅ | ✅ | ✅ | Prerender + bundle-cleanliness gate, inside the build; `check-og.mjs` on every built page and `robots.txt` |
| `azure-pa-demo-*` | ✅ | ✅ | ✅ | **Playwright E2E** (acceptance only), then the bundle gate inside the build |

`@ronl/pa-cockpit` has no deploy workflow of its own — it is a library both the
frontend and the demo consume — so until v2026.09.6 its tests ran nowhere in CI,
even though a change to it already triggered the frontend build through that
workflow's path filter. Both frontend workflows now run them, ahead of the
frontend's own suite: a break there explains a break here.

`azure-pa-demo-acc.yml` is the only **deploy** workflow that runs an
end-to-end suite; the frontend's suite runs in its own workflow, the
[`E2E` gate](#e2e-the-frontend-suite-on-every-pull-request-into-acc). The demo's
workflow installs a Chromium browser first and runs the suite **before** the
build. The install step has
`timeout-minutes: 10`: `--with-deps` runs `apt-get` against the runner's Ubuntu
mirror, and a mirror that stops answering would otherwise hang the job until
GitHub's six-hour limit; a healthy install takes about twenty seconds. The demo needs no
backend, database or Keycloak — Playwright starts its own dev server and that is
the whole environment. See [PA-demo suite](testing/pa-demo.md).

### Static-site deploy shape

The three static sites share one shape:

```
npm ci
    ↓
Build @ronl/shared          (frontend and pa-demo only)
    ↓
Lint → Type-check → Unit tests → [E2E, pa-demo only]
    ↓
Build for the target environment
    ↓
[frontend and public site] check-og.mjs <acceptance|production>
    ↓
[frontend only] runtime-config.mjs --check-dist   (the shipped config.js)
    ↓
Azure/static-web-apps-deploy   (skip_app_build: true)
    ↓
[frontend only] Wait, then verify HTTP 200
```

`scripts/check-og.mjs` in the frontend and in the public site reads the **built**
`dist/` and fails the build step when its link-preview tags are not the target
environment's: `og:url`, `og:image`, `og:title` (with its `[ACC] ` prefix on
acceptance), the `robots` meta tag, the canonical link, an unfilled
`%VITE_…%` placeholder, and the preview image missing from `dist/`. The
frontend's copy also checks every single-board tenant's page
(`dist/<id>/index.html`, written by `vite-plugin-tenant-pages.ts`): its own
`og:url` and canonical link (`<site>/<id>`), its card
`og-image-<id>-<acc|prod>.png`, the title prefix, the `robots` tag, and a rewrite
for `/<id>` in the shipped `staticwebapp.config.json`. It rejects two routes
there that differ only by a trailing slash, because Static Web Apps treats them
as duplicates and refuses the whole configuration at upload. The public
site's copy checks every prerendered `index.html`, expects exactly one
canonical link per page, and compares `robots.txt` byte for byte — `Disallow:
/` on acceptance. The unit tests prove the template and the `.env` files agree;
this step proves the file actually shipped is the right one, because an
acceptance card that reaches Teams or LinkedIn is cached there for days. The
PA demo has no such step.

`skip_app_build: true` matters more than it looks: the deploy action uploads an
artifact **this pipeline built**, rather than building one inside a floating
vendor container. See
[Supply-chain gate → What this does not protect](../../contributing/supply-chain.md#what-this-does-not-protect).

### Backend pipeline

```
npm ci → Build @ronl/shared → Lint → Lint the OpenAPI document → Unit tests
    ↓
tsc → Verify dist/index.js
    ↓
Prepare deployment package (incl. openapi/openapi.json) → Create zip → Upload artifact
    ↓
azure/login (OIDC)  →  az webapp deploy
    ↓
Liveness check (5 × 10s on /v1/health/live)
    ↓
Verify the deploy took effect (12 × 15s, comparing /v1/health build.sha)
```

*Lint the OpenAPI document* runs `npm run lint:openapi` in both backend
workflows: it builds `openapi/openapi.json` and lints it with Spectral against the
vendored NL API Design Rules 2.2.1 ruleset, before the tests, so a broken rule
fails fast and by name. The tests then include the coverage gate that compares
the document with the routes actually served, and the artifact carries
`openapi/openapi.json` for `GET /v1/openapi.json` — see
[API specification](../reference/api-specification.md).

*Unit tests* is `npm test`, which in the backend is `jest --coverage && node
scripts/check-conformance-coverage.cjs`. The second step fails the run when an
operation in the document was never compared against a real response
(`expectToMatchOperation`) during the suite; the tests record each comparison
in the log `scripts/jest-global-setup.cjs` allocates as `CONFORMANCE_LOG`. It is
a separate process after `&&` rather than a Jest `globalTeardown` because an
error thrown there is printed and the run still exits 0. A focused `npx jest`
run does not go through `npm test` and never reaches the step; a missing log
makes it exit 0 with a note.

Since v2026.09.10 the backend is deployed **by the workflow**, not by hand. Three
parts of that are worth knowing, because each replaced something that had gone
wrong:

- **Authentication is OIDC, not a publish profile.** SCM basic auth is disabled
  on both App Services — measured on the resources rather than assumed
  (`basicPublishingCredentialsPolicies/scm` `allow=false`) — so a
  publish-profile deploy would be rejected outright. The workflow does what the
  hand-run scripts did (retired in v2026.11.6), `az webapp deploy` over an ARM token, with a
  machine identity instead of a human session. That removes the failure that
  once stopped a release reaching acceptance: an expired `az login`, discovered
  after the merge. The acceptance and production identities are separate and
  each scoped to its own App Service, so a mistake in the acceptance workflow
  cannot reach production.
- **The bundle installs from the lockfile.** It used to be `npm install
  --production` in a directory holding a `package.json` and **no lockfile**, so
  it re-resolved every caret range at deploy time. On 29 August 2026 an
  acceptance deploy shipped `@anthropic-ai/sdk` freshly jumped 42 minor versions
  and `uuid` five majors, none of it matching what any build had verified. The
  install now runs `npm ci --omit=dev --workspace=@ronl/backend` in a staging
  copy holding the root manifest and lockfile. A production dependency the
  lockfile records under the workspace rather than hoisted — `altcha-lib` is
  one — is merged into `deploy/node_modules` afterwards; the genuinely ambiguous
  case, where the same package is *also* hoisted, fails rather than guessing.
- **The deploy proves itself.** A `build-info.json` in the artifact records the
  commit and run that produced it, `/v1/health` reports it, and the workflow
  polls that value until it matches the commit just deployed. The previous build
  keeps answering while Azure starts the new one, so a liveness check passes
  against either — without this, a deploy that silently left the old artifact
  serving would have passed every check above it.

On acceptance those four steps are gated `if: github.event_name !=
'pull_request'`, so a pull request builds and tests the backend without shipping
it and the build check stays required.

Since v2026.09.7 `azure-backend-acc.yml` also runs on a pull request to `acc`,
so the backend suite gates the branch that caused a failure rather than
reporting it on `acc` after the merge.

`azure-backend-prod.yml` deliberately has no `pull_request` trigger — and since
v2026.09.10 no `push` trigger either. Every commit reaching `main` is promoted
from `acc` and has already run this suite on its own pull request, so re-running
it on the promotion says nothing new, while `audit` and `scan`, which *are*
required on `main`, report there on every pull request regardless of base. The Linked Data
Explorer excludes the trigger from its production workflow for the same reason:
its production environment no longer carries a required reviewer, which was
removed on 24 September 2026, so both repositories rest the exclusion on the
promotion argument alone. **Neither environment in this repository has any
protection rule at all.**

---

## Path filters

Workflows trigger only when relevant files change. On the **acceptance** side
that is an ordinary `paths:` filter on a `push`; on `pull_request` it is **not**,
and the section after next explains why. On the **production** side the filters
no longer sit on a trigger at all — they moved into a script.

| Acceptance workflow | Paths |
|---|---|
| `azure-backend-acc.yml` | `packages/backend/**`, `packages/shared/**` except `packages/shared/styles/**`, `package-lock.json`, `package.json`, `.nvmrc`, own file |
| `azure-frontend-acc.yml` | `packages/frontend/**`, `packages/shared/**`, `packages/pa-cockpit/**`, `keycloak-themes/**` (since v2026.11.0: the login theme's guard tests run in this suite), `package-lock.json`, `package.json`, `.nvmrc`, own file |
| `azure-pa-demo-acc.yml` | `packages/pa-demo/**`, `packages/shared/**`, `packages/pa-cockpit/**`, `package-lock.json`, `package.json`, `.nvmrc`, own file |
| `azure-publicsite-acc.yml` | `packages/public-site/**`, `package-lock.json`, `package.json`, `.nvmrc`, own file |
| `zizmor.yml`, `semgrep.yml` | **none, deliberately** — both scanners must run on every pull request |

The root `package-lock.json` and `package.json` are in all four, because every
workspace resolves through them: a lockfile-only change — Renovate's lock-file
maintenance above all — moves every app's dependencies, so it builds and tests
all four on its pull request and deploys all four on `acc` when it merges. It
does not earn a pull-request preview: the preview decision ignores files named
`package.json` or `package-lock.json` (see [A preview is
opt-in](#a-preview-is-opt-in)).

### The production filters live in a script

`scripts/promotion-targets.sh` is the one place that answers for all four
production deploys. It reads changed paths on stdin and writes one
`<target>=true|false` line per target, which the promotion workflow uses
directly as its `outputs:` source.

| Target | Matches (anchored at the repository root) |
|---|---|
| `backend` | `packages/backend/`, `packages/shared/` except `packages/shared/styles/`, `azure-backend-prod.yml`, `package-lock.json`, `package.json`, `.nvmrc` |
| `frontend` | `packages/frontend/`, `packages/shared/`, `packages/pa-cockpit/`, `keycloak-themes/`, `azure-frontend-prod.yml`, `package-lock.json`, `package.json`, `.nvmrc` |
| `pa_demo` | `packages/pa-demo/`, `packages/shared/`, `packages/pa-cockpit/`, `azure-pa-demo-prod.yml`, `package-lock.json`, `package.json`, `.nvmrc` |
| `public_site` | `packages/public-site/`, `azure-publicsite-prod.yml`, `package-lock.json`, `package.json`, `.nvmrc` |

Each pattern mirrors the `paths:` filter its acceptance sibling carries. Since
v2026.11.4 that includes the root `package-lock.json` and `package.json` in all
four, so a promotion that changes nothing but the lockfile deploys all four, as
acceptance built, tested and deployed all four from that same change; before,
only the backend matched them. `scripts/promotion-targets.test.mjs` holds the
cases, and runs in `audit`. The acceptance copy is the reference, and the two
have to be kept in step by hand. The frontend pattern includes
`keycloak-themes/`, although the frontend deploy does not ship the theme, because
the theme's guard tests run in the frontend suite: a theme-only promotion runs
that suite on `main` as it did on `acc`, and redeploys the frontend.

A target can also carry an exclusion, in the script's `EXCLUDE` table: paths it
ignores although its pattern matches them. The backend's is
`packages/shared/styles/`. `packages/shared/` holds both `@ronl/shared`, which
the backend depends on, and `styles/`, which only the frontend and the PA-demo
load, so a stylesheet change alone used to redeploy the backend and restart its
App Service ([#474](https://github.com/open-regels/ronl-business-api/issues/474)).
The ACC workflow's push filter (`'!packages/shared/styles/**'`, a negation that
applies after the pattern it narrows) and its `changes` job leave out the same
directory. Three cases in `promotion-targets.test.mjs` cover it: styles only,
styles with a source change, and any other shared file.

Three details in it are load-bearing:

- **It is a file rather than a `run:` block** precisely so the decision can be
  run locally against a real commit range. A `run:` block can be read but not
  run, and this decision is the only thing standing between a promotion and a
  deploy that does not happen.
- **`--all` is the fail-safe.** Three cases reach it: a `workflow_dispatch`,
  which carries no `before`; a first or force push, whose `before` is all zeros;
  and a `before` the clone cannot resolve. A promotion whose range cannot be
  read is not a promotion that changed nothing.
- **`promote-to-production.yml` is in none of the patterns.** Each deploy
  workflow lists *itself* so that a change to it gets exercised by running it;
  the promotion workflow runs on every promotion already, so listing it would
  mean editing a comment in it redeployed all four sites.

The diff is taken with `--no-renames`, because with rename detection a moved
file appears under its new name only — and a file moved *out of*
`packages/backend/` would then not deploy the backend it was removed from.
GitHub's own path filters count both names; so does this.

`.nvmrc` is in all eight deploy filters since v2026.09.9, and its absence was a
real hole rather than an oversight to tidy: `.nvmrc` sets the Node version every
one of these workflows builds, tests and ships on, so a Node bump used to build
nothing, test nothing and deploy nothing — and the new version then reached the
next unrelated deploy untested. Each pattern was checked to match `.nvmrc` at
the repository root only.

### Why the `pull_request` filter moved into a job

This is the part worth copying into another repository, because the reasoning is
not obvious from either half on its own.

**A required status check must report on every pull request.** GitHub waits for
a check it has been told to require. It does not reason about relevance.

**A workflow whose trigger filters it out never starts, and so reports
nothing.** A `paths:` filter on `pull_request` is evaluated before the run
exists. There is no skipped run, no neutral conclusion, no check at all — so a
required build check would leave every pull request that does not touch its
paths waiting forever, unmergeable.

**A job skipped by its own `if:` reports success.** That is the escape: the
workflow starts, the expensive job does not run, and the check reports green.

So each of the four ACC deploy workflows now:

1. drops `paths:` from its `pull_request` trigger entirely — it starts on every
   pull request to `acc`;
2. runs a small `changes` job first, which asks the GitHub API for the pull
   request's files and matches them against **one regular expression mirroring
   the push filter** (renames counted under both names, as GitHub's own filter
   does; the backend's job first drops `packages/shared/styles/`, as its push
   filter does);
3. gates the build and close jobs on that job's `relevant` output.

Since v2026.09.10 the same job also emits a second, independent output,
`preview`, which decides whether this pull request gets a deployed copy — see
[Pull-request previews](#pull-request-previews).

The gate is deliberately fail-safe. The jobs run when `changes` says *relevant*
**and** when `changes` did not succeed at all, so a failed API lookup means a
full build rather than a free pass. The push trigger keeps its own `paths:`
filter — nothing is required on a push, so none of this applies there.

!!! warning "Required checks match by job *name*"
    The ruleset names `Build and Deploy ACC Frontend`, not the workflow or the
    job id. Renaming one of those jobs silently detaches the requirement, so the
    rename and the ruleset change belong in the same pull request.

The root lockfile and manifest are in all four filters, as the table above
shows. A lockfile-only pull request therefore builds and tests every app; it
claims no Static Web Apps staging environment, because the preview decision
ignores those two files.

!!! note "The plan ceiling is not what it was when this rule was written"
    The frontend app was on the **Free** plan, three staging environments, when
    five open pull requests exhausted it on 28 August 2026. Read from Azure on
    15 September 2026, all three *acceptance* apps are **Standard** — ten
    environments — and it is the *production* frontend that is Free. The
    argument for keeping the filters narrow is now about what a lockfile-only
    change should legitimately deploy, not about running out of room.

`packages/pa-cockpit/**` appears in two filters because both the frontend and
the demo consume that package; a cockpit change that triggered neither would
version and deploy nothing.

`packages/shared/**` is in the demo's filter even though its imports from shared
are type-only and erased before the bundler sees them. A shared-only change
cannot alter the demo's compiled output — but without the filter, a breaking
type change would never run the demo's type-check, and would surface later at an
unrelated pull request.

!!! note "A `package.json`-only change still triggers the backend build"
    `packages/backend/**` matches `package.json`, so adding a script or bumping
    `engines` fires a full backend build even though no source changed, and on a
    push to `acc` or `main` that build deploys byte-identical code. The question to
    ask is not *did the workflow run* but:

    ```bash
    git diff --name-only <last-deployed-sha>..HEAD -- packages/backend/src packages/shared/src
    ```

    Empty output means there is nothing to deploy.

---

## Concurrency

The four acceptance workflows declare a `concurrency:` group keyed
`${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}`
with `cancel-in-progress: true`.

The four production workflows and the promotion set **`false`**, so runs queue —
interrupting a live production deploy to start another is worse than waiting.
They also key their group on a **literal naming the app** rather than on
`${{ github.workflow }}`, and that is not cosmetic: inside a called workflow
that expression resolves to the **caller's** name, so four groups equal to the
promotion's own would deadlock every deploy against the job waiting for it. The
promotion's own group is the bare literal `promote-to-production`, for the same
reason.

Without this, two merges minutes apart sent two deployments at the same Azure
environment and **Azure picked a loser**, reporting `Deployment Canceled` on a
job that had done nothing wrong.

!!! important "The group key must distinguish the event, not just the ref"
    Keyed on `github.ref` alone, the `pull_request(closed)` teardown and the
    `push` deploy that a merge fires simultaneously land in the same group and
    cancel each other at random — observed as two acceptance deploys skipped and
    one preview left standing. Keying pull requests on their number and pushes
    on the ref keeps the two apart.

`azure-backend-acc.yml` gained a group of its own when it started running on
pull requests, keyed the same way: without it a branch pushed twice in quick
succession runs the backend's whole suite twice over.
`azure-backend-prod.yml` carried none while a push to `main` was its only
automatic trigger — one push, one run. It has one now (`deploy-backend-prod-…`,
queueing), because `workflow_dispatch` remains the escape hatch for deploying
the backend alone and that can collide with the backend deploy a promotion is
already running. Two `az webapp deploy` calls at the same App Service is the
failure it prevents.

---

## Branch strategy

```
feature/*  →  PR to acc  →  audit + path-matched deploys  →  merge  →  main
                  ↓                                                     ↓
             ACC deploys                                    promote-to-production
                                                                        ↓
                                                    backend, then the three sites
```

A pull request is **required** to land on either branch, and its required
checks must pass — a repository ruleset enforces both on `acc` and on `main`. A
direct push is rejected. Squash and rebase merging are disabled repo-wide, because
changelog entries name commits by SHA and both alternatives rewrite those
hashes.

Releases therefore land through a pull request rather than a local fast-forward.

### Required checks and branch rules

| | `acc` | `main` |
|---|---|---|
| Ruleset | `acc supply-chain gate` | `main promotion gate` |
| Required status checks | `audit`, `scan`, the four build checks, `lockfile-review` and `E2E` | `audit`, `scan` |
| Pull request | Required, 0 approvals, merge method `merge` only | Required, 0 approvals, merge method `merge` only |
| `deletion` | Blocked | Blocked |
| `non_fast_forward` | Blocked | Blocked |

The four build checks on `acc` are `build` (the backend), **Build and Deploy ACC
Frontend**, **Build and Deploy ACC PA Demo** and **Build and Deploy ACC Public
Site**. They were promoted together with `scan` once each of their workflows
could report on every pull request — see [Why the `pull_request` filter moved
into a job](#why-the-pull_request-filter-moved-into-a-job).

`E2E` is required on `acc` since v2026.12.2 (read from the ruleset on
17 December 2026). Its workflow runs only on pull requests into `acc`, so it
never reports on a promotion and `main` cannot require it — see
[`E2E`](#e2e-the-frontend-suite-on-every-pull-request-into-acc).

`lockfile-review` is required on `acc` and not on `main`. It runs on a
promotion pull request to `main` as well, since its workflow has no branch
filter, but there it is advisory: every lockfile change reaching `main` has
already passed it on its own pull request to `acc` — see [`lockfile-review`](#lockfile-review-what-a-lockfile-change-contains).

`main` requires the two scanners — `audit`, and since 29 September 2026 `scan` —
but none of the four build checks, and that makes it the weaker branch in this
one respect. It is deliberate: **none of the production workflows has a
`pull_request` trigger at all** — and since v2026.09.10 they have no `push`
trigger either — so there is no build check there to require. Every commit
reaching `main` is promoted from `acc`, where the full set has already reported
on its own pull request.

The cost of that is recorded rather than glossed: because these are not required
checks, a promotion that deploys nothing looks the same to the branch as one
that deploys everything. See [If the promotion workflow breaks, nothing deploys
— silently](#how-a-promotion-reaches-production).

The two rulesets differ in one further parameter, deliberately:
`require_extra_approval_for_unattributed_changes` is `true` on `acc` and
`false` on `main`, because the promotion that created `main` carried commits
under three author identities against a ruleset requiring zero approvals — the
flag would have demanded an approval nobody could give. It is preserved rather
than harmonised, and written down in both places so that the next person to
compare them does not read it as drift.

!!! note "The rulesets are the only layer"
    Neither branch carries classic branch protection any more:
    `GET /repos/open-regels/ronl-business-api/branches/{acc,main}/protection` answers
    `404 Branch not protected`. The vestigial classic layer, which reported
    `allow_force_pushes: true` while the ruleset's `non_fast_forward` rule
    refused the push, was deleted on both branches. To read the rules, read the
    rulesets (`GET /repos/open-regels/ronl-business-api/rulesets`), not the
    protection endpoint.

---

## Pull-request previews

Each preview deploys to its own Static Web Apps staging environment — but since
v2026.09.10 only when someone asks for one.

### A preview is opt-in

Every pull request that touched an app's paths used to deploy a public copy of
it. Most showed nothing a build had not already proved, and each one is a public
URL and a slot on a plan with a ceiling this repository has hit. The clearest
case: three Renovate security pull requests claimed **eight** preview
environments between them, because each path filter matches its own
`package.json` and a dependency bump therefore looks exactly like a source
change.

A preview is now created only when **both** hold:

1. the pull request changed something other than a manifest, and
2. it carries the `preview` label.

Adding the label starts a run — `labeled` is in the workflow's trigger types.

!!! important "Both conditions gate the deploy *step*, not the job"
    That distinction is the whole design. `build_and_deploy_job` is the only
    place the frontend, PA demo and public site are linted, type-checked,
    unit-tested and built on a pull request. Gating the *job* would have made
    labelling a precondition for verifying the code at all — and because a
    skipped job reports success, the required check would have passed having
    tested nothing.

The two decisions fail safe in opposite directions, deliberately. The build
filter errs towards **building** when the GitHub API call fails, because an
error must never be a free pass. The preview decision **withholds**, because the
risk it guards is publishing a copy of an unreviewed branch rather than failing
to test one.

### A preview can reach the acceptance backend

Until v2026.09.10 it could not. A preview gets an ephemeral origin that is not
in the backend's `CORS_ORIGIN` allowlist, and there is a new one per pull
request, so it cannot be listed — which meant a preview could only demonstrate
that static pages render, on an environment the pull request had already paid to
build and deploy.

`CORS_ORIGIN` is handed to `cors` as an array matched by exact equality, so
adding an origin per pull request would have meant an App Service settings write
and a restart of the shared acceptance backend for every preview. So `origin`
becomes a **function**, and three properties of it matter:

- **Matched on the app's stable slug, not on the domain.** A
  `*.azurestaticapps.net` pattern would let any Azure Static Web App in the
  world make credentialed cross-origin requests to the tier. Azure derives a
  preview hostname from the app's stable slug, so `CORS_PREVIEW_SLUGS` carries
  slugs and the pattern anchors on them.
- **Never in production**, enforced in code rather than by trusting the setting
  to be empty — so a value that finds its way onto the production App Service
  changes nothing about what production accepts.
- **The guard reads the deployment environment, not `NODE_ENV`.** Acceptance
  deliberately runs `NODE_ENV=production`, so keying on that would have treated
  it as production and refused every preview, leaving the feature silently doing
  nothing.

Verified live on both tiers afterwards: the three registered slugs allowed on
acceptance, refused on production, and five near-miss origins — another tenant's
app, a slug that merely starts the same, a look-alike domain, the app's own
default hostname, and a non-numeric environment — refused on both.

### Previews that outlive their pull request

A preview is deleted by a close job when the pull request closes, and that job
cannot catch everything: **GitHub does not run `pull_request` workflows while a
pull request has a merge conflict**, closing included. On 12 September 2026
three Renovate security pull requests left eight previews behind across three
apps. Nothing reported them; they were found by listing environments from Azure
by hand on 15 September, and again on 20 September when they were still there.

`npm run check-previews` (`scripts/check-previews.sh`) now asks from the other
end: it lists the environments Azure actually has, compares them with the pull
requests GitHub has open, and names every orphan. It finds the apps by their
`repositoryUrl` rather than by workflow filename, so an app added later is
checked without editing the script, and it reads **every** subscription
`az account list` returns, because these six apps span two of them.

Anything unchecked is reported rather than passed over, and that rule earned its
place while the script was being written: an expired Azure refresh token made
`az staticwebapp list` fail, and with stderr discarded it returned an empty list
— indistinguishable from a subscription holding no apps. So the session is
proven with a real ARM call rather than `az account show`, which reads cached
state and succeeds against a token that expired days ago; a subscription that
cannot be read fails the command; and finding no apps at all fails too, because
it means nothing was compared. Like `check-mirror`, it **never deletes** — it
prints the exact command and stops.

### The plan ceiling

There is a staging-environment ceiling per app, and it was hit: when the three
frontends were on the Free plan, three environments each, a one-file change
redeployed all three sites and five open pull requests exhausted the quota on
28 August 2026. Read from Azure on 15 September 2026, the three *acceptance* apps
are on **Standard** — ten environments — and it is the *production* frontend
that is Free.

A dependency pull request is not automatically preview-free, which
`renovate.json` once claimed: only lockfile-only and root-only ones are. One
editing `packages/pa-cockpit/**` is relevant to **both** `frontend-acc` and
`pa-demo-acc`, since both workflows consume that package — though under the
label rule above it now claims a preview on neither unless someone asks.

---

## Required GitHub secrets and variables

| Secret | Used by |
|---|---|
| `AZURE_STATIC_WEB_APPS_API_TOKEN_ACC` | Frontend |
| `AZURE_STATIC_WEB_APPS_API_TOKEN_PUBLIC_SITE_ACC` | Public site |
| `AZURE_STATIC_WEB_APPS_API_TOKEN_PA_DEMO_ACC` | PA-demo |
| `GITHUB_TOKEN` | Preview comments and teardown (scoped per job) |

Production deploys use the matching `_PROD` token names, passed explicitly by
`promote-to-production.yml` — one token per site call, never `secrets: inherit`.

**The backend workflows need no secret at all.** They authenticate with OIDC, so
what they read are repository **variables**, which need no passing into a called
workflow:

| Variable | Used by |
|---|---|
| `AZURE_CLIENT_ID_ACC` | `azure-backend-acc.yml` |
| `AZURE_CLIENT_ID_PROD` | `azure-backend-prod.yml` |
| `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID` | both |

Each backend job grants itself `id-token: write` to mint the token `azure/login`
exchanges for an ARM token, and the promotion grants the same on the call,
because a called workflow cannot hold more permission than its caller.

!!! warning "There is no publish profile, and `AZURE_WEBAPP_PUBLISH_PROFILE_*` is dead"
    Those secrets date from March 2026 and nothing reads them. SCM basic auth is
    **disabled** on both App Services, so a publish-profile deploy would be
    rejected — which is why the backend deploys over OIDC instead.

### Storing a token without breaking the deploy

Use `scripts/set-secret.sh`. Piping a token straight out of the Azure CLI into
`gh secret set` stores a **trailing newline** — 120 bytes where the key is 119.
Both halves are the documented way to do their job; the composition is what goes
wrong. It cost the public site its first production deploy, and the failure
named nothing: every step passed, then *"An unknown exception has occurred"*
with a DeploymentId printed first, which reads as an upload that began and
failed rather than an authentication that never happened.

The script reads the value from **stdin**, strips leading and trailing
whitespace, refuses an empty result, and reports the **byte count** it stored.
The byte count is the point: a secret cannot be read back, so nothing about a
stored secret can afterwards confirm or deny a stray newline. Stdin is read with
a sentinel rather than plain command substitution, which strips trailing
newlines itself and would therefore store the right value while reporting the
wrong count — for exactly the case this exists to catch. The value is never
echoed, never passed as an argument, and never written to a file.

`GITHUB_TOKEN` is **read-only by default**, with `pull-requests: write` granted
only to the six jobs that comment on pull requests, `pull-requests: read` on the
four `changes` jobs that look up a pull request's changed files, and
`permissions: {}` on the three that only tear down a preview.

---

## Rolling back

**Backend** — `workflow_dispatch` `azure-backend-prod.yml` from the Actions tab
against the previous commit; it deploys the backend alone. Or use the Azure
Portal: App Service → Deployment Center → select a previous deployment →
*Redeploy*. There is no hand-run path any more: the break-glass
`deploy-backend-to-{acc,prod}.sh` scripts, which resolved dependencies on a
developer machine against semver ranges with no lockfile, were retired in
v2026.11.6, closing the exception the repository's supply-chain register had
kept open for them.

**Static sites** — Azure Static Web Apps keeps deployment history. Azure Portal:
Static Web App → Environments → select a previous deployment → *Promote*.

---

## Related

- [Supply-chain gate](../../contributing/supply-chain.md) — pinning, least privilege,
  and the `audit` gate
- [Container images](deployment/container-images.md) — the images `images.yml`
  publishes
- [E2E tests](testing/e2e.md) — the suite the `E2E` gate runs
- [Testing — Overview](testing/overview.md) — what the suites the pipelines run
  actually cover
