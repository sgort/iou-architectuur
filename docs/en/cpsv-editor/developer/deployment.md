---
component: CPSV Editor
---

# Deployment

---

## Environments

| Environment | URL | Branch |
|---|---|---|
| Production | https://cpsv-editor.open-regels.nl | `main` |
| Acceptance | https://acc.cpsv-editor.open-regels.nl | `acc` |

All changes go to `acc` first. After acceptance testing, they are merged to `main` for production deployment.

---

## CI/CD pipeline

Nine workflows live in `.github/workflows/`. Two deploy the application, and
one builds and publishes it as a container image; the rest audit it, scan it,
review its dependencies, record what was released, or clean up after a pull
request.

| Workflow name | File | Job (check) | Runs on | Purpose |
|---|---|---|---|---|
| **Deploy ACC (orange-beach)** | `azure-static-web-apps-orange-beach-0574c2a03.yml` | `changes`, `Build and deploy ACC` | pushes to `acc`; pull requests into `acc` | Lint, test, build, check the shipped configuration, run the journeys and deploy acceptance |
| **Deploy PROD (white-sky)** | `azure-static-web-apps-white-sky-02b674303.yml` | `changes`, `Build and deploy PROD` | pushes to `main`; pull requests into `main` | The same, deploying production |
| **Container image** | `images.yml` | `build`, `publish` | pull requests into `acc` or `main`; pushes to `acc`/`main` | Build and smoke-test the image; on a push, publish it to GHCR — see [Container image](#container-image) |
| **Supply-chain audit** | `zizmor.yml` | `audit` | every pull request; pushes to `acc`/`main` | Workflow analysis, Renovate config, lockfile sync, formatting, registry signatures, pin truth |
| | | `lockfile-review`, `lockfile-review-comment` | every pull request | What the pull request's `package-lock.json` and `package.json` change contains, whether every locked package is the registry's own, and the dependency gate: a new direct dependency without a register entry, or a version younger than 14 days, fails it. Reported in the run summary and a pull request comment |
| **Semgrep** | `semgrep.yml` | `scan` | every pull request; pushes to `acc`/`main` | Semgrep Code and Supply Chain over the source and the npm tree |
| **Close preview environments** | `close-preview-environments.yml` | `Close ACC staging environment`, `Close PROD staging environment` | every pull request closed into `acc` or `main` | Deletes the pull request's Static Web Apps preview |
| **Dependency audit** | `dependency-audit.yml` | `dependency-audit` | daily at 05:17 UTC; on demand; pull requests touching the audit itself | `npm audit` of both `acc` and `main` |
| **Dependency review** | `dependency-review.yml` | `dependency-review` | quarterly, at 06:23 UTC on the second day of January, April, July and October; on demand; pull requests touching the review itself | Whether each direct dependency is still maintained |
| **Release SBOM** | `sbom.yml` | `release-sbom` | pushes to `main`; on demand; pull requests touching the SBOM tooling | CycloneDX SBOM of the released version |

Every job runs on `ubuntu-24.04` rather than `ubuntu-latest`, so a change of
Ubuntu release arrives as a diff in this repository instead of silently under
every job at once. That label pins the *release*, not the image — GitHub
rebuilds `ubuntu-24.04` about weekly and a hosted runner cannot be pinned to a
digest — which the repository's `SECURITY-PIPELINE.md` records as an accepted
risk.

The deploy jobs are named for the environment they deploy. Required checks
match by job name, so `Build and deploy ACC` can be required on `acc` without
ambiguity, and renaming it means updating the ruleset in the same change. For
the same reason the daily audit's job is `dependency-audit` and the quarterly
review's is `dependency-review`, not `audit`: a second job called `audit` would
make the required context ambiguous — one passing and one failing check under
one name, which no ruleset can satisfy.

### Which changes deploy

A push to `acc` or `main` that changes only documentation does not deploy.
`paths-ignore` on the push trigger covers `docs/**`, `.claude/**` and
`**/*.md`. That is a denylist on purpose: an allowlist would mean enumerating
every path that affects the build, and anything forgotten from it would
*silently skip a deploy*, which is worse than one unnecessary preview.

Pull requests are filtered differently in each deploy workflow:

- **ACC** has no path filter on its `pull_request` trigger. The workflow always
  starts, and a `changes` job matches the pull request's files against the same
  list; a documentation-only pull request skips the build. A workflow its
  trigger filters out never starts and reports no check at all, so a required
  check would wait forever — whereas a job skipped by its own `if:` reports
  success. The fallback is deliberately fail-safe: the build runs whenever
  `changes` did *not* succeed, so a failed lookup means a full build, never a
  free pass.
- **PROD** works the same way since v2026.12.4: no path filter on its
  `pull_request` trigger and a `changes` job of its own, so a documentation-only
  promotion still reports `Build and deploy PROD` — skipped, which passes. Until
  then PROD kept `paths-ignore` on both triggers, so a promotion that touched
  only documentation never started it, which kept the job off the `main`
  ruleset (ttl-editor#131). It is now a required check there.

### What a deploy runs

```
checkout (persist-credentials: false)
       ↓
setup-node (node-version-file: .nvmrc → 24.24.0)  →  npm ci
       ↓
npm run lint  →  npm run test:ci  +  scripts/runtime-config.test.mjs
       ↓
Build: npm run build
       with VITE_BACKEND_URL (on ACC also VITE_KEYCLOAK_URL and VITE_OPERATON_URL), VITE_BUILD_SHA, VITE_BUILD_RUN
       writes dist/config.js; fails if dist/index.html is missing
       ↓
Shipped configuration: runtime-config.mjs --check-dist dist
       dist/config.js names this tier's backend, Keycloak and engine;
       no ACC or PROD hostname anywhere in dist/assets/
       ↓
Install Chromium  →  Stack-free journeys (npm run test:e2e:stack-free, on dist/)
       ↓
Start the LDE stack (linked-data-explorer's lde-stack action, pinned to a commit on LDE's acc):
       the released ghcr.io/open-regels/lde-backend image, pinned by version and digest;
       Keycloak with the CI realm; Operaton and Postgres
       ↓
Stack journeys (npm run test:e2e, against the dev server and that stack)
       ↓
Stop the LDE stack (always; fails if any LDE container survives)
       ↓
Azure/static-web-apps-deploy
       app_location: '/dist', skip_app_build: true   (uploads, builds nothing)
       ↓
https://cpsv-editor.open-regels.nl      (main)
https://acc.cpsv-editor.open-regels.nl  (acc)
```

A failure at any step above Deploy blocks the deploy; on a failed journey the
job uploads the Playwright report and prints the stack's logs.

**The install that is tested is the install that ships.** The bundle is built
on the runner, from the tree `npm ci` installed and on the Node the tests just
ran on, and the deploy action uploads `dist/` as it is. The `dist/index.html`
check exists because the deploy action, given an empty or wrong directory,
uploads it and reports success. Before v2026.09.7 the action built the bundle
itself, with Oryx inside its own container, on a Node the repository never
chose (Node 22.22.0); production now runs on the `.nvmrc`-pinned Node, currently
24.24.0. Renovate's `nvm` manager maintains `.nvmrc`.

**The configuration that ships is checked** (v2026.12.2). The endpoints are no
longer visible inlined in the bundle, so *Shipped configuration* runs
`scripts/runtime-config.mjs --check-dist` against the `dist/` about to ship:
`dist/config.js` must name this tier's own backend, Keycloak and Operaton engine
(the engine since v2026.12.6), so a build from the wrong `.env.*` values stops the
deploy — for production it also verifies the Keycloak and Operaton URLs, which come
from `.env.production` rather than the workflow — and
no file under `dist/assets/` may contain the backend, Keycloak or Operaton host of
either tier. The URLs are literals in the step, not template expressions.

**The journeys run before Deploy** (v2026.12.1, against LDE's released backend
image since v2026.12.4). The stack-free journeys run on the `dist/` about to
ship, served by `vite preview`. The DMN journeys then validate, deploy and
evaluate against an LDE stack the job starts itself — never against ACC or PROD,
whose engines hold real deployments; each tier has its own engine since
v2026.12.6 — and sign in as the CI
realm's throwaway user, so no secret is involved. In CI the guard
`e2e/localGuard.check.mjs` refuses any service that is not on the runner before
a journey runs, and Playwright refuses a `test.only`. *Stop the LDE stack* runs
whatever happened before it: the LDE backend runs another repository's code, and
Deploy hands the Static Web Apps token to a container on the same runner, so if
any LDE container survives the step fails and Deploy does not run. The stack
action is pinned by a commit on LDE's `acc` — LDE creates no git tags — and
`check-supply-chain` accepts that pin only as a commit in `acc`'s history; it is
bumped by hand with its register row. See
[Testing](testing.md#end-to-end-journeys-need-a-live-stack).
Every `uses:` reference is pinned to a commit digest rather than a tag, each
job declares least-privilege `permissions:`, and the checkout step does not
persist a git credential into the workspace. See
[Supply-Chain Pinning](../../contributing/supply-chain.md) for why, and for
what that hardening deliberately does not cover. The deploy action's container
image, `staticappsclient:stable`, still floats and cannot be pinned; it now
only uploads, but still receives the deploy token and the built artifact.

**Deploys queue per branch.** Both deploy workflows set `concurrency` with the
group `deploy-${{ github.ref }}` and `cancel-in-progress: false`. A deploy that
has started always finishes; a run still waiting is replaced by a newer one,
which GitHub shows as cancelled, not failed, so the newest commit is the one
deployed. Without the group, merges that land minutes apart deploy in
parallel, and Azure cancels the older upload when the newer one starts, which
the deploy action reports as *Deployment Failed* although nothing broke. Each
pull request has a ref of its own, so previews still build side by side.
`semgrep.yml` sets its own concurrency, cancelling only superseded
pull-request runs.

### Dependency audit, review and release SBOM

Three workflows answer questions about dependencies rather than about a commit.

**Dependency audit** runs daily, because a new advisory lands against code that
has not changed. It audits **both `acc` and `main`** — Dependabot watches only
the default branch, `acc` — reading each branch's lockfile with
`npm audit --package-lock-only`, so it installs nothing. It fails on a **high or
critical advisory in production dependencies**; moderate, low and dev-only
advisories are listed but do not fail it. `scripts/audit-tree.mjs` groups the
report by advisory rather than by package, because one advisory on a widely used
package otherwise reads as dozens of findings. It exits `2` when the audit could
not run at all, and that is handled with the same weight as a finding, never as
a clean tree. Results go to the run summary and to **one tracking issue** the
workflow opens, updates and closes.

**Dependency review** runs once a quarter, because an abandoned package raises
no advisory and opens no Renovate pull request, so neither the daily audit nor
Renovate notices one. `scripts/dependency-review.mjs` reads every direct
dependency from `package-lock.json` and asks the npm registry and the GitHub API
for its last release, deprecation, maintainers, licence and whether its
repository is archived; it installs nothing. The criteria are the ones
linked-data-explorer's `docs/dependency-criteria.md` sets for adding a
dependency. The run never fails on a finding — a finding is for a person — and
reports in its summary and in **one issue per quarter**, which records the
outcomes; a re-run in the same quarter adds the fresh evidence as a comment
and leaves the issue body alone. Since v2026.11.3 the review also lists what the
dependency register still holds open — overrides, replacements and cooldown
overrides — and the previous quarter's Renovate security pull requests that
passed the cooldown, until each is dealt with.

**Release SBOM** covers the fact that a promotion to `main` *is* a release here
— there are no tags. `scripts/write-sbom.mjs` writes
`docs/sbom/<name>-<version>.cdx.json`: CycloneDX, production dependencies only,
from the lockfile alone. It has npm list the whole tree
(`npm sbom --package-lock-only`) and keeps every package the lockfile does not
mark dev, rather than relying on `npm sbom --omit=dev`, whose dev filter left
production packages such as `react` and `react-dom` out of the document. A
production package npm does not list at all stops the generation with an error
instead of being dropped silently. It has three modes: write (`npm run sbom`, a
release step), `--check` (`npm run sbom:check`: strict, a missing or stale
document fails) and `--verify-release` (a missing document fails, drift only
warns). The comparison leaves out the three fields that change when the content
does not — `serialNumber`, `metadata.timestamp` and `metadata.tools`, the npm
that generated the document — so a release SBOM written with another npm than
CI's still matches; a different component list or dependency graph still fails.
The committed file keeps all three fields (ttl-editor#269).

The workflow runs both checks **before** it generates the document, because
generation overwrites the committed file and a check after it would compare the
file with itself. On the release pull request — the one that adds or changes
this version's document — the strict `--check` runs, and again on every push to
it. On a promotion only `--verify-release` runs: a promotion carries commits
merged after the release, so the lockfile may have moved while the committed
document is still the right one. The workflow then uploads the document as an
artifact, kept 90 days — the maximum on a public repository — so the committed
copy is the durable one.

### Supply-chain guards around the install

- **Lockfile sync.** The `audit` job runs a step named *Lockfile matches
  package.json* — `npm ci --dry-run --ignore-scripts` — so a lockfile that
  disagrees with `package.json` fails under its own name. Its stated limit: it
  checks the pull request's merge commit against *that* base, so a pull request
  green against a stale base and merged into a moved one is not caught. Merge
  dependency pull requests one at a time, rebasing each onto the merged `acc`.
- **Registry signatures.** After its `npm ci`, the `audit` job runs
  `npm run audit:signatures` (`scripts/audit-signatures.sh`), which runs
  `npm audit signatures` over the installed tree: the registry signature of
  every package, and the provenance attestation of those that have one. An
  invalid or missing signature fails; a package without an attestation passes.
  A registry gap — an advertised attestation that returns 404, after which npm
  verifies nothing more — also fails, with its own message. It runs here rather
  than in the daily audit because a signature can only change with
  `package-lock.json`, and every such change comes through a pull request.
- **Lockfile review.** The `lockfile-review` job compares the pull request's
  `package-lock.json` and `package.json` with the base's, reading the files only,
  and reports
  new and removed packages, downgrades, licence changes, new install scripts
  and new packages whose licence `lockfile-review.json` does not allow. Those
  are review prompts, and so are new aliases and links. The job fails, with
  no override (v2026.12.6), on: a locked package whose address is not the
  npm registry's tarball for exactly that name and version, or that has no
  integrity hash (only a package bundled by its parent's `bundleDependencies`
  may lack both); a new version whose hash or `bundleDependencies` differs
  from what the registry publishes; a changed address, hash or
  `bundleDependencies` for a version already locked; a link to anything but a
  project directory, or a package with its own lockfile; a second npm
  lockfile or an `npm-shrinkwrap.json`; a reviewed file that is not a regular
  file in git (`scripts/check-regular-files.sh`, so no symbolic link,
  submodule or directory); and dependencies in `package.json` that differ
  from the lockfile's copy. After the self-tests and the register check
  below, the job succeeds at once when neither `package-lock.json` nor
  `package.json` changed. Each new **direct** dependency is
  listed, and the dependency gate below decides whether it may merge. The job
  runs with a read-only token (`contents`, `issues` and `pull-requests: read`);
  a separate `lockfile-review-comment` job, which checks out no code, holds the
  `pull-requests: write` token and posts or updates the comment, for
  same-repository branches only. It also runs when the review left no
  report: the comment then says the review could not run and links to the
  job log. When a later push no longer changes the packages, it updates an
  earlier comment to say so and creates none.
- **Dependency gate** (v2026.11.3). The same job runs
  `scripts/dependency-gate.mjs` (per its header shared with lvg and pa, no
  longer byte-identical with the Linked Data Explorer's and the RONL Business
  API's copy), and fails the pull request on either of two
  findings. A direct dependency new to a manifest, in any dependency field,
  needs an entry in `dependency-register.json` in the same pull request: a
  verdict for each of the six criteria, the version assessed and an outcome
  (*keep* or *replace*). The gate gathers the evidence itself from the npm
  registry, the GitHub API and the lockfile, and fails an entry that claims a
  criterion holds which the evidence contradicts, an unmet criterion or
  *needed* without a written reason, an assessed major that is not the locked
  one, or a cited issue that is closed. And every package version the
  lockfile adds or changes must have been published at least
  `minReleaseAgeDays` (14, in `lockfile-review.json`) before the run. The
  ways through are committed and logged: an override citing an open issue
  (`"status": "override"`, or a `cooldownOverrides` entry), or, for a young
  version, a Renovate security pull request whose `security` label the
  GitHub API shows renovate[bot] adding; the gate waits up to 60 seconds for
  that label rather than starting a second run on `labeled`. The gate's
  self-test and `--check-register` run before the comparison, so a malformed
  register fails even when the lockfile is unchanged. An unreachable registry
  or API exits `2` and fails the check, never reads as clean. One limit is
  recorded in `SECURITY-PIPELINE.md`: the job runs the pull request's own copy
  of the gate, and the rulesets require no approvals, so a pull request can
  weaken it. That shows in the diff.
- **Cooldown.** The root `.npmrc` sets `min-release-age=14`, so npm will not
  resolve a version published less than 14 days ago — covering lock-file
  maintenance and workstation installs, which Renovate's own 14-day cooldown
  cannot reach. npm 11.10 or newer honours it (Node 24.24.0 bundles 11.21.3);
  `npm ci` ignores it by design, so CI is neither blocked nor protected by it.
  The dependency gate checks the same 14 days on the lockfile a pull request
  brings, and that is where CI is protected. With the key present, Renovate
  passes npm no `--before` of its own and leaves the cutoff to npm, on its
  update pull requests and on lock-file maintenance alike. So a security fix
  younger than 14 days stops at npm: Renovate raises the pull request without
  waiting, npm refuses the version, and Renovate does not retry. Update the
  lockfile on that branch by hand with
  `npm install <package>@<version> --min-release-age=0` — on that one command
  line, never in `.npmrc` — and say why in the pull request
  (linked-data-explorer#373).
- **Majors.** Renovate never offers an npm package's `X.0.0`, so the earliest a
  major can arrive is its first patch, and majors wait for Dependency Dashboard
  approval. The Ubuntu 26.04 runner major is deferred by a Renovate rule that
  records its reason: `ubuntu-latest` still resolves to 24.04.

---

## Pull request workflow

`acc` is protected by the `acc supply-chain gate` ruleset: it requires a pull
request and four passing checks — `audit`, `scan`, `Build and deploy ACC` and
`lockfile-review` — with no bypass actors. **A direct `git push origin acc` is
rejected outright** — including for releases, and including for the repository
owner. `main` is protected by the `main promotion gate` ruleset: a pull request,
merge commits only, and three passing checks — `audit`, `scan` and, since the
v2026.12.4 promotion, `Build and deploy PROD` — again with no bypass actors. A
promotion whose lint, tests, build or journeys fail can no longer merge; before,
such a failure only stopped the deploy after the merge. A check that wrongly
blocks a promotion comes off the ruleset rather than being bypassed. Both
rulesets also block deleting the branch and non-fast-forward pushes.

1. Create a feature branch from `acc`.
2. Make changes and test locally (`npm run test:ci`, `npm run lint`, `npm run check-format`).
3. Push the branch and open a pull request targeting `acc`.
4. The pull request runs `audit`, `scan`, `lockfile-review` and
   `Build and deploy ACC`; the last produces a Static Web Apps preview
   deployment, or is skipped — and passes — when the pull request changes only
   documentation. All four must be green to merge.
5. Merge with a merge commit. It is the only merge method the repository
   allows: changelog entries cite commits by SHA, and squashing or rebasing
   would orphan every citation.
6. Merging *is* the push to `acc`, which triggers the acceptance deploy. Verify
   behaviour on the ACC environment.
7. Open a pull request from `acc` to `main` for production release. It needs
   `audit`, `scan` and `Build and deploy PROD`, which runs the same build and
   journeys against the production configuration, before it can merge.

---

## Azure Static Web Apps

The application is deployed as a static site. No server-side rendering is involved. The build output is the `dist/` directory produced by `npm run build` (Vite), built on the runner and uploaded as-is with `skip_app_build: true`. It was `build/` under Create React App until v2026.09.1 — the deploy workflows and the build changed in the same commit, because that rename cannot be half-applied.

There is no `staticwebapp.config.json` in the repository, so routing and CORS
fall back to the Static Web Apps defaults.

---

## Container image

Since v2026.12.3 the editor is also published as a container image,
`ghcr.io/open-regels/ttl-editor`, for organisations that run it themselves. Our
own tiers do not use it: acceptance and production still deploy their own build
to Azure Static Web Apps, as above. How an organisation runs the image together
with the Linked Data Explorer and the rest of the stack is the subject of
[Run IOU Yourself](../../run-iou-yourself/index.md).

**What the image is.** A multi-stage `Dockerfile` on `node:24.23.0-slim`,
pinned by digest (the image stays on 24.23.0 while `.nvmrc` names 24.24.0), `linux/amd64` only. The build stage runs `npm ci` and
`npm run build` with placeholder settings on the `.invalid` domain, then
`runtime-config.mjs --check-dist` requires the placeholders in `dist/config.js`
and fails the build if a tier hostname reached the bundle. The run stage holds
`dist/`, `serve.mjs`, `runtime-config.mjs` and `runtime-config.json`. It runs as
the non-root `node` user on **port 8080**; the server and its settings file are
owned by root and read-only to that user, and only `dist/` is writable, because
`config.js` is written there at start-up. A health check fetches `/config.js`.

**Settings.** At start-up `scripts/serve.mjs` writes `config.js` from the
environment, then serves the built app: the SPA fallback, 404 for missing assets
and for paths that would escape `dist/`, no caching for `config.js` and
`index.html`, long-lived caching for hashed assets. It uses Node's standard
library only.

| Variable | Required | Default |
|---|---|---|
| `BACKEND_URL` | yes | — |
| `KEYCLOAK_URL` | yes | — |
| `OPERATON_URL` | yes | — |
| `KEYCLOAK_REALM` | no | `ronl` |
| `KEYCLOAK_CLIENT_ID` | no | `ttl-editor` |

The container refuses to start while a required setting is missing or unsafe,
and names it. The settings are the ones `runtime-config.json` describes — see
[Local Development](local-development.md#environment-variables).

**How it is built and published.** `images.yml` runs on every pull request into
`acc` or `main`, with read-only permissions: the server's and the tag rules'
self-tests, an image build, and `scripts/smoke-image.sh` against it. On a push to
`acc` or `main` a separate `publish` job, the only one with write permissions,
pushes the image with these tags (`scripts/image-tags.mjs`):

| Branch | Tags |
|---|---|
| `acc` | `sha-<commit>`, `acc` |
| `main` | `sha-<commit>`, `stable`, and the release version, e.g. `2026.12.4` |

A version tag never moves: on `main` the workflow pushes it only when GHCR
confirms it does not exist yet, and fails rather than guess when GHCR's answer is
unclear. The pushed image carries a BuildKit SBOM attestation and the OCI labels
(title, version, revision, source, licence `EUPL-1.2`); the job pulls it back by
digest and runs the smoke test again, then signs build provenance with
`actions/attest-build-provenance`, so an image can be checked with
`gh attestation verify oci://ghcr.io/open-regels/ttl-editor@sha256:<digest> --owner open-regels`.
BuildKit comes from `mirror.gcr.io`, pinned by digest, and the Dockerfile's
Docker Hub pulls go to that mirror first (v2026.12.4), because Docker Hub refuses
the runners' anonymous pulls at times. `serve.mjs`, `runtime-config.mjs` and
`image-tags.mjs` are shared with the Linked Data Explorer as byte copies, each
guarded by a fingerprint file.

---

## Environment variables

Since v2026.12.2 the backend, Keycloak and Operaton URLs are not inlined in the
bundle: the build writes them into `dist/config.js`, which the app reads at
start-up (see [Local Development](local-development.md#environment-variables)).
`vite build` runs in production mode, so it loads `.env.production` — for both
environments — and the Build step overrides what differs per tier. Only the build
provenance is still inlined into the bundle.

| Variable | Set by | Value |
|---|---|---|
| `VITE_BACKEND_URL` → `backendUrl` | The Build step, per environment, overriding `.env.production` | `https://acc.backend.linkeddata.open-regels.nl` (ACC), `https://backend.linkeddata.open-regels.nl` (PROD) |
| `VITE_OPERATON_URL` → `operatonUrl` | ACC: the Build step, overriding `.env.production`. PROD: `.env.production` | `https://acc.operaton.open-regels.nl` (ACC), `https://operaton.open-regels.nl` (PROD), each tier's own engine since v2026.12.6 |
| `VITE_KEYCLOAK_URL` → `keycloakUrl` | ACC: the Build step, overriding `.env.production`. PROD: `.env.production` | `https://acc.keycloak.open-regels.nl` (ACC), `https://keycloak.open-regels.nl` (PROD); realm `ronl` and client `ttl-editor`, the defaults |
| `VITE_BUILD_SHA`, `VITE_BUILD_RUN` | The Build step, from `github.sha` and `github.run_number` | Build provenance shown in the Changelog tab, inlined in the bundle |

Until v2026.11.1 the ACC build set only `VITE_BACKEND_URL`, so it took `VITE_KEYCLOAK_URL`
from `.env.production` and sent its sign-in to the production Keycloak, which has no
client for it. The *Shipped configuration* step now catches that kind of mistake before
the deploy. Until v2026.12.6 the ACC build likewise took `VITE_OPERATON_URL` from
`.env.production`, so rules published from ACC named the production engine; rules
published earlier keep that address.

`.env.acceptance` exists but is loaded by nothing: only `--mode acceptance`
would read it, and no workflow passes that. Locally, `npm start` uses
`.env.development` (`localhost:3001` for the Linked Data Explorer backend,
`localhost:8081` for Operaton).

The build provenance is passed in rather than derived from git at build time,
so the build id has exactly one source. The release version identifies a
release, not a build of it: ACC and PROD can serve different builds of the same
version, and the SHA and run number tell them apart.

No TriplyDB credential is part of the build or of the browser. Publishing goes through the
Linked Data Explorer backend, which holds the TriplyDB base URL, account and token
(`TRIPLYDB_BASE_URL`, `TRIPLYDB_ACCOUNT`, `TRIPLYDB_API_TOKEN`); the editor keeps only the
chosen dataset name in `localStorage`.

Each environment's Keycloak `ttl-editor` client is registered by ronl-business-api's
`scripts/keycloak-add-lde-clients.sh` with one exact origin, so a pull request's preview
environment, on a host of its own, cannot sign in unless its origin is added to the client.
