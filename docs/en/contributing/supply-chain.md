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

# Pinning

Pinning guards against code changing underneath a build without a change in the repository: a moved tag, a
re-pointed image, a package version published this morning. Every input a build fetches is named by something
that cannot move: a commit hash for a workflow action, a digest for a container image, an integrity hash for an
npm package, a `--hash` for a Python package. Renovate keeps those pins current, and proposes nothing younger
than 14 days.

What happens to a pull request that changes the pins (the lockfile review, the cooldown check, the audits) is on
[Dependencies](dependency-scanning.md).

## How it works

```mermaid
flowchart LR
    A["Workflow action"] --> A1["uses: owner/action@40-character SHA"]
    I["Base or service image"] --> I1["image:tag@sha256 digest"]
    N["npm package"] --> N1["package-lock.json v3, sha512 integrity"]
    P["Python package"] --> P1["requirements.txt with --hash, pip --require-hashes"]
    T["Node toolchain"] --> T1[".nvmrc exact version"]
    R["Renovate"] -->|"after 14 days"| U["update pull request into acc"]
    U --> A1
    U --> I1
    U --> N1
    U --> P1
    U --> T1
```

1. **Actions.** Every `uses:` names a full commit SHA with the version as a comment
   (`actions/checkout@3d3c42e… # v7.0.1`). `.github/zizmor.yml` sets the `unpinned-uses` policy to `hash-pin` for
   every action, first-party included, and the `audit` job runs zizmor on every pull request.
2. **Pin truth.** zizmor checks the format of a pin, not that it is the right commit. In the three applications
   (`npm run check-supply-chain`) and the Norm Editor (`scripts/check-supply-chain.mjs`), the `audit` job resolves
   every SHA through the GitHub API and compares the workflows with the register in `SECURITY-PIPELINE.md`: digests,
   versions, counts. One action is pinned by a commit on a branch:
   the Linked Data Explorer's `lde-stack`, which the other two applications use and which has no release tags. For it the
   check asks that the commit is in the history of the Linked Data Explorer's `acc`.
3. **Images.** Images are written `name:tag@sha256:…` (index digests, so the pin holds on amd64 and arm64).
   Renovate's `docker:pinDigests` keeps them current where it is enabled. The images that CI pulls in the three
   applications do not come from Docker Hub directly: BuildKit pulls through `mirror.gcr.io`, with Docker Hub as the
   fallback, and Operaton and PostgreSQL come from copies with the same digest on `ghcr.io/open-regels`.
4. **npm.** `package-lock.json` (lockfileVersion 3) records a `sha512` integrity and a registry origin for every
   package. CI and every deploy install with `npm ci`, which installs exactly the lockfile. The `audit` job also
   runs `npm ci --dry-run --ignore-scripts`, so a lockfile that does not match `package.json` fails under its own
   name.
5. **Python (CPRMV, Norm Editor).** `serve_api/requirements.txt` and `requirements-dev.txt` are compiled by `pip-compile
   --generate-hashes` on Linux, Python 3.14, `pip-tools==7.6.2`. The image installs with `--require-hashes
   --no-deps`; the `audit` job recompiles and fails on drift, and dry-runs both files with `--require-hashes`.
   A person's recompile (`make deps-linux`) runs pip 26.3 with `PIP_UPLOADED_PRIOR_TO=P14D`, so pip resolves only
   files at least 14 days old; the variable is applied, not written into the files that `audit` compares byte for byte.
   The Norm Editor compiles the requirements of `rdf_api`, `nlp_api/API_NLP` and `contracts` the same way with
   `scripts/pip-compile.sh`, in the image `rdf_api` builds on, with `pip-tools==7.7.0`; its images install with
   `--require-hashes`, and `audit` recompiles and fails on drift. The person compiling passes
   `PIP_UPLOADED_PRIOR_TO=P14D`; the script does not set it.
6. **Renovate** proposes updates to all of the above, waits 14 days after a release, and opens its pull requests
   against `acc`.

## What is pinned, per repository

| Component | Workflow actions | Runner | Node | Python | Packages | Container images |
|---|---|---|---|---|---|---|
| CPSV Editor | 35 `uses:` in 9 workflows, all SHA | `ubuntu-24.04` | `.nvmrc` 24.24.0 | — | `package-lock.json`, integrity | base image `node:24.23.0-slim` by digest |
| Linked Data Explorer | 63 in 17 workflows, all SHA | `ubuntu-24.04` | `.nvmrc` 24.23.0; `engines.node` `>=24.22.1` | — | root `package-lock.json` (workspaces) | the same base image; `lde-stack` and `deploy/compose/`: every image, tag and digest |
| RONL Business API | 82 in 22 workflows, all SHA | `ubuntu-24.04` | `.nvmrc` 24.23.0; `engines` node `>=24.22.1`, npm `>=11.10.0` | — | root `package-lock.json` (workspaces) | the same base image; `docker-compose.yml`: six images, tag and digest; `deployment/keycloak-acc/`, `deployment/operaton-acc/` and `deployment/vm/`: see below |
| CPRMV | 36 in 7 workflows, all SHA; `bats-core` checked out at a SHA | `ubuntu-24.04` | `24.22.2` literal, for the Renovate validator only; the specification build image `node:26.14.0-bookworm` | CI `python-version: '3.14'`; image `python:3.14-bookworm@sha256:…` | `requirements*.txt` with hashes; the ReSpec toolchain's `html/package-lock.json`, integrity, `npm ci` | API image, Caddy, the specification build image and the GitLab Pages `node:26-alpine`, all by digest |
| Norm Editor | 48 in 8 workflows, all SHA | `ubuntu-24.04` | `NODE_VERSION: 24.24.0` literal in the workflows; Dockerfiles `node:24.24.0` by digest; no `.nvmrc` | `PYTHON_VERSION: 3.14.10` in the workflows; images `python:3.14.11-slim` by digest | `backend/` and `gui/package-lock.json`, integrity, `npm ci`; `rdf_api`, `nlp_api/API_NLP` and `contracts` requirements with hashes | every Dockerfile and `docker-compose.yml`, tag and digest |

In the three applications, workflows set Node either from `.nvmrc` (`node-version-file`) or as a literal (`'24.24.0'`
in the CPSV Editor, `'24.23.0'` in the Linked Data Explorer and the RONL Business API); the literal is used by jobs
that run tools rather than the application (the audit, the config validator, the daily audit, which reads both
branches). Renovate maintains both. The Norm Editor names `NODE_VERSION` and `PYTHON_VERSION` at the top of each
workflow, and a custom Renovate manager moves them with the base images.

**RONL Business API's VM files.** ACC Keycloak (`deployment/keycloak-acc/`) and ACC's own Operaton engine
(`deployment/operaton-acc/`, `operaton/operaton:2.1.5`), each with its PostgreSQL 16, pin every image by tag and
digest and are deployed as CPRMV's API is: a reconciler on the acceptance VM applies what is merged into `acc`, and a
daily workflow (`keycloak-acc-status.yml`, `operaton-acc-status.yml`) checks that the VM runs the digests the file
pins. Renovate leaves Operaton's minor and major updates there to a person, on purpose. `deployment/vm/` holds the
compose files applied by hand on the other virtual machines, not by a workflow: Caddy (`caddy:2.11.9-alpine`),
Operaton production (`operaton/operaton:1.0.0`), Skosmos and the PROD Keycloak's Postgres are pinned by digest;
`quay.io/keycloak/keycloak:23.0` (PROD) and the Operaton image in `deployment/vm/operaton/test/` by tag only. A pin
there records what a VM should run; nothing reads what it does run.

**CPRMV's deployed image.** The VM reconciler pulls `ghcr.io/open-regels/cprmv-api:sha-<commit>`, resolves its
digest and runs the image by that digest.

### Tools pinned by hand

Renovate does not parse a version inside a `run:` block or an `npx` argument, so these move by hand:

| Tool | Pin | Where |
|---|---|---|
| Renovate config validator | `npx --package renovate@44.50.3` | `zizmor.yml`, all five repositories |
| BuildKit | `mirror.gcr.io/moby/buildkit:v0.35.2@sha256:…`, in `driver-opts` | `images.yml`, the three applications; `e2e.yml` in the RONL Business API |
| The LDE stack action, and the repositories checked out beside it | a commit SHA; Renovate is off for it | CPSV Editor deploy workflows; `e2e.yml` in the Linked Data Explorer and the RONL Business API |
| The stack's Keycloak, Operaton, PostgreSQL and `lde-backend` images | tag and digest | `lde-stack/action.yml` in the Linked Data Explorer |
| Semgrep | `pip install semgrep==1.176.1` into a venv | `semgrep.yml`, all five |
| pip-tools | `pip-tools==7.6.2` (also `constraints.pipTools` in `renovate.json`) | CPRMV `zizmor.yml`, `serve_api/Makefile` |
| pip-audit | `pip-audit==2.10.1` | CPRMV `dependency-audit.yml`, `ci.yml` |
| cyclonedx-bom | `cyclonedx-bom==8.0.1` | CPRMV `sbom.yml` |
| pip (compile container) | `pip==26.3`; 26.1 is the first pip that reads `PIP_UPLOADED_PRIOR_TO=P14D` | CPRMV `serve_api/Makefile` (`deps-linux`) |
| pytest (script workflows) | `pytest==9.1.1`, equal to the pin in `serve_api/requirements-dev.txt` | CPRMV `sbom.yml`, `zizmor.yml` (`requirements-review`), `dependency-review.yml` |

zizmor itself is the `version: '1.29.0'` input of `zizmor-action`, in all five. In the applications and CPRMV,
Renovate tracks it as the image `ghcr.io/zizmorcore/zizmor` in the `github actions` group, and the action installs it
from a hash-locked requirements file it ships per version, so the action bump and the version bump merge together.
The Norm Editor's register records it as moved by hand, after the action.

## Renovate, per repository

All five repositories extend `config:recommended` and `helpers:pinGitHubActionDigests`, set
`minimumReleaseAge: "14 days"` and `internalChecksFilter: "strict"`, and target `acc` (the default branch; the
Linked Data Explorer, the RONL Business API and the Norm Editor also name it in `baseBranchPatterns`). Pull requests never target
`main`, which changes only by promotion.

| Component | Extra extends | Majors | `0.x` minors | Groups | PR limits | Holds |
|---|---|---|---|---|---|---|
| CPSV Editor | — | Dashboard approval; never `X.0.0` (npm) | routine | none | 5 open, 2 per hour | `tailwindcss` major, `eslint` major, `ubuntu` major, `Azure/static-web-apps-deploy` |
| Linked Data Explorer | `:dependencyDashboard` | Dashboard approval; never `X.0.0` (npm) | Dashboard approval | github actions; backend, frontend, ropa-site, dso-map-site; container base image with `.nvmrc` | 5 open, 2 per hour | `ubuntu` major, `Azure/static-web-apps-deploy` |
| RONL Business API | `:dependencyDashboard`, `docker:pinDigests` | Dashboard approval; never `X.0.0` (npm) | Dashboard approval | github actions; backend, frontend, pa-demo, public-site | 5 open, 2 per hour | `ubuntu` major, `Azure/static-web-apps-deploy`, Docker `redis` held to 7.0–7.2, Operaton minor and major in `deployment/operaton-acc/` |
| CPRMV | `docker:pinDigests` | Dashboard approval; never `X.0.0` (PyPI) | routine | Python minor and major, behind approval | 2 open | `ubuntu` major |
| Norm Editor | `docker:pinDigests` | Dashboard approval; never `X.0.0` (npm, PyPI) | routine | gui, backend, rdf-api, nlp-api; github actions; container base images with the workflows' Node and Python; Python minor and Azure API versions, behind approval | 5 open | `ubuntu` major; `nlp_api` and `contracts` requirements (moved by hand, security updates still proposed) |

- **Schedule.** Updates are proposed whenever they clear the 14 days. Lock-file maintenance, the only update
  that refreshes transitive packages, runs `before 5am on monday`. In the three applications and the Norm Editor it is
  exempt from both PR limits (`prConcurrentLimit: 0`, `prHourlyLimit: 0` on its own rule); in CPRMV it has priority
  within the limit. The Norm Editor runs it for npm only: for Python it is off, because Renovate cannot pass the
  cooldown to pip-compile.
- **Security lane.** `vulnerabilityAlerts` sets `minimumReleaseAge: null`, the label `security`, and no Dashboard
  approval, so a fix for an advisory is proposed at once, majors included. In the three applications npm still
  applies `.npmrc`'s `min-release-age` to that pull request: Renovate passes npm no cutoff of its own and does not
  retry on `ETARGET`, so a fix younger than 14 days stops at npm, and the lockfile is updated on that branch by hand
  with `--min-release-age=0` (below). It reads Dependabot alerts, which are
  enabled on all five repositories; Dependabot security updates are disabled, so nothing opens competing pull
  requests that ignore the cooldown.
- **`engines`.** Linked Data Explorer and RONL Business API apply `rangeStrategy: widen` to `engines`, so Renovate
  never raises the floor. RONL Business API's `engines.npm` `>=11.10.0` is also the npm Renovate installs for
  itself, and so the floor of the cooldown below.
- **CPRMV specifics.** The `pip-compile` manager maintains both requirements files. A `customManagers` regex finds
  the base image a second time in `serve_api/Makefile` (`PY_IMAGE = python:…@sha256:…`), so the Dockerfile and the
  Makefile move in one pull request; a Python minor needs the requirements recompiled on that pull request.

### The cooldown stops at the manifest

Renovate's `minimumReleaseAge` holds back the updates Renovate proposes. It does not reach the transitive tree:
for lock-file maintenance Renovate hands resolution to the package manager. The package manager therefore
carries the cooldown too.

| Component | Renovate's own updates | `npm install`, `npm update`, lock-file maintenance | `npm ci` | Workstation check |
|---|---|---|---|---|
| CPSV Editor | 14 days | `.npmrc` `min-release-age=14` | installs the lockfile as it is | `deps:check` warns below npm 11.10 |
| Linked Data Explorer | 14 days | `.npmrc` `min-release-age=14` | installs the lockfile as it is | `deps:check` warns below npm 11.10 |
| RONL Business API | 14 days | `.npmrc` `min-release-age=14` | installs the lockfile as it is | `deps:check` fails below npm 11.10 |
| CPRMV | 14 days | a person's `make deps-linux`: `PIP_UPLOADED_PRIOR_TO=P14D`; Renovate's lock-file maintenance: none, its pip-compile manager passes no cutoff | the image installs the hashed requirements as they are | — |
| Norm Editor | 14 days | npm: no `.npmrc`, not in place; Python: a person's `scripts/pip-compile.sh` with `PIP_UPLOADED_PRIOR_TO=P14D`, which the script does not set; Renovate's Python lock-file maintenance is off | installs the lockfile as it is; the images install the hashed requirements as they are | — |

npm enforces `min-release-age` from 11.10; older npm ignores it without a warning. The pinned Node (24.24.0 in the
CPSV Editor, 24.23.0 in the other two applications) bundles an npm that enforces it, and `deps:check` (`scripts/check-deps.sh`, run at dev-server start and in the pre-push
hook) flags a workstation on an older npm. An urgent fix may pass `--min-release-age=0` on one command line,
never in `.npmrc`, with the reason in the pull request.

`npm ci` ignores the setting on purpose, so the lockfile itself is checked when it changes: the `lockfile-review`
job fails a pull request that adds or changes any package version younger than 14 days. That check, its
exceptions, and RONL Business API's daily proof that npm really refuses a young version are on
[Dependencies](dependency-scanning.md#the-cooldown-on-lockfile-versions). In CPRMV, `requirements-review` checks both
requirements files the same way, and logs instead of blocking the young pins in Renovate's own pull requests
([Dependencies](dependency-scanning.md#cprmv-the-same-gate-for-pypi)). In the Norm Editor, `lockfile-review` and
`requirements-review` check both ecosystems, and block young versions in Renovate's pull requests too.

## What this does not protect

- **The Static Web Apps deploy container.** `Azure/static-web-apps-deploy` runs
  `mcr.microsoft.com/appsvc/staticappsclient:stable`, a floating tag inside a third-party action. Every deploy that
  builds an app sets `skip_app_build: true`, so the bundle is built on the runner from `npm ci` and the container
  only uploads it; it still receives the deploy token and the bundle. Linked Data Explorer's `ropa-site` has no
  `package.json` and is uploaded as it is, without `skip_app_build`.
- **`Azure/static-web-apps-deploy@v1` moves by hand.** `v1` is both a 2021 tag and a 2024 branch head; the
  workflows pin the branch head `4d27395…`, and Renovate updates for this action are disabled because it would
  resolve the tag.
- **The runner image.** `ubuntu-24.04` pins the Ubuntu release, not the image; GitHub rebuilds it and a hosted
  runner cannot be pinned to a digest. Renovate holds the `ubuntu` major.
- **The browser in the end-to-end jobs.** The locked `@playwright/test` fixes which Chromium build is fetched, without a
  checksum; the system libraries it needs come from the runner's `apt` sources, unpinned.
- **Code from a sibling repository.** The end-to-end steps run the Linked Data Explorer's stack action at a pinned
  commit, in the CPSV Editor inside the job that also deploys. That job removes the stack's containers before it deploys.
- **The App Service runtime.** The Linked Data Explorer and RONL Business API backends run on Azure App Service,
  whose Node runtime is set as `NODE|<major>-lts`: a major, nothing finer.
- **Tools and what they install.** The hand-pinned tools above fix their own version, not their transitive
  dependencies.
- **The npm Renovate runs.** Hosted Renovate installs npm for each job, the newest release matching the
  repository's constraints (in the RONL Business API, `engines.npm`). That install is not held to the cooldown; the
  resolution it then performs is. The RONL Business API's `SECURITY-PIPELINE.md` derives this from Renovate's source,
  not from a job log.
- **Pin truth in CPRMV.** CPRMV has no `check-supply-chain`; the register in its `SECURITY-PIPELINE.md` is kept by
  hand, and `shellcheck` is the runner's, unpinned.
- **CPRMV's Python minor.** CI names `python-version: '3.14'`, a minor; the image pins a digest.
- **The specification build's system packages (CPRMV).** `html/build.Dockerfile` pins its base image by digest and
  pandoc and PlantUML by checksum; the Debian packages it installs (Chromium, TeX Live, Graphviz and others) come from
  `apt` unpinned.
- **Renovate's pip-compile in CPRMV.** Lock-file maintenance re-resolves CPRMV's transitive pins with no upload
  cutoff; `requirements-review` lists those young pins but does not block them.
- **Hand-applied VM files.** RONL Business API's `deployment/vm/` compose files are pulled by hand, and the PROD
  Keycloak image and the Operaton test image pin by tag only. Tracked in ronl-business-api#196.
- **What the Norm Editor leaves floating.** No `.npmrc`, so `npm install` on a workstation has no cooldown; the
  transitive dependencies of `pm2`, the certbot Azure plugin, pip-tools, cyclonedx-bom, pip-audit, semgrep and the
  Renovate validator; `setuptools` (`>=61`); the Alpine packages of the certbot image; shellcheck, Docker and `az`
  from the runner. Its `SECURITY-PIPELINE.md` lists each.

## Where it lives

| What | Path |
|---|---|
| Pin policy for zizmor | `.github/zizmor.yml` |
| Pin checks (`audit` job) | `.github/workflows/zizmor.yml`; `scripts/check-supply-chain.mjs` (applications, Norm Editor) |
| Pin register and exceptions | `SECURITY-PIPELINE.md` in each repository |
| Renovate policy | `renovate.json` |
| Node version | `.nvmrc`; `engines` in `package.json` |
| Package-manager cooldown | `.npmrc` (`min-release-age=14`); CPRMV `serve_api/Makefile` (`deps-linux`); Norm Editor `scripts/pip-compile.sh` |
| Workstation toolchain check | `scripts/check-deps.sh` (`npm run deps:check`) |
| Lockfiles | `package-lock.json`; CPRMV `serve_api/requirements.txt`, `serve_api/requirements-dev.txt`, `html/package-lock.json`; Norm Editor `backend/` and `gui/package-lock.json`, `requirements*.txt` in `rdf_api/`, `nlp_api/API_NLP/`, `contracts/` |
| CPRMV base image | `serve_api/Dockerfile` line 1 and `PY_IMAGE` in `serve_api/Makefile` |
| Images | the applications' Dockerfiles and `images.yml`; Linked Data Explorer `.github/actions/lde-stack/action.yml`, `deploy/compose/`; RONL Business API `docker-compose.yml`, `deployment/vm/**/docker-compose.yml`; RONL Business API also `deployment/keycloak-acc/compose.yml`, `deployment/operaton-acc/compose.yml`; CPRMV `deployment/vm/{acc,stable}/compose.yml`, `html/build.Dockerfile`, `.gitlab-ci.yml`; Norm Editor its Dockerfiles and `docker-compose.yml` |
| Required checks | the `acc supply-chain gate` and `main promotion gate` rulesets; see [Branches & Promotion](branch-protection.md) |
