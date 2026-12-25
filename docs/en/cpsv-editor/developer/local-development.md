---
component: CPSV Editor
---

# Local Development

This guide covers running the CPSV Editor locally, the Linked Data Explorer backend it
talks to, and the two Docker containers from the RONL Business API stack that backend
needs.

---

## When you need a local backend

In development mode the editor sends every backend call to `http://localhost:3001`, the
Linked Data Explorer (LDE) backend. Form editing, TTL generation, and TTL import and
export happen in the browser and work without it. These features call the backend:

| Feature | Backend route | Source |
|---|---|---|
| Where the backend reads from, then the RONL analysis and method concepts from the RONL endpoint it names, loaded **on mount** | `GET /v1/triplydb/read-target`, then `POST /v1/triplydb/query` | `src/utils/triplydbHelper.js`, `src/utils/ronlHelper.js`, `src/hooks/useEditorState.js` |
| SHACL validation | `POST /v1/shacl/validate` | `src/utils/shaclHelper.js` |
| Where publishing goes, for the required-services picker, loaded **on mount** | `GET /v1/triplydb/publish-target` | `src/utils/triplydbHelper.js`, `src/hooks/useEditorState.js` |
| TriplyDB publishing and its connection test, as the signed-in author | `POST /v1/triplydb/publish`, `/v1/triplydb/test-connection` | `src/utils/triplydbHelper.js` |
| DMN validate, deploy and evaluate, and whether test deploys are offered | `POST /v1/dmns/validate`, `/v1/dmns/deploy`, `/v1/dmns/evaluate/{key}`; `GET /v1/dmns/deploy/options` | `src/components/tabs/DMNTab.jsx` |
| DSO handoff from the LDE (`?dsoImport=dmn`) | `GET /v1/dso/toepasbare-regels/{id}/dmn` | `src/hooks/useDsoImport.js` |

Because the RONL concepts load as soon as the editor opens, starting the editor without a
backend is not silent. The editor first asks the backend for its read target, and a
backend that does not answer within 5 seconds, or has no TriplyDB configured, gets no
concepts request: the Legal tab then says "The backend has no TriplyDB configured, so
RONL concepts cannot be loaded." and the Vendor tab "The backend has no TriplyDB
configured, so vendors cannot be loaded." Locally, the usual cause is not TriplyDB but
a backend that is not running. When the read target answers and the concepts query
itself fails, the tabs report "Failed to load concepts from TriplyDB" and "Failed to load
vendors from TriplyDB".

Signing in does not go through this backend: the browser talks to Keycloak directly, at
the `keycloakUrl` in `config.js`, locally `VITE_KEYCLOAK_URL` (see
[the local stack](#the-local-stack)). The backend verifies the
token the editor then sends with a deploy or a publish.

The same backend serves the Linked Data Explorer. Changing it for the editor can break
the explorer, and the other way round.

---

## The local stack

```
┌─────────────────────────────────────────────────────────────┐
│  Local Development Environment                              │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  CPSV Editor                 Linked Data Explorer frontend  │
│  http://localhost:3000       http://localhost:3000          │
│  — or :3002 alongside LDE    (React / Vite)                 │
│  (React / Vite)                                             │
│           │                          │                      │
│           └────────────┬─────────────┘                      │
│                        ↓                                    │
│            Linked Data Explorer backend                     │
│            http://localhost:3001                            │
│            (Node.js + Express + TypeScript)                 │
│                        │                                    │
│          ┌─────────────┴──────────────┐                     │
│          ↓                            ↓                     │
│  Docker (ronl-business-api stack)   Remote services         │
│  • ronl-operaton  localhost:8081    • TriplyDB              │
│  • ronl-postgres  localhost:5432      api.open-regels.      │
│  • ronl-keycloak  localhost:8080      triply.cc             │
│                                     • DSO APIs              │
│                                       (pre-production)      │
└─────────────────────────────────────────────────────────────┘
```

Operaton is **not** remote in local development. The LDE backend's
`packages/backend/.env.example` points `OPERATON_BASE_URL` at
`http://localhost:8081/engine-rest`, the `ronl-operaton` container from the
ronl-business-api stack, and the editor's `.env.development` sets `VITE_OPERATON_URL` to
`http://localhost:8081`. TriplyDB and the DSO APIs stay remote.

Since v2026.11.1 Keycloak is local too. The editor's `.env.development` sets
`VITE_KEYCLOAK_URL` to `http://localhost:8080`, the `ronl-keycloak` container from the same
stack, realm `ronl`. The browser signs in there directly, and the backend fetches the
realm's keys from it to verify a token. Without it the editor still works, signed out.

---

## Prerequisites

| Tool | Version | Why |
|---|---|---|
| Node.js | 24.24.0 | `.nvmrc`. CI installs exactly this version (`node-version-file: .nvmrc`). The LDE repository pins its own version in its own `.nvmrc`, currently 24.23.0. |
| npm | 11.10 or newer | `.npmrc` sets a 14-day cooldown (`min-release-age=14`) that older npm ignores without a warning. Node 24.24.0 bundles npm 11.21. npm 10 also crashes on anything that re-resolves the tree (`npm install <package>`, `npm update`) — see below. |
| bash | on `PATH` | `npm start` runs `npm run deps:check`, which is `bash scripts/check-deps.sh`; the pre-push hook runs it too. On Windows, npm runs scripts through `cmd.exe`, so `bash` must be found on `PATH` — Git for Windows provides one. |
| Git | — | |
| Docker | — | Only to run the LDE backend: its `dev` script refuses to start without the `ronl-postgres` and `ronl-operaton` containers. |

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

!!! warning "npm 10 crashes on re-resolving the tree"
    The README records that npm 10 (bundled with Node 22) installs from the lockfile with
    `npm ci`, but crashes on `npm install <package>`, `npm update`, or regenerating the
    lockfile, with `Cannot read properties of null (reading 'edgesOut')` — a resolver bug
    hit on `vitest`'s optional peer chain. npm 11 resolves the same tree. Verified with
    npm 10.9.4 and 11.19.1 on 11 September 2026.

`scripts/check-deps.sh` warns at every `npm start` and every push when npm is older than
11.10, and names `npm install -g npm@11` as the fix. It is a warning, not a failure.

---

## Install and start the editor

```bash
git clone https://github.com/open-regels/ttl-editor.git
cd ttl-editor
npm ci
npm start
```

What each step does:

| Step | Effect |
|---|---|
| `npm ci` | Installs exactly what `package-lock.json` records. |
| `postinstall` → `node scripts/write-deps-marker.mjs` | Copies the lockfile to `node_modules/.package-lock-installed.json`, the snapshot `deps:check` compares against. |
| `prepare` → `husky` | Installs the Git hooks in `.husky/`. |
| `npm start` → `npm run deps:check && vite` | Checks the install against the lockfile, then starts the Vite dev server on `http://localhost:3000`. It does not open a browser. |

`deps:check` compares the lockfile with the install marker, ignoring the repository's own
version number so a release bump alone does not count as a change. When they differ, or
`node_modules` or the marker is missing, it exits 1, prints `npm ci` as the fix, and Vite
does not start. A fast-forward brings lockfile changes in and installs nothing, so this is
what catches a stale install after a pull.

Since v2026.12.2 `deps:check` also refuses an **incomplete lockfile**, one that lacks a
dependency while npm still calls it up to date — neither `npm ls` nor `npm ci` notices
that. Its message comes before the stale-install advice and, when both apply, says to fix
the lockfile before `npm ci`. `npm run deps:lockfile` runs that check alone
(`scripts/check-lockfile-complete.mjs`, the same file as in the Linked Data Explorer).
Fix a lockfile that lost an entry with `npm update <name> --package-lock-only`. The
required `lockfile-review` check runs the same test on every pull request.

!!! note "`npm ci`, not `npm install`"
    `npm install` re-resolves the version ranges. `npm ci` installs the lockfile as it is,
    and ignores the `.npmrc` cooldown by design — the lockfile is the source of truth. Use
    `npm install <package>` only to add or upgrade one package. `npm ci` deletes
    `node_modules` first, so stop the dev server before running it.
    A new **direct** dependency also needs its entry in `dependency-register.json`
    in the same pull request, or `lockfile-review` fails (v2026.11.3, see
    [Deployment](deployment.md#supply-chain-guards-around-the-install));
    `node scripts/dependency-gate.mjs --check-register` checks the file's shape
    locally, without the network.

The port is fixed: `vite.config.mjs` sets `server: { port: 3000, strictPort: true }`. The
LDE backend allowlists browser origins for CORS by port, and `strictPort` stops Vite from
quietly moving to another port that the backend does not allow. If 3000 is taken, the
editor exits instead of starting.

---

## Running alongside the Linked Data Explorer

### Port 3000 is taken twice

The LDE frontend's dev server also uses port 3000 (`packages/frontend/vite.config.ts`).
With it running, `npm start` in the editor fails because of `strictPort`. The LDE's
`packages/frontend/.env.development` resolves this the other way round: it says to run
the CPSV Editor on a non-3000 port, and sets

```
VITE_CPSV_EDITOR_URL=http://localhost:3002
```

That is where the LDE's DSO explorer sends its DSO → DMN handoff link. `3002` is in the
backend's local CORS allowlist, together with `3000`. So when both frontends run, start
the editor on 3002:

```bash
npm start -- --port 3002
```

npm appends the arguments after `--` to the end of the script string, so this runs
`npm run deps:check && vite --port 3002`. The appending is confirmed on npm 11.11; Vite's
CLI accepts `--port`, and a CLI option overrides the config file. Starting the editor
this way has not been tested end to end.

Sign-in adds a constraint of its own. Keycloak's `ttl-editor` client accepts one exact
origin: the `TTL_ORIGIN` that ronl-business-api's `scripts/keycloak-add-lde-clients.sh`
registered, whose example is `http://localhost:3002`, next to the LDE on 3000. Sign in
from the port the client was registered for; from any other, Keycloak refuses the
redirect. The end-to-end journeys run the editor on 3000 — see [Testing](testing.md).

### Start the LDE backend

The backend needs three things before it starts: Docker containers, a `.env`, and an
install.

**1. The Docker containers.** The backend's `dev` script runs
`bash scripts/check-docker.sh` first. That script exits 1 unless the `ronl-postgres` and
`ronl-operaton` containers are both running and, where they define a health check,
healthy. Both come from the ronl-business-api `docker-compose.yml`:

```bash
cd ../ronl-business-api
docker compose up -d postgres operaton
```

| Container | Host port | Notes |
|---|---|---|
| `ronl-postgres` | 5432 | PostgreSQL 16 |
| `ronl-operaton` | 8081 → 8080 | Operaton 2.1.5 on an H2 file database. Its health check allows a 60-second start period. |
| `ronl-keycloak` | 8080 | Keycloak 23, realm `ronl`. Not part of the backend's Docker check, but needed to sign in, and by the backend to verify a token: start it with `docker compose up -d keycloak` |

Starting `operaton` also runs the one-shot `operaton-init` service, which fixes
ownership of the volume first. Once the containers exist, `docker start ronl-postgres
ronl-operaton` is enough. See [RONL Business API — Local Development](../../ronl-business-api/developer/local-development.md)
for that stack.

The LDE backend stores assets in a `lde_assets` database in the same PostgreSQL. Its
`.env.example` gives the one-time setup:

```bash
docker exec -it ronl-postgres psql -U postgres -c "CREATE USER lde_user WITH PASSWORD 'lde_password';"
docker exec -it ronl-postgres psql -U postgres -c "CREATE DATABASE lde_assets OWNER lde_user;"
docker exec -it ronl-postgres psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE lde_assets TO lde_user;"
```

**2. The `.env`.**

```bash
git clone https://github.com/open-regels/linked-data-explorer.git
cd linked-data-explorer
cp packages/backend/.env.example packages/backend/.env
```

Without it, `OPERATON_BASE_URL` and `TRIPLYDB_ENDPOINT` are empty, and
`packages/backend/src/utils/config.ts` throws
`Missing required configuration: triplydb.endpoint, operaton.baseUrl` when the backend
loads. The example file's values are the local ones: port 3001, Operaton on
`localhost:8081`, and a CORS allowlist that includes `http://localhost:3000` and
`http://localhost:3002`.

**3. Install and start.**

```bash
npm ci
npm run dev:backend
```

The backend listens on `http://localhost:3001`.

### LDE root scripts

| Script | Starts |
|---|---|
| `npm run dev` | The frontend only, on port 3000 |
| `npm run dev:backend` | The backend only, on port 3001 |
| `npm run dev:full` | Both, through `concurrently` |

Each runs the LDE's own `deps:check` first. There is no `dev:frontend` script. See
[Linked Data Explorer — Local Development](../../linked-data-explorer/developer/local-development.md)
for the explorer itself.

---

## Environment variables

Since v2026.12.2 the editor reads its endpoints at start-up from **`config.js`**, not from
the bundle. `config.js` is a small script, served next to `index.html` and loaded before
the app, that sets one frozen global, `window.__TTL_CONFIG__`. `src/config.js` is the one
module that reads it: `getConfig()` reads the global on every call, so nothing keeps a
stale copy, and throws `ConfigMissingError`, naming the settings, when the global is
absent or a setting is not a non-empty string. `src/startApp.jsx`, which `index.jsx`
calls, checks it first. When it throws, the page shows one sentence instead of the
editor, and sign-in is not attempted:

- *The editor is not configured: config.js was not loaded. Check that it is served next
  to index.html.* — when the global is absent;
- *The editor is not configured: … missing. Set them where the editor is deployed.*,
  naming the missing settings — when `config.js` is incomplete.

Which settings exist is described in `runtime-config.json` at the repository root, which
`src/config.js` and the generator `scripts/runtime-config.mjs` both read, so the app and
the generator cannot disagree. The file holds names and defaults only, never a hostname:

| Setting | Variable | Default | Purpose | `.env.development` |
|---|---|---|---|---|
| `backendUrl` | `BACKEND_URL` | — | The LDE backend — SPARQL proxy, the read and publish targets, SHACL validation, TriplyDB publishing, DSO handoff, DMN validate/deploy/evaluate | `http://localhost:3001` |
| `keycloakUrl` | `KEYCLOAK_URL` | — | Keycloak for sign-in | `http://localhost:8080` |
| `keycloakRealm` | `KEYCLOAK_REALM` | `ronl` | The realm | not set |
| `keycloakClientId` | `KEYCLOAK_CLIENT_ID` | `ttl-editor` | The Keycloak client | not set |
| `operatonUrl` | `OPERATON_URL` | — | The Operaton base the DMN tab shows as its **Base URL**, and from which it builds the evaluate URL it **publishes** as `cprmv:implementedBy` | `http://localhost:8081` |

A URL setting must be `http` or `https`, without credentials, a query or a fragment; a
realm or client id must be a name (letters, digits, `.`, `_` and `-`, at most 255
characters). A refused value is never echoed, so a password in a URL cannot reach a log.
There are no hostname fallbacks in the code: a setting that is missing is an error that
names it.

Where `config.js` comes from:

| Where the editor runs | `config.js` |
|---|---|
| `npm start` | `runtimeConfigPlugin`, in `scripts/runtime-config.mjs` and registered in `vite.config.mjs`, serves `/config.js` on every request, uncached, from the mode's `.env` files and the `VITE_` variables in the environment: `VITE_BACKEND_URL`, `VITE_KEYCLOAK_URL`, `VITE_OPERATON_URL`, and the optional `VITE_KEYCLOAK_REALM` and `VITE_KEYCLOAK_CLIENT_ID`. A bad setting is logged to the Vite terminal, prefixed `[runtime-config]`, and to the browser console, and the page shows the sentence above |
| `npm run build` | The same plugin writes `dist/config.js` from the same values. A missing or bad setting fails the build, naming it |
| The container image | Its server writes `config.js` at start-up from `BACKEND_URL`, `KEYCLOAK_URL`, `OPERATON_URL` and the two optional settings — see [Deployment](deployment.md#container-image) |

The plugin also puts `<script src="/config.js">` at the top of `<head>`, so the settings
exist before the app's module script runs. It reads Vite's resolved environment, so
Vite's own precedence still decides which file wins. The `REACT_APP_` names from before
the v2026.09.1 Vite migration are no longer read. Which tracked file applies depends on
the Vite mode:

| File | Loaded by |
|---|---|
| `.env.development` | `npm start` (Vite dev server, development mode) |
| `.env.production` | `npm run build`, locally **and** in both deploy workflows (production mode) |
| `.env.acceptance` | Nothing. No script passes `--mode acceptance`. The ACC workflow builds in production mode and overrides `VITE_BACKEND_URL`, `VITE_KEYCLOAK_URL` and `VITE_OPERATON_URL` with the acceptance backend, Keycloak and engine. |
| `.env.example` | Nothing — a template listing the variables. |

For a personal override, Vite also reads `.env.development.local`; `.gitignore` excludes
it and the other `.local` variants. The dev server's `/config.js` picks such an
override up as the inlined variables did before.

Only the build provenance, `VITE_BUILD_SHA` and `VITE_BUILD_RUN`, is still inlined into
the bundle by Vite: it describes the build, not the environment. The deploy workflows
inject it — see [Build Provenance](../../contributing/build-provenance.md); a local build
shows *local build*.

!!! warning "`operatonUrl` decides what a published DMN claims, not where it deploys"
    Deploy and evaluate both go through the Linked Data Explorer backend, which
    targets **its own** configured Operaton — so where a DMN lands in local
    development is decided by the local backend's `OPERATON_BASE_URL`, not by this
    setting. What this setting does decide is the evaluate endpoint the editor
    records for the decision and writes into the TTL as `cprmv:implementedBy`.
    Publishing from a local session therefore publishes a `localhost:8081`
    endpoint. Publish from acceptance or production, whose builds name their own
    tier's engine: acceptance `https://acc.operaton.open-regels.nl`, production
    `https://operaton.open-regels.nl`.

---

## Build and preview locally

```bash
npm run build     # vite build → dist/
npm run preview   # serves dist/ on http://localhost:3000
```

`npm run build` runs in production mode, so it reads `.env.production`: a local build
writes a `dist/config.js` that points at the **production** backend,
`https://backend.linkeddata.open-regels.nl`. The deploy workflows get their acceptance or
production backend by setting `VITE_BACKEND_URL` on the build step, not from
`.env.acceptance`, and check the `dist/config.js` they are about to ship. Because the
endpoints live in `config.js`, one build can serve any environment once its `config.js`
is replaced — which is what the container image does at start-up.

`npm run preview` uses the same fixed port as the dev server:
`preview: { port: 3000, strictPort: true }`. The stack-free journeys
(`npm run test:e2e:stack-free`) serve `dist/` on `:4174` instead — see
[Testing](testing.md#end-to-end-journeys-need-a-live-stack).

---

## Tests and hooks

```bash
npm run test:ci   # everything, once, with coverage
npm test          # watch mode
```

See [Testing](testing.md) for the per-layer scripts, the Playwright journeys and the
current test count. `npm run test:runtime-config` and `npm run test:serve` run the
self-tests of the runtime-config generator and the container image's server, outside
Vitest.

Husky installs two hooks:

| Hook | Runs |
|---|---|
| `pre-commit` | `npx lint-staged` — `prettier --write` and `eslint --fix` on staged files under `src/`, and `prettier --write` on `package.json` |
| `pre-push` | `npm run deps:check`, then `npm run lint`, then `npm run check-format` |

Neither hook runs the tests. The ACC deploy workflow runs `npm run lint` and
`npm run test:ci` before it builds, and the journeys after it, so a failing test blocks
the pull request — but the feedback arrives in CI rather than on your machine. Run `npm run test:ci` yourself before
pushing.

!!! warning "In a new `git worktree`, run `npm ci` before committing"
    Without it neither hook runs, and nothing says so. Husky sets `core.hooksPath` to
    `.husky/_`, a relative path that git resolves in each worktree, and that directory is
    generated by `npm ci` (through `prepare`), not tracked. Git treats a hooks path that
    does not exist as no hooks, so the commit and the push exit 0. CI repeats every check
    the hooks make and the required checks gate the merge, so a skipped hook costs time,
    not safety.

---

## Getting a change to ACC

!!! danger "`acc` accepts pull requests only"
    The `acc supply-chain gate` ruleset on `acc` requires a pull request and four
    passing checks, with no bypass actors. A direct push is rejected, for the
    repository owner as much as anyone.

| Required check | Workflow |
|---|---|
| `audit` | `zizmor.yml` (Supply-chain audit) |
| `scan` | `semgrep.yml` (Semgrep) |
| `Build and deploy ACC` | `azure-static-web-apps-orange-beach-0574c2a03.yml` (Deploy ACC) |
| `lockfile-review` | `zizmor.yml` (Supply-chain audit) |

```bash
# 1. Work on a branch, never on acc directly
git checkout -b feature/your-topic

# 2. Commit, push the branch, and open a pull request against acc
git push -u origin feature/your-topic
gh pr create --base acc

# 3. Watch the required checks
gh pr checks

# 4. Merge once green. Merging is the push to acc, and triggers the deploy.
gh pr merge <n> --merge
```

The repository allows merge commits only — squash and rebase merging are disabled — and
deletes the head branch on merge.

**Preview deployments.** The Deploy ACC workflow's `changes` job lists the pull
request's files. `Build and deploy ACC` builds and uploads a Static Web Apps preview only
when at least one file falls outside `docs/`, `.claude/` and `*.md`. For a docs-only pull
request the job is skipped, which reports success, so the required check is still
satisfied. If the `changes` job itself fails, the build runs anyway.

See [Deployment](deployment.md) for the pipeline and
[Supply-Chain Pinning](../../contributing/supply-chain.md) for the gate.

---

## Maintainer scripts

These are not part of day-to-day development; several are run at each release.

| Script | What it does |
|---|---|
| `npm run lint:fix` | `eslint . --fix` |
| `npm run format` | `prettier --write .` |
| `npm run check-supply-chain` | Checks that each pinned GitHub Actions digest resolves to the version its comment claims, and that `SECURITY-PIPELINE.md` still matches the workflows. `--offline` skips the API. |
| `npm run check-mirror` | Compares `acc` and `main` on the `gitlab` mirror with GitHub. Never pushes; prints the command and exits 1 on drift. |
| `npm run check-previews` | Lists Azure Static Web Apps preview environments with no open pull request. Needs an Azure login. Never deletes. |
| `npm run audit:signatures` | Runs `npm audit signatures` over the installed tree: registry signatures, and provenance attestations where a package has them. Needs `npm ci` first. The required `audit` job runs the same script. |
| `npm run sbom` | Writes the release SBOM (CycloneDX, production dependencies only) to `docs/sbom/`. |
| `npm run sbom:check` | Exits 1 if this version's SBOM is missing or no longer matches the lockfile; the fix is `npm run sbom`. Run it after `npm run sbom` and after anything that moves the lockfile before the release commit. |
