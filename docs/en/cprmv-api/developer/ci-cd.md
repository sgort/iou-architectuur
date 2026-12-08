---
component: CPRMV
---

# CI/CD

CPRMV is developed on GitHub, in [open-regels/cprmv](https://github.com/open-regels/cprmv), and its pipeline runs on GitHub Actions. Three workflows check every pull request and every push to `acc` and `main`, a fourth checks those that change the specification's sources, a fifth audits the dependencies daily, a sixth keeps a bill of materials per release, and a seventh reviews every direct dependency each quarter; a push to either branch also publishes the API image and waits until the tier's VM runs it, and a push to `acc` then tests the acceptance site against the real sources. GitLab keeps one job: it publishes the ReSpec specification.

---

## Branches and tiers

Two long-lived branches each drive a tier. `acc` is the default and integration branch and runs on acceptance; `main` is the stable release. Feature branches start from `acc`; only release pull requests go from `acc` into `main`. Nothing reaches either branch except through a pull request.

| Tier | Branch | Host | Image tags | GitHub environment |
|---|---|---|---|---|
| acceptance | `acc` | `acc.cprmv.open-regels.nl` | `sha-<commit>`, `acc` | `acceptance` |
| stable | `main` | `cprmv.open-regels.nl`, alias `cprmv.open-rules.eu` | `sha-<commit>`, `stable`, `<version>`, `vYYYY.MM.N` | `stable` |

`scripts/ci-tier.sh` maps the branch to the tier, host, environment and branch name; any other ref, a tag included, has no tier and fails. A merge into `acc` or `main` is therefore a deploy: see [VM Deployment](vm-deployment.md).

---

## The workflows

| Workflow | File | Runs on | Jobs |
|---|---|---|---|
| CI | `ci.yml` | pull requests into `acc` or `main`; pushes to `acc` and `main`; by hand | `test`, `build`, `e2e`, `publish`, `deploy`, `e2e-live` |
| Supply-chain audit | `zizmor.yml` | every pull request; pushes to `acc` and `main` | `audit`, `requirements-review`, `requirements-review-comment` |
| Semgrep | `semgrep.yml` | every pull request; pushes to `acc` and `main` | `scan` |
| Specification | `spec.yml` | pull requests into `acc` or `main` and pushes to them that change `html/`, `rdf/`, `serve_api/data/`, `serve_api/respec/`, `serve_api/requirements.txt`, `scripts/build-spec.sh`, `.gitattributes` or the workflow; by hand | `spec` |
| Dependency audit | `dependency-audit.yml` | daily at 05:17 UTC; by hand; pull requests that change the audit itself or `html/package-lock.json` | `dependency-audit` |
| Dependency review | `dependency-review.yml` | 2 January, April, July and October; by hand; pull requests that change the review, the gate scripts, their tests, the register or the requirements | `dependency-review` |
| Release SBOM | `sbom.yml` | pushes to `main`; by hand; pull requests that change the workflow, the SBOM script or its tests, `docs/sbom/`, `serve_api/requirements.txt`, `serve_api/pyproject.toml` or `serve_api/RELEASE` | `release-sbom` |

`audit`, `requirements-review` and `scan` have no branch or path filter on pull requests, so a pull request cannot avoid a required check by its base branch or the files it touches. CI has no path filter on pushes either: the VM maps every commit of its branch to one image, and a commit without an image would stall it. The Actions layer cache keeps a documentation-only rebuild cheap.

Every job runs on `ubuntu-24.04` with a read-only token, except `publish` (packages, attestations and the OIDC token for signing), `e2e-live`, the dependency audit and the dependency review (issues), and `requirements-review-comment` (pull requests). Pull-request runs of CI, Semgrep and Specification are cancelled when a newer commit arrives; pushes queue, so a commit being published is never cancelled half way.

### CI (`ci.yml`)

**`test`** installs `serve_api/requirements-dev.txt` with `--require-hashes` on Python 3.14, compiles and imports the API (`py_compile src/serve.py`, `from src.serve import app`), and runs the unit tests from `serve_api/` with branch coverage of `src/` and `methods/` (`pytest --cov=src --cov=methods --cov-branch`). The step `API coverage floor` then runs `scripts/check-coverage.py`, which fails unless every file reaches 90%, or the figure it is listed at in `serve_api/coverage-ratchet.json`; that list is empty. The job then runs the specification generator's tests (`python -m pytest html/test`), shellcheck over every tracked `*.sh` outside `rdf/` and over the reconciler's test stubs, and the bats suites in `scripts/test` and `deployment/vm/reconciler/test` (bats-core v1.14.0, checked out by commit, with pip-audit 2.10.1 installed for the audit script's tests). See [Testing](testing.md).

**`build`** builds the image from `serve_api/` with the commit, the run number, the release number and the vocabulary version as build arguments, loads it locally and runs `scripts/smoke-health.sh`: it starts the container, waits up to 60 seconds for `GET /health`, and fails unless `build.sha` equals the commit. The layer cache is read on every run and written only by pushes, so a pull request cannot poison it. `scripts/read-release.sh` reads the release number from `serve_api/RELEASE` and fails the job on anything but one line `vYYYY.MM.N`; without the file, before the first release, the number is empty. `scripts/read-version.sh` reads the version from `serve_api/pyproject.toml` and fails the job unless it is `MAJOR.MINOR.PATCH`; it becomes the image's version label. The job saves the image as the artifact `cprmv-api-ci`, kept one day, for `e2e`.

**`e2e`** runs after `build`, on pull requests and pushes alike. It loads that image and starts it in the tier's `compose.yml` with Caddy, through `deployment/e2e/compose.override.yml`: the API answers from the recorded sources (`serve_api/test/shim/sitecustomize.py`), and Caddy gets the tier's Caddyfile without its host-name block (`scripts/e2e-caddyfile.sh`), as there is no DNS or certificate. The tier is the base branch on a pull request, the pushed branch on a push and `acc` on a manual run. It then runs `pytest serve_api/test/e2e` against the stack. See [Testing](testing.md#end-to-end-tests-e2e).

**`publish`** runs only on a push to `acc` or `main`, after `build`, and is the only job of the workflow that can write packages. It resolves the tier and pushes the image to `ghcr.io/open-regels/cprmv-api` as `sha-<commit>` and the tier tag (`acc` or `stable`) and, on `main`, as the vocabulary version from `serve_api/pyproject.toml` and as the release number, when there is one. The push carries a BuildKit SBOM attestation. It then pulls what the registry holds, by digest, runs the same smoke test on it, and attests build provenance for that digest.

**`deploy`** runs after `publish`, in the tier's GitHub environment, and pushes nothing. `scripts/wait-for-deploy.sh` polls the tier's `https://<host>/deploy-status.json` every 20 seconds for up to 15 minutes. It passes when the VM reports `running.sha` equal to the commit **and** `https://<host>/health` reports the same `build.sha`; it fails at once when the VM reports state `broken`, or reports this commit as `failed` or `restored`; and it passes as *superseded* when the branch has already moved to a newer commit, which the VM will deploy instead. Anything it cannot fetch or parse is not a verdict: it keeps polling until the time-out.

**`e2e-live`** runs only on a push to `acc`, after `deploy`, in the `acceptance` environment for its `DSO_API_KEY` secret. It runs `pytest serve_api/test/live` against `https://acc.cprmv.open-regels.nl`, with the real sources behind it. The sources are outside the project's control, so a failure does not fail the run: the job opens or updates one tracking issue, "Live end-to-end tests against acceptance failing", labelled `ci`, with the report's last 40 lines and the key blanked out (`scripts/live-issue-body.sh`), and the next passing run closes it. See [Testing](testing.md#live-tests-e2e-live).

### Supply-chain audit (`zizmor.yml`)

The job **`audit`** checks the supply-chain policy and reports on every part even when one fails: zizmor 1.29.0 over the workflows (every action reference must be a commit hash, first-party actions included, as `.github/zizmor.yml` records); the Renovate configuration, with `renovate-config-validator --strict`; that `requirements.txt` and `requirements-dev.txt` are exactly what `pip-compile.sh` produces from `pyproject.toml` on the runner; and that every requirement carries a hash.

### Dependency register gate (`requirements-review`)

The job **`requirements-review`**, in the same workflow, decides whether a change to the Python dependencies may merge (ICTU recommendations 1 and 6). It is the Python version of the gate in the [RONL Business API](../../ronl-business-api/developer/cicd.md#lockfile-review-what-a-lockfile-change-contains), the Linked Data Explorer and the CPSV Editor. On every run it runs the scripts' tests and checks that the register is well formed. On a pull request that changes `requirements.txt`, `requirements-dev.txt`, `pyproject.toml` or the register in `serve_api/`, it also checks:

| Check | Blocks on | Listed only |
|---|---|---|
| The pins (`requirements_review.py`) | a pin without hashes, or from anywhere but PyPI | a licence off the allow-list, or no wheel for the image, on an added pin |
| New direct dependencies (`dependency_gate.py`) | no entry in `serve_api/dependency-register.json`; an entry that says a criterion holds while PyPI or GitHub says it does not; a missing or short reason; an assessed major other than the locked one; a cited issue that is not open | |
| The cooldown (`dependency_gate.py`) | a pin added or changed that has been on PyPI for less than 14 days, on a person's pull request | the same on a pull request Renovate opened |

The register holds 15 direct dependencies, each with a verdict and a reason per criterion, the version assessed and an outcome. The allow-list and the 14 days are in `serve_api/lockfile-review.json`. The result is posted as one comment on the pull request, by a separate job that holds the only write token and runs no repository code; a pull request from a fork gets the job summary only. The check fails when PyPI or GitHub cannot be reached: a check that could not run never counts as clean.

There are three ways through, each written in the comment: an override in the register that cites an open issue, a `cooldownOverrides` entry that does, or a security pull request from Renovate.

!!! warning "The cooldown is enforced on people, and logged on Renovate"
    Renovate cannot give `pip-compile` a cutoff date, so its weekly maintenance nearly always brings a transitive pin younger than 14 days. Blocking those would stop the maintenance. The exception follows the pull request's author: commits a person pushes to a `renovate/*` branch fall under it too, so review such a pull request as a person's change.

### Dependency review (`dependency-review.yml`)

On the second day of every quarter **`dependency-review`** gathers the evidence for every direct dependency again and opens one issue, labelled `dependencies` (ICTU recommendation 11). It lists entries whose locked major has moved past the assessed one, dependencies to replace and overrides with the state of their issue, and the previous quarter's security updates and young pins from Renovate. A person records keep, replace or accept for each finding in the issue. It is not a merge check.

### Semgrep (`semgrep.yml`)

**`scan`** runs `semgrep ci` (Semgrep 1.176.1, Code and Supply Chain) on the full history, so the scan is diff-aware. It fails on findings the Semgrep policy marks as blocking, and on a scanner that cannot run. A pull request from a fork gets no `SEMGREP_APP_TOKEN`, so `scan` fails for it ([open-regels/cprmv#4](https://github.com/open-regels/cprmv/issues/4)); contributors push a branch to the repository instead.

Findings are triaged by hand; the first triage, on 27 November 2026, covered the findings of `acc` at `2341daa` and `main` at `502a351`. A Code finding that is a verified false positive is suppressed inline: a comment with the reason, then `# nosemgrep: <full rule id>` directly above the flagged line, so the reason is reviewed in the pull request and holds for every Semgrep project that scans the repository. The `urlopen` calls in `core_web.py`, `frbr_sru.py` and `eli.py`, the method loader's import in `serve.py` and the `/ref` redirect, whose allowlist Semgrep does not recognise as a sanitiser, are suppressed this way. Everything else is triaged in the Semgrep UI with a comment: Supply Chain findings, which have no inline mechanism, and Code findings accepted as true positives. The platform's API does not return those comments, so the table *Findings we accept, and why* in `SECURITY-PIPELINE.md` is the record. It holds one accepted Code finding: the Logius `respec-nlgov.js` in `html/index.html`, loaded without an `integrity` hash because Logius replaces that unversioned build in place; ReSpec strips the tag from the exported specification. The Supply Chain findings in `html/package-lock.json` are left for the ReSpec toolchain audit ([open-regels/cprmv#21](https://github.com/open-regels/cprmv/issues/21)). Local Semgrep state, `.semgrep/`, is git-ignored.

### Specification (`spec.yml`)

**`spec`** checks that the committed specification is what its sources build. It builds the image of `html/build.Dockerfile`, which pins every tool of the build, and runs `sh scripts/build-spec.sh --skip-image` in it, exactly as a maintainer does locally. It fails when the result differs from what is committed, the PDF left out because pandoc and LaTeX embed the build time; when the build wrote the published folder of an earlier version, it says so separately. It also fails on a PDF of 100,000 bytes or less, and keeps the built specification of the current version as the artifact `specification` for 30 days. The image has its own layer-cache scope, written only by pushes. It runs only when the specification's sources change, and is not a required check.

### Dependency audit (`dependency-audit.yml`)

Every day the audit runs `pip-audit` 2.10.1 over the pinned requirements of both `acc` and `main` (`scripts/audit-requirements.sh`). Any known advisory in a shipped dependency (`serve_api/requirements.txt`) fails it; pip-audit grades no severity. Advisories in development-only dependencies are listed and do not fail it. On both branches it also runs `npm audit --package-lock-only` over `html/package-lock.json`, the ReSpec build's toolchain (`scripts/audit-npm-lock.sh`): it is not shipped, but runs on the machines that build the specification, so a high or critical advisory fails the audit, and moderate and low ones are listed. An audit that cannot run counts as a failure, never as clean. Outside pull requests it opens, updates and closes one tracking issue, labelled `security` and `ci`. Accepted advisories would be listed in `scripts/pip-audit-accepted.txt`; there are none. It is not a merge check.

### Release SBOM (`sbom.yml`)

**`release-sbom`** keeps a CycloneDX bill of materials for every release (ICTU recommendation 10). `scripts/write-sbom.py` runs `cyclonedx-bom` 8.0.1 on `serve_api/requirements.txt`, the shipped and hash-locked dependencies, and writes `docs/sbom/cprmv-api-<release>.cdx.json`, named after `serve_api/RELEASE`; without that file it refuses. The output is deterministic: no serial number or timestamp, and sorted, so the same requirements give the same bytes. The release is in the file name only: the document's root component is `cprmv` at the vocabulary version from `serve_api/pyproject.toml`, so a copy separated from its name does not say which release it describes. The requirements record no dependency graph, so the graph in the document is flat.

The job first runs the script's own tests. On a push to `main` the release must have its SBOM (`--verify-release`; drift is only a warning, because a promotion carries later commits); on the pull request that adds a release's SBOM it must match the requirements exactly (`--check`). It then uploads the document as an artifact kept 90 days; the committed copy is the durable one. It is not a required check. The development dependencies are not in the document; the daily dependency audit covers them. The image's own SBOM, with its Debian packages, is the attestation `publish` attaches in GHCR.

---

## Required checks

Two branch rulesets gate the branches: **acc supply-chain gate** on `acc` and **main promotion gate** on `main`. Both require `audit`, `scan`, `test`, `build` and `requirements-review`, and the acc gate requires `e2e` as well, as read on 8 December 2026. `SECURITY-PIPELINE.md` records that `e2e` is added to the main gate once it has reported on a release pull request into `main`. Both rulesets require a pull request (with no approvals), allow merge commits only, block force pushes and deletion, and have no bypass actors. `publish`, `deploy`, `e2e-live` and `spec` are not required. `deploy` fails while a VM is down, and that must not block a merge; `e2e-live` runs after the merge; `spec` runs only on changes to the specification's sources. Required checks match by job name, so renaming a job means updating the rulesets. `.github/rulesets/acc.json` and `main.json` record what the live rulesets hold; CI does not apply them.

---

## Pinning and Renovate

Nothing the pipeline fetches floats where a pin exists. Actions are pinned to commit hashes; the Python base image (`python:3.14-bookworm`), the Caddy image and the GitLab Pages image are pinned by digest; both requirements files are compiled with `--generate-hashes` on Linux and installed with `--require-hashes`. `SECURITY-PIPELINE.md` in the repository is the register of every pin and who moves it.

Renovate moves actions, images and Python packages after a 14-day minimum release age, without that wait for security fixes. `requirements-review` checks the same 14 days on every pin, transitive ones included ([above](#dependency-register-gate-requirements-review)). Majors wait for approval in the Dependency Dashboard, and a PyPI `X.0.0` is never offered (ICTU recommendation 7). A Python minor moves the image, the `Makefile` copy of it and the workflows' `python-version` in one pull request, on approval. Lock-file maintenance runs on Monday mornings. A few tools are pinned by hand because Renovate cannot read them (Semgrep, pip-audit, pip-tools, the Renovate validator, `cyclonedx-bom`, the `pip` in the compile container, and the `pytest` of the three workflows that test scripts, which must equal the pin in `requirements-dev.txt`); shellcheck is whatever the runner ships.

---

## ReSpec publication

GitLab keeps one job. `.gitlab-ci.yml` holds `create-pages` (`node:26-alpine`, pinned by digest), which runs on a push of `main` and publishes the committed `html/public` to GitLab Pages at `https://standaarden.open-regels.nl/standards/cprmv/<version>/`. It builds nothing: the ReSpec is built locally with `sh scripts/build-spec.sh`, in the pinned image of `html/build.Dockerfile` (ReSpec, PlantUML class diagrams, a pandoc PDF), and committed, both to `html/public/<version>/` and to `serve_api/respec/`; the [Specification workflow](#specification-specyml) checks that what is committed is what the sources build. `html/public/` has no index of its own, so the Pages root answers 404 and the versioned paths serve. `/bump-release` pushes `main` to the GitLab remote as a fixed step of every release, fast-forward only; that push starts the job ([Cutting a release](#cutting-a-release)).

---

## Releasing

### Two version numbers

CPRMV carries two version numbers, and they move independently.

| | Release | Vocabulary and API version |
|---|---|---|
| Example | `v2026.12.0` | `0.4.4` |
| Form | `vYYYY.MM.N`: `.0` is a month's first release, `.1` and `.2` follow in that month, and the count restarts each month; the `v` keeps it from reading as a vocabulary version | `MAJOR.MINOR.PATCH` |
| What it names | a release of production: whatever a release pull request took to `main`, such as dependency updates, fixes and pipeline changes | the CPRMV vocabulary, its specification, and the API's routes and namespaces |
| Kept in | `serve_api/RELEASE`, one line, written only by a release | `version` in `serve_api/pyproject.toml`, which the API reads (`src/utils/constants.py`) and CI turns into the image's `org.opencontainers.image.version` label; `html/package.json`; `html/js/config.js`; the `rdf/<version>/` folder and the namespaces |
| Where it shows | `/health` `release`; the image tag `vYYYY.MM.N` on `main`; the SBOM's file name, `docs/sbom/cprmv-api-vYYYY.MM.N.cdx.json` | `/` and `/health` `version`; the image tag `<version>` on `main` and the image's version label; `rdf/<version>/`, the `/<version>/methods` route and the namespaces under `https://cprmv.open-regels.nl/<version>/`; the specification at `https://standaarden.open-regels.nl/standards/cprmv/<version>/`; the root component inside the SBOM; `CHANGELOG.md` |
| How it moves | at every release, by `/bump-release` | rarely, by `scripts/bump-vocabulary.py`, through its own pull request into `acc` with a `CHANGELOG.md` entry, merged before the release that carries it |

Production was released several times at 0.4.3 with different dependencies, so 0.4.3 alone does not say what runs; the release does. The release is built into the image on both tiers, so on acceptance `/health` reports the last release its code is at or after, and `build.sha` says exactly what runs. There are no git tags and no GitHub Releases. The site's [changelog](changelog-roadmap.md) lists the releases above the vocabulary and API versions.

`scripts/bump-vocabulary.py <new version>` raises the vocabulary version. It refuses, before writing anything, unless every place agrees on the current version, the new one is higher and `serve_api/data/` is what `rdf/<old>/` defines. It then copies `rdf/<old>/` to `rdf/<new>/` and renumbers it, freezes the old method definitions in `serve_api/data/<old>/` so that the old version's method IRIs keep resolving, sets the new version everywhere it is written, and regenerates `serve_api/data/` and the specification's Markdown and diagrams. The ReSpec build and the `CHANGELOG.md` entry are left by hand. `scripts/test/test_vocabulary_version.py` checks that every place agrees.

### Cutting a release

A release is cut with the repository's Claude Code command `/bump-release` (`.claude/commands/bump-release.md`), or `/bump-release vYYYY.MM.N` for an explicit number. It never pushes to `acc` or `main` and never merges a pull request; a maintainer merges both.

1. It lists the open pull requests, Renovate's and others, and asks which belong in the release; those are merged into `acc` first.
2. It computes the next number from `serve_api/RELEASE` on `acc` and `main` and today's date.
3. It asks whether the vocabulary version changes too. Usually it does not; if it does, that change is its own pull request, merged before the release, and the command does not make it.
4. On a branch `release/vYYYY.MM.N` from `acc` it writes `serve_api/RELEASE` and the release SBOM, and opens the pull request `Release vYYYY.MM.N` into `acc`. Its merge deploys acceptance.
5. It opens `Release vYYYY.MM.N` from `acc` into `main`. Its merge deploys production: `publish` tags the image `sha-<commit>`, `stable`, `<version>` and `vYYYY.MM.N`.
6. It checks that `cprmv.open-regels.nl` and `cprmv.open-rules.eu` report the release and the merge commit at `/health`, that GHCR has the tag, and that the Release SBOM run passed.
7. It pushes `main` to the GitLab remote, which publishes the specification. This is a fixed step of every release: fast-forward only, checked with `git merge-base --is-ancestor` first and `git ls-remote` after; if GitLab has diverged, it stops.
8. Housekeeping: the local branches are fast-forwarded and the release branch is deleted.

### The release SBOM

The SBOM is generated in the Python image from the `FROM` line of `serve_api/Dockerfile`, with the `cyclonedx-bom` version `sbom.yml` pins; both are read from the repository, so the command does not go stale when Renovate moves the image. `--check` must pass before the release pull request is opened, and the `release-sbom` job runs it again on that pull request. See [Release SBOM](#release-sbom-sbomyml).
