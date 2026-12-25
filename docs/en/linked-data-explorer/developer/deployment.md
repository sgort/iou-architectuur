---
component: Linked Data Explorer
---

# Deployment

The Linked Data Explorer has seventeen GitHub Actions workflows. Eight deploy — one per deployable package per environment. The four ACC deploys start when a pull request is merged into `acc`; the four production deploys are called, in order, by a ninth, `promote-to-production.yml`, when a promotion is merged into `main`. No deploy waits for a human approval: the gates are the pull request rulesets and the checks each workflow runs. The remaining eight deploy nothing to our tiers — Semgrep and zizmor scan the code and the workflows themselves, `e2e.yml` runs the browser journeys on every pull request into `acc`, `images.yml` builds the container images and publishes them to GHCR, `sbom.yml` records the SBOM of each release, `dependency-audit.yml` audits both branches daily, `dependency-review.yml` gathers the evidence for the quarterly review of every direct dependency, and `dso-map-nightly.yml` checks the DSO map's nightly run.

---

## Workflow overview

| Workflow | Started by | Target |
|---|---|---|
| `azure-frontend-acc.yml` | push to `acc`, path-filtered; pull requests into `acc` | Azure Static Web Apps (ACC) |
| `azure-backend-acc.yml` | push to `acc`, path-filtered; pull requests into `acc` (build and test, no deploy); manual | Azure App Service (ACC) |
| `azure-ropa-site-acc.yml` | push to `acc`, path-filtered; pull requests into `acc` | Azure Static Web Apps — public ROPA site (ACC) |
| `azure-dso-map-site-acc.yml` | push to `acc`, path-filtered; pull requests into `acc` | Azure Static Web Apps — public [DSO quality map](dso-quality-map.md) (ACC) |
| `promote-to-production.yml` | push to `main`, no path filter; manual (`dry_run`) | Calls the four production workflows below, in order |
| `azure-backend-production.yml` | called by the promotion; manual | Azure App Service (production) |
| `azure-frontend-production.yml` | called by the promotion; pull requests into `main` (production preview) | Azure Static Web Apps (production) |
| `azure-ropa-site-prod.yml` | called by the promotion; pull requests into `main` (production preview) | Azure Static Web Apps — public ROPA site (production) |
| `azure-dso-map-site-prod.yml` | called by the promotion; pull requests into `main` (production preview) | Azure Static Web Apps — public DSO quality map (production) |
| `semgrep.yml` | every pull request; push to `acc` and `main` | — (Semgrep Code and Supply Chain, job `scan`) |
| `zizmor.yml` | every pull request; push to `acc` and `main` | — (supply-chain audit: jobs `audit`, and on pull requests `lockfile-review` and `lockfile-review-comment`) |
| `e2e.yml` | every pull request into `acc`, no path filter | — (the [browser journeys](testing.md#end-to-end-journeys), job `E2E`; the CPSV Editor's journeys against this backend, job `TTL editor journeys`; and the stack action's own check, job `Stack action (backend)`) |
| `images.yml` | every pull request and push to `acc` and `main` | GHCR — the [container images](#container-images-ghcr), published on a push only |
| `sbom.yml` | push to `main`; manual; pull requests touching the SBOM tooling or `docs/sbom/**` (the release pull request) | — (release SBOM) |
| `dependency-audit.yml` | daily at 05:17 UTC; manual; pull requests touching the audit | — (audits `acc` and `main`) |
| `dependency-review.yml` | quarterly, at 06:23 UTC on 2 January, April, July and October; manual; pull requests touching the review | — (opens the quarter's dependency review issue) |
| `dso-map-nightly.yml` | daily at 04:47 UTC, only when the variable `DSO_MAP_NIGHTLY_ENABLED` is `true`; manual | — (checks that the [nightly run](dso-quality-map.md#the-daily-check) stored new data; by hand, starts a run) |

The production backend job declares `environment: production`. Its only protection rule is a branch policy; it has **no required reviewer**. The reviewer was removed on 24 September 2026 ([#210](https://github.com/open-regels/linked-data-explorer/issues/210)): it gated the one production deploy that already carried the most automated checks, while both production site workflows deployed with no approval at all. What orders the production deploys now is the promotion itself — see [How a promotion reaches production](#how-a-promotion-reaches-production).

---

## Frontend deployment

The frontend builds to a static site on the Node version pinned in `.nvmrc` (24.23.0), which the workflows read with `node-version-file`:

```
merge into acc (ACC)   /   called by the promotion (production)
  npm ci
  lint, typecheck, unit tests
  npm run build:acc   (ACC)   /   npm run build:prod   (production)
  Shipped configuration   (runtime-config.mjs --check-dist)
  Azure Static Web Apps deployment action, uploading that build (skip_app_build)
```

The two build commands differ only in the `config.js` they write: `build:acc` takes the backend, Keycloak, CPSV Editor and Operaton addresses from `.env.acceptance`, `build:prod` from `.env.production`. Since v2026.12.5 the bundle itself names no tier; the app reads the addresses from `config.js` when it starts (see [Frontend — runtime configuration](frontend.md#runtime-configuration-configjs)).

**The *Shipped configuration* step checks what is about to ship** (since v2026.12.5). Between the build and the deploy, it runs the shared generator's `--check-dist` on `dist/` and fails the job, so nothing is deployed, when `dist/config.js` does not name this tier's backend, Keycloak, CPSV Editor and Operaton engine — a build made from the other tier's `.env` file, for example — or when `dist/assets/` contains any of the eight tier hostnames of the backend, Keycloak, the CPSV Editor or Operaton. The production workflow, which the promotion calls, runs the same step with production's addresses. Because the Changelog tab bundles `changelog.json` into `dist/assets/`, a changelog entry that names a tier hostname fails this step too, so release notes name the tier instead.

**ACC:** `https://acc.linkeddata.open-regels.nl`
**Production:** `https://linkeddata.open-regels.nl`

### `staticwebapp.config.json` is generated, not committed

The frontend's Static Web Apps configuration is written **at build time** by a Vite plugin, `packages/frontend/vite/cspPlugin.ts`, into the build output — where Azure Static Web Apps reads it. It carries a `Content-Security-Policy-Report-Only` header built from the build mode's `VITE_BACKEND_URL`, the backend `config.js` names, so ACC's policy names the ACC backend in `connect-src` and production's names production's, together with `Reporting-Endpoints`, `X-Content-Type-Options: nosniff` and `Referrer-Policy: strict-origin-when-cross-origin`. A missing or invalid API URL **fails the build** rather than producing a policy that points nowhere. Since v2026.11.2 the plugin also takes `VITE_KEYCLOAK_URL`: its origin joins `connect-src`, and the policy admits the silent session-check frame with `frame-src 'self'` plus that Keycloak, and `frame-ancestors 'self'` instead of `'none'`. An invalid Keycloak URL fails the build too.

Violations are reported to `POST /v1/csp-reports` on the same backend, which logs one line per violation — look for `[CSP] violation` in `az webapp log tail` — and stores nothing. The policy is report-only until those reports justify switching it to enforcing.

The two public sites do commit theirs: `packages/ropa-site/staticwebapp.config.json` and `packages/dso-map-site/public/staticwebapp.config.json`.

---

## Backend deployment

The backend builds TypeScript and runs on Azure App Service (Linux, `NODE|24-lts`), building and testing on the Node version pinned in `.nvmrc` (24.23.0). Both backend workflows run the same steps:

```
merge into acc (ACC)   /   called by the promotion (production)
  npm ci (backend package only)
  lint · lint the OpenAPI descriptions · typecheck · unit tests
  npm run build                        (tsc → dist/)
  prepare the deployment package       (dist/, the SHACL shapes, both OpenAPI documents, config/, deploy/build-info.json;
                                        on ACC also e2e-fixtures/)
  wake the deployment service          (scripts/wake-deploy-service.mjs, at most five minutes)
  Azure Web Apps deploy
  health check                         (HTTP 200 from /api/health, for up to ten minutes)
  verify v1 endpoints                  (build, shape layers, OpenAPI versions, native binding — see below)
  warn about TriplyDB endpoints        (scripts/triplydb-health-warnings.mjs; never fails the run)
  E2E fixtures in step                 (ACC only: scripts/wait-for-fixtures.mjs, at most five minutes)
```

**ACC:** `https://acc.backend.linkeddata.open-regels.nl`
**Production:** `https://backend.linkeddata.open-regels.nl`

**The OpenAPI descriptions gate the deploy.** `npm run lint:openapi` builds `openapi/openapi.json` from `openapi/openapi.yaml` and `openapi/openapi.v2.json` from `openapi/openapi.v2.yaml`, and lints both with Spectral against the NL API Design Rules 2.2.1 before anything is built. The packaging step copies both documents into `deploy/openapi/` and fails when either is missing or empty, so `/v1/openapi.json` and `/v2/openapi.json` cannot ship answering `500`.

**The deployment package carries its own provenance.** The workflow writes `deploy/build-info.json` — the commit SHA, the run number and the run id — into the artifact, and `/v1/health` reports it as a `build` block. `version` and the `API-Version` header still name the release.

**The SHACL shapes ship with the code.** `packages/backend/shapes` is copied into the deployment package; `tsc` emits only `dist/`, so without that copy the validator runs with no shape layers loaded. Until v2026.09.5 only the ACC workflow copied them.

**The DSO map's lists ship with it too** (v2026.12.0). `config/dso-map-activities.json` and `config/dso-authorities.json` are read at start-up, and the backend does not start without them. The packaging step fails when either is missing or empty.

**ACC's package carries the E2E fixtures** (v2026.12.3, [#414](https://github.com/open-regels/linked-data-explorer/pull/414)). The ACC workflow copies the repository's `e2e-fixtures/` into the package, where the backend reads it at runtime to keep ACC's engine in step with it ([Backend — the e2e-fixtures sync](backend.md#the-e2e-fixtures-sync-acc)). `e2e-fixtures/**` is among the ACC workflow's path filters, so a merge that changes only a fixture redeploys the backend, and that redeploy is what puts the changed fixture on ACC's engine. A bundle that is not in `e2e-fixtures/` remains a manual deploy from the Modeler. All twelve RIP phases are among the fixtures. The production package does not carry the fixtures.

**The deployment service is woken first** (v2026.12.1, [#395](https://github.com/open-regels/linked-data-explorer/pull/395)). App Service puts its deployment service to sleep when it is not used. Starting it can take about 50 seconds, and the upload is cut off after a minute: on 4 December 2026 two deploys to acceptance in a row failed with a `503` that way. `scripts/wake-deploy-service.mjs` asks it something harmless, with the deploy's own publish profile, until it answers quickly, for at most five minutes. It never fails the run: when the service does not wake up, the deploy step is the one to fail.

---

## Environment variables (Azure App Service)

Set through the Azure CLI or the Azure portal. **None of these values is recorded in the repository** — there is no infrastructure-as-code for App Service settings, so the portal is the only place the deployed values exist.

**ACC:**

```bash
az webapp config appsettings set \
  --name ronl-linkeddata-backend-acc \
  --resource-group RONL-Preproduction \
  --settings \
    NODE_ENV=acceptance \
    DEPLOYMENT_ENV=acc \
    PORT=8080 \
    CORS_ORIGIN="…" \
    TRIPLYDB_ENDPOINT="https://api.open-regels.triply.cc/..." \
    OPERATON_BASE_URL="https://acc.operaton.open-regels.nl/engine-rest" \
    OPERATON_USERNAME="…" \
    OPERATON_PASSWORD="…" \
    KEYCLOAK_URL="https://acc.keycloak.open-regels.nl" \
    TEST_DEPLOY_ENABLED=true \
    E2E_FIXTURES_SYNC="https://acc.operaton.open-regels.nl/engine-rest" \
    TRIPLYDB_ACCOUNT="…" \
    TRIPLYDB_API_TOKEN="…" \
    LOG_LEVEL=info
```

**Production:**

```bash
az webapp config appsettings set \
  --name ronl-linkeddata-backend-prod \
  --resource-group RONL-Production \
  --settings \
    NODE_ENV=production \
    DEPLOYMENT_ENV=prod \
    PORT=8080 \
    CORS_ORIGIN="…" \
    TRIPLYDB_ENDPOINT="https://api.open-regels.triply.cc/..." \
    OPERATON_BASE_URL="https://operaton.open-regels.nl/engine-rest" \
    OPERATON_USERNAME="…" \
    OPERATON_PASSWORD="…" \
    KEYCLOAK_URL="https://keycloak.open-regels.nl" \
    TRIPLYDB_ACCOUNT="…" \
    TRIPLYDB_API_TOKEN="…" \
    LOG_LEVEL=info
```

Production leaves `TEST_DEPLOY_ENABLED` unset, so it has no anonymous test deploys, and `E2E_FIXTURES_SYNC` unset, so its engine is never synced with the E2E fixtures. Since 25 December 2026 ACC deploys to an Operaton engine of its own, so the E2E fixtures and test deploys no longer land on production's engine ([ronl-business-api#547](https://github.com/open-regels/ronl-business-api/issues/547)).

`SCM_DO_BUILD_DURING_DEPLOYMENT=false` must be set on both App Service instances — the build happens in GitHub Actions, not on Azure.

| Variable | Default | Notes |
|---|---|---|
| `DEPLOYMENT_ENV` | falls back to `NODE_ENV` | The tier `/v1/health` and the root page report: `acc` or `prod`. |
| `CORS_ORIGIN` | `http://localhost:3000` | Comma-separated allowlist. **An update replaces the whole value** — see below. |
| `OPERATON_USERNAME` / `OPERATON_PASSWORD` | unset | The engine login, sent as basic auth by every call to Operaton (since v2026.11.1). **Required on ACC and production**: when the tier (`DEPLOYMENT_ENV`, else `NODE_ENV`) reads ACC or PROD, the backend refuses to start without both. Processes deploy only through this client, so Operaton credentials never come from a request. `OPERATON_API_KEY` is removed. |
| `KEYCLOAK_URL` | `http://localhost:8080`, but none when the tier is ACC or PROD | The Keycloak serving realm `ronl`, whose tokens the write routes accept (since v2026.11.2). **Required on ACC and production**: the backend refuses to start without it. ACC's Keycloak is `https://acc.keycloak.open-regels.nl`, production's `https://keycloak.open-regels.nl`. |
| `KEYCLOAK_REALM` | `ronl` | The realm. |
| `AUTH_CLIENTS` | `linked-data-explorer,ttl-editor,lde-e2e`; `linked-data-explorer,ttl-editor` when the tier is PROD | Clients whose tokens are accepted, matched against the token's `azp`. Production has no `lde-e2e` client, so its default leaves it out (since v2026.11.3); the variable can stay unset there. |
| `TEST_DEPLOY_ENABLED` | off | Anonymous test deploys to tenant `TestOnly`. Enabled only by the exact value `true`; meant for localhost and ACC, and left unset on production. |
| `TRIPLYDB_ENDPOINT` | the DMN-discovery endpoint of `TRIPLYDB_BASE_URL` and `TRIPLYDB_ACCOUNT` | The default SPARQL endpoint. **Optional** since v2026.12.5: the backend refuses to start only when neither it nor `TRIPLYDB_ACCOUNT` is set. ACC and production set both. |
| `TRIPLYDB_BASE_URL` | `https://api.open-regels.triply.cc` | The TriplyDB the editors publish to (since v2026.11.2) and, since v2026.12.5, read from: the [read target](backend.md#read-target-v2026125), the asset lookups and the logo lookups use it. Must be `https:` on a host in `TRIPLYDB_ALLOWED_HOSTS`; a trailing slash is dropped. With account and token set, a refused value is named at startup in the warning *Publishing is off: TRIPLYDB_BASE_URL is refused*, and publishing answers `503`. |
| `TRIPLYDB_ACCOUNT` / `TRIPLYDB_API_TOKEN` | unset | The account, for reading and publishing, and the token, for publishing only and held only by the backend. Without both, the backend still starts and the publishing routes answer `503`; without the account, `GET /v1/triplydb/read-target` answers `503` too, and the explorer offers no TriplyDB presets. Set `TRIPLYDB_BASE_URL` and `TRIPLYDB_ACCOUNT` together with `TRIPLYDB_ALLOWED_HOSTS`. |
| `TRIPLYDB_ALLOWED_HOSTS` | `api.open-regels.triply.cc` | Hosts `TRIPLYDB_BASE_URL` may name; the URL must also be `https:`. |
| `PUBLIC_URL` | unset | Where the backend is reached from outside, for the `servers` of `/v1/openapi.json` and `/v2/openapi.json` (since v2026.12.6). Unset, each document names the request's own `Host` and `X-Forwarded-Proto`, which is what ACC and production use. An `http` or `https` origin without path, query or fragment; any other value stops the backend at start-up. |
| `E2E_FIXTURES_SYNC` | empty, which is off | The engine the backend keeps in step with `e2e-fixtures/` (since v2026.12.3). **Set on ACC only**, to the value of `OPERATON_BASE_URL`: the sync runs only when the two name the same engine, and on a mismatch it deploys nothing and `/v1/health` reports `e2eFixtures.state` `failed`. With it unset the ACC deploy fails at *E2E fixtures in step*. |
| `E2E_FIXTURES_ROOT` | `<package root>/e2e-fixtures`, else the repository's `e2e-fixtures/` | Where the sync reads the fixtures. Not needed on ACC, whose package carries them. |
| `DSO_MAP_NIGHTLY_UTC` | empty, which is off | When the backend starts the DSO map's nightly run, `HH:MM` in UTC (since v2026.12.1). `01:17` on production; **leave it empty on ACC**. Needs *Always On*. The other `DSO_MAP_*` settings are on [DSO Quality Map](dso-quality-map.md#settings). |
| `ALLOW_LOCAL_ENDPOINTS` | off | Admits `http:` and local addresses as caller-supplied endpoints. **For local development only**; enabled only by the exact value `true`, and never set on ACC or production. |

!!! danger "`CORS_ORIGIN` replaces, it does not append"
    `az webapp config appsettings set --settings CORS_ORIGIN=…` overwrites the entire list. Retyping it from memory, or running an example with `…` left in, silently drops every origin you did not name — with no error, and no test that would notice. Read the current value first and append to it:

    ```bash
    CUR=$(az webapp config appsettings list -g <rg> -n <app> \
          --query "[?name=='CORS_ORIGIN'].value" -o tsv)
    az webapp config appsettings set -g <rg> -n <app> \
      --settings CORS_ORIGIN="$CUR,https://new.origin.example"
    ```

    The two tiers deliberately allow different origins. Probed on 19 September 2026, production allows its own two frontends — `linkeddata.open-regels.nl` and `cpsv.open-regels.nl` — and nothing else. Acceptance allows `acc.linkeddata.open-regels.nl`, `acc.cpsv.open-regels.nl` and both documentation tiers, `iou-architectuur.open-regels.nl` and `acc.iou-architectuur.open-regels.nl`, which is what lets the [API Specification](../reference/api-specification.md) page send test requests to acceptance and never to production. A disallowed origin gets an ordinary response with no `Access-Control-Allow-Origin` header, which the browser then refuses.

---

## Container images (GHCR)

Since v2026.12.6 every push to `acc` and `main` also publishes two container images, built by `.github/workflows/images.yml` ([#452](https://github.com/open-regels/linked-data-explorer/pull/452)):

- `ghcr.io/open-regels/lde-backend` — the backend API, carrying what the Azure deployment package carries: the compiled backend, the SHACL shapes, `config/`, both OpenAPI documents and the build info. Its health check calls [`GET /v1/health/ready`](backend.md#health).
- `ghcr.io/open-regels/lde-frontend` — the explorer, served by a small Node server, `scripts/serve.mjs`, which writes `config.js` at start-up from `BACKEND_URL`, `KEYCLOAK_URL`, `KEYCLOAK_REALM`, `KEYCLOAK_CLIENT_ID`, `CPSV_EDITOR_URL` and `OPERATON_URL` and sends the [Content-Security-Policy](frontend.md#content-security-policy) with those origins. A missing or malformed setting stops the container and names the setting. `OPERATON_URL` is required from v2026.12.8: an image started without it stops and names the setting, so set it before moving a pin to that version.

Both run as a non-root user and listen on port 8080. Neither holds a secret or one of our tier hostnames: every setting arrives through the environment at start-up, and the backend's build fails on any tier hostname in what it ships.

**They are for organisations that run the Linked Data Explorer themselves.** Our own tiers still deploy to Azure, through the workflows above; the images change nothing there.

**When they are built and published.** The workflow builds both images on every pull request and every push to `acc` or `main`, runs the server's and the tag rules' tests, and smoke-tests each image: the backend is started with a Postgres beside it and checked for readiness, build and version, DMN validation and the OpenAPI servers. Only a push to `acc` or `main` publishes. The tags are the same for both images:

| Tag | When |
|---|---|
| `sha-<commit>` | each published commit; with quick successive pushes an intermediate commit may be skipped |
| `acc` | a push to `acc`; always ends on the branch head |
| `stable` | a push to `main`; always ends on the branch head |
| `<version>` | a push to `main`, the root `package.json` version, only when that tag does not exist yet; a version tag never moves |

**Each image carries an SBOM and a signed build-provenance attestation**, and the packages are public, so they can be pulled without credentials. Verify an image by its digest:

```bash
gh attestation verify oci://ghcr.io/open-regels/lde-backend@sha256:<digest> --owner open-regels
gh attestation verify oci://ghcr.io/open-regels/lde-frontend@sha256:<digest> --owner open-regels
```

If a publish on `main` fails after the version tag was pushed, a re-run does not move or re-attest that tag: publish a new version instead.

**Running them.** The repository's compose stack, [`deploy/compose/`](https://github.com/open-regels/linked-data-explorer/tree/main/deploy/compose), runs the Linked Data Explorer and the CPSV Editor from these images behind Caddy and, with the opt-in profile `rba` ([#488](https://github.com/open-regels/linked-data-explorer/pull/488)), the RONL Business API's two images as well; [`docs/organisation-guide.md`](https://github.com/open-regels/linked-data-explorer/blob/main/docs/organisation-guide.md) explains the settings, sign-in, users and roles, tenants, a first process, HTTPS on a server and upgrading ([#453](https://github.com/open-regels/linked-data-explorer/pull/453)). On this site, [Run IOU Yourself](../../run-iou-yourself/index.md) is the guide for organisations.

---

## Branch strategy

```
feature/xyz  →  acc  →  main
                 ↓         ↓
               ACC       production
             (each deploy  (one promotion: backend first,
              on its own)   then the three sites)
```

All changes go to `acc` first, through a pull request. After acceptance testing, `acc` is promoted to `main` through a pull request, and merging it starts the promotion described below. Both branches change only through a pull request; the rulesets that enforce it are listed under [The rulesets](#the-rulesets).

---

## How a promotion reaches production

`promote-to-production.yml` is the only workflow a push to `main` starts that deploys anything. (Semgrep, zizmor and `sbom.yml` run on the same push; none of them deploys.) It calls the four production deploys as reusable workflows, in this order:

```
changes ──▶ backend ──┬──▶ frontend
                      ├──▶ ropa-site
                      └──▶ dso-map-site
```

Until [#210](https://github.com/open-regels/linked-data-explorer/issues/210) each production workflow started itself on a push to `main`, with its own path filter, and the three raced: on the v2026.09.6 promotion the ROPA site finished deploying before the backend had started building.

**Its trigger has no path filter, on purpose.** The workflow is what decides which deploys a promotion needs, so it has to start on every push to `main` — a filter would mean the decision never ran. It can also be dispatched by hand, with a `dry_run` input that **defaults to true**: a dry run reports which deploys would be needed and stops before deploying anything.

**The `changes` job decides.** It first runs `scripts/promotion-targets.test.mjs`, then feeds `git diff --name-only --no-renames` over the pushed commit range to `scripts/promotion-targets.mjs`, which answers `backend`, `frontend`, `ropa_site` and `dso_map_site` with `true` or `false`. `--no-renames` makes a moved file count under both its old and its new name, as GitHub's own path filters do. When the range cannot be read — a manual dispatch, a first push or force-push, or a `before` commit the clone does not have — it runs the script with `--all` and deploys everything. A failure of the `changes` job itself also deploys everything: each deploy runs when `changes` did not succeed, as well as when it said `true`.

**The backend goes first, and alone.** The three sites wait for it, then run in parallel. Each site deploys only when the backend's result is `success` or `skipped` — a positive list, so a cancelled backend stops them too — and its own target is needed. A failed backend stops all three.

**The path rules live in one place.** `scripts/promotion-targets.mjs` holds the four patterns. The backend's, the frontend's and the DSO map site's include the root `package.json`, `package-lock.json` and `.nvmrc`; the ROPA site's does not. Changes to the ACC workflows or to the promotion workflow itself deploy nothing. The three production site workflows still carry their own paths on their `pull_request` trigger, and the test's drift guard fails when those lists and the script's patterns stop agreeing.

### The production preview on a promotion pull request

The frontend, ROPA site and DSO map site production workflows keep a `pull_request` trigger on `main`. A promotion pull request therefore builds a preview of the **production** site from `acc`, so the real thing can be looked at before anything is promoted. That preview is not part of the promotion sequence: a different trigger, a different concurrency group, and it runs before the promotion exists.

It was kept deliberately (commit `e14a79a`), with its costs recorded:

- a public URL on the production resource, serving unreleased code, for as long as the pull request is open;
- an environment slot on the production Static Web App;
- teardown depends on `close_pull_request_job`, and GitHub does not run `pull_request` workflows while a pull request has a merge conflict — closing included — so a conflicted pull request that is closed can leave its preview behind.

The **backend is excluded on purpose**: a preview site is a page to look at, while a preview backend on production would be a second live API against production data.

The site jobs are named **Build and Deploy Production Frontend**, **Build and Deploy Production ROPA Site** and **Build and Deploy Production DSO Map Site**, distinct from the ACC jobs, because required checks are matched by job name.

### The rulesets

| Ruleset | Branch | Pull request | Required checks |
|---|---|---|---|
| `acc supply-chain gate` | `acc` | required, 0 approvals, merge commits only | `audit`, `scan`, `deploy`, `Build and Deploy Frontend`, `Build and Deploy ROPA Site`, `lockfile-review`, `Build and Deploy DSO Map Site`, `E2E`, `TTL editor journeys` |
| `main promotion gate` | `main` | required, 0 approvals, merge commits only | `audit`, `scan` |

Both also block deleting the branch and non-fast-forward pushes.

The map site's ACC build, `Build and Deploy DSO Map Site`, is required (read on 8 December 2026), so a pull request that breaks the map site's lint, types, tests or build cannot be merged into `acc`. A pull request that does not touch the map reports the check as skipped, which passes.

`E2E`, the browser journeys of `e2e.yml`, was added on 14 December 2026, as `E2E (signed out)`, and renamed `E2E` on 15 December when the journeys began to sign in; `SECURITY-PIPELINE.md` records both. It runs on every pull request into `acc` with no path filter, so it cannot go missing there. `TTL editor journeys`, from the same workflow, was added on 17 December 2026 ([#460](https://github.com/open-regels/linked-data-explorer/issues/460)): it runs the CPSV Editor's journeys against the backend of the pull request, so a backend change that breaks the editor cannot be merged. The workflow's third job, `Stack action (backend)`, is not required. `acc` requires nine checks (read on 19 December 2026). Neither ruleset has a bypass actor, administrators included; if the editor's journeys turn out flaky, `SECURITY-PIPELINE.md` says the check comes off the ruleset, not that somebody merges past it.

### Supporting workflows

- **`sbom.yml`** runs on every push to `main`. It first runs the generator's own test, `node scripts/write-sbom.test.mjs`, then its checks, and only then generates. On the push, `--verify-release` checks that the committed `docs/sbom/` file for the released version exists, failing when it is missing and warning when it has drifted. On a pull request it runs the strict `--check` instead. The committed file must describe exactly what the lockfile gives: every component and the dependency graph. The fields that change while the content does not (`serialNumber`, `metadata.timestamp`, and since v2026.11.3 `metadata.tools`, the npm that wrote it) are left out of the comparison, so a release SBOM written with another npm than CI's passes ([#299](https://github.com/open-regels/linked-data-explorer/issues/299)). The check runs only when the pull request changes this version's SBOM file, which is the release bump ([#255](https://github.com/open-regels/linked-data-explorer/issues/255)); on any other pull request the committed file belongs to an earlier release and the check is skipped. Both checks run **before** the generate step, because that step writes the same `docs/sbom/` file in the workspace, and a check after it compares a fresh generation with itself and cannot fail ([#274](https://github.com/open-regels/linked-data-explorer/issues/274)). The workflow then uploads the SBOM as an artifact kept for 90 days. The committed copy is the durable one.
- **What the SBOM lists.** `scripts/write-sbom.mjs` writes a CycloneDX document of the production dependencies, from the lockfile alone (`--package-lock-only`, no install). The production set is read from the lockfile — every package it does not mark `dev`, `devOptional` included, plus the workspace packages — and not from `npm sbom --omit=dev`, whose filter left `react`, `react-dom`, `scheduler` and dozens of other production packages out of this repository's SBOM ([#297](https://github.com/open-regels/linked-data-explorer/pull/297)). A production package that npm does not list stops the generation instead of writing an incomplete document.
- **`dependency-audit.yml`** runs daily at 05:17 UTC and audits both `acc` and `main`. A high or critical advisory in production dependencies fails it and opens — or updates — a tracking issue, which it closes once the audit is clean.
- **zizmor's lockfile step.** `zizmor.yml` runs `npm ci --dry-run --ignore-scripts`, so a `package-lock.json` that no longer matches `package.json` fails under its own name rather than inside a later install.
- **Registry signatures.** The `audit` job runs `npm run audit:signatures` (`scripts/audit-signatures.sh`) after its `npm ci`: `npm audit signatures` checks the registry signature of every installed package, and the provenance attestation of those that have one ([#249](https://github.com/open-regels/linked-data-explorer/issues/249)). An invalid or missing signature fails it, and so does a registry gap — an advertised attestation that returns `404`, after which npm checks nothing further. A package without an attestation passes. It runs here, in a required job on every pull request, rather than in the daily audit, because a signature can change only when `package-lock.json` does.
- **The RIP phase-model check.** The `audit` job also runs `npm run check-rip-bpmn`, so the RIP BPMN copies and fingerprints are checked in the required job, not only in the pre-push hook.
- **`lockfile-review`.** On every pull request, `zizmor.yml` first runs the tests of its scripts — `scripts/lockfile-diff.test.mjs`, `scripts/dependency-gate.test.mjs`, `scripts/check-lockfile-complete.test.mjs` and `node --test scripts/check-regular-files.test.mjs` — and checks that `dependency-register.json` parses (`node scripts/dependency-gate.mjs --check-register`). Two more steps follow: the root `package-lock.json` must be the only npm lockfile in git, with no second lockfile and no `npm-shrinkwrap.json`, and every reviewed file — `package-lock.json`, `lockfile-review.json`, `dependency-register.json`, the root `package.json` and each `packages/*/package.json` — must be a regular file, not a symbolic link (`scripts/check-regular-files.sh`). All of this runs even when nothing it compares changed, so a broken register fails the check at once. Only then, when `package-lock.json` or any `package.json` differs from the base branch's, does it compare the lockfile with the base's, using `scripts/lockfile-diff.mjs` with `--manifest package.json` and the policy in `lockfile-review.json`. The report says what moved — new packages, origins, downgrades, licences, install scripts. The job fails on an entry whose address is not the npm registry's own tarball of its name and version, or that has no integrity hash (a package inside another's tarball, listed in its `bundleDependencies`, excepted; its version still gets the cooldown); on another address, hash or `bundleDependencies` for a version that was already there, or a hash or `bundleDependencies` of a new version that differs from what the registry publishes; on a link to anything but a directory of this repository that the lockfile describes; on dependencies in a `package.json` that differ from the lockfile's copy, each workspace compared with its own `package.json`, which decides what is direct; and on a lockfile, `package.json` or register it cannot read. New aliases and new links are listed for the reviewer and do not fail the check. With the lockfile and every `package.json` unchanged the job passes at that point, which is what lets it be a required check on `acc`. `lockfile-review-comment` posts one combined report on a pull request from this repository; when the check stopped before the comparison, the comment says *The lockfile review could not run — the check fails* and links to the job log, and when nothing it compares changed, it only updates an earlier comment.
- **The dependency gate**, since v2026.11.4 ([#368](https://github.com/open-regels/linked-data-explorer/pull/368)). `scripts/dependency-gate.mjs` runs in the same job, so it needed no ruleset change. It replaces the checklist the report used to give each new direct dependency. It blocks in two cases:
    - **A direct dependency new to a manifest**, in any of `dependencies`, `devDependencies`, `optionalDependencies` and `peerDependencies`, blocks until `dependency-register.json` holds an entry for it. The entry needs a verdict for each of the six criteria in `docs/dependency-criteria.md`, the version assessed, and an outcome, keep or replace. The gate checks the entry against the npm registry, the GitHub API and the lockfile. A criterion may not be said to hold where the evidence says it does not. An unmet criterion and `needed` need a reason of at least 40 characters, and two reasons may not be identical. The assessed major must be the one locked, and a cited issue must be open. A deprecated package or an archived repository fails unless the outcome is replace. An entry may instead be an override that cites an open issue, which passes and is reported as still to be assessed; so is a new dependency that a Renovate security pull request brings in with no entry.
    - **A package version the lockfile adds or changes** blocks while it is younger than `minReleaseAgeDays` (14) in `lockfile-review.json`, whatever wrote the lockfile. Two exceptions pass, and the report lists both under *Cooldown exceptions*. One is a committed `cooldownOverrides` entry citing an open issue. The other is a Renovate security pull request: the author is `renovate[bot]`, and the GitHub API shows `renovate[bot]` adding the `security` label. The gate polls the labels for up to 60 seconds. `zizmor.yml` deliberately runs only on the default `pull_request` types. A run on `labeled` would put two runs on one commit, and the cancelled one would leave a required check red.

    The job's token is read-only, with `contents: read`, `issues: read` and `pull-requests: read`. The gate exits 2, and the check fails, when its input, the register, the registry or the API cannot be used. `SECURITY-PIPELINE.md` names one limit: the job runs the pull request's own copy of the gate, and the rulesets require no approvals, so a pull request could weaken the gate by editing it. That shows in the diff.
- **`dependency-review.yml`** runs once a quarter, and can be started by hand. It runs `node scripts/dependency-review.test.mjs`, then `scripts/dependency-review.mjs`, which reads every direct dependency from `package-lock.json` and asks the npm registry and the GitHub API whether each still meets the same criteria — a release in the last 12 months, not deprecated, repository not archived, and the rest. It writes the evidence to the job summary and opens the quarter's review issue, or adds the fresh evidence as a comment when that issue exists, where a person records keep, replace or accept. Since v2026.11.4 it also lists what the dependency register still holds open — overrides, replace outcomes with their follow-up issue, and cooldown overrides — and the Renovate security pull requests merged in the previous quarter, the cooldown's exceptions. A finding does not fail the run. On a pull request that touches the workflow, `dependency-review.mjs`, `lockfile-diff.mjs`, `dependency-gate.mjs` or `dependency-register.json`, the review runs and the issue step is skipped.

### A promotion, as it ran

The v2026.09.8 promotion — run [36255107973](https://github.com/open-regels/linked-data-explorer/actions/runs/36255107973), at `4148c9a` on 26 September 2026 — is the sequence working as designed. The `changes` job printed `PASS: 24 checks` for the decision script's test, read 16 changed files, and answered `backend=true`, `frontend=true`, `ropa_site=false`. The backend deployed first (16:20–16:24 UTC), the frontend deployed once it had succeeded (16:24–16:27 UTC), and the ROPA site was skipped.

---

## Post-deployment verification

### What the workflows check

The backend workflows do not stop at a health check, because the health check passes against the **previous** build too — Azure keeps it answering while it starts the new one. After the deploy, *Verify v1 endpoints* asserts, in both the ACC and the production workflow:

- **`build.sha` equals the commit this run deployed** — so a deploy that left the old artifact serving fails instead of passing. `/v1/health` is read every fifteen seconds against a **ten-minute deadline** (since v2026.12.3, [#357](https://github.com/open-regels/linked-data-explorer/issues/357)). Each attempt logs which of the two it is waiting on: no readable answer, a restart in progress, or the previous build, which Azure has not swapped out yet. At the deadline the previous `build.sha` fails as *the deploy did not take effect*, and no answer as *the new build did not come up*. The deadline replaced a count of 12 attempts, about four minutes: on the v2026.11.3 promotion the old build answered for 40 seconds and the app was then silent for about three and a half minutes, the check gave up just before the new build answered, and because the backend job failed, the frontend was skipped and production was left half-promoted.
- **`shacl.complete` is `true`** — every SHACL shape layer loaded. Read in the same loop.
- **`/v1/openapi.json` and `/v2/openapi.json` describe the running release** — the `info.version` of each equals the `version` `/v1/health` reports, retried up to five times.
- **The libxmljs2 native binding loads on the deployed app.** The step posts a small DMN to `POST /v1/dmns/validate` and fails only when the base layer reports a native-load error — a message matching `NODE_MODULE_VERSION` or `was compiled against` — never because the DMN is invalid. The packaging step already proves the binding loads on the runner; this proves it on the host, where on 23 September 2026 a stale `.node` file broke DMN validation for every user while health, `build.sha` and the shape layers all reported fine.

The *Health check* step before it, which waits for an HTTP `200` from `/api/health`, has the same ten minutes; it passes against either build.

**A TriplyDB outage no longer fails a deploy** (since v2026.12.6). `/v1/health` answers `200` with `status: degraded` when only TriplyDB is down, and `503` only when Operaton is (see [Backend — Health](backend.md#health)). So the health check passes when TriplyDB is down and still fails when Operaton is. After *Verify v1 endpoints*, a step *Warn about TriplyDB endpoints that are down* runs `scripts/triplydb-health-warnings.mjs` against the tier's `/v1/health` and raises a warning, with a line in the job summary, for each endpoint it reports down, naming its dataset and URL. It runs with `continue-on-error`, so it never fails the run.

Each failed attempt logs the values it read. **Every assertion runs.** Since v2026.09.7 a failed check sets `checks_failed` and the step fails at the end, naming each failure, instead of exiting at the first one — on the v2026.09.6 promotion the version comparison failed first, and the native-binding check below it never ran.

### E2E fixtures in step (ACC)

The ACC workflow ends with one more step, **E2E fixtures in step** (since v2026.12.3, [#414](https://github.com/open-regels/linked-data-explorer/pull/414)). It runs `node scripts/wait-for-fixtures.mjs` with ACC's `/v1/health` and the commit the run deployed, and polls every fifteen seconds. Only an answer whose `build.sha` is that commit counts, since the previous build keeps answering while Azure starts the new one. It passes when `e2eFixtures.state` is `in-sync` with a `checkedAt`, and fails the run:

- when the state is `failed`, printing the `problems` lines;
- when the state is `off`, because `E2E_FIXTURES_SYNC` is not set on the ACC App Service and ACC's engine would drift unnoticed;
- when the first check has not finished within five minutes, or the deployed build never answered.

### Release checklist

At each release, once both environments are deployed, run these against ACC and production. Each row says what passing looks like.

| Check | Request | Passes when |
|---|---|---|
| Backend health | `GET /v1/health` | `status: healthy`, the release `version`, and a `build` label naming the deployed commit |
| E2E fixtures | `GET /v1/health` | `e2eFixtures.state` is `in-sync` on ACC and `off` on production |
| TriplyDB endpoints | `GET /v1/health` | every entry in `services.triplydb.endpoints` is `up` |
| Read target | `GET /v1/triplydb/read-target` | `200`, with the base URL, the account and the `dmnDiscovery`, `ronl` and `facts` endpoints |
| OpenAPI description | `GET /v1/openapi.json` | `info.version` is the release; the path count matches the release notes |
| v2 OpenAPI description | `GET /v2/openapi.json` | `info.version` is the release |
| v1 norms deprecation | `GET /v1/norms` | `Deprecation: @1793491200`, `Sunset: Wed, 01 Nov 2028 00:00:00 GMT` and `Link: </v2/norms>; rel="successor-version"` headers |
| Outbound guard | `GET /v1/dmns?endpoint=https://169.254.169.254/latest/meta-data/` | `400`, `application/problem+json`, `code: INVALID_INPUT` — an internal address is refused before any request is made |
| Malformed body | `POST /v1/dmns/validate` with the body `{"bad` | `400`, `application/problem+json`, `code: MALFORMED_BODY` |
| CSP collector | `POST /v1/csp-reports`, `Content-Type: application/csp-report` | `204` |
| Frontend policy | response headers of the frontend root | `Content-Security-Policy-Report-Only` present, with `connect-src 'self'`, **that environment's** backend and its Keycloak, and `frame-src 'self'` with the same Keycloak |
| Frontend headers | the same response | `Reporting-Endpoints`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin` |
| DSO paging | `POST /v1/dso/activiteiten/oin?env=prod` with the OIN of Provincie Zuid-Holland, `00000001002306608000` | every page combined — the item count equals `page.totalElements` |
| SPARQL through the backend | `POST /v1/triplydb/query`, `ASK { ?s ?p ?o }` against the RONL endpoint | `{"boolean": true}` |
| Public ROPA | `GET /v1/ropa/public`, and the public ROPA site | `200` for both |
| DSO map | `GET /v1/dso/map/public/activities`, and the DSO map site | `200` for both; on production `datum` is today or yesterday |
| Asset status | `GET /v1/assets/forms` | no form without a `status` |
| Writes closed | `POST /v1/dmns/drd/deploy` without a token | `401`, `application/problem+json`, `code: UNAUTHENTICATED` |
| Test deploys | `GET /v1/dmns/deploy/options` | `testDeploy.enabled` is `true` on ACC and `false` on production |

The CSP collector check sends one synthetic report, which the backend logs as a violation; give it a `document-uri` that says it is a probe, so the log line cannot be mistaken for a real one.

### v2026.09.5 — measured 19 September 2026, 12:44 UTC

| Check | ACC | Production |
|---|---|---|
| Backend health | healthy · 2026.09.5 · `build 379cbab · #193` | healthy · 2026.09.5 · `build ec4792f · #19` |
| OpenAPI description | 2026.09.5 · 63 paths | 2026.09.5 · 63 paths |
| Outbound guard | `400` problem+json `INVALID_INPUT` | `400` problem+json `INVALID_INPUT` |
| Malformed body | `400` problem+json `MALFORMED_BODY` | `400` problem+json `MALFORMED_BODY` |
| CSP collector | `204` | `204` |
| Frontend policy | report-only · `connect-src 'self' https://acc.backend.linkeddata.open-regels.nl` | report-only · `connect-src 'self' https://backend.linkeddata.open-regels.nl` |
| Frontend headers | present | present |
| DSO paging, Zuid-Holland | 516 of 516 | 516 of 516 |
| SPARQL through the backend | `true` | `true` |
| Public ROPA — endpoint · site | `200` · `200` (`acc.ropa.open-regels.nl`) | `200` · `200` (`ropa.open-regels.nl`) |
| Asset status | 253 forms, none without a status | 42 forms, none without a status |

The asset-status row checks the **outcome** of the v2026.09.5 migration that made `form_schemas.status` and `document_templates.status` `NOT NULL`. The migration itself runs at start-up and cannot be observed from outside; that no row lacks a status can.

v2026.09.5 was also the release that put the outbound guard ([#142](https://github.com/open-regels/linked-data-explorer/issues/142)) into production. Before it, the production backend would request any host a caller named.

### v2026.09.8 — the production verify step, 26 September 2026

The release checklist above was not run by hand for v2026.09.8. What is on record is the production backend's own *Verify v1 endpoints* step in the promotion run [36255107973](https://github.com/open-regels/linked-data-explorer/actions/runs/36255107973), at `4148c9a`:

| Check | Production |
|---|---|
| Running build | `4148c9a` on the fifth read — the first four, 16:23:19 to 16:24:07 UTC, still returned the previous build, `99e29f9`, with every shape layer loaded |
| SHACL shape layers | all loaded |
| OpenAPI description | `info.version` 2026.09.8, equal to `/v1/health` |
| Native binding | libxmljs2 loads on the deployed app |

The first four reads are the stale window the three-minute loop exists for: the previous build kept answering, and a check that stopped at the health endpoint would have passed against it.
