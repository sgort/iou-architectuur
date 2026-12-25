---
component: Linked Data Explorer
---

# Local Development

This guide sets up the Linked Data Explorer on a workstation: the frontend, the backend, and the two containers the backend needs from the RONL Business API stack. The frontend sends every SPARQL and Operaton call through the backend, so both run at the same time.

---

## Prerequisites

| Requirement | Why |
|---|---|
| **Node.js 24.23.0** | The version `.nvmrc` names, and the one CI builds and tests on. `package.json` requires `>=24.22.1`, at the root and in `packages/backend`. |
| **npm 11.10 or newer** (recommended) | `.npmrc` sets `min-release-age=14`, a 14-day cooldown on newly published versions. Older npm ignores the setting without a warning, so `scripts/check-deps.sh` warns at every dev-server start and push when npm is older than 11.10. |
| **bash on `PATH`** | The root scripts run `bash scripts/check-deps.sh`, and the backend's `dev` script runs `bash scripts/check-docker.sh`. |
| **Docker** | The backend's Docker check calls `docker info` and `docker inspect` from that bash. |
| **Git** | |
| **The RONL Business API stack** | Its `postgres` and `operaton` services, as the containers `ronl-postgres` and `ronl-operaton`. |

!!! note "Selecting the Node version with nvm"
    nvm on macOS and Linux (nvm-sh) reads `.nvmrc`: run `nvm install` and `nvm use` in
    the repository. **nvm-windows does not** — a bare `nvm use` stops with
    `expected "<version> ..."` — so pass it the file's contents:

    ```powershell
    nvm install (Get-Content .nvmrc)   # PowerShell
    nvm use (Get-Content .nvmrc)
    ```

    ```bash
    nvm install "$(cat .nvmrc)"        # Git Bash
    nvm use "$(cat .nvmrc)"
    ```

    Then check `node -v`. If it still prints another version after `nvm use` reported
    success, a standalone Node.js install comes earlier on `PATH` than nvm's link —
    `where.exe node` lists every `node.exe` in the order they win. Uninstall the
    standalone Node.js (typically in `C:\Program Files\nodejs`) and run `nvm use` again,
    from an elevated PowerShell if nvm has to create its link there.

!!! warning "Windows: `bash` must be Git Bash"
    npm runs package scripts through `cmd.exe` on Windows, so `bash` in those scripts resolves through the Windows `PATH`. It must resolve to Git for Windows' bash, and the Docker CLI must be reachable from that bash.

**Which services are local and which are remote:**

| Service | Where it runs locally |
|---|---|
| PostgreSQL | `ronl-postgres` container, host port `5432` |
| Operaton | `ronl-operaton` container, `http://localhost:8081/engine-rest` |
| TriplyDB | Remote: `api.open-regels.triply.cc` |
| DSO APIs | Remote: the Omgevingswet pre-production and production services. The DSO Explorer needs a DSO API key. |

`ronl-operaton` is Operaton 2.1.5 on a file-based H2 database. It starts after a one-shot `operaton-init` container that hands the `operaton-data` volume to the engine's non-root user, so a fresh volume does not fail on permissions. How to bring up the stack is described in [RONL Business API — Local Development](../../ronl-business-api/developer/local-development.md).

---

## Install

```bash
git clone https://github.com/open-regels/linked-data-explorer.git
cd linked-data-explorer
npm ci
```

`npm ci`, not `npm install`: it installs exactly what `package-lock.json` records and never re-resolves version ranges. Two root lifecycle scripts run with it:

- `postinstall` (`scripts/write-deps-marker.mjs`) copies `package-lock.json` to `node_modules/.package-lock-installed.json`. `npm run deps:check` compares the lockfile against this snapshot later.
- `prepare` runs `husky || true`, which installs the Git hooks.

---

## Backend configuration

```bash
cd packages/backend
cp .env.example .env
```

`.env.example` is a working local file as it stands. The backend does not start without a `.env`: `src/utils/config.ts` validates its configuration when the module loads and throws `Missing required configuration: …` when the default SPARQL endpoint or `OPERATON_BASE_URL` is empty. Since v2026.12.5 `TRIPLYDB_ENDPOINT` is not required itself: unset, it defaults to the DMN-discovery endpoint of `TRIPLYDB_BASE_URL` and `TRIPLYDB_ACCOUNT`, and only when neither it nor `TRIPLYDB_ACCOUNT` is set does the error add *(triplydb.endpoint: set TRIPLYDB_ENDPOINT or TRIPLYDB_ACCOUNT)*. The only exception is `NODE_ENV=test`.

The keys that matter locally:

| Key | Value in `.env.example` | What it does |
|---|---|---|
| `PORT` / `HOST` | `3001` / `localhost` | Where the backend listens |
| `CORS_ORIGIN` | `http://localhost:3000,http://localhost:3001,http://localhost:3002,http://localhost:5174` and the four deployed LDE and CPSV Editor origins | Credentialed CORS allowlist. The LDE frontend runs on `3000`. The comment above the key says that this is the local list and not a template for the deployed tiers. |
| `TRIPLYDB_ENDPOINT` | The `DMN-discovery` SPARQL service on `api.open-regels.triply.cc` | Default SPARQL endpoint. Optional when `TRIPLYDB_ACCOUNT` is set |
| `ALLOW_LOCAL_ENDPOINTS` | `true` | Admits `http:` and local SPARQL endpoints (see below) |
| `OPERATON_BASE_URL` | `http://localhost:8081/engine-rest` | The local `ronl-operaton` container (required) |
| `OPERATON_USERNAME` / `OPERATON_PASSWORD` | `ldeBackend` / `ldeBackend` | The engine login, sent as basic auth. The account is created by the `operaton-accounts` one-shot in the RONL Business API's `docker-compose.yml`. Not required to start locally, but the engine refuses calls without it. On ACC and production both are required. |
| `KEYCLOAK_URL` / `KEYCLOAK_REALM` | `http://localhost:8080` / `ronl` | The Keycloak whose tokens the write routes accept: the RONL Business API's local one. Its `scripts/keycloak-add-lde-clients.sh` creates the realm role `lde-author` and the clients `linked-data-explorer`, `ttl-editor` and `lde-e2e`, which the realm import does not carry. Give your user `lde-author` to save, deploy and publish |
| `AUTH_CLIENTS` | `linked-data-explorer,ttl-editor,lde-e2e` | Clients whose tokens are accepted |
| `TEST_DEPLOY_ENABLED` | `true` | A signed-out DMN deploy goes to tenant `TestOnly` instead of answering `401` |
| `E2E_FIXTURES_SYNC` / `E2E_FIXTURES_ROOT` | commented out | The engine the backend keeps in step with `e2e-fixtures/`, and where it reads them. Set on ACC only; leave it empty locally, where `npm run e2e:deploy-fixtures` deploys the fixtures instead |
| `TRIPLYDB_BASE_URL` / `TRIPLYDB_ACCOUNT` / `TRIPLYDB_API_TOKEN` | commented out | The TriplyDB the backend reads from and publishes to; the token is for publishing only. Without account and token, publishing answers `503`. Without the account, `GET /v1/triplydb/read-target` answers `503` too, and the explorer starts with no TriplyDB presets and a notice saying so: uncomment `TRIPLYDB_BASE_URL` and `TRIPLYDB_ACCOUNT` to get the DMN Discovery and RONL presets locally |
| `PUBLIC_URL` | commented out | The origin the OpenAPI documents name as their server. Unset, they name the request's own host, which is right locally |
| `LOG_LEVEL` / `LOG_FORMAT` | `info` / `json` | `json` writes one JSON object per line, each with a `timestamp`. Any other value, such as `pretty`, writes coloured, timestamped lines. |
| `EDOCS_STUB_MODE` | `true` | eDOCS calls are stubbed. Stub mode is also the default when the key is absent. |
| `DATABASE_URL` | `postgresql://lde_user:lde_password@localhost:5432/lde_assets` | Asset storage (see [PostgreSQL setup](#postgresql-setup-local)) |
| `DSO_API_KEY` / `DSO_API_KEY_PROD` | `your-dso-api-key-here` | Replace these with real keys to use the DSO Explorer. The DSO base URLs default to pre-production, and the `_PROD` variants hold the production ones. |
| `DSO_MAP_NIGHTLY_UTC` and the other `DSO_MAP_*` keys | commented out | The [DSO map's nightly batch](dso-quality-map.md#settings). Leave `DSO_MAP_NIGHTLY_UTC` empty locally: the batch calls the DSO's production environment. |
| `DEPLOYMENT_ENV` | commented out | Tier label. Falls back to `NODE_ENV`, so leave it unset locally. |

**Why `ALLOW_LOCAL_ENDPOINTS`.** Since v2026.09.5, the backend refuses any caller-supplied endpoint that does not use `https:` or that points to an internal address, including `localhost`. That is right for ACC and production and wrong for a laptop, where the useful endpoints are local. `ALLOW_LOCAL_ENDPOINTS=true` admits them. It takes effect only for the exact value `true`. For the same reason, the frontend's **Local Jena** endpoint preset appears only in development builds. See the [outbound guard](backend.md#outbound-guard).

The backend's Jest setup, `scripts/jest-env.cjs`, pins `ALLOW_LOCAL_ENDPOINTS=false` and `TRIPLYDB_ALLOWED_HOSTS` to their production values, and `TEST_DEPLOY_ENABLED` to `false`, before any module reads `.env`. This setting in your `.env` therefore does not change what the tests assert. Without that pin, 46 outbound-guard tests failed on a machine configured for local Jena.

---

## PostgreSQL setup (local)

Locally, the LDE reuses the `ronl-postgres` container from the RONL Business API stack. That stack's init script does not create the LDE database, so create the database and user once. These are the commands `.env.example` documents:

```bash
docker exec -it ronl-postgres psql -U postgres -c "CREATE USER lde_user WITH PASSWORD 'lde_password';"
docker exec -it ronl-postgres psql -U postgres -c "CREATE DATABASE lde_assets OWNER lde_user;"
docker exec -it ronl-postgres psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE lde_assets TO lde_user;"
```

The `DATABASE_URL` in the copied `.env` already points at this database.

The backend runs its migrations on every start, before it begins listening. Look for `[DB] Migrations applied` in the log. To list the tables:

```bash
docker exec -it ronl-postgres psql -U lde_user -d lde_assets -c "\dt"
```

When `DATABASE_URL` is empty, the backend logs `[DB] Skipping migrations — database not configured` and runs without asset storage. The frontend's localStorage fallback keeps working for development.

!!! note "Shared container, isolated database"
    The `ronl-postgres` container hosts several databases. The LDE uses `lde_assets` with a dedicated `lde_user`. The RONL Business API uses `audit_logs` with `audit_user`. The two databases are fully isolated.

---

## Frontend configuration

Vite reads `packages/frontend/.env.development`, which is committed and needs no changes:

```env
VITE_BACKEND_URL=http://localhost:3001
VITE_CPSV_EDITOR_URL=http://localhost:3002
VITE_OPERATON_URL=http://localhost:8081
VITE_KEYCLOAK_URL=http://localhost:8080
```

The app does not read these when it is built. The dev server turns them into `/config.js`, which the page loads before the app, and a missing one is logged in the dev server's terminal; the page then says *The explorer is not configured: …* instead of starting. See [Frontend — runtime configuration](frontend.md#runtime-configuration-configjs).

!!! warning "`VITE_API_BASE_URL` was renamed `VITE_BACKEND_URL` in v2026.12.5"
    No alias reads the old name. If your own `.env.development.local`, or your shell, still sets
    `VITE_API_BASE_URL`, Vite refuses to start, `npm run dev` included, with a message to rename it.
    Rename it to `VITE_BACKEND_URL`.

`VITE_CPSV_EDITOR_URL` is the CPSV Editor that the DSO-to-DMN publish handoff opens. Run the editor on port `3002` locally, because the LDE's dev server uses `3000`. `VITE_OPERATON_URL` is the engine whose Cockpit a DRD card in the Chain Composer opens; locally the RONL Business API stack's `ronl-operaton` on port 8081. Where a process is deployed is still the backend's decision: since v2026.09.6 the deploy modal asks the backend which Operaton it deploys to.

---

## Starting the services

Start the `ronl-postgres` and `ronl-operaton` containers first. Then, from the repository root, use one terminal:

```bash
npm run dev:full       # backend and frontend together (concurrently)
```

or two terminals:

```bash
npm run dev:backend    # terminal 1: backend
npm run dev            # terminal 2: frontend
```

| URL | Service |
|---|---|
| `http://localhost:3000` | Frontend (Vite also binds `0.0.0.0` and prints a Network address) |
| `http://localhost:3001` | Backend: root page, `/v1`, `/v1/health`, `/v1/openapi.json`, and the `/v2` routes `/v2/norms` and `/v2/openapi.json` |

### The checks that run first

**Dependency check.** All three root scripts run `npm run deps:check` (`scripts/check-deps.sh`) first. It compares `package-lock.json` with the snapshot taken at the last install, ignoring the repository's own version numbers. When they differ, it stops and names the fix, `npm ci`. Since v2026.12.5 it also refuses an incomplete lockfile, one in which a dependency an entry declares resolves to no entry, through `scripts/check-lockfile-complete.mjs`; `npm run deps:lockfile` runs that check alone. It also warns when npm is older than 11.10. A `git merge --ff-only` brings in lockfile changes and installs nothing, and this check is what says so. On 14 September 2026, a routine fast-forward of `acc` left one workstation with 152 packages at a different version and 95 missing compared with what CI tests. `npm ci` removes `node_modules` first, so stop the dev servers before you run it. Running `npm run dev` inside a package directory skips this check.

**Backend startup.** The backend's `npm run dev` runs these steps in order:

1. `predev` (`build:openapi`) regenerates both OpenAPI documents: `openapi/openapi.json` from `openapi/openapi.yaml`, and `openapi/openapi.v2.json` from `openapi/openapi.v2.yaml`. Both JSON files are generated and gitignored.
2. `scripts/check-docker.sh` checks that the Docker daemon answers and that `ronl-postgres` and `ronl-operaton` are running. A container with a health check must report `healthy`. Each container gets a green, yellow (running, not yet healthy) or red (not running or missing) line. If any container is not ready, the script exits non-zero and prints:

    ```text
    docker start ronl-postgres ronl-operaton
    ```

    and, for containers that don't exist yet:

    ```text
    cd ../ronl-business-api && docker compose up -d postgres operaton
    ```

3. `nodemon` watches `src/**/*.ts` and runs `tsx src/index.ts`.

`npm run docker:check` in `packages/backend` runs step 2 on its own.

### What the backend logs

With the default `LOG_FORMAT=json`, every log line is a JSON object with its own `timestamp`. The start sequence is:

- `[DB] Migrations applied` (or the skip warning when `DATABASE_URL` is empty)
- `Server started`, with `environment`, `host`, `port`, `corsOrigin`, `triplydbEndpoint` and `operatonBaseUrl`
- `API available at: http://localhost:3001/v1`
- `Health check: http://localhost:3001/v1/health`
- `Legacy API: http://localhost:3001/api (deprecated)`

When `TRIPLYDB_ACCOUNT` and `TRIPLYDB_API_TOKEN` are set but `TRIPLYDB_BASE_URL` is refused, a warning *Publishing is off: TRIPLYDB_BASE_URL is refused* follows, with the reason; when the account is set but the base URL is refused, *TriplyDB reads are off: TRIPLYDB_BASE_URL is refused*.

When the migrations fail — the database is down, or `lde_assets` does not exist — the backend logs *[DB] Database migrations failed; stopping* with the reason, the connection string replaced by `[DATABASE_URL]`, and exits with code 1.

The same logger also writes to `logs/error.log` and `logs/combined.log` under `packages/backend`, and every request is logged as `Incoming request`.

---

## Verifying the setup

```bash
curl -s http://localhost:3001/v1/health | jq '.'
```

The response has this shape (values abbreviated):

```json
{
  "name": "Linked Data Explorer Backend",
  "version": "2026.10.1",
  "environment": "development",
  "build": { "sha": "", "shortSha": "", "run": "", "isTracked": false, "label": "local build" },
  "status": "healthy",
  "uptime": 12.3,
  "timestamp": "…",
  "services": {
    "triplydb": { "status": "up", "latency": 150, "lastCheck": "…" },
    "operaton": { "status": "up", "latency": 20, "lastCheck": "…" }
  },
  "shacl": { "complete": true, "…": "…" },
  "documentation": "/v1/openapi.json"
}
```

- `version` is the CalVer release from `packages/backend/package.json`, and the response also carries it in the `API-Version` header.
- `environment` is `NODE_ENV`.
- `build` reads `local build` with `isTracked: false` locally. Only the deploy workflows write the `build-info.json` that identifies a tracked build.
- `status` is `healthy` with HTTP 200, or `degraded` when TriplyDB or Operaton does not answer: with HTTP 503 when Operaton is down, and with HTTP 200 when only TriplyDB is (since v2026.12.6). Locally, Operaton is `ronl-operaton`, so `operaton: down` means that container is down and your network is not the cause. `triplydb: down` points to the network or to the remote service; `services.triplydb.endpoints` says which endpoint.
- `GET /v1/health/ready` answers `200` as soon as the backend serves requests, with no outbound call, so it says the process is up even when TriplyDB or Operaton is not.
- `shacl.complete` reports whether all SHACL shape layers loaded. It never changes `status`.

The [Health endpoint](backend.md#health) section describes each field.

**In the browser:** open `http://localhost:3000`, choose **DMN Orchestration** (the GitBranch icon) and check that the DMN list loads. The DevTools console should show no CORS errors.

---

## RoPA records (local)

### Seed example records

After the database is running and the backend has started once, so that the migrations have created the tables, seed the four example RoPA records from `packages/backend`:

```bash
cd packages/backend
npx tsx src/db/seed-ropa.ts
```

Expected output:

```text
[seed-ropa] Seeding RoPA records…
[seed-ropa] AwbShellProcess (Flevoland) → <uuid>
[seed-ropa] TreeFellingPermitSubProcess → <uuid>
[seed-ropa] AwbZorgtoeslagProcess → <uuid>
[seed-ropa] ZorgtoeslagProvisionalSubProcess → <uuid>
[seed-ropa] Done.
```

The seed is idempotent. Re-running it updates existing rows in place via `ON CONFLICT (bpmn_process_id) DO UPDATE`.

### Verify records in the database

```bash
docker exec -it ronl-postgres psql -U lde_user -d lde_assets \
  -c "SELECT bpmn_process_id, process_level, status FROM ropa_records ORDER BY process_level;"
```

Expected output:

```text
         bpmn_process_id          | process_level | status
----------------------------------+---------------+--------
 AwbShellProcess                  | shell         | active
 AwbZorgtoeslagProcess            | shell         | active
 TreeFellingPermitSubProcess      | subprocess    | active
 ZorgtoeslagProvisionalSubProcess | subprocess    | active
(4 rows)
```

### Verify the public endpoint

```bash
curl -s "http://localhost:3001/v1/ropa/public?organisation=flevoland" | jq '.data | length'
```

This returns `4`. If it returns `0`, the `controller_name` values in the seeded records do not contain "flevoland". Check the controller names in `src/db/seed-ropa.ts` and re-run the seed.

### Test the public site locally

`packages/ropa-site/index.html` has no build step and no URL to edit. It derives its API base from `location.hostname`:

| Hostname | API base |
|---|---|
| `localhost` or `127.0.0.1` | `http://localhost:3001` |
| starts with `acc.` | `https://acc.backend.linkeddata.open-regels.nl` |
| anything else | `https://backend.linkeddata.open-regels.nl` |

Serve the file on localhost so that it calls your local backend:

```bash
cd packages/ropa-site
npx serve .
```

`serve` listens on port 3000 by default. If the LDE frontend already holds that port, `serve` picks another one, or you can choose one with `-l <port>`.

!!! warning "Opening from `file://` calls production"
    A page opened directly from disk has an empty hostname, so it falls through to the production backend and does not use your local one. Use `npx serve .` to test against local data.

CORS does not get in the way: `middleware/cors.middleware.ts` answers the public mounts listed in `utils/publicPaths.ts` (`/v1/ropa/public`, `/v1/bundles/public`, `/v1/dso/map/public`, `/v1/openapi.json` and `/v2/openapi.json`) with `origin: '*'` for `GET` and `OPTIONS`, whatever `CORS_ORIGIN` holds.

### The DSO quality map

With the backend on port 3001, `npm run dev --workspace=packages/dso-map-site` serves the map on `http://localhost:5501`. It chooses its backend by host name in the same way. A local database has no results until a run has filled it. See [DSO Quality Map — implementation](dso-quality-map.md#running-it-locally).

---

## Environment comparison

| Aspect | Local development | ACC |
|---|---|---|
| Backend URL | `http://localhost:3001` | `https://acc.backend.linkeddata.open-regels.nl` |
| Frontend URL | `http://localhost:3000` | `https://acc.linkeddata.open-regels.nl` |
| Operaton | `ronl-operaton` container, `http://localhost:8081/engine-rest` | Set in the App Service configuration, see [Deployment](deployment.md#environment-variables-azure-app-service) |
| PostgreSQL | `ronl-postgres` container, `lde_assets` database | Azure Database for PostgreSQL Flexible Server, see [PostgreSQL deployment](deployment-postgresql.md) |
| DB migrations | Run on every backend start | Run on every backend start |
| RoPA seed | Run manually: `npx tsx src/db/seed-ropa.ts` | Run manually. No workflow runs it. |
| `ropa-site` API base | `http://localhost:3001`, derived from the hostname | `https://acc.backend.linkeddata.open-regels.nl`, derived from the hostname |
| `ropa-site` hosting | `npx serve .` | Azure Static Web Apps, deployed by `azure-ropa-site-acc.yml` on a push to `acc` that touches `packages/ropa-site/**` |
| CORS for public routes | `origin: '*'` for the five public mounts, regardless of `CORS_ORIGIN` | Same |
| `build` in `/v1/health` | `local build` | `build <sha> · #<run>` |

---

## Tests and code quality

From the repository root:

```bash
npm test               # every workspace: backend Jest, frontend and map site Vitest
npm run typecheck      # tsc --noEmit in every workspace
npm run lint           # ESLint in every workspace
npm run lint:fix
npm run format         # Prettier, writing
npm run check-format   # Prettier, checking only
npm run test:scripts   # eight of the thirteen test harnesses in scripts/
```

[Testing](testing.md) has the suites, their current counts, the contract subset and the CI gate.

`npm run test:scripts` runs on Windows as well as Linux; all eight harnesses passed on Windows on 17 December 2026. The other five have no npm script, and CI runs each in the workflow that uses the script it tests: `node scripts/lockfile-diff.test.mjs` and, since v2026.11.4, `node scripts/dependency-gate.test.mjs` and, since v2026.12.8, `node --test scripts/check-regular-files.test.mjs` in the `lockfile-review` job, `node scripts/write-sbom.test.mjs` in `sbom.yml`, and `node scripts/dependency-review.test.mjs` in `dependency-review.yml`.

### Browser journeys

The `packages/e2e` workspace holds the Playwright journeys (see [Testing — end-to-end journeys](testing.md#end-to-end-journeys)). Its scripts:

```bash
npm run install:browser -w @linked-data-explorer/e2e   # once: Chromium for Playwright
npm run test:support -w @linked-data-explorer/e2e      # the harness's own checks, no browser
npm run test:e2e -w @linked-data-explorer/e2e          # builds both packages, then runs every journey
```

`test:e2e` starts its own backend on port 3101 and a preview of the frontend on 4173, so the dev servers on 3000 and 3001 keep running; a port already in use fails the run rather than being reused. Locally it uses the RONL Business API stack's `ronl-operaton`, Keycloak and `ronl-postgres`, and refuses any of them that is not on this machine. Give the credentials from the shell, never a `.env`: `E2E_OPERATON_USERNAME`, `E2E_OPERATON_PASSWORD`, `E2E_KEYCLOAK_PASSWORD`, `E2E_KEYCLOAK_CLIENT_SECRET` and `E2E_DATABASE_URL`, which must name a database `lde_e2e` on this machine. The one-time steps — the `lde_e2e` database and user, and `http://localhost:4173` as a redirect and web origin of the client `linked-data-explorer` — are in `packages/e2e/README.md`.

### Git hooks

Husky installs two hooks:

| Hook | Runs |
|---|---|
| `pre-commit` | `npx lint-staged`: `prettier --write` and `eslint --fix` on staged files in `packages/frontend/**` (`js`, `jsx`, `ts`, `tsx`, `json`, `css`, `md`), `packages/backend/src/**/*.ts` and `packages/dso-map-site/**` (Prettier only) |
| `pre-push` | `npm run deps:check`, then `npm run check-rip-bpmn`, then `npm run lint`, then `npm run check-format` |

When a hook fails, fix what it names. Never bypass it.

---

## Repository scripts

The root `package.json` also defines these scripts:

| Script | What it does |
|---|---|
| `deps:check` | `bash scripts/check-deps.sh`: checks the installed dependencies against the lockfile, refuses an incomplete lockfile, and warns about npm older than 11.10 |
| `deps:lockfile` | `node scripts/check-lockfile-complete.mjs`: checks that every dependency a lockfile entry declares resolves to an entry. Exit code 0 complete, 1 incomplete (each missing dependency named), 2 unreadable |
| `audit:signatures` | `bash scripts/audit-signatures.sh`: runs `npm audit signatures` on the installed tree, verifying each package's registry signature and, where it has one, its provenance attestation. It reads `node_modules`, so it needs `npm ci` first. The required `audit` job runs it on every pull request. |
| `check-supply-chain` | `node scripts/check-supply-chain.mjs` |
| `sbom` | `node scripts/write-sbom.mjs`: writes the CycloneDX software bill of materials of the production dependencies, read from the lockfile, to `docs/sbom/<name>-<version>.cdx.json` |
| `sbom:check` | `node scripts/write-sbom.mjs --check`: exits 1 when the committed SBOM for the current version is missing or its components or dependency graph no longer match the lockfile; the serial number, timestamp and the npm that wrote it are not compared. `sbom.yml` runs the same check on the release pull request. |
| `test:scripts` | Runs eight harnesses one after the other: `promotion-targets`, `dso-dossier`, `generate-gemeente-boundaries`, `wake-deploy-service`, `wait-for-fixtures`, `triplydb-health-warnings`, `check-lockfile-complete` and `image-tags`, each `scripts/<name>.test.mjs` |
| `check-mirror` | `bash scripts/check-mirror.sh`: compares `acc` and `main` on `origin` with the `gitlab` mirror. It prints the push command for any drift and never pushes. |
| `check-rip-bpmn` | `node scripts/check-rip-bpmn-copies.mjs`: compares the `e2e-fixtures/flevoland/` copies of the twelve RIP phase models byte for byte with their source under `examples/organizations/flevoland/`, and checks the source files against the sha256 fingerprints in `rip-bpmn-fingerprints.json`. The fingerprints also cover two declared-phase models, `GedelegeerdBesluitProcess.bpmn` and `ManagementCapacityClaimProcess.bpmn`. `--write` regenerates the fingerprints and refreshes the `e2e-fixtures` copies. `pre-push` runs it, and so does the required `audit` job in CI. |
| `e2e:deploy-fixtures` | `node scripts/deploy-e2e-fixtures.mjs`: deploys the `e2e-fixtures/` bundle through the local LDE backend (`LDE_URL`, default `http://localhost:3001`): the shared decisions without a tenant, then each manifest process with its sub-processes, forms and documents under its tenant. It refuses an LDE backend that deploys to an Operaton that is not on this machine. It is a deploy helper, not a test runner. |
| `authorities:generate` | `node scripts/generate-dso-authorities.mjs`: writes the list of authorities for the frontend and, since v2026.12.0, for the backend |
| `boundaries:generate` | `node scripts/generate-gemeente-boundaries.mjs`: writes the gemeente boundaries of a year for the [DSO map](dso-quality-map.md#every-january) |
| `dso:dossier` | `node scripts/dso-dossier.mjs` |
| `build` / `preview` | Builds the frontend or previews the build |

In `packages/backend`, `docker:check`, `build:openapi`, `lint:openapi`, `test:contract` and `test:openapi-coverage` cover the Docker check and the OpenAPI document.

---

## Getting a change to ACC

`acc` accepts changes only through a pull request. The `acc supply-chain gate` ruleset blocks direct pushes, force-pushes and deletion. It requires a pull request, merged with a merge commit, and these status checks: `audit`, `scan`, `deploy`, `Build and Deploy Frontend`, `Build and Deploy ROPA Site`, `Build and Deploy DSO Map Site`, `lockfile-review`, `E2E`, the browser journeys, and `TTL editor journeys`, the CPSV Editor's journeys against the pull request's backend. `lockfile-review` reports what a pull request changes in `package-lock.json`. It succeeds at once when the lockfile and every `package.json` are unchanged and the dependency register parses. It fails on a package that is not the npm registry's own tarball of its name and version or has no integrity hash, and since v2026.12.8 on a `package.json` that differs from the lockfile's copy, a second npm lockfile, or a reviewed file that is not a regular file. Since v2026.11.4 it also fails on a direct dependency new to a manifest that has no valid entry in `dependency-register.json`, and on a package version younger than 14 days. See [Deployment → Supporting workflows](deployment.md#supporting-workflows) for the rules and the exceptions.

1. Create a branch from `acc` and push it.
2. Open a pull request into `acc`. The backend workflow's `deploy` job runs lint, the OpenAPI lint, typecheck, the full test suite and the build on the pull request, and skips its deploy steps. It does so only when the pull request touches `packages/backend/`, the root `package.json` or `package-lock.json`, `.nvmrc`, the workflow itself, or `e2e-fixtures/`, `examples/` or `packages/frontend/public/examples/`, which the backend's fixture and bundle tests read. The frontend, RoPA site and DSO map site workflows build from the pull request.
3. Merge the pull request. The push to `acc` deploys the backend, frontend, RoPA site and DSO map site to ACC. Each of these workflows filters on the paths it deploys.

Production follows the same pattern. A pull request from `acc` into `main` (the `main promotion gate` ruleset requires `audit` and `scan`), and its merge runs `promote-to-production.yml`, which deploys the backend first and the three sites after it. See [Deployment](deployment.md).
