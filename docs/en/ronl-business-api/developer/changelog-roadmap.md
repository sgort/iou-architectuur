---
component: RONL Business API
---

# Changelog & Roadmap

---

## Changelog

## v2026.12.5 — ACC Gets Its Own Process Engine, and the E2E Gate Works Every RIP Phase (December 2026)

> The engines: [Operaton deployment](deployment/operaton.md), [Deployment overview](deployment/overview.md), [Caddy](deployment/caddy.md). The frontend's engine address: [Frontend deployment](deployment/frontend.md#runtime-configuration-configjs), [Container images](deployment/container-images.md), [Environment variables](../reference/environment-variables.md#runtime-configuration-configjs). Pipeline: [CI/CD](cicd.md), [lockfile review](cicd.md#lockfile-review-what-a-lockfile-change-contains). Tests: [E2E](testing/e2e.md), [Infra-board tests](testing/dashboards/infra-board.md#e2e), [Testing](testing/overview.md).

**ACC has its own Operaton engine** ([#547](https://github.com/open-regels/ronl-business-api/issues/547)). What is deployed or started on ACC no longer lands in the engine production uses. The ACC engine runs Operaton 2.1.5 on its own PostgreSQL 16 database, on the VM that also runs ACC CPRMV and ACC Keycloak; it requires a login from the first start and is limited in memory and CPU. A reconciler on the VM compares the merged compose file with what runs every two minutes and deploys the difference, so a change to the engine is a merged pull request. Each deploy dumps the database first, a failed deploy with the same images goes back by itself, a lower Operaton or PostgreSQL major version is refused, and an engine that answers without a login is stopped. Its public site keeps the rule paths open — reading process, decision and deployment definitions and evaluating a decision — so published links to rules keep working; everything else needs a login. Three scripts set it up through Azure without SSH, and an owner's script sets the passwords and switches the LDE or RBA backend on ACC to the engine or back. The RBA and LDE ACC backends, the CPSV Editor on ACC and the Cockpit links were switched on 25 December; ACC started empty. Production stays on `operaton.open-regels.nl`, which is not upgraded further: its move to a hosted engine is [#610](https://github.com/open-regels/ronl-business-api/issues/610).

**Each environment links to its own engine.** The *Operaton Cockpit* card under Gereedschap opens the engine of the environment it is on. The `rba-frontend` image needs a new setting, `OPERATON_URL` — the engine's base URL without `/engine-rest` (`VITE_OPERATON_URL` in a build) — and refuses to start without it, naming it; the ACC and production workflows check the value before a deploy. **Process models are now deployed to production separately**, because each environment has its own engine; the promotion guide says so, and the E2E suite refuses to write to production's engine unless that is confirmed (`CONFIRM_PROD=1`).

**The E2E suite works the nine remaining RIP phases.** R2.3, R3.1, R3.2, R4.1 (two routes), R5.1 to R5.4 and R6.1 are worked through on the Infra-board as R2.1 already was: start the phase for a project that finished the previous one, complete every task, and find the project under Gereed, along the routes Infra took in its own test on ACC. Forms are filled from the definition the page receives. The new tests are skipped against production, whose rate limit is too low for them. The gate checks out linked-data-explorer at its current `acc`, whose fixture bundle holds all twelve phases. Two tests no longer fail on timing. On the release pull request the E2E gate ran 80 tests in 19 specs: 73 passed, 1 flaky (passed on retry), 6 skipped.

**The dependency gate checks the origin and hash of every npm package** ([#606](https://github.com/open-regels/ronl-business-api/pull/606)). The required `lockfile-review` check verifies that every package in the lockfile is the npm registry's own tarball of that name and version, with the hash the registry publishes; each `package.json` is compared with the lockfile's copy; a second lockfile, or one that is not a regular file, is refused. A lockfile edited by hand has to be regenerated with npm.

**Also in this release.** Daily site and status checks for the ACC engine (`operaton-acc-site.yml`, `operaton-acc-status.yml`), and its runbook. The backend package keeps version `2026.12.4`, so the backend's `/v1/health` reports `"version": "2026.12.4"` on this release. The release SBOM is `docs/sbom/ronl-business-api-2026.12.5.cdx.json`. The [suites](testing/overview.md) stand at 6,066 tests in 372 files, all passing (measured on 25 December on a tree identical to `main` `cb8e115`).

**What stays open.** [#610](https://github.com/open-regels/ronl-business-api/issues/610): production's engine. [#609](https://github.com/open-regels/ronl-business-api/issues/609): without `OPERATON_BASE_URL` a development backend falls back to production's engine. [#602](https://github.com/open-regels/ronl-business-api/issues/602): the backend image does not create its `audit_logs` table. [#196](https://github.com/open-regels/ronl-business-api/issues/196): the production VM.

**Shipped.** Release [#612](https://github.com/open-regels/ronl-business-api/pull/612), promoted in [#613](https://github.com/open-regels/ronl-business-api/pull/613) on 25 December. Production runs build `cb8e115` · #26.

---

## v2026.12.4 — R2.1 Records a Project's Case Folder in eDOCS, and ACC Keycloak Moves Under a Reconciler (December 2026)

> The case folder: [Infra-board](../user-guide/infra-board.md#starting-a-project-on-a-phase), [The case folder template](../user-guide/infra-board.md#the-case-folder-template), [Documents](../features/documents.md), [Backend development](backend-development.md#edocs-service-and-external-task-worker), [Environment variables](../reference/environment-variables.md#edocs), [Keycloak realm](../reference/keycloak-realm.md#general). ACC Keycloak: [Keycloak deployment](deployment/keycloak.md), [Caddy](deployment/caddy.md), [CI/CD](cicd.md). Tokens: [Authentication & IAM](../features/authentication-iam.md#validating-a-token), [Security & compliance](../features/security-compliance.md). Tests: [Infra-board tests](testing/dashboards/infra-board.md), [Testing](testing/overview.md).

**A project chooses its eDOCS case folder at the start of R2.1** ([#577](https://github.com/open-regels/ronl-business-api/pull/577)). The start form has a block *Zaakmap in eDOCS*: the case folder template, a copy changed for this project only, or an existing eDOCS folder by number. The choice is recorded before the process starts, and the process gets the variable `zaakmapKeuze`; *Aanmaken projectmap eDOCS* follows it and still never holds a project up. Running projects are not affected.

**Infra can edit the case folder template** ([#575](https://github.com/open-regels/ronl-business-api/pull/575), [#576](https://github.com/open-regels/ronl-business-api/pull/576)). Beheer › *Zaakmap-sjabloon* shows the default case folder of RIP projects as a branch diagram, with the eDOCS templates in the folders their documents are filed in. People with the new realm role `infra-zaakmap-beheer` can change folders and templates and save a new version, which applies to projects that start later; the rest of the team can look. Each tenant keeps numbered versions — Flevoland starts with version 1, taken from case folder 28103 — and each project keeps its own copy, so a later version never changes a running project. Two people cannot overwrite each other's version. The API refuses a broken structure, naming the folder or template that is wrong. After deploy, production needs the role: create it with `scripts/keycloak-add-rip-roles.sh` (`ROLE_PREFIX=infra-zaakmap-`) and grant it to the people who maintain the template; ACC has it.

**R2.1 can create the case folder in eDOCS, where that is switched on** ([#589](https://github.com/open-regels/ronl-business-api/pull/589)). When a project has no case folder and creation is enabled, RBA creates it from the structure chosen at the start, `<number> <name>` with every subfolder `<number>-<code> <name>`, records it on the project as soon as it exists, and continues a half-made one on the next run; the step asks the engine for a ten-minute lock. Two new settings: `EDOCS_CASE_FOLDER_CREATE_ENABLED` (off by default; nothing changes without it) and `EDOCS_CASE_FOLDER_DEPARTMENT` (default `B29 INFRA PROJ`). It needs an eDOCS account that may create folders; on ACC and production creation is off until eDOCS there provides one ([#590](https://github.com/open-regels/ronl-business-api/issues/590)), and R2.1 starts without a case folder while the chosen structure stays recorded with the project. Projects also find an Infra case folder kept as an ordinary folder, not only as a workspace, and eDOCS's refusal for missing rights (HTTP 206) now counts as a failure, so a document is no longer recorded as filed when it is not ([#574](https://github.com/open-regels/ronl-business-api/pull/574)).

**Uploads go into the subfolder of their template** ([#594](https://github.com/open-regels/ronl-business-api/pull/594)). An upload on a RIP task is filed into the subfolder its eDOCS template is linked to, matched on folder code rather than name; without a match, or when eDOCS fails while looking, at the top level as before, and the upload never fails on this. The panel says *Bezig met uploaden naar eDOCS… Dit kan even duren.* and afterwards which folder the file went into.

**The project page follows the automatic steps** ([#591](https://github.com/open-regels/ronl-business-api/pull/591), [#592](https://github.com/open-regels/ronl-business-api/pull/592), [#595](https://github.com/open-regels/ronl-business-api/pull/595)). After a task is completed it reads history and open tasks again every 3 seconds, for at most 3 minutes per step, so the diagram moves on and the next task appears without a refresh. The header has a new cell, *Zaakmap eDOCS*, with the case folder's number and name, *Nog niet aangemaakt* before R2.1 has one, or *Gesimuleerd (eDOCS stub)*.

**ACC Keycloak moved to its own VM and is deployed by a reconciler** ([#578](https://github.com/open-regels/ronl-business-api/issues/578), [#582](https://github.com/open-regels/ronl-business-api/pull/582)–[#588](https://github.com/open-regels/ronl-business-api/pull/588)). On 22 December ACC Keycloak moved to the VM that runs ACC CPRMV, behind CPRMV's Caddy, with the same Keycloak 23 image (pinned by digest), hostname and realm keys; `keycloak-compare-realms.sh` was the check before DNS moved. Its site file gates the admin console, the admin API and the `master` realm on an allowlist, refuses `;` path parameters that would bypass the gate, and fails closed when the list is missing or empty ([#551](https://github.com/open-regels/ronl-business-api/issues/551), for ACC); CI validates it against CPRMV's Caddy daily. A release is the content of `deployment/keycloak-acc/compose.yml` and the login theme: a timer deploys every change merged into `acc`, swaps a theme without restarting, takes a database dump before any other restart, restores the previous release only when that is safe, and publishes its status, which a daily workflow checks. This replaces the hand deploy of ACC Keycloak ([#196](https://github.com/open-regels/ronl-business-api/issues/196)); the old VM's ACC Keycloak is removed. ACC Keycloak now sends each security header once ([#583](https://github.com/open-regels/ronl-business-api/pull/583)).

**Security fixes.** The backend accepts only access tokens as bearer tokens: an ID token issued to the frontend's client passed the signature, issuer and audience checks, and now gets `401 INVALID_TOKEN` like a refresh token or a token without `typ` ([#580](https://github.com/open-regels/ronl-business-api/pull/580), [#482](https://github.com/open-regels/ronl-business-api/issues/482)). `getUser()` no longer writes the decoded token, and with it a citizen's `bsn`, to the browser console, and a test fails on any console call there ([#581](https://github.com/open-regels/ronl-business-api/pull/581), [#477](https://github.com/open-regels/ronl-business-api/issues/477)). The Entra provider is hidden on the Keycloak login form with `hideOnLoginPage`, the key Keycloak 23 reads, and the login theme's provider list passes axe's list rule ([#579](https://github.com/open-regels/ronl-business-api/pull/579), [#497](https://github.com/open-regels/ronl-business-api/issues/497)).

**Also in this release.** Phases that are not deployed are readable in the Beheer menu, and the green *Gedeployed* label is darker, both for WCAG AA. `axios` ^1.22.0 in pa-cockpit, `concurrently` ^10.1.0, and Alpine 3.25.0 for the local `operaton-init` container. The release SBOM is `docs/sbom/ronl-business-api-2026.12.4.cdx.json`.

**What stays open.** [#590](https://github.com/open-regels/ronl-business-api/issues/590): case folder creation on ACC and production. [#593](https://github.com/open-regels/ronl-business-api/issues/593): two projects with the same project number can share one case folder. [#603](https://github.com/open-regels/ronl-business-api/issues/603): the ACC Keycloak compose test fails on Windows, and five reconciler checks cannot fail. [#196](https://github.com/open-regels/ronl-business-api/issues/196): the production VM.

**Shipped.** Release [#598](https://github.com/open-regels/ronl-business-api/pull/598), promoted in [#600](https://github.com/open-regels/ronl-business-api/pull/600) on 23 December. Production ran build `9daf602` · #25.

---

## v2026.12.3 — The Public Site Shows Which Version of the Rules It Describes (December 2026)

> What a reader sees: [Public site](../user-guide/public-site.md#versions-of-a-services-rules). What the catalogue holds: [Regelcatalogus](../features/regelcatalogus.md#the-versions-of-a-services-rules). Where the versions come from: [CPSV Editor](../../cpsv-editor/user-guide/dmn-tab.md#the-version-of-the-rules). Tests: [Testing](testing/overview.md).

**The public site shows the versions of a service's rules** ([#570](https://github.com/open-regels/ronl-business-api/issues/570)). Since its v2026.12.5 the CPSV Editor publishes a list of versions with a service. A service's page on the public site now names the current version and its date under the title, says that the rules, concepts and DMN file on the page belong to that version, and lists every version in a table with its date and what changed. A version published as an example is marked *Voorbeeld*. The services tab of the Rule catalogue shows the current version too, and the pages written at build time hold the same texts. A service without versions looks as it did.

**The API gives the same list.** `GET /v1/public/regelcatalogus` and the rule items of `GET /v1/public/search` carry an optional field `versies`, with per version `nummer`, `huidig`, `datum`, `toelichting` and `voorbeeld`: the current version first, then from new to old. The order follows the link from each version to the one before it, because versions can share a date. When the versions cannot be read, the rest of the catalogue is served as usual with the versions last read; when a published list names two current versions, none is marked.

**What stays open.** Of an earlier version only the record is published, not its rules, so the site cannot show how an earlier version decided. The catalogue inside the caseworker portal does not show versions. The older open points of v2026.12.2 stand.

**Also in this release.** The release SBOM is `docs/sbom/ronl-business-api-2026.12.3.cdx.json`. There are no new settings and no dependency moved. The [suites](testing/overview.md) stand at 5,840 tests in 365 files, all passing.

**Shipped.** Release [#572](https://github.com/open-regels/ronl-business-api/pull/572) on 19 December. Production runs build `c96a905` · #24.

---

## v2026.12.2 — RBA Ships as Container Images, Reads Its Addresses at Start-Up, and Pull Requests Are Gated on the E2E Suite (December 2026)

> The images: [Container images](deployment/container-images.md), [Run IOU yourself](../../run-iou-yourself/index.md). The frontend's addresses: [Frontend deployment](deployment/frontend.md#runtime-configuration-configjs), [Frontend development](frontend-development.md#runtime-configuration), [Local development](local-development.md), [Troubleshooting](troubleshooting.md). The backend's settings: [Environment variables](../reference/environment-variables.md), [AI assistant](mcp-ai-assistant.md). Pipeline: [CI/CD](cicd.md#e2e-the-frontend-suite-on-every-pull-request-into-acc). Tests: [E2E](testing/e2e.md), [Testing](testing/overview.md).

**The backend and the frontend ship as container images.** `rba-backend` and `rba-frontend` are published to `ghcr.io/open-regels` for organisations that run RBA themselves, and for the E2E gate ([#553](https://github.com/open-regels/ronl-business-api/issues/553)). `images.yml` builds and smoke-tests both on every pull request into `acc` and `main` and pushes nothing; on every push to `acc` or `main` it publishes them with a BuildKit SBOM and a signed build-provenance attestation, pulls each back by digest and smoke-tests it again. Tags: `sha-<commit>` always, `acc` or `stable` per branch, and on `main` the release version, never moved once it exists. `gh attestation verify` proves an image came from this repository's workflow. The backend image installs the production dependencies from the lockfile, as the Azure deploy package does, runs as `node` on port 8080 with only `logs/` writable, and fails its build if the code or the OpenAPI document names a tier host. The frontend image writes `config.js` from `API_URL`, `KEYCLOAK_URL` and `LDE_API_URL` at start-up and refuses to start without them. ACC, production and the previews are unchanged: they keep their own Azure builds.

**The frontend reads its addresses at start-up.** The backend, Keycloak and Linked Data Explorer addresses, with the Keycloak realm and client, are no longer built into the JavaScript ([#552](https://github.com/open-regels/ronl-business-api/issues/552)). `index.html` loads `config.js` before the app, so one build can serve any environment. ACC and production behave as before: their builds write `dist/config.js` from `.env.acceptance` and `.env.production`, and both Azure frontend workflows now run `scripts/runtime-config.mjs --check-dist` before they deploy, which fails unless `config.js` names that tier and no tier hostname appears in `dist/assets/`. `src/config.ts` is the only reader, and an ESLint error forbids reading the addresses from `import.meta.env` again. Without `config.js`, or with a setting missing, the page shows one Dutch sentence naming it and does not start sign-in. The generator is linked-data-explorer's and ttl-editor's `scripts/runtime-config.mjs`, copied unchanged with its fingerprint test.

**The backend names no tier host.** `LDE_API_URL` no longer defaults to the ACC Linked Data Explorer and is always required; `CPRMV_URL` no longer defaults to the ACC CPRMV and is required while `MCP_ENABLED` and `CPRMV_MCP_ENABLED` are both on. Without them the backend refuses to start and names the setting. ACC was given both before this deployed (`scripts/azure-acc-lde-cprmv-settings.sh`); production already set both. A local `packages/backend/.env.development` needs them too. `/v1/openapi.json` now fills in, per response, this instance's server — `PUBLIC_URL`, a new optional setting, or else the request's Host and `X-Forwarded-Proto` — and its Keycloak token URL, so ACC and production each list only themselves, where both used to list production and acceptance.

**Pull requests into `acc` are gated on the E2E suite.** A new workflow, `e2e.yml`, runs the frontend's Playwright suite on every pull request into `acc`, on a stack it starts on the runner; it never touches ACC or another shared tier ([#265](https://github.com/open-regels/ronl-business-api/issues/265)). linked-data-explorer's stack action starts Keycloak with RBA's realm and login theme, Operaton and the LDE backend; `scripts/e2e-stack.sh` starts RBA's Postgres, Redis, backend and frontend; the process bundle is deployed through the LDE backend. `scripts/e2e-plan.mjs` builds the side a pull request changes and takes the other from its `acc` image, pinned by digest. Every external integration is stubbed or pointed at an `.invalid` host; a GitLab stand-in, `scripts/e2e-gitlab-stub.mjs`, answers the Infra-board's use-case lists. The realm export now selects the RONL login theme and Dutch as its only language, as on ACC. *E2E* has been a required check on `acc` since its first green run. The release's own run: 67 tests, 61 passed and 6 skipped.

**Also in this release.** The Officiële Bekendmakingen endpoint is the setting `OB_SRU_BASE`, defaulting to the same address (`https://repository.overheid.nl/sru`), like `TK_API_BASE` and `EU_API_BASE` beside it; unset, the backend behaves as before. An incomplete lockfile is refused: linked-data-explorer's check is ported unchanged, and the required `lockfile-review` job, `npm run deps:check` and the pre-push hook run it ([#550](https://github.com/open-regels/ronl-business-api/pull/550)). Node.js 24.23.0 in `.nvmrc` and the tooling literals ([#546](https://github.com/open-regels/ronl-business-api/pull/546)). `actions/setup-node` v7.2.0, pinned by digest in every workflow that uses it, with its row in the pin register ([#548](https://github.com/open-regels/ronl-business-api/pull/548)); `check-supply-chain` verifies a pin by a commit on another repository's branch, as the stack action's is, and its 13 tests now run before the check. Prettier 3.10.2 ([#555](https://github.com/open-regels/ronl-business-api/pull/555)) and `@testing-library/user-event` ^14.6.14 in pa-cockpit ([#549](https://github.com/open-regels/ronl-business-api/pull/549)). The ProcessView specs start their own data and remove it afterwards, and `RipR22Process` and `RipR24Process` are now required by the suite's global setup ([#560](https://github.com/open-regels/ronl-business-api/issues/560)); a local stack needs `npm run e2e:deploy-fixtures` once more. The release SBOM has 470 components (npm 11.21.3). Unit tests were re-measured on 17 December: 364 files and 5,810 tests, all passing, three files and 44 tests more ([Testing](testing/overview.md)). `PUBLIC_URL` and `OB_SRU_BASE` are new, optional settings; `LDE_API_URL` is now required everywhere.

**What stays open.** [#554](https://github.com/open-regels/ronl-business-api/issues/554): the frontend image serves tenant paths the root page, so a shared link shows the generic title and description. RBA is not yet in the organisation compose stack ([linked-data-explorer#473](https://github.com/open-regels/linked-data-explorer/issues/473)). [#497](https://github.com/open-regels/ronl-business-api/issues/497): the Flevoland provider on the Keycloak login form fails three accessibility scans on ACC. [#196](https://github.com/open-regels/ronl-business-api/issues/196): the VM's images.

---

## v2026.12.1 — React Router 7 Clears the Production Advisories, and Machine-to-Machine Completion Checks a Task's Documents (December 2026)

> The document gate and its roles: [Tasks](../features/tasks.md#completing), [Operaton MCP client](operaton-mcp-client.md#m2m-operaton), [Operaton access patterns](operaton-access-patterns.md#pattern-3-ronl-business-api-m2m-routes-v1m2m), [Authentication & IAM](../features/authentication-iam.md), [Infra-board](../user-guide/infra-board.md#documents-at-a-task), [Frontend development](frontend-development.md#taskformviewer), [BPMN design criteria](../reference/bpmn-design-criteria.md#linked-documents-werkwijze-b-and-b), [Processes](../features/processes.md#swimlane-model-of-a-process). Test accounts and the DSO map client: [Keycloak realm](../reference/keycloak-realm.md#test-users), [Keycloak deployment](deployment/keycloak.md#changing-the-realm-on-acc-and-prod). Operations: [Backend development](backend-development.md#middleware-stack), [Environment variables](../reference/environment-variables.md#logging), [AI assistant](mcp-ai-assistant.md#legislation-tools-cprmv). Pipeline: [CI/CD](cicd.md#dependency-audit-daily-on-acc-and-main), [security.txt](deployment/caddy.md#securitytxt). Tests: [Testing](testing/overview.md).

**React Router 7, and the production audit is clean.** `react-router-dom` 6 carried advisories that only React Router 7.18 fixes: open redirects through a backslash in `<Link>` and through a tab character in `redirect()` paths, unsafe reflection in `deserializeErrors`, and a ReDoS in `matchPath` on trailing slashes, accepted until March 2027. `react-router` 7.18.7 now replaces `react-router-dom` in the frontend, the public site and the PA-demo, and is PA-Cockpit's peer. The apps use only the declarative router, which `react-router` itself exports in 7; no app uses a data router. Imports and `vi.mock` calls in 46 source files name `react-router`, and the lockfile drops `@remix-run/router`. The four React Router 6 rows leave the accepted-risk table in `SECURITY-PIPELINE.md`, and the ReDoS entry leaves `audit-accepted.json` ([#542](https://github.com/open-regels/ronl-business-api/issues/542), closing [#395](https://github.com/open-regels/ronl-business-api/issues/395)). `cross-spawn` 7.1.1 clears the critical and two high advisories behind the failing daily audit of [#516](https://github.com/open-regels/ronl-business-api/issues/516), which a clean run of the audit on 13 December 2026 closed; all three need Windows, the backend runs on a Linux App Service, and the package reaches production through `@modelcontextprotocol/sdk`. The daily audit now reports no production advisory ([#543](https://github.com/open-regels/ronl-business-api/issues/543)). dompurify goes to 3.5.0, and the audit script reads `audit-accepted.json`: a production high or critical advisory listed there with a reason, an issue and an `until` date is reported but does not fail the audit until that date ([#528](https://github.com/open-regels/ronl-business-api/issues/528)).

**Machine-to-machine completion checks a task's documents.** `POST /v1/m2m/task/{id}/complete` now drops `linkedDoc_*` variables and runs the same document check as `POST /v1/task/{id}/complete`, refusing with `422 LINKED_DOCUMENT_MISSING` while a linked document, a figure, a folder checklist or the kredietcheck is missing ([#529](https://github.com/open-regels/ronl-business-api/issues/529)). The RIP document routes admit a caseworker, an admin or an Infra-board role (`infra-medewerker`, `infra-projectteam`, a `rip-*` role); `/v1/edocs` stays caseworker or admin. Linking follows the rule for completing: a candidate group of the task, or its assignee. In the realm export the four RIP role accounts lose `caseworker`, so they behave as a RIP-only user does, and `test-infra-ontwerper-flevoland` works the R2.2–R2.4 document tasks of the design and cost roles ([#532](https://github.com/open-regels/ronl-business-api/issues/532)). The caseworker inbox reads Infra-board documents only for a task of a RIP phase; `GET /v1/rip/instances/{id}/documents` returns `uploadMaxBytes` (`EDOCS_LINKED_UPLOAD_MAX_MB`), and the panel refuses a larger file by it instead of a fixed 20 MB; and swimlane nodes draw their linked (B/B+) documents, marked apart from the generated ones ([#531](https://github.com/open-regels/ronl-business-api/issues/531)). An upload to a project without a projectmap now shows its document under the notice, *Geüpload naar eDOCS, niet in de projectmap*, where before nothing on screen changed and the upload was repeated; and `edocsWorkspaceError` says why the R2.1 step found no projectmap ([#534](https://github.com/open-regels/ronl-business-api/issues/534)). Together these close [#498](https://github.com/open-regels/ronl-business-api/issues/498), the findings on v2026.11.6's document flow.

**The Infra-board asks the engine once per list.** A board load asked Operaton for the active and the completed list of each of the twelve RIP phases separately, which ACC's engine queued for seconds. `getRipPhaseLists` asks once for every phase and once for the four variables the rows show, so a board load drops from about 63 engine queries to about 28; a list now succeeds or fails as a whole ([#536](https://github.com/open-regels/ronl-business-api/issues/536)). A request that takes at least `SLOW_LOG_MS` (default 500) is logged as *Slow request*, at `info`, with how many Operaton calls it made and how long they took; a single Operaton call that slow logs *Slow Operaton call* ([#535](https://github.com/open-regels/ronl-business-api/issues/535)). R2.1 draws *Uitvoeren PSU* in the Projectleider row, and the swimlane parser leaves out a lane without a flow node ([#541](https://github.com/open-regels/ronl-business-api/issues/541), closing [#540](https://github.com/open-regels/ronl-business-api/issues/540)).

**Also in this release.** The repository moved from `sgort/ronl-business-api` to `open-regels/ronl-business-api` on 12 December 2026; `check-previews.sh` and the criteria link the lockfile review posts follow it, and GitHub redirects the old links. The assistant reaches CPRMV 0.4.3 on `/mcp/`: `CPRMV_URL` gets its trailing slash, `celex_cellar_by_celex` leaves the allow-list, and the system prompt falls back from `ref_ref_get` to `rules_rules` on a redirect ([#533](https://github.com/open-regels/ronl-business-api/issues/533), closing [#489](https://github.com/open-regels/ronl-business-api/issues/489)). The platform VM's `security.txt` files, expired since 21 March 2026, name `info@open-regels.nl`, are unsigned and expire on 1 December 2027; a new daily workflow, `security-txt.yml`, opens an issue 45 days before they expire ([#527](https://github.com/open-regels/ronl-business-api/issues/527), closing [#512](https://github.com/open-regels/ronl-business-api/issues/512)). A change to `packages/shared/styles/` alone no longer redeploys the backend, on `acc` or in a promotion ([#474](https://github.com/open-regels/ronl-business-api/issues/474)). The strict SBOM check compares content, not the npm that generated the file ([#481](https://github.com/open-regels/ronl-business-api/issues/481), [#539](https://github.com/open-regels/ronl-business-api/issues/539)). `scripts/keycloak-add-dso-map-client.sh` adds the `lde-batch` role and client with which the Linked Data Explorer's nightly DSO map workflow signs in ([#521](https://github.com/open-regels/ronl-business-api/issues/521)). The root `package.json` records the install-script decisions npm 12 will need ([#500](https://github.com/open-regels/ronl-business-api/issues/500)); `SECURITY-PIPELINE.md` documents that npm refuses a Renovate security fix younger than 14 days with `ETARGET` and gives the manual override ([#525](https://github.com/open-regels/ronl-business-api/issues/525)); zizmor-action moves to v0.9.2, zizmor stays at 1.29.0. `ChangelogPanel.test.tsx` reads every version toggle in one pass, 4.7 s → 1.0 s ([#504](https://github.com/open-regels/ronl-business-api/issues/504)). The OpenAPI description still documents 141 operations; it no longer calls the signing route the only `422` in the API. The release SBOM has 470 components, as before (npm 11.19.1). Unit tests were re-measured on 13 December: 361 files and 5,766 tests, all passing, one file and 46 tests more, and the fourteen script tests pass ([Testing](testing/overview.md)). The end-to-end suites were not re-run: no spec changed, so their figures predate React Router 7. `SLOW_LOG_MS` is a new, optional setting with a default.

**What stays open.** The RIP phase models, including the R2.1–R2.4 models that declare linked documents, are deployed on the ACC and the production process engines. [#497](https://github.com/open-regels/ronl-business-api/issues/497): the Flevoland provider on the Keycloak login form fails three accessibility scans on ACC. [#196](https://github.com/open-regels/ronl-business-api/issues/196): the VM's images.

---

## v2026.12.0 — Only the People a Task Names May Work It, and a Task's Form Waits for Its Documents (December 2026)

> Who may work a task: [Tasks](../features/tasks.md#claiming), [API design](../features/api-design.md#error-handling), [ValidSign signing](validsign-signing.md#the-routes-across-two-routers), [BPMN design criteria](../reference/bpmn-design-criteria.md#candidate-groups-decide-who-may-work-a-task). Documents at a task: [Infra-board](../user-guide/infra-board.md#documents-at-a-task), [Caseworker](../user-guide/caseworker.md#claiming-and-completing-a-task), [Frontend development](frontend-development.md#taskformviewer). Tests: [Testing](testing/overview.md), [Infra-board tests](testing/dashboards/infra-board.md#e2e).

**Only a task's candidates may claim, complete or sign it.** A process model names the roles for each task. Until now that decided which tasks a person saw in their list, and the routes that act on a task checked only the organisation. `POST /v1/task/{id}/claim`, `POST /v1/task/{id}/complete` and `POST /v1/validsign/task/{taskId}/package` now answer `403 NOT_CANDIDATE` unless the caller is in one of the task's candidate groups, is named as a candidate, or is its assignee. The candidates are read from the engine for the running task, after the organisation check. A task that names nobody is refused to everyone, and when the candidates cannot be read the request fails and nothing is done. A refusal is audited. A claimed task stays open to the rest of its group, because a claim cannot be released. Nothing changes on screen for someone working the tasks in their own list. The rule is in `auth/task-access.ts` ([#517](https://github.com/open-regels/ronl-business-api/pull/517)).

**A RIP task's form appears once its documents are read.** A form has its own submit button, so a form shown while the task's documents were still loading could be submitted before it was known what the task asks for. That submit was refused, and the notice was gone as soon as the documents arrived. The Infra-board and the caseworker inbox now show *Documenten laden…* first and the form after it; the form also appears when the documents cannot be read. A project without an eDOCS projectmap can now upload the document a task asks for: the error about the missing projectmap used to hide the upload button as well ([#518](https://github.com/open-regels/ronl-business-api/pull/518), closing [#508](https://github.com/open-regels/ronl-business-api/issues/508)).

**Also in this release.** The R2.1 end-to-end journey links the PSU-presentatie its model asks for. The no-access spec expects the Woo card to offer the Flevoland account, as it has since v2026.11.6. The OpenAPI description gives the three routes one shared `403`, `TaskRefused`; it still documents 141 operations. The unit tests count 360 files and 5,720 tests, all passing, one file and 25 tests more ([Testing](testing/overview.md)). No dependency moved: the release SBOM has 470 components, as before (npm 11.19.1). There are no new settings and no App Service change.

**What stays open.** [#498](https://github.com/open-regels/ronl-business-api/issues/498), the findings on v2026.11.6's document flow, except the stalled journey; the models that declare linked documents are still not deployed on ACC or production. [#497](https://github.com/open-regels/ronl-business-api/issues/497): the Flevoland provider shows on the Keycloak login form, which fails three accessibility scans on ACC. [#512](https://github.com/open-regels/ronl-business-api/issues/512): the platform VM's `security.txt` files expired on 21 March 2026. [#516](https://github.com/open-regels/ronl-business-api/issues/516), the daily dependency audit: `cross-spawn` (critical, on Windows only; both App Services run Linux) and `react-router` 6 (high), both in production since before this release.

---

## v2026.11.7 — Node 24, So npm Keeps the Fourteen-Day Cooldown, and No New Dependency Merges Unassessed (November 2026)

> Node 24: [Local development](local-development.md#prerequisites), [CI/CD](cicd.md#node-runtime), [Backend deployment](deployment/backend.md#azure-app-service-configuration), [Backend development](backend-development.md), [AI assistant](mcp-ai-assistant.md). The cooldown: [CI/CD](cicd.md#the-package-manager-cooldown), [Daily audit](cicd.md#dependency-audit-daily-on-acc-and-main). The register gate: [CI/CD](cicd.md#lockfile-review-what-a-lockfile-change-contains), [Quarterly review](cicd.md#dependency-review-quarterly-on-every-direct-dependency). Tests: [Testing](testing/overview.md#ci).

**Node 24, so npm enforces the cooldown.** The root `.npmrc` has set `min-release-age=14` since [linked-data-explorer#119](https://github.com/open-regels/linked-data-explorer/issues/119), but `.nvmrc` named Node 22.23.4. Its npm 10.9.9 reads the setting and ignores it without a warning, so every `npm install` on a workstation could resolve a version published minutes earlier. `.nvmrc` now names Node 24.22.3, which bundles npm 11.19.1: 24.22.2 in [#501](https://github.com/open-regels/ronl-business-api/pull/501), then 24.22.3 in [#502](https://github.com/open-regels/ronl-business-api/pull/502). In the root and in `packages/backend`, `engines` now requires `node >=24.22.1` and `npm >=11.10.0`, the first npm that enforces the key; hosted Renovate takes its npm from that floor too. Each App Service was switched to `NODE|24-lts` before the bump reached it: ACC before #501 merged into `acc`, PROD just before the promotion ([#510](https://github.com/open-regels/ronl-business-api/pull/510)). The backend now builds and runs on 24 on both. The Renovate rule that held Node 24 is removed; a later Node major waits as a Dependency Dashboard checkbox, to be ticked only once each App Service runs it. `scripts/check-deps.sh`, the first step of `npm run dev` and of `pre-push`, now fails below npm 11.10 instead of warning, and names `nvm use`. `operaton-mcp`'s `engines.node >=22.0.0` is a floor, and the assistant's Process Engine source works on ACC under 24.

**A daily proof that npm refuses.** `scripts/cooldown-proof.mjs` picks a version of a frequently published package, `@types/node` first, that is younger than the cooldown, and asks npm to install it in a temporary directory holding a copy of `.npmrc`. It passes only if npm refuses and the same command with `--min-release-age=0` succeeds, so a network failure can never pass as a refusal. With its tests, it runs daily as the *Cooldown proof* step of `dependency-audit.yml`, before the audit; a failure reaches the audit's tracking issue, and the job fails on the worse of the two results. Measured on 27 November 2026: npm 10.9.9 did not refuse; npm 11.19.1 and 12.2.2 did. `.npmrc` and `SECURITY-PIPELINE.md` no longer say that Renovate takes the stricter of two cutoffs, or that it retries a security update without the cutoff on `ETARGET`. Neither happens: with `min-release-age` in `.npmrc`, Renovate passes no `--before` and leaves the cutoff to npm, and its security pull requests pass no minimum age.

**A new direct dependency needs a recorded assessment before it merges.** The required `lockfile-review` check now also runs `scripts/dependency-gate.mjs`, ported from [linked-data-explorer#368](https://github.com/open-regels/linked-data-explorer/pull/368) in [#503](https://github.com/open-regels/ronl-business-api/pull/503). A direct dependency new to a manifest needs an entry in the new `dependency-register.json`: a verdict and a reason for each of the six criteria, the version assessed, and an outcome. The gate checks each entry against what the npm registry, the GitHub API and the lockfile say. It also blocks any package version the lockfile adds or changes that is younger than 14 days (`minReleaseAgeDays` in `lockfile-review.json`), which covers what `npm ci` does not. There are two ways through, and the comment logs each: a committed override, or a `cooldownOverrides` entry, that cites an open issue; or a Renovate security pull request whose `security` label `renovate[bot]` added, read from the GitHub API, which the gate waits up to 60 seconds for. No label a person sets will do. The job gains `issues: read` and `pull-requests: read`, and runs the gate's tests and `--check-register` before the comparison, so a malformed register fails even a pull request that leaves the lockfile alone. "New" now means new to that manifest, `peerDependencies` included; the old rule skipped a package already direct in another workspace, which is how `@axe-core/playwright` reached the frontend in #413 without a checklist. The comment's tick-box checklist is gone. The register starts with three entries assessed after the fact: `stylelint` at the root (added in #376; its footprint fails the criterion, and `svg-tags` has no licence recorded, [#499](https://github.com/open-regels/ronl-business-api/issues/499)) and `@axe-core/playwright` in `packages/public-site` and `packages/frontend` (MPL-2.0, test-only, as quarterly review #362 decided). The quarterly `dependency-review` now lists the register's open overrides and replacements, and the previous quarter's Renovate security exceptions, and retries the registry and GitHub after a 429 or a 5xx. ICTU recommendations 1 and 6.

**Also in this release.** GitHub Actions ([#461](https://github.com/open-regels/ronl-business-api/pull/461)): the tooling Node literal goes to 24.22.3 in `dependency-audit.yml`, `dependency-review.yml`, `sbom.yml`, `upstream-certs.yml` and both `zizmor.yml` jobs, and `zizmorcore/zizmor-action` goes to v0.8.1, which the pin register now records; zizmor itself stays at 1.29.0. `SECURITY-PIPELINE.md` now says how the action installs zizmor: since v0.8.0 from a pip lock file with `--require-hashes`, not from a digest-pinned container. Dependencies: lock file maintenance refreshes the transitive tree, with 130 packages updated (38 of them runtime) and 2 removed, none downgraded, each version at least 14 days old by the gate ([#458](https://github.com/open-regels/ronl-business-api/pull/458)). The runtime updates include the bpmn-io stack, axios 1.21.1, follow-redirects 1.16.3, express-rate-limit 8.7.4, jose 6.2.17 and marked 18.2.0, and Playwright moves to 1.65.1. Smaller updates: axios ^1.21.1 in pa-cockpit ([#506](https://github.com/open-regels/ronl-business-api/pull/506)); prettier 3.10.1, with nothing reformatted ([#507](https://github.com/open-regels/ronl-business-api/pull/507)); `@testing-library/user-event` ^14.6.10 ([#493](https://github.com/open-regels/ronl-business-api/pull/493)); and the local `redis:7.2-alpine` digest ([#492](https://github.com/open-regels/ronl-business-api/pull/492)). No application code changed. The OpenAPI description still documents 141 operations. The release SBOM has 470 components, one fewer (npm 11.19.1). No test file changed, so the unit tests still count 359 files and 5,695 tests, all passing: the backend's 115 files and 2,932 tests were re-measured on 28 November, and the other four workspaces stand as measured on 27 November. The self-contained script tests go from ten to twelve, with `cooldown-proof.test.mjs` (25 checks) and `dependency-gate.test.mjs` (130) ([Testing](testing/overview.md#ci)).

**What stays open.** [#498](https://github.com/open-regels/ronl-business-api/issues/498), the findings on v2026.11.6's document flow: none are addressed here. [#508](https://github.com/open-regels/ronl-business-api/issues/508): `rip-r21-journey.spec.ts` now stalls on an R2.1 task submit, the risk v2026.11.6 named — its completion waits for the PSU-presentatie — seen against localhost with the new models, which are not yet deployed on ACC or production. [#504](https://github.com/open-regels/ronl-business-api/issues/504): `ChangelogPanel.test.tsx` times out under the parallel frontend run on Node 24, and passes alone. [#500](https://github.com/open-regels/ronl-business-api/issues/500): npm 12 blocks install scripts by default, so `allowScripts` must be recorded before the toolchain reaches it. [#505](https://github.com/open-regels/ronl-business-api/issues/505): the static-site workflow comments still describe Node 22 as current. [#499](https://github.com/open-regels/ronl-business-api/issues/499): `svg-tags`' licence. [#196](https://github.com/open-regels/ronl-business-api/issues/196): the VM's images.

---

## v2026.11.6 — The Infra-board's Tasks Link Their eDOCS Documents, and the Backend Deploys Only From CI (November 2026)

> The Infra-board: [Infra-board](../user-guide/infra-board.md#documents-at-a-task), [Tasks](../features/tasks.md#completing), [Documents](../features/documents.md#documents-a-task-must-link), [BPMN design criteria](../reference/bpmn-design-criteria.md#linked-documents-werkwijze-b-and-b), [Environment variables](../reference/environment-variables.md#edocs), [API design](../features/api-design.md#error-handling), [eDOCS — Live Testing](testing/edocs-live-testing.md), [Backend development](backend-development.md#edocs-service-and-external-task-worker). The Woo-dashboard: [Entra ID](deployment/entra-id.md), [Getting started](../user-guide/getting-started.md#signing-in). Deploys: [Backend deployment](deployment/backend.md), [CI/CD](cicd.md#rolling-back). Test accounts: [Keycloak realm](../reference/keycloak-realm.md#test-users), [Local development](local-development.md#test-users). Flevoland's accent: [Municipality themes](../reference/municipality-themes.md#flevolands-palette).

**The Infra-board's tasks link the documents they produce in eDOCS.** In the R2.1 to R2.4 models, a task that produces a document kept in eDOCS (werkwijze B) or one with key figures (B+) shows **Documenten bij deze taak** above its form. You pick the document from the project's eDOCS projectmap — for the V&G collection, a folder — or upload a file, which is filed into the projectmap; you enter a B+ document's figures; you see which required documents a linked folder still lacks; and you answer the kredietcheck, which proposes *binnen* or *buiten projectkrediet* and asks for a reason when you choose otherwise. **Taak voltooien** stays disabled until nothing is missing, and the server checks the same: `POST /v1/task/{id}/complete` answers `422 LINKED_DOCUMENT_MISSING` with a `missing` list, stores the figures and the projectkrediet as `Long`, recomputes the kredietcheck's suggestion itself, and drops any `linkedDoc_*` sent with the completion. Links are written only by `POST /v1/rip/instances/{id}/documents/{slug}/link` and `…/upload`, which check the tenant first, then that the producing task is open and the caller is in its candidate groups, and are audit-logged. `GET /v1/rip/instances/{id}/documents` now lists every document the instance's model declares — generated (A) and linked (B, B+) — with its status, eDOCS number, live version, figures and checklist, plus the kredietcheck; `GET …/workspace` lists the projectmap as the person. A project page gets a **Documenten** panel per phase, and a phase page's WIP table an eDOCS column and the blockade. R2.4's *Projectraming DO* opens with R2.3's VO figures and projectkrediet, to confirm or change. The caseworker's Taken inbox renders the same block for a RIP task ([#488](https://github.com/open-regels/ronl-business-api/pull/488)).

**The models say which documents a task links.** Four BPMN attributes describe a document the process does not generate but must know about — `ronl:linkedDocumentRef`, `ronl:documentFigures`, `ronl:documentChecklist` and `ronl:kredietCheck` — while `ronl:documentRef` keeps meaning a generated (A) document. The R2.1–R2.4 models that carry them live in the Linked Data Explorer ([linked-data-explorer#362](https://github.com/open-regels/linked-data-explorer/pull/362)); the parser fixtures and `rip-bpmn-fingerprints.json` follow them, and swimlane nodes carry `linkedDocs` beside `docs`. Those models are not yet deployed on the ACC or the production process engines, so the document block and the B and B+ rows appear there only once they are.

**eDOCS, as the test library behaves.** A new R2.1 step, worker topic `rip-edocs-projectmap`, looks up the project's eDOCS workspace — creating it if none is found — and records it; it never fails the process, because creating a workspace still fails on the DM server, and a project without one goes on and is told it has no projectmap when it links. Uploading straight into a workspace is still refused, so with `EDOCS_WORKSPACE_UPLOAD_ENABLED` at its default, `false`, an upload goes to eDOCS on its own and is then filed into the projectmap with `POST /documents/{id}/references`; the link records the name eDOCS shows. `EDOCS_LINKED_UPLOAD_FORM` names the eDOCS profile form for those uploads (empty: `D_INTERN_NIEUW`), and `EDOCS_LINKED_UPLOAD_MAX_MB` caps a file at 20 MB by default; the upload route parses its own body, beyond the 1 MB the rest of the API accepts. The DM server ignores `filter` on `GET /workspaces`, so the workspace search — which until now returned the first workspace for every project — pages through the list and matches the project number itself ([#487](https://github.com/open-regels/ronl-business-api/issues/487) tracks the cost). eDOCS refusals are shown in Dutch, and an empty projectmap says what to do and offers **Opnieuw laden**. Starting the next phase selects projects by instance, so two projects with the same number no longer select together. The local realm gains four Flevoland test accounts for the document flow, one per RIP role: `test-infra-pl-flevoland` (`rip-projectleider`), `test-infra-po-flevoland` (`rip-projectondersteuner`), `test-infra-ao-flevoland` (`rip-ao`) and `test-infra-aandrager-flevoland` (`rip-aandrager`).

**The Woo-dashboard opens with the Flevoland account.** Flevoland IT created the Entra ID app role `IOU_WOO`, for the group `Flv-role-IOU-WOO-contributors`. The identity provider's eighth mapper, `role-iou-woo`, turns it into the realm role `woo-coordinatie`, synced on every login like the other four role mappers; `scripts/keycloak-add-entra-idp.sh` has been re-run locally, on ACC and on PROD. The Woo card now offers **Flevoland-account**, and the no-access dialog and the dashboard's own no-access panel name `IOU_WOO`. **Uitloggen** in the no-access dialog did nothing after a page reload and took two clicks otherwise: the dialog survives a reload in router state, where `keycloak-js` is not initialised, so `keycloak.logout()` threw. `logoutTo()` now goes to Keycloak's end-session endpoint itself when `keycloak-js` holds no session, and the dialog closes before the logout so the round trip cannot bring it back ([#490](https://github.com/open-regels/ronl-business-api/pull/490)).

**The backend deploys only from CI.** `deploy-backend-to-acc.sh` and `deploy-backend-to-prod.sh` are deleted. The backend reaches acceptance and production only through `azure-backend-acc.yml` and `azure-backend-prod.yml`, which install with `npm ci` from the root lockfile ([#35](https://github.com/open-regels/ronl-business-api/issues/35)). The scripts were the last place the deployed dependency tree was resolved from semver ranges on a developer machine, without a lockfile — ICTU recommendations 3 and 4. `SECURITY-PIPELINE.md` closes the exception *"The backend is deployed outside CI, and its dependencies are unpinned"*, as its register said it would close, and `.npmrc`, `.gitignore` and the workflow comments now describe the scripts as retired ([#491](https://github.com/open-regels/ronl-business-api/pull/491)).

**Flevoland's accent fill is pink.** Production has run this since 18 November 2026, promoted with v2026.11.5 by [#476](https://github.com/open-regels/ronl-business-api/pull/476) without a release cut; this release lists it ([#473](https://github.com/open-regels/ronl-business-api/pull/473)). For the Flevoland tenant the accent fill — rail cards, buttons, badges, chips, tab counts and the live badges — goes from yellow `#fec612` with dark text to pink `#e60078` with white text (4.53:1); dark text on the pink would be 3.55:1, below AA. A new shared token, `--rba-flevoland-pink-fill`, backs `--rba-accent-fill`. The warning fill stays yellow with dark text, and the Woo dashboard's yellow bucket takes the warning's text colour. For every tenant the rail-card subtitles on the Infra-board, Woo and PA-Cockpit lose their `opacity: 0.85`, which on the pink fell to 3.5:1. Flevoland IT's token files, the Keycloak theme and the `accent` in `tenants.json`, which nothing on screen uses, are unchanged. See [Municipality themes](../reference/municipality-themes.md#flevolands-palette).

**Also in this release.** vite ^6.4.6 in pa-cockpit, which the frontend and the PA demo compile in ([#485](https://github.com/open-regels/ronl-business-api/pull/485)); concurrently ^10.0.7, root tooling for the local dev servers ([#480](https://github.com/open-regels/ronl-business-api/pull/480)); alpine 3.24.4 for `operaton-init` in `docker-compose.yml`, local only ([#484](https://github.com/open-regels/ronl-business-api/pull/484)). The document chips get their own colour tokens, `--rba-doc-a`, `--rba-doc-b` and `--rba-doc-bp`, each with its tint and checked at AA. The OpenAPI description documents 141 operations, three more. The release SBOM has 471 components, as before (npm 11.19.1), and the workflows' `uses:` references are unchanged. The unit tests count 359 files and 5,695 tests, all passing, seven files and 253 tests more: the documents flow brings four backend and three frontend files ([Testing](testing/overview.md)).

**What stays open.** [#405](https://github.com/open-regels/ronl-business-api/issues/405), the next step of the Flevoland look; [#196](https://github.com/open-regels/ronl-business-api/issues/196), the VM's images, which keep ICTU recommendations 3 and 4 open for this repository; and [#487](https://github.com/open-regels/ronl-business-api/issues/487), the cost of reading the whole workspace list. Which eDOCS document type the secretariaat and the archive expect for these uploads is still to be agreed, which is why `EDOCS_LINKED_UPLOAD_FORM` exists.

---

## v2026.11.5 — Sign-In Only From Our Own Addresses, and the BRP Asks Who Is Looking (November 2026)

> The client: [Keycloak realm](../reference/keycloak-realm.md#client-ronl-business-api), [Keycloak deployment](deployment/keycloak.md#changing-the-realm-on-acc-and-prod), [Frontend deployment](deployment/frontend.md#keycloak-redirect-uris). BRP access: [BRP API endpoints](../reference/brp-api-endpoints.md#authentication), [JWT claims](../reference/jwt-claims.md), [Authentication & IAM](../features/authentication-iam.md#roles-and-authorization). Citizen starts: [Processes](../features/processes.md#who-owns-the-case). Signing: [ValidSign signing](validsign-signing.md#what-the-callback-accepts). Promotions and CI: [CI/CD](cicd.md).

**The sign-in client accepts only its own addresses.** `ronl-business-api` accepted every redirect URI and every web origin on ACC and PROD, and the frontend sent no PKCE: `keycloak-js` 23 sends a code challenge only when asked. The client is public, so an authorization code sent to an attacker's address could be exchanged for the user's session. The frontend now sends PKCE with `S256`. The realm export allows only `http://localhost:5173/*`, sets web origins and post-logout URIs to `+`, and requires `S256`. `scripts/keycloak-restrict-rba-client.sh` applies the same to a live realm and probes the result: the listed origins accepted, a foreign one refused, PKCE required or not. `RBA_PREVIEW_PREFIX` adds a wildcard for pull request previews on ACC, where that risk is accepted and web origins stay `*`; the script refuses it for production. On 17 November 2026 both realms were narrowed and PKCE was enforced on both ([#188](https://github.com/open-regels/ronl-business-api/issues/188)). This fix reached PROD before the release, through a promotion without a release cut ([#462](https://github.com/open-regels/ronl-business-api/pull/462)).

**A BRP lookup is your own, or part of your work.** `POST /v1/brp/personen` checked the token and nothing else. `auth/brp-access.ts` now decides before the upstream is called. `brp-raadpleger`, a new realm role that every caseworker holds through the `caseworker` composite, may look up anyone at `substantieel`, the level an Entra ID login carries. Anyone else may look up only their own record: at `hoog`, with a `bsn` claim on the token, and with a query naming that BSN and nothing else. Refusals are `403` problem details — `INSUFFICIENT_ASSURANCE`, `BSN_CLAIM_MISSING`, `BRP_SUBJECT_MISMATCH` — and are audited. The frontend takes the BSN from the token only, so its username table is gone. `scripts/keycloak-add-brp-raadpleger.sh` adds the role, the composite, the `bsn` mapper and the test citizens' BSN to a live realm and reads them back; it has run on ACC and PROD ([#319](https://github.com/open-regels/ronl-business-api/issues/319)).

**A citizen starts only what is offered.** `resolveStartTenant` refuses a citizen's start of any process outside the citizen services registry, also under their own tenant, with `403 PROCESS_NOT_OFFERED`; staff starts are unchanged ([#350](https://github.com/open-regels/ronl-business-api/issues/350)).

**Signing refuses what cannot work.** A signer whose e-mail address equals `VALIDSIGN_SENDER_EMAIL` gets `409 SIGNER_IS_SENDER` before anything is created in ValidSign, where it used to end in a bare `500` and an orphan package; the panel explains that a colleague has to sign and offers no retry ([#340](https://github.com/open-regels/ronl-business-api/issues/340)). The callback accepts only `Authorization: Basic <raw key>`, the form ValidSign sends; one signing on ACC logged six `basic-raw` callbacks and no rejections ([#150](https://github.com/open-regels/ronl-business-api/issues/150)). In stub mode a second click on **Onderteken** waits for the first and shows its result, instead of *Ondertekenen mislukt* for a signature that was recorded.

**One European Parliament source.** The scrape of *Ingediende teksten* is gone, with `EP_TEXTS_SUBMITTED_ENABLED`, `epTeksten` in `GET /v1/pa/sources/status`, its row in the cockpit's sources overview, and `cheerio`, which only it used. Its host refuses ACC, and the EP Open Data API already delivers these reports and motions. What only the scrape added was the committee: new EU signals carry none on any tier, and stored signals keep their label ([#57](https://github.com/open-regels/ronl-business-api/issues/57)).

**The Infra-board.** The task surface and the signing frame used `--v2-*` variables nothing defined, so their borders took the text colour and the task panel lost its background; they now use defined ones, and `css-tokens.test.ts` fails on any fallback-less `var(--v2-*)` no stylesheet declares ([#301](https://github.com/open-regels/ronl-business-api/issues/301)). **Ctrl+K** finds projects waiting between phases, from the rows the portfolio uses ([#382](https://github.com/open-regels/ronl-business-api/issues/382)). The deployment status and the phase counts come once from `RipActiveAcrossPhasesProvider`: two requests where there were six ([#78](https://github.com/open-regels/ronl-business-api/issues/78)).

**The findings of v2026.11.4 are resolved** ([#457](https://github.com/open-regels/ronl-business-api/issues/457)). `keycloak-add-entra-idp.sh` lowercases with `tr`, so it runs on bash 3.2. The frontend's production pattern includes `keycloak-themes/`, so a theme-only promotion runs the frontend suite on `main`. `SECURITY-PIPELINE.md` counts six local images.

**Also in this release.** `SECURITY-PIPELINE.md` gains a register of accepted Semgrep Supply Chain findings, with the reason, decision and revisit condition per advisory, because the platform's API does not return triage comments ([iou-architectuur#132](https://github.com/sgort/iou-architectuur/issues/132)); the certificate probe's `rejectUnauthorized: false` carries its reason and a `nosemgrep`. hono 4.13.16, `@hono/node-server` 2.1.6 and fast-xml-parser 5.12.0 clear eight Dependabot alerts. supertest moves to 7.3.1, the `@types/uuid` stub is gone, the backend no longer pins prettier itself, and importing the public site's `prerender.ts` no longer starts a prerender ([#364](https://github.com/open-regels/ronl-business-api/issues/364), [#365](https://github.com/open-regels/ronl-business-api/issues/365), [#287](https://github.com/open-regels/ronl-business-api/issues/287), [#290](https://github.com/open-regels/ronl-business-api/issues/290)). The `audit` job runs two more script tests. Still 45 `uses:` references across 15 workflows. The release SBOM has 471 components, 22 fewer (npm 11.19.1). Unit tests were re-measured on 18 November at the tree of `1784a72`: 352 files and 5,442 tests, all passing (backend 2,754, frontend 1,787, PA-Cockpit 516, PA-demo 109, public site 276), and the ten script tests pass. The end-to-end suites were not re-run: no spec, helper or configuration changed in this release.

**What stays open.** [#405](https://github.com/open-regels/ronl-business-api/issues/405), the next step of the Flevoland look, and [#196](https://github.com/open-regels/ronl-business-api/issues/196), the remaining VM images. The `bsn` claim comes from a user attribute until DigiD is real.

**Found while documenting it** ([#477](https://github.com/open-regels/ronl-business-api/issues/477), [#478](https://github.com/open-regels/ronl-business-api/issues/478)). `getUser()` writes the whole decoded token to the browser console, and that token now carries the `bsn` claim, so a signed-in citizen's BSN reaches the console; today that is a test number. The audit entry of a BRP lookup records only the first BSN of the query, so a refused list of the caller's own and another person's number shows only the caller's, and a caseworker's query by name records none. The OpenAPI description of the package route does not list `SIGNER_IS_SENDER` under its `409`.

---

## v2026.11.4 — Ended Cases Show Their Lists, and the Findings of Three Releases Resolved (November 2026)

> History reads: [Dynamic forms](../features/dynamic-forms.md#submitting). Starting a process: [Caseworker](../user-guide/caseworker.md#proces-starten), [Processes](../features/processes.md#who-may-start-it), [Frontend development](frontend-development.md#making-a-process-startable-by-caseworkers). The VM's Caddy: [Caddy](deployment/caddy.md). The Keycloak guard: [Keycloak deployment](deployment/keycloak.md). Promotions: [CI/CD](cicd.md).

**An ended case shows its dynamic lists.** v2026.11.3 parsed `Json` variables in the running instance's reads only. All ten history variable reads now go through one helper, `getHistoryVariables`: it reads deserialised, as before, and only when the result holds a `Json` variable does it read again with `deserializeValues=false` and parse those values, matched by row id — what `getProcessVariables` does for a running instance. So a form-js dynamic list on an ended instance comes back as its rows, through `GET /v1/process/:id/historic-variables`, the machine-to-machine historic route and the archive, while Java-serialised `Object` variables — decision results such as `completenessResult` and `svbResult` — stay objects. The variable hints read only names and types, without deserialising. A `Json` value that is not valid JSON no longer fails a read, running or historic: `fromJsonVariableText` keeps it as its text and logs it. The first version of this fix (7f6fe20) read every history variable undeserialised, which turned those decision results into base64 text; its commit message still says so, and the release replaced it (aaeb7b5) before it shipped.

**Proces starten counts every start form.** `hasStartForm` also counts a non-empty `camunda:formKey` on the process's own start event, not only a `camunda:formRef`, and the OpenAPI description of `GET /v1/process/startable` says *by formRef or formKey*. Such a process opens the start form viewer instead of starting with no variables. The viewer shows Camunda Forms only, so a process whose `formKey` is an embedded or expression form reports that no form is available and cannot be started from the section — by design, rather than starting it without its form. The row button reads **Start proces**, and its accessible name starts with the visible text, *Bezig…* included, while a start runs (WCAG 2.5.3).

**The pipeline tests what it relies on.** `test:stylelint` — the tests of the custom `rba/selector-root-class` rule and the lint summary — ran in no workflow or hook; it now runs in `zizmor.yml`'s required `audit` job, after its `npm ci`, with two new script tests beside it. `keycloak-add-lde-clients.test.mjs` covers the production guard of `keycloak-add-lde-clients.sh`, which recognised production only by its exact URL and now compares the host name, whatever else the URL carries — scheme, credentials, port, path, query, a trailing dot, letter case. It lowercases with `tr`, because the `${h,,}` form left the host empty on bash 3.2 and let the test accounts through, and it refuses the test accounts when it can read no host. `promotion-targets.test.mjs` covers `promotion-targets.sh`, whose frontend, PA-demo and public-site patterns now include `package.json` and `package-lock.json`, as their acceptance filters do: a lockfile-only promotion deploys all four applications, where it used to deploy the backend only. This release's own promotion was one, and deployed all four.

**The VM's Caddy is pinned.** The VM and the engine-rest test harness both run `caddy:2.11.9-alpine`, pinned by tag and digest, so the allowlist is proven on the version the VM runs; the VM's image had floated on `caddy:2-alpine` while the harness pinned 2.10.2. The temporary engine-rest access log from the allowlist rollout is gone from `deployment/vm/caddy/Caddyfile`, and the rollout's last step is done. `SECURITY-PIPELINE.md` says which VM images are pinned and why.

**Also in this release.** `@ronl/shared` keeps only `OrganisationType`: its copy of `TenantConfig` had fallen behind the frontend's and nothing imported it, so the type lives in `packages/frontend/src/services/tenant.ts` alone. `init-databases.sql` says the `tenants` table is read by nothing. The eDOCS go-live notes link the current [live-testing page](testing/edocs-live-testing.md), and stale comments in the Operaton production compose file and the accessibility baseline are corrected. The in-app changelog moves the ⌘K accessible-name fix (b34c098, #444) to the top of 2026.11.2, where it shipped, names the MCP SDK's nested express 5.3.0 and jose 6.2.14, and calls the ⌘K hint in the v2026.11.0 entry *to be fixed in #405*. The release SBOM has 493 components (npm 11.19.1). Re-measured on 14 November 2026, the unit suites ran 351 files and 5,434 tests, all passing — 17 tests more, from the history reads, the Json guard, the start-form rule and the button — and the eight self-contained script tests under `scripts/` passed; the end-to-end suites were not re-run, since no spec changed ([testing](testing/overview.md)).

**What stays open.** The findings recorded for v2026.11.3, v2026.11.2 and v2026.11.1 ([#453](https://github.com/open-regels/ronl-business-api/issues/453), [#445](https://github.com/open-regels/ronl-business-api/issues/445), [#433](https://github.com/open-regels/ronl-business-api/issues/433)) and the remaining items of [#354](https://github.com/open-regels/ronl-business-api/issues/354) are resolved. Still open, on purpose: [#405](https://github.com/open-regels/ronl-business-api/issues/405), the second step of the Flevoland look, including the ⌘K hint's contrast; and [#196](https://github.com/open-regels/ronl-business-api/issues/196), pinning the remaining VM images and bringing their deployment under the pipeline.

**Found while documenting it** ([#457](https://github.com/open-regels/ronl-business-api/issues/457)). `keycloak-add-entra-idp.sh` still lowercases with `${VAR,,}`, which bash 3.2 rejects outright, and the frontend's production pattern in `promotion-targets.sh` omits `keycloak-themes/**`, which its acceptance filter lists, so a theme-only promotion runs no frontend suite on `main`. Both were resolved in [v2026.11.5](#v2026115-sign-in-only-from-our-own-addresses-and-the-brp-asks-who-is-looking-november-2026), which also corrected the image count.

---

## v2026.11.3 — Caribisch Nederland, and Starting Any Process a Caseworker May Start (November 2026)

> The landing page: [Getting started](../user-guide/getting-started.md#voor-inwoners), [Municipality themes](../reference/municipality-themes.md#caribisch-nederland). Starting a process: [Caseworker](../user-guide/caseworker.md#proces-starten), [Processes](../features/processes.md#who-may-start-it), [Frontend development](frontend-development.md#making-a-process-startable-by-caseworkers). Dynamic lists: [Dynamic forms](../features/dynamic-forms.md#submitting). The BRP upstream: [Troubleshooting](troubleshooting.md#the-citizen-timeline-is-blank), [BRP API endpoints](../reference/brp-api-endpoints.md), [CI/CD](cicd.md#upstream-certs-daily).

**Caribisch Nederland joins at `/bes`.** The openbare lichamen of Bonaire, Sint Eustatius and Saba are one tenant, `bes`, with the Caseworker board, a wide logo, a blue, red and yellow theme on a `#f6f3ea` page, its own link preview and social card for ACC and PROD. Its landing page is the first to word itself — *Eén werkvoorraad voor drie eilanden.* — and the first with a section for residents: `TenantConfig` gains two optional fields, `copy`, merged over the organisation type's landing copy, and `citizen`, which `CitizenEntry.tsx` renders between the hero and the points with greetings (*Bon bini · Welcome · Welkom*), the three islands, three services and an **Inloggen met DigiD** button. Tenants without them are unchanged. Below 560 px the top-bar logo is capped at 36 px, so a wide logo fits beside **Inloggen**. The tenant's contact details are not known yet and stay empty. The realm export gains `test-citizen-bes` and `test-caseworker-bes`, and the test citizen maps to the usual test BSN.

**A caseworker can start any process the model lets them start.** A process model may name who may start it in `camunda:candidateStarterGroups`, which the Linked Data Explorer's Modeler edits under *Candidate starter*. `POST /v1/process/:key/start` now refuses anyone outside declared groups with `403 NOT_CANDIDATE_STARTER` and an audit entry, reading the definition the start will run and failing closed when it cannot. The new `GET /v1/process/startable` lists, for a member of staff, the latest definitions of their tenant and the untenanted ones that declare a group they hold, each resolved as a start would resolve it, with `hasStartForm`. On it the Caseworker board builds **Proces starten**, under **Taken** in **Werk**: a row per process with a **Start process** button, which starts the process at once and confirms the dossier, or opens its start form first. The section is switched on per tenant through `leftPanelSections`, so far only for Caribisch Nederland. A process that declares no groups starts exactly as before, and none of the processes in this repository declares any.

**Dynamic lists save, and show their rows.** A form-js dynamic list submits an array of rows, which the backend sent to Operaton as a `Json` variable holding the array itself; the engine accepts only text there, so the save failed. Reading it back, a deserialising read returned Spin's internal node rather than the rows, so a form showing the list saw none and submitted an empty one over the stored list. `toOperatonVariable` now serialises `Json` values in the task-complete, process-start, decision and machine-to-machine routes, and `getProcessVariables` re-reads `Json` variables as text and parses them ([#449](https://github.com/open-regels/ronl-business-api/pull/449)).

**An unreachable BRP says so.** On 13 November 2026 the BRP mock's reverse proxy served a certificate for another host, and the citizen timeline went blank on ACC and PROD while the API answered a bare `500` and `/v1/health` said *healthy*. `POST /v1/brp/personen` now answers a transport failure with `502 BRP_UPSTREAM_UNREACHABLE` and logs its code; `/v1/health` reports the upstream under `dependencies.brp`, from a `HEAD` probe with a 5-second timeout, without letting it decide the overall status; and a fifteenth workflow, `upstream-certs.yml`, checks the certificate daily at 05:41 UTC and opens a tracking issue when it does not validate or expires within 14 days ([#446](https://github.com/open-regels/ronl-business-api/pull/446)). The base URL moved to `services/brp-upstream.ts`. This fix reached PROD before the release: a promotion on the morning of 14 November (d36458d, [#447](https://github.com/open-regels/ronl-business-api/pull/447)) put it on `main` without a release bump, and deployed the backend only.

**Also in this release.** The in-app changelog listed the ⌘K accessible-name fix and the Playwright 1.64 sign-in scan under 2026.11.3; they shipped in [v2026.11.2](#v2026112-the-authoring-tools-sign-in-through-the-ronl-keycloak-november-2026), where v2026.11.4 moved them. The lockfile changes versions only, and the release SBOM — 493 components, npm 11.19.1 — is unchanged in size. `SECURITY-PIPELINE.md` registers the new workflow: 45 `uses:` references across 15 workflows. Re-measured on 14 November 2026, the unit suites ran 351 files and 5,417 tests, all passing — three files and 99 tests more, from Proces starten, the BRP upstream check and the new organisation — and the end-to-end suites ran 84 tests across 20 specs: 77 passed and 7 skipped, the public site 6/6 serially with two timeouts in its parallel run ([testing](testing/overview.md)).

**Found while documenting it** ([#453](https://github.com/open-regels/ronl-business-api/issues/453)). The Json fix covers the running instance's variables only: `getHistoricVariables` and the bulk historic read still deserialise, so a dynamic list read through the historic-variables routes most likely still comes back as Spin's node. `getProcessVariables` parses Json text with a bare `JSON.parse`, so one malformed value fails the whole read. `hasStartForm` looks only at `camunda:formRef`, so a process whose start form is a `camunda:formKey` is started directly, without variables. The **Start process** button is English in a Dutch interface, and while a start runs its visible text is *Bezig…* while its accessible name stays *Start process: …* (WCAG 2.5.3, *Label in Name*). The in-app changelog places the ⌘K fix under the wrong version. And the `/bes` E2E test and the landing page's login hints need `test-caseworker-bes` and `test-citizen-bes`, which the release adds only to the local realm import, not to ACC or PROD. The findings recorded for v2026.11.2 and v2026.11.1 ([#445](https://github.com/open-regels/ronl-business-api/issues/445), [#433](https://github.com/open-regels/ronl-business-api/issues/433)) are still open, apart from the in-app changelog now carrying the ⌘K fix. All of them were resolved in [v2026.11.4](#v2026114-ended-cases-show-their-lists-and-the-findings-of-three-releases-resolved-november-2026).

---

## v2026.11.2 — The Authoring Tools Sign In Through the RONL Keycloak (November 2026)

> The clients and the role: [Keycloak realm](../reference/keycloak-realm.md), [Keycloak deployment](deployment/keycloak.md). The header exception: [Caddy](deployment/caddy.md#security-headers). The engine image: [Operaton deployment](deployment/operaton.md). The ⌘K buttons: [Frontend development](frontend-development.md#the-k-action).

**The Linked Data Explorer and the ttl-editor sign in through the same Keycloak.** `scripts/keycloak-add-lde-clients.sh` adds what they need to the `ronl` realm: the realm role `lde-author`, which the Linked Data Explorer's backend requires for every change to the shared library, and the public PKCE clients `linked-data-explorer` and `ttl-editor`, each with its own role, username and full-name mappers, so their tokens carry `realm_access.roles`, `preferred_username` and `name` whatever the realm's default scopes are ([linked-data-explorer#163](https://github.com/open-regels/linked-data-explorer/issues/163)). Like the other Keycloak scripts it creates or updates in place and offers `--dry-run`; the realm import file is not changed. `--with-e2e` adds the confidential client `lde-e2e` and a user of that name for the Linked Data Explorer's fixture deploy, and `--with-test-author` adds `test-author-flevoland`, a Flevoland employee test account holding `lde-author`; both options are refused against production. On 12 November 2026 both clients existed on ACC and on PROD.

**keycloak-js can run its third-party-cookie check.** The Keycloak sites' header snippet set `X-Frame-Options: SAMEORIGIN` on every response, including the pages under `/realms/*/protocol/openid-connect/3p-cookies/` that keycloak-js loads in a hidden frame before every silent `check-sso`. Blocked, the Linked Data Explorer and the ttl-editor could not pick up a session after the sign-in popup or on reload. Caddy now removes the header on that path only, and every other Keycloak response keeps it. On 12 November 2026 the change was live on both Keycloak sites.

**The ⌘K buttons say what they show.** axe-core 4.14, which arrived with the lockfile refresh, checks that a control's accessible name contains its visible text (WCAG 2.5.3, *Label in Name*). The ⌘K buttons on Caseworker V2 and PA-Cockpit had `aria-label="Snel navigeren"` in place of their visible *Spring naar …* text; the label is gone, as it already was on the Infra-board and Woo. The sign-in scan in `accessibility.spec.ts` now waits with `page.waitForFunction`, because since Playwright 1.64 `locator.waitFor` also waits for the pending navigation to Keycloak, which the scan never lets finish ([#444](https://github.com/open-regels/ronl-business-api/pull/444)). This fix is part of v2026.11.2; it was merged after the release bump, and the in-app changelog lists it under 2026.11.3.

**The VM's engine image is pinned by digest.** `deployment/vm/operaton/prod/docker-compose.yml` names `operaton/operaton:1.0.0@sha256:74659f07…`, the image the VM already runs, so a re-pull cannot move it. The upgrade off 1.0.0 stays with [#423](https://github.com/open-regels/ronl-business-api/issues/423); Renovate's pull requests for 1.1.5 and 2.2.0 were closed in its favour.

**Dependencies.** A lockfile refresh under the fourteen-day release-age rule, with no downgrades: among others axios 1.21.0 (now also the declared range in `pa-cockpit`), `@modelcontextprotocol/sdk` 1.32.2, pg 8.23.1, qs 6.16.2, hono 4.13.14, axe-core 4.14.0 and Playwright 1.64.1. Five runtime packages are new, pulled in by those updates: temporal-polyfill, temporal-spec, temporal-utils, `@codemirror/streamparser` and micromark-util-edit-map. The tooling workflows move to Node 24.22.2, which bundles the same npm 11.19.1, so the release SBOM — 493 components — is still generated with that npm. `curlimages/curl` 8.23.0 in the local stack; vite ^6.4.5 and vitest ^4.1.12 in `pa-cockpit`.

**Found while documenting it.** The release notes name express 5.3.0 and jose 6.2.13; both are the copies nested under the MCP SDK — the backend's own express stays 4.22.3 — and the lockfile has jose 6.2.14. The comment above the pinned Operaton image still says digest pinning "comes with #196", and `e2e/a11y-baseline.ts` still says it was measured with axe-core 4.13. The findings recorded for v2026.11.1 ([#433](https://github.com/open-regels/ronl-business-api/issues/433)) are all still open: the ⌘K hint is still called "fixed in #405", `test:stylelint` runs in no workflow or hook, the temporary engine-rest access log is still in the `Caddyfile`, and the VM's Caddy image still floats. These, and the version figures above, were corrected in [v2026.11.4](#v2026114-ended-cases-show-their-lists-and-the-findings-of-three-releases-resolved-november-2026).

---

## v2026.11.1 — The Process Engine Asks Who Is Calling (November 2026)

> The engine and its proxy: [Operaton deployment](deployment/operaton.md), [Caddy](deployment/caddy.md), [Operaton access patterns](operaton-access-patterns.md). Running it locally: [Local development](local-development.md). Measured suites: [Testing](testing/overview.md).

**The engine's REST API requires a login.** Until this release anyone who knew the engine's address could read cases and start or change them, outside every check the Business API makes ([#415](https://github.com/open-regels/ronl-business-api/issues/415)). The VM engine is now pinned to Operaton 1.0.0 with REST authentication and its own permission checks on, and its CORS off. Reading the rules — definitions, their XML, deployments and their resources — and evaluating a decision stay public: the reverse proxy forwards such a request, when it carries no credentials of its own, as a read-only account the engine itself limits to exactly that. Everything else needs the caller's own credentials. The proxy sets a single `Access-Control-Allow-Origin: *` on the public paths only, and strips the engine's copy, which browsers would otherwise reject as a double header. A test harness in `deployment/vm/operaton/test/` runs the same engine version and proxy and proves the rules: 22 engine checks and 57 proxy checks.

**Every caller sends credentials, and a deployment without them does not start.** The backend's external-task worker posted fetch-and-lock, complete and failure without credentials; it now uses `OPERATON_USERNAME` and `OPERATON_PASSWORD` like the rest of the backend, and `validateConfig` refuses a production start (ACC and PROD both run `NODE_ENV=production`) without them. `GET /v1/decision/:key` used a bare request without credentials; it now goes through `OperatonService`. Every value the service places in an engine URL path goes through `engineSegment()` — encoded, with `.` and `..` refused — because the backend calls the engine as an administrative account and Express has already decoded route parameters.

**The local engine behaves like the VM's.** `docker compose up` gives the local Operaton the same login and permission checks, switches off the invoice example (which does not start on an empty database with authorization on), and runs a new one-shot, `operaton-accounts`, which provisions local service accounts with the same script as the VM. The E2E helpers and the RIP scripts send credentials too; they default to the stack's local admin only for a local engine and stop with a message anywhere else.

**Also in this release.** The project carries the EUPL v1.2 as a `LICENSE` file. follow-redirects 1.16.2 for an advisory in the backend's runtime tree, under the `.npmrc` urgent-security exception; the GitHub Actions `setup-node` 7.1.0, `upload-artifact` 7.0.2 and `zizmor-action` 0.8.0; the Keycloak compose files' Postgres image pinned by digest; prettier 3.9.10, concurrently 10.0.6, `@testing-library/user-event` 14.6.8 and alpine 3.24.3 in the local stack.

**Found while documenting it.** The temporary access log the rollout added to the engine's proxy block is still in `deployment/vm/caddy/Caddyfile`, and the VM's Caddy image is a floating `caddy:2-alpine` while the harness pins 2.10.2. Both were resolved in [v2026.11.4](#v2026114-ended-cases-show-their-lists-and-the-findings-of-three-releases-resolved-november-2026).

---

## v2026.11.0 — Flevoland's Colours, and Every Dashboard Scanned for Accessibility (November 2026)

> Tenant themes: [Municipality themes](../reference/municipality-themes.md). How the styles are organised: [Frontend development](frontend-development.md#styling-guidelines). The login theme: [Keycloak deployment](deployment/keycloak.md). The scans: [E2E](testing/e2e.md).

**The Flevoland tenant takes Flevoland's own palette.** Flevoland IT's token file lives in `packages/shared/styles/flevoland/`, and the shared `--rba-*` tokens point at its semantic tokens when `<html>` carries `data-tenant="flevoland"`, which the theme loader now sets. Navy text, Material greys, a `#f8f8f8` page, Flevoland's status colours, and yellow fills with dark text; pink stays for accent text and lines. Tailwind's gray, slate, red, green, blue, amber, orange and yellow scales point at `--twc-*` variables whose defaults are Tailwind's own, so other tenants render as before. Every neutral, brand and status colour in the stylesheets and inline styles now comes from the tokens: hex values went from 369 to 22, all data and category colours, and a test fails CI on any new one. Since 18 November 2026 the accent fill is pink with white text and yellow is left to the warning fill; see the note at the [top of the changelog](#changelog).

**The sign-in path has one look.** Keycloak cannot tell tenants apart before sign-in, so its login page takes Flevoland's colours, from a copy of the token file kept in step by `npm run sync:keycloak-tokens` and a test. The *Verbinding maken...* screen uses the same blues instead of flashing Tailwind's lighter blue on the way back from Keycloak or Entra ID. The theme now exists once, in `keycloak-themes/ronl/`; the unmounted copy under `deployment/vm/keycloak/themes/` is gone, and the PROD compose file mounts the themes as the VM does.

**One stylesheet for the dashboard chrome.** The 294 declarations Caseworker V2 and PA-Cockpit had in common live once in `packages/shared/styles/v2-chrome.css`; `npm run check:css-move` proves such a move changes no cascade, per tenant, and `npm run check:css-equivalence` that no colour moves by more than ΔE2000 1.0.

**Accessibility is checked in the E2E suite.** `accessibility.spec.ts` scans ten page types with axe-core at WCAG 2.0–2.2 levels A and AA — the landing page, the sign-in screen, three Keycloak forms, the four Flevoland dashboards and Caseworker V2 for Heusden. A critical or serious violation fails unless it is listed in `e2e/a11y-baseline.ts`, and a listed one that no longer occurs fails too. The first run against ACC found the PA-Cockpit score total at 4.23:1 contrast; it now reads 6.13:1.

**Found while documenting it.** The release notes call the ⌘K search hint "fixed in #405", but [#405](https://github.com/open-regels/ronl-business-api/issues/405) is still open and `e2e/a11y-baseline.ts` lists the hint as a known finding on all five dashboards. Since v2026.11.4 the in-app entry says *to be fixed in #405*.

---

## v2026.10.4 — An Offline Source Says So, and the Assistant Joins the E2E Suite (October 2026)

> The assistant: [MCP AI Assistant](mcp-ai-assistant.md), [LLM providers](llm-provider-architecture.md). Settings: [Environment variables](../reference/environment-variables.md). The Node versions: [CI/CD](cicd.md).

**A source that cannot connect is shown offline instead of breaking every chat.** The CPRMV server had stopped serving its MCP endpoint, but its provider had set its client before the connect failed, so `/v1/mcp/sources` reported it connected, the dock preselected it, and every chat failed with "Not connected". All five providers now close and clear a half-open client when connect fails, so the source shows *(offline)* and cannot be selected; and `McpRegistry` leaves out a connected source whose tool listing throws, so a provider dying mid-session cannot take a chat down ([#396](https://github.com/open-regels/ronl-business-api/issues/396)).

**CPRMV's tools follow their new names.** fastmcp 4, which CPRMV now pins, names its three tools `rules_rules`, `ref_ref_get` and `celex_cellar_by_celex`. The allowlist uses those names, and logs a warning naming the missing and the listed tools when an allowed one is absent, so the next rename shows in the startup log ([#397](https://github.com/open-regels/ronl-business-api/issues/397)).

**A stub model lets the E2E suite chat.** `StubLlmProvider` calls nothing external and answers *"Stub model: received N tools."*, while the chat still runs through the real MCP registry. It is offered only with `LLM_STUB_ENABLED=true`, registered last so it is never the default, and refused at start-up on a production tier. `assistant.spec.ts` asks it a question through the dock and reports any offline source in the Playwright report.

**Node and dependencies.** `.nvmrc` moves to Node 22.23.4 and the workflows' tooling Node to 24.22.1, the releases that fix CVE-2026-111497. `@modelcontextprotocol/sdk` ^1.32.1 closes four advisories; a lockfile refresh brings the production advisories from 30 to 2, under the `.npmrc` urgent-security exception ([#394](https://github.com/open-regels/ronl-business-api/issues/394), the rest in [#395](https://github.com/open-regels/ronl-business-api/issues/395)). The release SBOM is generated with the npm the SBOM workflow uses, so the strict check no longer fails on the tool field alone. stylelint 17.16.

---

## v2026.10.3 — One Process View for Every Dashboard, and the Projects Between Phases (October 2026)

> What a user sees: [Infra-board](../user-guide/infra-board.md), [Caseworker](../user-guide/caseworker.md). How it is built: [Frontend development](frontend-development.md#the-process-view).

**ProcessView draws every BPMN diagram the same way.** `components/process/ProcessView.tsx` combines a stepper slot, title bar, legend and swimlane; a dashboard passes the data, and the viewer comes from the Keycloak token (`useViewer`). The marks on tasks, the viewer's lanes and the legend are derived in `processMarks.ts`, and the legend lists only what the diagram shows. The Caseworker overview moved onto it first, then the Infra-board's project page, which so gains the Caseworker look: *jouw rol* on the viewer's lanes, *jouw taak* on the viewer's own task, *geclaimd* on a colleague's, a dashed outline on every task that is not the viewer's. The separate Caseworker styling of the swimlane is gone ([#277](https://github.com/open-regels/ronl-business-api/issues/277), closed), and `process-view-guard.test.ts` fails when anything outside `components/process` imports the swimlane directly.

**Gateways say what they are.** A decision is a diamond with a question mark and its question above it; a parallel split or join is a bar captioned *tegelijk* or *alles klaar*; an exclusive merge is a small dot. The Caseworker's step list names an unnamed gateway by its kind instead of its element id. *Procesgegevens* is folded by default in both task panels, and claiming a task on the Infra-board refreshes its open tasks at once.

**The portfolio keeps the projects between phases.** It was fed only by running instances, so a project that had finished a phase but not started the next dropped out of it. `GET /v1/rip/phases/completed` returns every phase's finished instances under the same rules as `/phases/active`, and the portfolio draws a project's furthest finished phase as *wachtend* until it runs again: *Wacht op start van* and the next phase, or *RIP afgerond* after R6.1 ([#383](https://github.com/open-regels/ronl-business-api/pull/383)).

**The decision document fallback splits a list.** When no completed user task carries a reference, `getDecisionDocument` now takes the first entry of a comma-separated `ronl:documentRef` instead of the whole string ([#371](https://github.com/open-regels/ronl-business-api/issues/371), found while documenting v2026.10.2).

**Shared design tokens, and stylelint reporting.** `packages/shared/styles/tokens.css` holds the `--rba-*` tokens the caseworker app and PA-Cockpit load; 192 hex values became tokens without a visual change. Stylelint runs report-only (`npm run lint:css`, `lint:css:summary`), in no workflow or hook. A Semgrep false positive on the eDOCS author merge is suppressed inline with its reason.

---

## v2026.10.2 — Every Dependency Weighed, Signatures Verified, and the Decision Document of the Path Taken (October 2026)

> The workflows: [CI/CD](cicd.md). The document a case produces: [Frontend development](frontend-development.md). Multi-output decisions: [BPMN Design Criteria](../reference/bpmn-design-criteria.md). Measured suites: [Testing](testing/overview.md).

**Every new dependency is weighed against written criteria, and every quarter all of them are.** The criteria are shared with the Linked Data Explorer and the CPSV Editor and live in the Linked Data Explorer's `docs/dependency-criteria.md`: maintained, maintainers, licence, release policy, footprint and need (ICTU recommendations 1 and 11, [sgort/linked-data-explorer#250](https://github.com/open-regels/linked-data-explorer/issues/250)). When a pull request adds a direct dependency, the lockfile-review comment lists it with a checklist of those criteria. A fourteenth workflow, `dependency-review.yml`, runs on the second day of each quarter and opens that quarter's review issue from registry and GitHub evidence for every direct dependency; the first, for 2026-Q4, is [#362](https://github.com/open-regels/ronl-business-api/issues/362).

**Registry signatures and provenance are verified on every pull request.** The required `audit` job runs `npm run audit:signatures` over the installed tree. It fails on an invalid or missing registry signature, and on an attestation the registry advertises but does not serve; a package without an attestation passes (ICTU recommendation 5, the provenance half, [sgort/linked-data-explorer#249](https://github.com/open-regels/linked-data-explorer/issues/249)).

**The release SBOM lists every production package, and its checks can fail.** `npm sbom --omit=dev` had dropped production packages — React among them — so `write-sbom.mjs` now has npm list the whole tree and keeps what the lockfile does not mark dev, plus the workspace packages; a production package npm does not list stops the generation ([#368](https://github.com/open-regels/ronl-business-api/pull/368)). The SBOM workflow tests that script and runs both checks before it generates the file, so they compare the committed document rather than a fresh one with itself ([#354](https://github.com/open-regels/ronl-business-api/issues/354)). The v2026.10.2 SBOM lists 487 components and was made with the npm CI uses.

**The decision document follows the path the case took.** `GET /v1/process/:id/decision-document` and its machine twin used to return the template of the first `ronl:documentRef` in the BPMN. Since the besluitvorming example produces a different document after escalation ([sgort/linked-data-explorer#246](https://github.com/open-regels/linked-data-explorer/issues/246)), the endpoint takes the document of the most recently completed user task that carries `ronl:documentRef` or `ronl:signatureRef`, and falls back to the first `ronl:documentRef` only when none does — so a single-document process gets the same template as before.

**Examples store DMN results as plain variables.** The HR onboarding and RIP phase 1 examples map each decision output into its own variable instead of `mapDecisionResult="singleResult"`, whose serialised map concurrent REST reads could collide on with ENGINE-03005, and lose the script tasks that only copied the outputs ([sgort/linked-data-explorer#273](https://github.com/open-regels/linked-data-explorer/issues/273)). The swimlane parser fixtures — the Thuisbatterij one with its completeness check and Awb 4:5 path — and `rip-bpmn-fingerprints.json` are refreshed from the Linked Data Explorer.

**Also in this release.** lint-staged 17.6, and an unused helper removed from `dependency-review.mjs`.

**Found while documenting it.** The decision document's fallback takes the first `ronl:documentRef` as written and does not split a comma-separated list, where the path-taken rule does ([#371](https://github.com/open-regels/ronl-business-api/issues/371)) — fixed in v2026.10.3.

---

## v2026.10.1 — Citizen Services Follow the Deployments, Every Organisation Its Own Page, and eDOCS as the Person (October 2026)

> For citizens: [Citizen portal](../user-guide/citizen-portal.md). The landing pages: [Getting started](../user-guide/getting-started.md). How a service is offered and started: [Processes](../features/processes.md). eDOCS as the person: [eDOCS live testing](testing/edocs-live-testing.md) and [Entra ID](deployment/entra-id.md). The assistant: [MCP AI Assistant](mcp-ai-assistant.md). Measured suites: [Testing](testing/overview.md).

**Citizen services come from a registry and from where each process is deployed.** A registry in `@ronl/shared` names the citizen services and whether each is offered across organisations — Zorgtoeslag, handled by Dienst Toeslagen — or only by the organisation that runs it. `GET /v1/process/available` derives from the latest deployment per tenant what a citizen's organisation actually offers, and the citizen dashboard shows exactly those cards; the same rule is enforced at start, so a citizen cannot start a service their organisation does not run, and an untenanted deployment never counts. The tenant features in `tenants.json` are retired, a Kapvergunning or Thuisbatterij is no longer offered to municipalities, an unknown service id is skipped rather than fatal, and DVTP is retired.

**Gemeente Heusden joins, with the Heusdenpas.** Heusden is a tenant with its own theme and landing page; its citizens see the Heusdenpas beside Zorgtoeslag, and the start form offers seven test cases to fill it in. *Mijn aanvragen* now lists applications, not the sub-processes they call, and access checks read the municipality without deserialising the process variables, so a claim no longer collides with the task pane.

**Every single-board organisation has its own landing page.** Amsterdam, Heusden, Dienst Toeslagen and Univé each have a page at `/<id>` with their own colours, logo, copy and link preview; old `/?tenant=` links redirect, and logging out returns you to your organisation's page. The build writes one page per organisation, with one Static Web Apps route each, and `check-og` checks every one.

**A board opens with the Flevoland account, and a refused board says why.** The Caseworker, PA-Cockpit and Infra-board cards carry a **Flevoland-account** button; a board your role does not open returns you to the landing page with a dialog naming your account, the missing role and the app role to ask for. The Flevoland (Entra ID) button no longer appears on the Keycloak login form.

**People act in eDOCS as themselves.** `/v1/edocs` now acts as the signed-in person — through their own eDOCS session, opened with the Entra ID token Keycloak stores for them — or as the service account for a listed machine client. Responses say which (`actingAs`), a refusal has its own code, and the new settings are validated at startup when eDOCS is live. Keycloak stores brokered Entra tokens and lets a person read their own; that exposure is an accepted risk, recorded in its own issue.

**The assistant's eDOCS tools act as the caseworker.** A tool call carries the caller's token in the MCP request's metadata, never in the model's arguments, so the eDOCS look-ups run as the person; a refusal comes back as a Dutch tool error and is never retried as the service, and an expired session asks the caseworker to sign in again.

**Documents record who they were made for.** The employee who acted is stamped as `edocsAuthor` and reserved against client writes; the background worker and ValidSign archive "namens" that employee, a signed document for its signer, and a person's own eDOCS write names them as author.

**The findings of the v2026.10.0 documentation run are fixed.** Swimlane lane names decode character references, the decline message is neutral, `keycloak-add-rip-roles.sh` grants nothing by default outside `rip-`, the declared-phase fixtures are drift-checked, and the deprecated `GET /v1/m2m/process/history` is removed.

**CI.** Every dependency pull request gets a lockfile review, required on `acc`; the frontends build and deploy on `acc` when only the lockfile changes; `check-swimlane-fixtures` runs in the `audit` job; the release pull request runs the strict SBOM check — though, because the workflow regenerates the SBOM before it checks it, neither SBOM check can fail yet ([#354](https://github.com/open-regels/ronl-business-api/issues/354)); and a stuck Playwright browser install in the PA demo job times out after ten minutes.

**Also in this release.** `dompurify` 3.4.16 and `@modelcontextprotocol/sdk` 1.31.0 for their advisories, the bearer token kept out of logs and copies, eDOCS caches that evict the least recently used entry, no run-time RegExp in the tenant-pages plugin, Renovate holding Redis on 7.2, `.nvmrc` 22.23.3, Prettier 3.9.9 and the lock-file refresh.

---

## v2026.10.0 — Every Error Is Problem Details, and a Besluit Is Prepared and Signed From the Dashboard (October 2026)

> The error shape: [API Design](../features/api-design.md). The new board section: [Caseworker](../user-guide/caseworker.md). Signing: [ValidSign signing](validsign-signing.md). Declared phases: [BPMN Design Criteria](../reference/bpmn-design-criteria.md). The machine API: [Operaton MCP Client](operaton-mcp-client.md). Measured suites: [Testing](testing/overview.md).

**Every error is RFC 9457 problem details — a breaking change for `/v1/m2m` callers.** Every 4xx and 5xx now answers `application/problem+json` with `type`, `status`, `title`, `detail` and `instance`, plus a `code` extension member, instead of `{ success: false, error: { code, message } }`: `error.code` is now `code`, and `error.message` is `detail`. On a failed process start the engine URL moves from `error.instance` to an `engine` extension, because `instance` is now the request path. Success responses keep `{ success: true, data }`. A malformed JSON body now answers 400 `MALFORMED_BODY` (and an oversized one 413) instead of 500, and the 404, catch-all and rate-limit handlers live in one tested `error.middleware.ts`. In the OpenAPI description a `Problem` schema replaces `ErrorEnvelope`, every operation documents its 400, and the NL API Design Rules' three problem-details rules now gate the lint. The dashboards are unchanged — an axios interceptor turns a problem back into the `ApiResponse` shape they read — and the public site reads `detail` (#216).

**Besluitvorming onder gedelegeerde bevoegdheid starts from the dashboard.** Unlike the citizen-initiated requests, this process is begun by a medewerker: **Besluitvorming → Besluit voorbereiden**, restricted to `besluit-indiener`, starts `GedelegeerdBesluitProcess`. Five realm roles, one per human swimlane — `besluit-indiener`, `-jurist`, `-bestuursautoriteit`, `-ondertekenaar` and `-registratie` — come with two Flevoland test users, and `test-caseworker-flevoland` gains `besluit-indiener`. A rail item appears only when the tenant lists it, so Flevoland's tenant sections gained the entry the role alone could not show. Acceptance and production do not re-import the realm: the roles are created there with `keycloak-add-rip-roles.sh`.

**Lopende and Afgeronde besluiten.** Two rail items below *Besluit voorbereiden*, for every `besluit-*` role, list the tenant's running and completed besluiten from `GET /v1/besluitvorming/active` and `/completed`. A running besluit shows its current step; a completed one its outcome — *ondertekend*, or *geëscaleerd — genomen/afgewezen*, where the bestuursautoriteit's decision wins over the declined signature that led there.

**Signing appears in every task view, with its state kept per task.** The signing panel moved out of the Infra-board into a shared component, behind a hook every task view asks whether a task signs through ValidSign — so the caseworker inbox shows it too, and a process turns signing on with `ronl:signatureRef` alone. Until the answer is in, a view shows *Ondertekening controleren…* rather than the fallback form, which would let a signature task be approved without signing. Signing state is recorded per task, so a later signing task in the same instance no longer opens as declined, and a late signature completes the task that sent the package. Signed documents are archived under names built from the template and the case's business key.

**A process can declare its own phases.** The caseworker stepper knew only the eight Awb phases. A process can now declare its own in its BPMN — `ronl:phases`, an optional `ronl:phaseLabel`, and `ronl:phase` on the node that starts each phase — and a process without the declaration reads as before through `ronl:awbPhase`; the two schemes never mix. The stepper, *Waar sta ik*, the overlay and the inbox hint all read the model's phase set, so a new process needs nothing from the Business API.

**`/v1/m2m`: one engine, history by `POST`, no access labels.** Machine-to-machine calls used a separate Operaton engine on acceptance and production; with `OPERATON_M2M_BASE_URL` unset they now use the main engine on every tier (#262). With one engine the guards matter more: an M2M task completion refuses `municipality`, `originTenantId` and `applicantId` with 400 `RESERVED_VARIABLE`, as `/v1` does, and an M2M start refuses a caller-supplied `municipality` or `originTenantId`, so the deployed tenant is the only source of the label (#261). The history query took its filter as a `GET` body, which clients, proxies and generated SDKs drop — silently returning the whole history; it is now `POST /v1/m2m/process/history`, and the `GET` answers for one more release with an RFC 9745 `Deprecation` header (#263).

**The Keycloak admin scripts keep secrets out of the process list.** The admin password reaches `curl` on stdin and the bearer token through a `0600` config file in a temporary directory removed on exit. `keycloak-add-entra-idp.sh` now deletes mappers removed from its JSON and fails on any it does not know — before, a removed role mapper went on granting its role while the run reported success (#252).

**Also in this release.** A lockfile-only install no longer rewrites the dependency marker, so `deps:check` stops reporting a stale `node_modules` as in sync (#288). The daily dependency audit made its first production catch — a high advisory in `braces` with no patched release, reachable only because `@tailwindcss/typography`, a build-time plugin, sat in the frontend's dependencies; it is now a devDependency (#303). Local Redis is pinned to 7.2, the last BSD-3-Clause line (the previous pin resolved to 7.4, which is RSALv2/SSPLv1). A conformance-log comment names the checker that actually runs.

---

## v2026.09.15 — Every File Clears an 85% Branch Margin (September 2026)

> Measured suites: [Testing](testing/overview.md) and [Coverage](testing/coverage.md).

**Every file now clears 85% branches, not just the 80% floor.** The per-file floor is 80%, and 32 files across four workspaces sat between 80.00 and 85 — `edocs.service.ts` at exactly 80.00, so one new uncovered arm would have turned a required check red. All 32 are now at 85% or above, most well past 90: eleven in the backend, thirteen in the frontend, six in pa-cockpit and the public site's footer, with tests only. One production change came with it: the public site's `resolveApiBase()` reads `import.meta.env` directly instead of through a cast, which Vitest's `vi.stubEnv` could not reach, so the prerender's `PUBLIC_API_BASE_URL` fallback and the no-base-URL error are now tested. The two arms still uncovered cannot occur in Node and are tracked in #294.

**Semgrep false positives in the link-preview checkers are suppressed in the code.** The `check-og` scripts in the frontend and the public site build a regular expression from literal attribute names and walk only their own `dist/` tree; each of the three flagged lines now carries its reason and a rule-specific `nosemgrep`, as the backend already did. Prettier moved to 3.9.7 in the root and the backend together, so the lockfile holds one copy.

---

## v2026.09.14 — The Caseworker Sees the Process, and Every Operation Is Documented and Checked (September 2026)

> The board: [Caseworker](../user-guide/caseworker.md). The marker it reads: [BPMN Design Criteria](../reference/bpmn-design-criteria.md). The published description: [API Specification](../reference/api-specification.md). Measured suites: [Testing](testing/overview.md).

**The Taken inbox shows where a task stands in its process.** For a task whose process is drawn in lanes, the list carries its Awb phase, and the task opens with a compact eight-phase Awb stepper — "Waar sta ik · Awb-fase 6 · stap 5 van 8", where phases 4 and 5 are one step — and Processtappen grouped per role, with *jouw rol* derived from the lane's candidate groups, handovers, gateway outcomes written like the swimlane's edge labels, and a *Hierna* that stops at the first gateway and continues into the parent after a subprocess. The whole swimlane opens in an overlay from the task or from ⌘K. A task without lanes keeps the flat step list. Procesgegevens is now a visible bar rather than a heading with a small triangle. The phases come from a new `ronl:awbPhase` marker in the BPMN, which the swimlane parser now reads alongside script, business-rule and call-activity nodes; an unmarked node inherits the phase of the nodes before it, and a process with no markers shows no stepper.

**Two endpoints feed it.** `GET /v1/process/{id}/lineage` returns an instance's process and the instance that called it, read from history so it also answers for ended instances, under the same tenant check as the activity history. `GET /v1/process/definition/key/{key}/swimlane` returns a process's swimlane model under the caller's tenant; the key must be an XML name, so `.` and `..` are refused with `400 INVALID_PROCESS_KEY` before they can reach the engine as a path. History entries now carry their process definition and, for a call activity, the called instance, and the activity history keeps its causal order when two steps start in the same millisecond.

**Every operation is documented, and every documented operation is checked against a real response.** The 18 machine-to-machine operations are described, `openapi/pending.json` is deleted, and the coverage test lost its ceiling: an undocumented route now fails the build. Route tests assert each response against its documented schema through `expectToMatchOperation` — compiled with Ajv's strict mode, so a misspelled keyword fails loudly — and `scripts/check-conformance-coverage.cjs` fails the backend's test run when the document holds an operation no test checked. Writing those assertions found eleven errors in the document and five descriptions YAML had silently split into bogus keys. With the lineage and swimlane routes, the document now describes 133 operations. The hand-written endpoint reference is retired in favour of the [API Specification](../reference/api-specification.md).

**`/v1/m2m` answers only allow-listed clients.** The token check only proved a token was valid for this API, which every person in the realm holds, so any signed-in user — citizens included — could list, start and delete instances on the machine-to-machine engine. The token's `azp` must now be on `M2M_ALLOWED_CLIENTS` (default `operaton-mcp-client`), or the request is refused with `403 M2M_CLIENT_NOT_ALLOWED` before any engine call (#237).

**The BRP proxy no longer writes BSNs into its log lines.** The request log wrote the query body, and both error paths the upstream body, which can echo it. The lines now carry the user, tenant, query type and subject count, and on failure the status and upstream problem code (#241). The audit trail keeps the consulted BSN on purpose — recording who consulted which person is what it is for — and audit entries are also written to the application log.

**A failed citizen start says why, outside production.** The start form's error handler received no argument, so every failure read only "Probeer het opnieuw". The three citizen forms now show the cause and the engine beneath the headline on every tier except production, and the viewer logs every failure to the console.

**Links unfurl as preview cards, and acceptance stays out of search engines.** The werkomgeving and the public site carry Open Graph and Twitter tags filled at build time per environment: acceptance is titled "[ACC]" and marked `noindex, nofollow`, and the public site's `robots.txt` disallows everything there. A `check-og` step checks the built pages in every deploy workflow before upload.

**Local setup is safe by default.** `.env.example` no longer ships with TLS verification disabled — the corporate-proxy lines are commented out — and `init-databases.sql` creates the `lde_assets` database the Linked Data Explorer's assistant provider expects. `SETUP.md` now points at this site. Comments that still described an exact Node `22.22.0`, a lockfile-less backend deploy and all four App Services on Node 22 are corrected.

**Tests and tooling.** Three files at exactly 80% branches got margin, which surfaced and fixed a latent crash in a dossier row; the changelog panel test no longer loads the whole release history and stopped failing under parallel load (#199); the end-to-end journeys accept the Linked Data Explorer's new Dutch task names, and the login helper matches the employee button exactly now that the landing page has two. `check-swimlane-fixtures` says which repository to update and refuses a sync in the destructive direction. Design handoff folders are kept out of the format check. Lockfile-only security bumps from the Semgrep triage of 30 September clear every Supply Chain finding with a non-breaking fix; the audit and SBOM workflows moved to Node 24.21.0, and the Skosmos image is pinned by digest.

---

## v2026.09.13 — Signing In With a Flevoland Account, and a Task's Every Document (September 2026)

!!! note "Promoted with v2026.09.14"
    v2026.09.13 reached production on 30 September 2026 in the `acc` → `main` promotion
    that carried v2026.09.14 (#292). The Entra ID sign-in needs its own identity provider
    and hand-assigned roles on each Keycloak — see [Entra ID](deployment/entra-id.md#rolling-out-to-an-environment).

> The sign-in runbook: [Entra ID (Provincie Flevoland)](deployment/entra-id.md). The broker in context: [Authentication & IAM](../features/authentication-iam.md) and [Keycloak Realm](../reference/keycloak-realm.md). The board: [Infra-board](../user-guide/infra-board.md). How the engine is read: [Operaton Access Patterns](operaton-access-patterns.md).

**Employees of Provincie Flevoland sign in with their own Flevoland account.** The landing page's primary action is now **Inloggen met uw Flevoland-account**, which sends `idpHint=entra-flevoland` through the existing `AuthCallback` path so Keycloak goes straight to Entra ID; on a Flevoland-managed laptop Entra signs the employee in with the account the device is joined to, usually without a prompt. *Bekijk de borden* stays, as a secondary link, and the Keycloak login page shows a **Flevoland (Entra ID)** button as a fallback. Choosing an identity provider — Flevoland or DigiD — now clears the redirect and the username hint a board card may have left behind, because neither belongs to that login: the landing page follows the role the provider grants. The backend is unchanged and still trusts exactly one issuer, Keycloak.

**Keycloak brokers the sign-in, and a script provisions it.** `scripts/keycloak-add-entra-idp.sh` creates or updates the OIDC provider `entra-flevoland` in realm `ronl` from `scripts/keycloak-entra-idp.json` — three mappers that set `municipality = flevoland`, `organisation_type = province` and `assurance_level = substantieel`, and four that map the Entra app roles `IOU_ADMIN`, `IOU_USERS`, `IOU_PA` and `IOU_INFRA` to `admin`, `caseworker`, `public-affairs` and `infra-projectteam`. All seven run on every login. The provider is deliberately not in the realm export, because it carries a client secret; the export stays secret-free. The script is idempotent — a re-run updates in place, which is also how a rotated secret goes in — checks the four mapped realm roles exist before creating anything, and never puts the secret in argv, a file or its output.

**Two things the live test corrected.** Entra emits the user role as `IOU_USERS`, not `IOU_USER`; the mapper expected the singular, never matched, and so never granted `caseworker`. And Entra issues tokens with the tenant id in lower case while Keycloak compares the token's `iss` to the configured issuer as an exact string, so an upper-case paste passed the script's GUID check and then failed every login; both IDs are now lower-cased, and pasted values are trimmed of whitespace and carriage returns first. A third correction is in the frontend: `canAccessRedirect` refused `/dashboard/caseworker` to anyone also holding `infra-projectteam`, an exception dating from when the caseworker dashboard was the only way in. A stored redirect is now a board the user *chose*, so it wins. The default board, picked when no card was clicked, is unchanged — Woo, then Infra-board, then PA-Cockpit, then Caseworker.

**A swimlane task shows every document it carries.** `ronl:documentRef` became a comma-separated list upstream, because a task can produce several deliverables: R2.2's *Opstellen concept VO* yields both an Ontwerptoelichting and an Objectenboom. `SwimNode.doc` becomes `SwimNode.docs`, a single-id attribute parses to a one-element list unchanged — which is what most of the 77 references across the twelve phases still are — and the board renders one badge per document.

**The twelve BPMN fixtures are pinned to their source.** `packages/backend/src/rip-swimlane/__fixtures__/` holds copies of linked-data-explorer's phase models, kept in step by hand, so the parser tests could stay green against a model the engine no longer runs. `scripts/check-swimlane-fixtures.mjs` now verifies committed sha256 fingerprints, backed by a byte-for-byte comparison when linked-data-explorer is checked out alongside; `--sync` copies from upstream. `rip-bpmn-fingerprints.json` is committed identically in both repositories, so each side can check itself with nothing else checked out: a model edited upstream fails there until its fingerprints are regenerated, a fixture edited here fails here because the edit belongs upstream, and updating both together is the only green path. The check runs in `pre-push`, ahead of the type checks.

**Deployed-BPMN derivations are cached by definition id, not by key.** A process-definition key is not a version — Operaton answers `/process-definition/key/{key}` with whatever is newest, so a redeploy changes what the key means while the key stays put. Three caches keyed on the key could not see that happen, and on acceptance on 28 September a redeploy of R2.2 three minutes after a backend restart left the swimlane rendering one document however often it was reloaded. Localhost never showed it, because the dev server restarts on every file change. `getCurrentDefinitionId` now resolves key and tenant to the id the key currently means — deliberately uncached, since caching it would put the staleness back one level up — and everything downstream is keyed by that id, with the previous version's entries dropped when the id moves. The separate phase-BPMN cache is gone rather than re-keyed, and a `boardOwner` lookup that threw is no longer cached. See [Operaton Access Patterns](operaton-access-patterns.md#caching-what-is-derived-from-deployed-bpmn).

**The end-to-end fixture bundle deploys with one command.** A fresh local Operaton has none of the processes and decisions the end-to-end global setup requires, and they could only be deployed by hand, file by file, through the BPMN Modeler. `npm run e2e:deploy-fixtures` deploys `linked-data-explorer/e2e-fixtures/manifest.json` in full through the running linked-data-explorer backend: the shared decisions without a tenant, and each process with its sub-processes, forms and documents in one request under its own. It refuses a deploy target that is not on this machine, validates every fixture before deploying any, and asks the engine for `GET /version` first so a stopped or still-starting Operaton is named rather than surfacing as a generic `DMN_DEPLOY_FAILED`. Two bugs were fixed on the way: the script treated each `ronl:documentRef` match as one template id, so a task with two documents yielded one id matching no template and the unmatched-reference check stopped the whole bundle — R2.2 now deploys 15 resources, including `rip-objectenboom.document`, which no deploy had included before.

**The deployer itself moved to linked-data-explorer, and a shim stays here.** The script read everything out of linked-data-explorer and posted it to linked-data-explorer's backend; only the script lived here. It now lives there, beside the fixtures and the manifest, and `scripts/deploy-e2e-fixtures.mjs` resolves the checkout (`LDE_PATH`, defaulting to a sibling), runs the real script and passes arguments and exit code through, so `npm run e2e:deploy-fixtures` and the command the global setup prints keep working. The two copies had already drifted once: when `ronl:documentRef` became a list, the copy here stopped matching any template and the bundle would have failed to deploy — found by reading, not by a test.

**The R2.1 journey takes R2.2's baseline from the counts response.** It waited up to twenty seconds for R2.2's *Klaar* badge, but the Faseladder renders no badge at all when a count is zero — so on a fresh engine the wait could never end, and the spec passed only while the engine still held R2.1 history. `openFaseladder` now returns both baselines from `GET /rip/phases/counts`, deriving R2.2's *Klaar* the way the board derives it, and the badge-waiting helper is gone.

**`check-previews` survives the carriage returns `az` writes on Windows.** The Azure CLI ends every `-o tsv` line with CRLF, and the script fed those values into later calls, so subscription ids and resource groups carried a trailing carriage return and every call built from them failed — during the v2026.09.12 release it reported three items `NOT CHECKED` straight after a fresh `az login` and exited 1. An `az()` wrapper strips the carriage return from every call and keeps the exit status, because telling *could not ask* apart from *nothing there* is what every check in the script depends on.

---

## v2026.09.12 — The API Describes Itself, and One Rule Decides Every Tenant (September 2026)

> The published description: [API Specification](../reference/api-specification.md). The tenant rules: [Authentication & IAM — Tenancy](../features/authentication-iam.md#tenancy). The pipeline: [CI/CD](cicd.md). Measured suites: [Testing](testing/overview.md).

**The backend publishes an OpenAPI description, and a test keeps it honest.** `GET /v1/openapi.json` is served at the location the NL API Design Rules prescribe, and the root banner advertises it again. `routes/registry.ts` is one array that drives three things: `index.ts` mounts from it, the banner advertises from it, and `src/openapi/coverage.test.ts` compares the document against it — failing when a served operation is neither described nor listed as pending, when a described one is not served, or when the pending list grows. Mount order, which used to be a comment, is data with a test: the ValidSign callback router must precede the authenticated one. The document is read once at module load, because a zip deploy overwrites files before it restarts the process, and a lazy read would let an old process serve a document from an artifact it is not running. `npm run lint:openapi` runs Spectral in both backend workflows; the NL API Design Rules found two real gaps — the servers needed `/v1` in the URI, and `API-Version` was not sent at all, so `version.middleware.ts` now sets it. Three rules are recorded as exceptions: `nlgov:semver`, because releases are CalVer, and the problem-details rules, because the API answers its own `{ success, error }` envelope. The unused `ENABLE_SWAGGER` is gone.

**113 of 131 operations are described, each checked against a running service.** Seven phases covered the unauthenticated surface (`/v1/public`, `/v1/media-aggregator`), the execution core (`/v1/process`, `/v1/task`, `/v1/decision`), documents, delivery and signing (`/v1/edocs`, `/v1/validsign`, `/v1/doccle`), policy analysis (33 operations under `/v1/pa`), and the rest (`/v1/rip`, `/v1/mcp`, `/v1/hr-capacity`, `/v1/hr`, `/v1/brp`, `/v1/admin`). Live testing corrected what reading the handlers had produced, again and again: list endpoints that answer `{ items, pagination }` rather than a bare array, request bodies nested differently than the code suggested, twenty omitted required fields found by comparing schemas with live samples. The document records the API as it is rather than as it might be tidied — four response envelopes, `snake_case` beside `camelCase`, one streaming operation (`POST /v1/mcp/chat`, server-sent events), and a second security scheme, `mediaAggregatorKey`, for `/v1/media-aggregator/search`, which requires a bearer token only when `MEDIA_AGGREGATOR_ACCEPT_KEY` is set. The remaining 18 operations are `/v1/m2m`, pending #214; they stay listed in `openapi/pending.json` and on [API Specification](../reference/api-specification.md).

**Tenant access is decided in one place, and fails closed.** The process routes decided tenancy from the `municipality` process variable; the task routes decided it from Operaton's deployment `tenantId`. The two diverged whenever someone started a process deployed under another organisation, leaving an instance half-readable by each tenant (#218) and task lists offering tasks the detail endpoint then refused (#219). `auth/tenant-access.ts` now decides every process and task question from `municipality` alone: a missing label refuses, and every refusal answers `403 TENANT_MISMATCH`. A start resolves the organisation the process is deployed under before anything reaches Operaton — the caller's own when it deploys the key, otherwise the single one that does, and `409 AMBIGUOUS_DEPLOYMENT` when several do. Staff are refused across organisations; a citizen's case goes to the deploying organisation, with `originTenantId` recording their own, and the applicant keeps read access to it. `municipality`, `originTenantId` and `applicantId` are reserved: a task completion carrying any of them gets `400 RESERVED_VARIABLE`. A minted business key now carries the owning organisation rather than the caller's (#234). The ValidSign task endpoints, which authenticated the caller but never compared organisations, now refuse another tenant's task before any signing request can be sent (#227).

**An unused Keycloak adapter is gone, and 48 packages with it.** `keycloak-connect` had been declared since the initial commit and imported by nothing — authentication is `jwt.middleware.ts` with `jsonwebtoken` and `jwks-rsa`. It sat under `dependencies`, so production carried 43 packages that existed only because of it, among them `chromedriver` at a floating tag; the production tree loses 48. Three Dependabot alerts can no longer arrive by that route.

**The frontend stops logging a BSN.** `brp.api.ts` logged the burgerservicenummer to the browser console on a failed person fetch — harmless with test users, not once DigiD fills the claim. The other Semgrep findings were triaged in the source, each false positive annotated with its reason, and a first verification scan that proved nothing (its ruleset did not contain the rules) was re-run with the exact rule ids: 14 before, 0 after.

**Every release carries an SBOM, and dependencies are audited daily.** `scripts/write-sbom.mjs` writes a CycloneDX document of the production dependencies to `docs/sbom/` as a bump-release step; `sbom.yml` uploads it on a promotion and asserts the released version has one. `dependency-audit.yml` reads the lockfiles of `acc` and `main` every morning and fails on a high or critical advisory in production dependencies. A step named "Lockfile matches package.json" now fails a pull request whose lockfile disagrees with `package.json` — added after three dependency pull requests merged back to back, each green against its own base, left `acc` with a lockfile matching no `package.json`. Renovate never offers a major's `X.0.0`, and Ubuntu 26.04 and Node 24 are deferred on record: both App Services run `NODE|22-lts`, which can be pinned only to a major, so the App Services move first and `.nvmrc` follows.

**The local stack's images are pinned.** `docker-compose.yml` pins all five images by tag and digest, maintained by Renovate; `alpine` and `operaton/operaton` were `:latest`, which nothing watched, and are now 3.24.2 and 2.1.5. See [Local Development](local-development.md).

---

## v2026.09.11 — Input Concepts Told Apart From Output Ones (September 2026)

**A service's concepts now say which side of the rules they sit on.** A regel detail page on the public site listed every concept of a service in one alphabetical row, so nothing distinguished the values the rules consume from the ones they produce. The distinction was already in the knowledge graph and was being dropped on the way out. The concept query now carries it two ways, one per generation of export: an older export states it as the variable's edge to the DMN (`cpsv:isRequiredBy` / `cpsv:produces`), a CPRMV 0.4.1 export only as the `/input/N` or `/output/N` tail of the variable URI. `conceptDirection()` reads the edge first and falls back to the URI. Across the live graph the two agree wherever both appear — 193 of 193 rows — and all 241 concept rows of all 14 services resolve to a side.

**The open API keeps its existing shape.** `PublicIndexItem` gains `begrippenIO`, the same concepts each with its direction; the flat `begrippen` array is left exactly as it was, because it is part of the open, anonymous API and outside consumers read it. Both lists are deduplicated — one concept can reach a service through more than one variable, as *Aanspraken* does in Digital Twin Inkomensregelingen, and neither list may name it twice. The detail page keeps its heading and the count of every concept, and divides the chips into **Invoer — gegevens die de regels nodig hebben** and **Uitvoer — wat de regels bepalen**. Two fallbacks keep a concept from going missing: a response with no directions at all, from a backend older than the field, renders the one undivided row it always did, and a concept the graph leaves undirected gets a group of its own rather than being filtered away. The grouping is per service, not per rule — all 21 concepts of the thuisbatterij service hang off a single DMN, so *Recht Op Subsidie* reads as an output of the service even though the third rule plausibly consumes it. Per-rule attribution is not in the graph.

**The config validator's Node moves to 24.21.0.** One line in `zizmor.yml`, and deliberately not shared with `.nvmrc`. The `renovate-config-validator` step runs on its own exact Node 24 because `renovate@44.50.3` declares `engines.node ^24.11.0`, and npm accepts a mismatch with an `EBADENGINE` warning rather than refusing — so before that pin the validator had been running unsupported and green. Everything else in CI builds, tests and ships on the repository's single `.nvmrc`, still `22.23.2`, which the App Service plans match. Renovate maintains this pin behind the same 14-day cooldown as every other dependency: v24.21.0 was released on 7 September, sixteen days before this release, checked against the Node release index rather than taken from the `stability-days` status — the day before, that status read *not met* on three lock-file maintenance branches that were in fact compliant.

**`/bump-release` runs the tests before it commits.** The release command normalised formatting and ran lint, but not the tests — and the step immediately above it edits source files: five `package.json` manifests and the lockfile. Lint and Prettier read a `package.json` as data; a test can read it as input, and then a version bump is a behaviour change. v2026.09.10 is what proved it. Step 6 now runs `npm test` at the root, which covers the workspaces with no deploy workflow of their own, and step 7's report must state that format, lint and test are clean with the suite's counts — because a step nothing reports on is a step that gets skipped.

---

## v2026.09.10 — A Promotion Is One Ordered Run, and the Backend Deploys Itself (September 2026)

**A push to `main` fired four deploy workflows at once and nothing sequenced them.** The backend job is the slowest of the four — it runs the full backend suite before it packages anything, while a Static Web App deploy is a build and an upload — so the frontends reliably finished first. A frontend calling a route the deployed backend does not serve yet gets a 404, and on the public site that is worse than transient: its build prerenders against the live API, so a prerender inside the window bakes the failure into the deployed output. `promote-to-production.yml` is now the only thing that triggers on a push to `main`. It works out what changed, then calls the four deploy workflows as reusable workflows — backend first, then the three sites in parallel once the backend has succeeded or been skipped. The four keep `workflow_dispatch` and lose their push trigger. The four `paths:` filters became `scripts/promotion-targets.sh`, one script that answers for all four, exercised against fourteen cases and five real commit ranges rather than only in anger. Secrets are named rather than inherited: `secrets: inherit` would have handed each site workflow the Keycloak VM's SSH key and the Semgrep token to deploy one static site, and the backend takes none at all because it authenticates with OIDC. A `dry_run` dispatch input, defaulting to true, proves the wiring without promoting. **`acc` is left alone**, because its ruleset names four build jobs and a reusable workflow's check renames every required context. The consequence worth knowing is recorded in the workflow's own header: if the promotion workflow breaks, nothing deploys — silently, because `main`'s ruleset requires only `audit` and these are not required checks. The escape hatch is that all four keep `workflow_dispatch`.

**The backend deploys from the workflow, over OIDC.** The cheap fix would have been a publish profile, as a neighbouring repository uses — but SCM basic auth is disabled on both of these App Services, measured rather than assumed, so a publish-profile deploy would be rejected. OIDC is not a new mechanism here: the hand-run scripts already deploy with `az webapp deploy` over an ARM token from `az login`. This is that same call with a machine identity instead of a human session, which removes the failure that stopped an earlier release reaching acceptance — an expired login, discovered after the merge. The deploy bundle now **installs from the lockfile**: it used to be `npm install --production` in a directory that had a `package.json` and no lockfile, so it re-resolved every caret range at deploy time, and on 29 August an acceptance deploy ran with `@anthropic-ai/sdk` freshly jumped 42 minor versions and `uuid` five majors, none of it matching what any build had verified. A `build-info.json` in the artifact records which commit and run produced it, `/v1/health` reports it, and the workflow polls that value until it matches the commit it just deployed — because the previous build keeps answering while Azure starts the new one, so a liveness check passes against either. On acceptance the deploy steps are gated on the event, so a pull request builds and tests without shipping and the build check stays required.

**The backend workflows are named for what they now do.** *Build Backend for ACC* was accurate while the workflow ended at `upload-artifact` and a person ran a script afterwards, and a workflow whose name understates it is how *"the build fired, so I should deploy"* became a habit. They are now **Deploy Backend to Azure ACC** and **… to Azure Production**, matching the four sibling workflows. An earlier note claimed renaming would silently un-require a check; that was wrong — the `acc` ruleset requires job names, not workflow names, and the job ids are untouched. The deploy bundle also stopped failing on un-hoisted dependencies: the staging install's guard asserted that no production dependency is installed under `packages/backend/node_modules`, and `altcha-lib` has been recorded there by the lockfile since it was added, so the guard failed every run. The guard becomes packaging — `deploy/` is the backend's root, so an un-hoisted entry is merged into `deploy/node_modules` after the hoisted tree is copied, and the genuinely ambiguous case, where the same package is also hoisted, still fails rather than guessing.

**A pull request's preview can reach the acceptance backend.** A Static Web Apps preview gets an ephemeral origin that is not in `CORS_ORIGIN`, and there is a new one per pull request, so it cannot be listed — which meant a preview could only ever demonstrate that static pages render, on an environment the pull request had already paid to build and deploy. `origin` is now a function, matched on the app's **stable slug** rather than on the domain: a `*.azurestaticapps.net` pattern would have let any Azure Static Web App in the world make credentialed cross-origin requests to the tier, so `CORS_PREVIEW_SLUGS` carries slugs and the pattern anchors on them. It is **never in production**, enforced in code rather than by trusting the setting to be empty, and the guard reads `deploymentEnv` rather than `nodeEnv` — acceptance deliberately runs `NODE_ENV=production`, so keying on `nodeEnv` would have treated it as production and refused every preview. Verified live on both tiers afterwards: the three registered slugs allowed on acceptance, refused on production, and five near-miss origins refused on both.

**A preview environment is created only when someone asks for one.** Every pull request that touched an app's paths deployed a public copy of it to a Static Web Apps slot, and most showed nothing a build had not already proved. The clearest case: three Renovate security pull requests claimed eight preview environments between them, because each path filter matches its own `package.json` and a dependency bump therefore looks exactly like a source change. All eight then leaked. A preview is now created only when the pull request changed something other than a manifest **and** carries the `preview` label; adding the label starts a run. Both conditions gate the deploy *step*, not the job — and that distinction is the whole design, since `build_and_deploy_job` is the only place the frontend, PA demo and public site are linted, type-checked, unit-tested and built on a pull request, and a skipped job reports success. The two decisions fail safe in opposite directions, deliberately: the build filter errs towards building when the GitHub API call fails, because an error must never be a free pass, while the preview decision withholds, because the risk it guards is publishing a copy of an unreviewed branch rather than failing to test one.

**`check-previews` reports preview environments that outlived their pull request.** A preview is deleted by a close job when the pull request closes, and that job cannot catch everything: GitHub does not run `pull_request` workflows while a pull request has a merge conflict, closing included. On 12 September three Renovate security pull requests left eight previews behind across three apps, found by hand on 15 September and still there on 20 September — eight public URLs serving old code, each holding a slot on a plan with a ceiling this repository has already hit. The script finds the apps by their `repositoryUrl` rather than by workflow filename, so an app added later is checked without editing it, and it reads every subscription `az account list` returns because these six apps span two of them. Anything unchecked is reported rather than passed over: the session is proven with a real ARM call rather than `az account show`, which reads cached state and succeeds against a token that expired days ago; a subscription that cannot be read fails the command; and finding no apps at all fails too, because it means nothing was compared. Like `check-mirror`, it never deletes — it prints the exact command and stops.

**`set-secret.sh` stores a GitHub secret without the whitespace that breaks deploys.** Piping a token straight out of the Azure CLI into `gh secret set` stores a trailing newline — 120 bytes where the key is 119. Both halves are the documented way to do their job; the composition is what goes wrong. It cost the public site its first production deploy, and the failure named nothing: everything passed, then *"An unknown exception has occurred"* with a DeploymentId printed first, which reads as an upload that began and failed rather than an authentication that never happened. The script reads the value from stdin, strips leading and trailing whitespace, refuses an empty result, and reports the byte count it stored — the byte count being the point, since a secret cannot be read back and nothing about a stored secret can afterwards confirm or deny a stray newline. The value is never echoed, never passed as an argument, and never written to a file.

**The API stops advertising documentation that was never served.** The root response promised documentation at `/v1/docs` and the startup log repeated the claim. Nothing ever mounted it, and the advertisement traces to the initial commit — so the service had promised documentation since day one and never served it. There is no Swagger, OpenAPI or Scalar dependency in the backend either: this was planned and not built, not a mount that regressed. Serving real documentation is the better answer for a service with 17 route groups and external consumers, and it stays open; until something serves it, saying nothing beats pointing a consumer at a 404. The banner moves into its own route module, and four tests now cover it, including that nothing in the payload mentions `/v1/docs`. What this deliberately does not fix: nothing enforces that every advertised path is mounted, because `index.ts` calls `startServer()` at import and a test cannot load it — keeping the two in step remains a human job, and the docstring says so rather than implying a guarantee that is not there.

**The vestigial `KEYCLOAK_CLIENT_SECRET` is gone, and placeholders fail the boot.** `ronl-business-api` is a public client: the realm export gives it `publicClient: true`, no secret and no service account, so there is no client secret to configure — and nothing in the backend ever read one. The setting was declared on `Config`, populated from the environment, required in production, and consumed by no code path, which is how the production App Service came to hold the literal `not-used`. It is removed rather than corrected, with a comment at the site recording why there is nothing to put back. The same investigation found the shape of a real problem, which this keeps: a boot-time check now rejects an *unfilled* value in production, not only an empty one, and `ANTHROPIC_API_KEY` uses it — that key is genuinely consumed, so an unfilled value currently boots healthy and fails at the first call. Matching is anchored, never by substring: `exchange-mechanism-2026` contains `change-me`, and failing a boot over a legitimate secret would be worse than the fault being prevented. Production only, because failing a developer's boot over an unfilled `.env` would be hostile.

**Acceptance's raised rate limit is recorded, and why it is per client.** Acceptance's `RATE_LIMIT_MAX_REQUESTS` was raised from 100 to 1000 so a full end-to-end run from one machine stops throttling in the PA cockpit specs, which spend about twenty requests per authoring journey. The settings table said acceptance ran 100 and justified production's value as parity with it; both halves were wrong, and that table is what the promotion is read from. It now carries the reasoning it left implicit: `TRUST_PROXY` is true on both tiers, so the limiter buckets per client rather than once per deployment, which is what makes a raise a convenience decision rather than a safety one — and production should not follow automatically, since a tenfold ceiling per client is a much weaker defence on a public tier.

**A Thuisbatterij journey, and an end-to-end suite that can run against a tier.** A third deep journey alongside the kapvergunning and zorgtoeslag ones: citizen applies, the six-decision `RechtEnHoogteSubsidieThuisbatterij` decision requirement diagram is evaluated, the caseworker reviews and closes the notify task. It exists to catch the failure that took Kapvergunning down on acceptance — a tenant-scoped process that cannot resolve its untenanted decisions refuses to instantiate. The harness is now target-aware: a `target` helper resolves the frontend, backend, Keycloak, Linked Data Explorer and Operaton URLs, each defaulting to the value the harness used to hard-code, so a plain local run is unchanged, and the journeys refuse to run against production without `CONFIRM_PROD=1`. The caseworker steps no longer take the first task with a matching name — the queue is shared, and on acceptance that selector found five open *Phase 6* tasks, four of them foreign — so `TakenInbox` renders the task's process-instance id as a data attribute and the helper resolves the run's own instances from its `businessKey`. Alongside it: a precondition gate that asks the engine for the seven decision keys the suite's processes call and asserts an **untenanted** version of each exists, because the confusing failure is not the absent DMN but the present one, deployed under an Organization and invisible to a `${null}` lookup; a `globalSetup` that launches Chromium once and, if it cannot, stops with one message naming the missing executable instead of 28 identical failures; pending-cleanup entries that record their engine, so a local run no longer looks an acceptance run's keys up on localhost and treats the file as handled; and the R2.1 journey resolved to the target's engine rather than a hard-coded `localhost:8081`, which had let the skip guard count instances on the wrong engine and let a run proceed where it should have refused.

**R2.1 starts with a project identity, and a tier that signs for real is a skip.** *Projectnummer* and *Projectnaam* became required when R2.1 is started from its own detail page in v2026.09.8, and the button is gated on both; the spec still clicked it with no input and waited ninety seconds for a control that can never become enabled. The behaviour was correct and the test was lagging the feature. Both fields are now filled from fixtures, `toBeEnabled()` before the click makes the gate an assertion rather than an implicit wait, and a new assertion checks the instance carries the number and name it was started with. Separately, the R2.1 journey refused to sign against acceptance and reported that refusal as a failure — acceptance runs ValidSign live on purpose, with a real sender address, so the refusal is correct and calling it red was the error. It now skips with a reason naming `VALIDSIGN_STUB_MODE` and the target, with the guard before the package call so nothing is created and `afterEach` still cleaning up.

**The smoke script has a prod target, behind `CONFIRM_PROD`.** `TARGET` accepted `local` and `acc` only, so verifying anything on production meant overriding two URLs by hand — which is how a client-secret rotation was verified on production. A production run now refuses to start without `CONFIRM_PROD=1`, and the guard is checked against the resolved URLs rather than against `TARGET`, so it holds however production was reached. The guard is not about damage, since the run never mutates anything; it is about the tier being real — the run authenticates as a confidential client, so a mistyped target leaves a token and a trail of requests in production's audit log for no reason.

**`packages/pa-cockpit` carries a release version rather than a pin.** v2026.09.9 gave `/bump-release` a rule to version the package when a release includes a change to it, but that changed the command file and nothing else, so the package's own scaffold test kept asserting the opposite — pinned at `1.0.0`. This release is the first to include a pa-cockpit change, and the test stopped it. The bump wins: the package is private and consumed as a wildcard, so its version constrains nothing at install time; what it does is record which pa-cockpit code a frontend or pa-demo release contains, for the lockfile and for the SBOM, audit and provenance tooling that reads it. Pinned at `1.0.0` it sat through 49 commits saying nothing, while `packages/shared` moved for a single devDependency range. The assertion now pins the rule rather than a literal.

**`tk.client`'s unreachable multi-term filter arm is gone.** `buildFilter` carried a branch joining clauses with `or` that had no caller. Removing it is not tidying: the arm built precisely the request the fan-out exists to avoid — measured against the live API, a five-term OR query took 23–48 seconds and blew the 15-second abort every time, so every multi-term criterion silently retrieved nothing and looked like a source with no matches. A working implementation of that, one call site away from being live again and with nothing in the code saying so, is worse than no implementation.

**Lock-file maintenance, and the first measured confirmation of the cooldown.** Renovate's weekly refresh moved 62 packages, among them `@playwright/test` 1.63.0, the `typescript-eslint` 8.70.0 family, `jose` 6.2.12, `undici` 7.29.1 and `altcha-lib` 2.4.0. Every version it introduced was at least fourteen days old when the branch was written, measured against the npm registry's own publish dates. Worth knowing: the `renovate/stability-days` status read *"Updates have not met minimum release age requirement"* on the branch anyway, because `lockFileMaintenance` is flagged rather than evaluated. The measurement is the thing to read, not the status. `@testing-library/user-event` moved to `^14.6.7` in the same release, and the understand-anything plugin's leftovers were removed now that nothing generates or reads them.

---

## v2026.09.9 — Every Deployed Process Shows, and the Build Checks Gate `acc` (September 2026)

**The public process library required a status the source database cannot hold.** A bundle had to carry `status === 'active'`, but the Linked Data Explorer's own constraint permits `example`, `wip` and `e2e` only — so nothing had ever passed that check. Production showed no processes at all, and acceptance showed only what the `PUBLIC_SHOW_WIP_PROCESSES` escape hatch let through. The filter now decides on board ownership alone, so both tiers behave the same way and the escape hatch is gone, including its rows in the promotion and go-live runbooks. `PUBLIC_PROCESS_BOARDS` replaces the hardcoded allowlist, defaulting to `caseworker`, so the public site's scope is configuration rather than code. A process also shows its status label on the listing and in search results now, not only on its detail page. The tests that let this through asserted against a status the source database cannot produce; the fixtures are rebuilt from the real vocabulary, and one case pins visibility as independent of the label.

**The `acc` ruleset gained five required checks, which first required moving each filter off its trigger.** A required check must report on every pull request, and a workflow whose `pull_request` trigger filters it out never starts and reports nothing — so a required build check would have left every unrelated pull request waiting forever. A job skipped by its own `if:` reports success instead. Each of the four ACC deploy workflows therefore drops the path filter from its trigger and gains a `changes` job, which asks the GitHub API for the pull request's files and matches them against one pattern mirroring the push filter; the build and close jobs run when that job says *relevant* **and** when it did not succeed at all, so a failed lookup means a full build rather than a free pass. Push triggers keep their filters. `acc` now requires `scan`, `build`, `Build and Deploy ACC Frontend`, `Build and Deploy ACC PA Demo` and `Build and Deploy ACC Public Site` alongside `audit`; `main` stays on `audit` alone, deliberately, because no production workflow carries a `pull_request` trigger at all. Being documentation-only, the pull request that recorded this was also its own test: every `changes` job reported `relevant` false, every build check was skipped, and it was mergeable.

**A change to `.nvmrc` now builds and deploys.** `.nvmrc` sets the Node version every deploy workflow builds, tests and ships on, and no path filter included it — so a Node bump built nothing, tested nothing and deployed nothing, and the new version reached the next unrelated deploy untested. Once the build checks became required, such a pull request also showed every required build check skipped and was mergeable. `.nvmrc` is now in the push filter of all eight app deploy workflows and in the `changes` pattern of the four ACC ones, each checked to match the repository root only and to leave its other matches as they were.

**A 14-day package-manager cooldown, in `.npmrc` rather than only in Renovate.** Renovate's `minimumReleaseAge` covers only the updates Renovate proposes; lock-file maintenance hands the refresh to npm, where the transitive tree actually moves, and Renovate documents that its own cooldown cannot apply there. A root `.npmrc` now sets `min-release-age=14`, so npm itself will not resolve a version younger than fourteen days. Measured before it was written: npm 11.10 or newer honours it on install and update, `npm ci` ignores it on purpose so CI cannot fail on it, and npm 10.9.8 — the version Node 22.23.2 bundles — ignores it without a warning, which is why `scripts/check-deps.sh` now warns when npm is older than 11.10. It does not reach the backend deploy, which installs in its own `deploy/` folder without a lockfile.

**Every job names `ubuntu-24.04`.** `ubuntu-latest` is a label GitHub moves to a new Ubuntu release on its own schedule, so an OS change used to arrive silently; it now arrives as a diff here. The label pins the release, not the image, which GitHub rebuilds about weekly and a hosted runner cannot pin by digest.

**Three statements about the pipeline stopped being true, and one never was.** The supply-chain register and two workflow comments said zizmor's `version:` input is bumped by hand, because Renovate's `github-actions` manager does not parse action inputs; for this action it does — Renovate maps `zizmor-action` to the image `ghcr.io/zizmorcore/zizmor` and maintains it behind the fourteen-day cooldown. `renovate.json` and a workflow comment also called the acceptance frontend Free: read from Azure on 15 September, all three acceptance apps are **Standard** and it is the *production* frontend that is Free. And a dependency pull request editing `packages/pa-cockpit` does hold previews, on both `frontend-acc` and `pa-demo-acc` — only lockfile-only and root-only ones do not.

**`/bump-release` versions `packages/pa-cockpit` when a release includes it.** Step 2 counted the package toward a release's scope, but step 4 had no rule to bump it, so it sat at `1.0.0` across 49 commits. It is now bumped, lockfile entry included, only when a pa-cockpit change is part of the release, and the report always names both `shared` and `pa-cockpit`.

---

## v2026.09.8 — The Callback Speaks Basic, and a New Project Is Named at Start (September 2026)

**ValidSign's callback would have `401`'d every time, invisibly.** The handler is registered with security type *Bearer token*, but `POST /v1/validsign/callback` read only an `x-validsign-secret` header — so every real callback was rejected, and nothing showed it, because the poller completes the signature anyway and the process looks healthy. The route now accepts `Authorization: Bearer <key>` as well, scheme matched case-insensitively, both through the same constant-time comparison. A rejection logs which credential forms arrived, never their values — header names and the `Authorization` scheme, with a scheme-less value logged as `(no scheme)` because it could be the key.

**That log line is what showed ValidSign sends `Basic`.** The first live signing on acceptance rejected all six callbacks for package `a2beacfa` with `authorization:Basic`, and the poller completed the signature seven seconds later. The value after `Basic` is never logged, by design, so the route now accepts every Basic form that still requires the key — the raw key, the base64-encoded key, and a base64 `name:key` pair with the key on either side. A value that merely *contains* the key, a wrong key in any form, or another scheme such as `Digest` is still a `401`, and `Bearer` and the header keep working. *"ValidSign callback received"* now logs which credential form matched, so the check can be narrowed to the one form ValidSign actually uses. Tests cover the four accepted Basic forms without the key appearing in the log, and four rejected variants.

**A new R2.1 project is named at start, and an unnamed one is shown by its state.** Projects started with *R2.1 starten* appeared in the portfolio as `—` for both number and name: the start sent no variables at all, and `projectNumber` and `projectName` are only set when the intake form is submitted. The start now asks for **Projectnummer** and **Projectnaam**, both required and trimmed, and passes them as start variables; the intake form asks for the same two fields and opens pre-filled with them. Instances started any other way still wait for the intake, so the backend's R2.1 phase lists return empty strings rather than an em dash, and `liveProjectName`/`liveProjectNumber` name a live instance in one place — *"Nieuw R2.1-project · intake open"* for a nameless R2.1 instance, *"RIP R2.x project"* for a later phase — reading an em dash as missing too, because frontend and backend deploy separately. The portfolio, the command palette and PhaseDetail's WIP and Gereed tables all use them.

**The board's live instances refresh without a page reload.** A project started outside the board did not appear until a hard refresh: v2026.09.5 moved the live instances into one aggregate request for the whole board, and that request ran once on mount with nothing calling its reload. The single aggregate request stays and is now repeated when the tab becomes visible again and when switching between Mijn dag, Portfolio and Beheer, skipped on first render — exactly one `GET /v1/rip/phases/active` per refresh, never one per consumer or per phase, and the tests pin that.

**`deps:check` stopped firing on release bumps, and now names `npm ci`.** `npm run dev` refused to start after every release even when no dependency had changed, because the check compared `package-lock.json` byte for byte with a post-install snapshot and every release bump rewrites our own package versions in that file. On a workstation last installed at v2026.09.5 and now on v2026.09.7, six entries differed — all six our own packages. The check now parses both files and ignores only this repository's own version numbers, so upgrading, removing or adding a third-party package is still reported and line endings no longer matter. The remedy it prints is **`npm ci`**, not `npm install`: the committed lockfile is the source of truth, while `npm install` re-resolves caret ranges with no package-manager cooldown.

**The install is checked against the lockfile before every push, not only when a dev server starts.** A push does not start a server, so a clone not reinstalled since the lockfile moved went straight into lint and check-format on the wrong tool versions. Not hypothetical: on 14 September a clone still had Prettier 3.8.1 installed after the lockfile moved to 3.9.6, and its push failed `check-format` on seven correctly formatted files with nothing saying the install was the problem. `deps:check` now runs first in the pre-push hook, and husky runs hooks with `sh -e`, so a stale install stops the push there rather than in a confusing place further along.

**The first lock-file maintenance, and the Prettier pin it needed first.** The refresh is the first this repository has had — `+5277 −5362` lines of `package-lock.json` and no manifest change — and it moved most of the exposure the first authenticated Semgrep scan had found on 12 September: Semgrep findings 435 → 25, reachable Supply Chain findings 249 → 0, open Dependabot alerts 154 → 7, and the seven open security pull requests closed by Renovate as superseded. None of the seven remaining alerts is reachable by a routine update. The refresh also moved Prettier from 3.8.1 to 3.9.6, which both `^3.1.1` declarations admit, and its pull request failed the required audit check at *Check formatting* on eight files it had not touched — the check working exactly as intended, since without it the refresh merges green and the next person's push fails on files they never opened. Prettier is now pinned exactly in both declarations, so a formatter change arrives as its own pull request.

**Renovate stops raising `engines` floors, and holds pre-1.0 minors.** `rangeStrategy bump` applies to `engines` too, and had raised `engines.node` to `>=22.23.2` and `engines.npm` to `>=10.9.9` — a floor no Node 22 release satisfies, since 22.23.2 bundles npm 10.9.8. Nothing enforces `engines` here, so a raised floor only produces `EBADENGINE` warnings on a slightly older toolchain and drifts the root away from `packages/backend` and App Service's `NODE|22-lts`. `engines` now uses `rangeStrategy widen`, which leaves a range untouched when the new version already satisfies it, so `>=22` stays `>=22` and the exact runtime stays in `.nvmrc`. Separately, Renovate classifies `0.4 → 0.5` as a *minor*, which let `eslint-plugin-react-refresh ^0.5.5` through — its 0.5.0 requires ESLint 9 and flat config, and every workspace is on ESLint 8, so audit, both ACC previews and the lockfile update all failed on `ERESOLVE`. Minor updates whose current version is below 1.0.0 now wait on the Dependency Dashboard like majors; patch updates stay routine and security fixes still bypass approval. Lock-file maintenance is exempt from the repository-wide pull-request limits, which had rate-limited its first scheduled run to nothing at all.

**The Node runtime moves to 22.23.2, and the config validator to an exact 24.20.0.** `.nvmrc` — the exact runtime every deploy workflow reads — moves past three Node security releases, and Renovate's own lockfile runs had been warning that npm 12 does not support 22.22.0. `zizmor.yml`'s `setup-node` for `renovate-config-validator` moves from a floating `'24'` to `24.20.0`, the last floating Node version in CI; it stays on Node 24 deliberately, because `renovate` declares `engines.node ^24.11.0`. Forty-one declared ranges in `packages/backend` also move up to versions already resolved, of which only `pg` 8.16.3 → 8.23.0 changes the installed runtime tree; the React, TypeScript, react-router, Vitest, Testing Library, ESLint, husky and lint-staged updates in this release are declared ranges the lockfile already held.

---

## v2026.09.7 — The CI Alignment Closes, and One Node Runtime (September 2026)

**`acc` and `main` now carry the same rules, which closes the CI alignment.** `acc` gained the `deletion` and `non_fast_forward` rules `main` had held since the week it was created — for a month `acc` could be force-pushed by anyone who could push to it, two rulesets in one repository differing in a way nobody had decided. The rules array was replaced whole with a `PUT` and then read back, because the response to a write is not evidence: omitting `require_extra_approval_for_unattributed_changes` has GitHub store it as `true` invisibly, which had nearly deadlocked the promotion pull request the `main` ruleset exists to protect. The two rulesets still differ in exactly one parameter, deliberately — `acc` keeps that flag `true`, `main` has it `false`, because its promotion carried commits under three author identities against a ruleset requiring zero approvals, so the flag would have demanded an approval nobody could give. Classic branch protection still reports `allow_force_pushes: true` on both branches; that is a vestigial second layer, and the ruleset's `non_fast_forward` is what refuses the push.

**An unmodelled RIP phase is now unrepresentable.** `processDefinitionKey` becomes required on `RipPhaseKey` in `@ronl/shared`, and the backend's `409 PHASE_NOT_MODELLED` branch goes with it: R5.3 completed the ladder, all twelve entries carry a key, and no input could reach that branch any more — its three tests had been reporting as skipped on every run since. Two frontend readers had been compensating for the optionality in silence. `PhaseDetail.tsx` used a double non-null assertion twice, and `rip-phases.catalog.ts` re-declared the field in a frontend-local interface populated by an optional-chained lookup, which yielded `undefined` on a miss and rendered `ontwerp` forever; it now throws, naming the phase and both lists. Verified in the running app against a local Operaton with all twelve processes deployed: the Faseladder reads 12 of 12 deelprocessen inzetbaar, with none waiting on deployment.

**`@ronl/shared` is kept free of logic, and now checked.** The package has no test runner, so a function placed there is not under-tested — it is outside the measurement entirely, and nothing signals that: no run fails and no number moves. v2026.09.4 had moved a branching label helper back out of it for exactly this reason, found by hand rather than by any check. The check uses the TypeScript compiler API rather than a pattern over text, because a regex cannot tell `(x: string) => void` in an interface — a `FunctionType`, which is what this package is for — from the same syntax assigned to a `const`, which is an `ArrowFunction` and is not. It runs in the `audit` job, which has no paths filter and is the required check, so every pull request reaches it — including the one that would add the first function to a package a filter does not yet watch.

**The GitLab mirror is checked at every release.** `scripts/check-mirror.sh` runs from step 8 of `/bump-release`. It never pushes: it prints the exact command and stops. It prints the remote-tracking form of the ref rather than the short one, and separates *behind* from *diverged* using `merge-base`, because those two states need different answers.

**The Node runtime has one source of truth.** Both App Service plans run `NODE|22-lts`, so eight workflows were building the deployed artifact on Node 20 and shipping it to a Node 22 host. The eight deploy workflows now read `node-version-file: .nvmrc`, `.nvmrc` carries an exact `22.22.0`, and `engines.node` moves to `>=22`. `zizmor.yml` keeps its literal `24` deliberately — its `renovate-config-validator` step needs Node 24, because `renovate` declares `engines.node ^24.11.0` and npm accepts the mismatch with a warning rather than refusing.

**Axios response headers are coerced to string at both form call sites.** `getDeployedTaskForm` and `getDeployedStartForm` each read a response header whose value axios 1.18 widens to a union. Both now wrap the read in `String()` rather than asserting the type away with a cast.

**Renovate is aligned with the cross-repository posture.** `lockFileMaintenance` was absent entirely, so nothing had ever refreshed the transitive tree. The global `dependencyDashboardApproval` is replaced by one scoped to majors, `prConcurrentLimit` is 5, four workspace groups cover the six packages and four deployables, and `baseBranchPatterns` is added so `main` never receives a dependency pull request directly.

**Semgrep scans for code and supply-chain findings**, in one job covering the whole monorepo — all six workspaces resolve through the single root `package-lock.json`, so there is one lockfile to read and no per-workspace fan-out to keep in step. It covers what `check-supply-chain` structurally cannot: that check verifies GitHub Actions digest pins resolve to the versions their comments claim, and says nothing at all about the packages in the lockfile. `scan` is deliberately **not** a required check while the baseline is triaged — requiring a check before knowing what it reports is how a gate ends up bypassed in its first week. Promotion is a ruleset change, so nothing in the workflow moves when it happens.

**The supply-chain check blocks a merge.** It had run with `continue-on-error: true` since its adoption. That does not merely keep the job green: it rewrites the *step's* reported conclusion too, and the honest outcome is not exposed by the REST API at all — observed on the `zizmor-action` bump to `v0.6.4`, where the step, the job and the pull request's checks list all read *success* while the step's own log carried a register mismatch. What the promotion had been waiting on is that Renovate rewrites workflow pins and never touches the register, so every action bump would fail a required check; resolved by updating the register on the bump's own branch, before merging.

**Formatting is checked in the `audit` job, not only at pre-push.** A Prettier 3.7 → 3.9 upgrade changed how short union types are formatted, and five files nobody had touched began failing `prettier --check` the moment the upgrade merged — with every CI check green. The symptom would have been the next person's `git push` failing on files they had never opened. It runs the root script, matching what the pre-push hook runs, and it belongs in `audit` because that job has no paths filter and is the required check, so a documentation-only pull request reaches it too.

**The backend suite runs on pull requests, not only after the merge.** The backend's 2008 tests used to run on `push` alone, so a backend pull request reached `acc` with `audit` as its only check — and `audit` validates workflows, `renovate.json` and the supply-chain register, saying nothing about whether the code works. No event guards were needed, unlike the Linked Data Explorer's equivalent change: that workflow deploys to Azure and had to gate six deploy-side steps on the event, while this one ends at an uploaded artifact and contains no deploy step at all. The path filters on both backend workflows also gain `package-lock.json` and `package.json`, safe to widen here and nowhere else because this job claims no Static Web Apps staging environment and so cannot exhaust the three-environment ceiling. A concurrency group keyed on the pull-request number stops a twice-pushed branch running the suite twice. The production workflow deliberately gains no `pull_request` trigger: every commit reaching `main` is promoted from `acc` and has already run this suite on its own pull request.

---

## v2026.09.6 — The Card Reads Production, and the Footer Names the Build (September 2026)

**The social card reads production.** The Open Graph card had acceptance baked into its pixels — an ACCEPTATIEOMGEVING badge, and `acc.plato.open-regels.nl` in its footer — so deployed to production unchanged it would have read ACC while `og:url` read PROD. `social-card-origin.ts` rewrites text, never pixels, which is why the image itself had to be re-captured: from the handoff's reference HTML at exactly 1× (1200×630), badge dropped, footer set to `plato.open-regels.nl`. The capture refuses to run unless Fira Sans and JetBrains Mono actually loaded, a silently substituted font being the failure mode that produces a card looking nearly right. One asset serves every tier, so the remaining trade is recorded rather than left to be discovered: an ACC link preview now shows the production hostname inside the image while `og:url` still points at ACC. It is written down in `index.html`, in `social-card-origin.ts` and in the go-live checklist.

**The public site's footer identifies the build, not just the release.** The version beside it comes from `package.json` and is bumped by hand at release time, so it names a release rather than a build of it — and ACC and PROD can serve different builds of the same version string. The footer's mono line now ends `publiek.open-regels.nl · v2026.09.2 · build 570fd98 · #412`, with the full 40-character SHA on the `title` attribute so it can be copied for a lookup without cluttering the line. Half-configured counts as untracked: a run number with no SHA behind it implies a provenance the bundle does not have, so an uninjected bundle reads `local build` rather than resembling a deployed one. `buildInfo.ts` and its eight tests are ported from `packages/frontend`. The env block goes on the **build** step in both workflows, because this package builds on the runner and the Static Web Apps action only uploads `dist/`.

**The prerendered seed is revalidated instead of trusted.** The prerender step embeds each route's data into the HTML as `__PUB_DATA__` so the first client render already has content; both consuming pages then returned early whenever the blob was present, so the public site rendered a snapshot frozen at the last build. That is why `/regels` showed two services SZW had already retired and a Diensten count of 14 while the caseworker dashboard, reading the identical API, showed one and 13 — and why the Begrippen counter had drifted 196 against 204. Both pages now paint the seed and revalidate underneath it, with the swap gated on `isSamePayload` so a matching response causes no state update and no re-render, preserving the absence of layout shift the seed exists for. A failed revalidation keeps what is on screen. The change covers every prerendered content route, not only the one where the drift was noticed.

**The per-file 80% branch floor is enforced in all five runner configs.** `perFile` is the mechanism and the whole point: measured against a package average the threshold is inert, because one file dropping to 40% barely moves an average near 90 and the regression the floor exists to catch passes. Branches only, deliberately — a functions floor at 80 would fail 31 files across the repository today. In the same pass, `@ronl/pa-cockpit`'s 476 tests are run by both frontend workflows: it is a library with no deploy workflow of its own, so until now its tests ran nowhere in CI, even though a change to it already triggered the frontend build through that workflow's path filter.

**`check-supply-chain` joins the `audit` job**, non-blocking at first. zizmor validates pin *format* — that a `uses:` names a 40-character SHA — and cannot say the SHA is the right one, so a wrong digest carrying a plausible `# v7.0.1` comment passes zizmor, Prettier and review alike. This step resolves every digest against the GitHub API and compares the register in `SECURITY-PIPELINE.md` with the workflows: digests, versions, the `(×N)` multiplicities and the totals headline. The multiplicities are not decoration — `setup-node` went from ×8 to ×9 when a step was added, and the register still said ×8 with every gate green.

**The changelog panel identifies the build.** One small monospace line under the changelog heading reads `build 570fd98 · #412`, with the full SHA on its `title`; a run number with no SHA renders `local build`. The values are injected by the deploy workflows and never derived from git at build time, because a build id that silently fails to resolve is worse than none. It lands in the lazily loaded `ChangelogPanelContent` chunk rather than in `index.js`.

---

## v2026.09.5 — The Board Asks Once (September 2026)

**Rendering one Infra-board screen fired up to 48 HTTP requests.** The active-across-phases hook issued one request per modelled phase — twelve — and four components called it independently, because `useAsync` has no cache and no dedup: the page itself, Portfolio, the command palette and ProjectDetail. Browsers allow roughly six connections per host, so those queued about eight deep and the swimlane model request waited behind them. That is the likely explanation for a diagram occasionally needing a page refresh before it appeared: the request was never lost, it was starved.

**One aggregate endpoint, and one provider sharing the fetch.** A new route returns every modelled phase's active instances in a single response, each row tagged with the phase it belongs to so the caller reshapes nothing. A provider at the board root shares that one fetch across all four consumers, following the `PaDataProvider` precedent. `useRipActiveAcrossPhases` keeps its name and signature and reads context instead, so three of the four call sites did not change at all. Calling the hook outside its provider now throws rather than quietly issuing a duplicate fetch — a deliberate trade toward loud failure, and one nothing at compile time enforces.

**One phase failing must not blank the rest.** That property used to come from the frontend's per-request `catch`; the backend now owns it. `Promise.allSettled` runs over every modelled phase, a rejected phase is logged and omitted, the response stays `200`, and only a total failure answers `500`.

**The parsed diagram is cached, not just its XML.** The swimlane model was rebuilt on every request: the BPMN was cached but the parse was not, so each diagram view re-read up to 74 shapes and 68 edges, re-ran the depth-first back-edge walk and re-layered the graph before throwing the result away. It is cached now, beside the XML cache and keyed the same tenant-inclusive way — a key without the tenant would reintroduce exactly the cross-tenant leak that convention exists to prevent. A definition's BPMN is immutable, so it never needs invalidating.

---

## v2026.09.4 — Swimlanes Derived From Deployed BPMN (September 2026)

**The phase diagram is now parsed from the BPMN Operaton actually has deployed, for all twelve phases.** `FASE1_LANES`, `FASE1_NODES` and `FASE1_EDGES` are deleted: they were a hand-kept copy of something the engine already knew, and the bug that started this work was exactly that copy going stale. A new backend endpoint returns lanes, nodes and edges parsed from the deployed definition, fetched by process-definition key rather than definition id — deliberately, so a phase with no running instance still resolves and mock portfolio rows get a diagram too.

**The parser is a pure function, so it is tested against the twelve real phase files rather than a mock of them.** BPMN XML in, swimlane model out: no I/O, no Operaton, no config. Lanes come from the drawn vertical position of their diagram shape; node-to-lane membership comes from the explicit lane references present in all twelve files, so no geometric inference is needed and a shape straddling a boundary cannot be misassigned. The BPMN's own coordinates are read for lane ordering and otherwise discarded — node positions are recomputed so all twelve share one visual language.

**Layering and rework detection, in an order that is not the obvious one.** Back edges are found *structurally first*, by a depth-first walk where an edge into a node already on the stack closes a cycle, and only then are columns computed over the forward edges alone. Deriving them from the columns cannot work: a cyclic relaxation pushes both endpoints of a loop rightwards until the pass cap, so nothing is left pointing backwards and columns inflate to roughly the node count. Layering is longest-path rather than shortest, so a node never sits left of its own predecessor.

**Four defects the R2.1-only renderer had never met.** *Thirty-eight nodes were invisible* across the twelve phases — nodes were positioned from their column and row alone, so two occupying the same cell drew at identical coordinates and all but the topmost vanished; R5.2 alone lost twelve. R2.1 is the only phase with no collisions, which is why it survived every review. Rework edges all routed through one fixed band, so loops with overlapping column ranges drew perfectly coincident lines; they now get their own reserve below the lane rows, and a phase with no rework loops renders at exactly the previous height. A finished rung drew every node white, because the activity history came from the *current* phase's instance while the diagram came from the *selected* one. And back-edge classification followed flat document order rather than each node's own outgoing list, so one R2.1 loop closed a cycle an edge downstream.

**Staleness cannot be detected using the variable whose change caused it.** Two successive attempts inferred whether data was current from the phase code alone — the very value that has already changed on the render where stale data leaks. The model now carries the phase it describes, so the question is answerable directly, and an empty model's blank code can never equal a real one. That makes the leak structurally impossible rather than guarded against.

**One renderer draws every phase, from a model prop** — a generalisation, not a redesign: same CSS classes, same SVG structure, same visual language. Four things R2.1 never exercised had to be handled: parallel gateways (R2.1 has none; the others hold 32, and drawing them as exclusive diamonds asserts the wrong semantics), more than one end event (twenty across the twelve, four in R5.3 alone), an empty model whose maximum over no nodes yields negative infinity and poisons every derived dimension, and wide models, which now scroll rather than clip. Tests assert that no SVG attribute contains `NaN` — a `NaN` in a width silently produces a broken diagram that every existence check would pass.

**Several tests turned out to be asserting nothing.** One claimed to pin accepted-versus-fabricated behaviour while asserting only that a swimlane existed and a label rendered — it would have passed whether the node read todo, active or done. Another was titled "spanning done/active/todo" over a scenario that can only produce done or active. The per-fixture back-edge count table could not verify the classification fix at all, because eleven of its twelve counts were recorded from the implementation's own output; an order-independent invariant replaced it — removing the back edges must leave an acyclic graph, checked by an independent topological sort.

**A coupling guard that was a copy checked against a copy.** `FASE1_DOCS` and `FASE1_NODE_ROLE` existed only as hand-transcribed duplicates in the backend suite, so editing a table left them green. A frontend test now imports the real tables, and the two sides triangulate from opposite ends of a boundary neither may cross.

**The element map is an allowlist, and now says so.** A comment claimed anything unlisted was treated as a task; it was not — the loop iterates the map's own keys, so an unlisted element type was omitted from the model entirely, leaving edges pointing at ids that are not there. Deliberately *not* fixed by iterating every child and defaulting, which would manufacture nodes out of sequence flows and lane sets. The protection is an invariant test: every id a lane declares must appear as a node, across all twelve fixtures, with those ids re-derived from the raw XML by regex so the test cannot share the parser's blind spot.

**The parsed tree is typed rather than cast to `any`.** Seven `any` annotations had put seven ESLint warnings into a repository that had none, and warnings do not fail the build, so the warning-clean state would have ended silently. `unknown` is the point: this file believes a document it did not write, and `any` would let a malformed one produce a confidently wrong model where `unknown` produces a compile error.

---

## v2026.09.3 — Twelve of Twelve Deelprocessen Inzetbaar (September 2026)

**R5.3 was the last rung with no process model, and it is deployed.** Its design sheet arrived on 3 September and it runs as `RipR53Process` on both the local engine and ACC — verified against the engine's REST API rather than taken from the deploy pull request: deployment form bindings throughout, `boardOwner` and `organization` set, tenant `flevoland`, and no form on the start event. The catalogue entry had been a placeholder with a source line reading `PLACEHOLDER`; all of it now derives from the deployed BPMN, and the six roles match the six candidate groups on the engine exactly — an independent check that the entry and the engine agree.

**The `beyond` phase concept is gone, and so is `geparkeerd`.** R5.3 was the catalogue's only `beyond` phase, so adopting it left the flag with no users. Removed with it: the `onbekend` deploy status, `skippedPhasesBefore` (which returned an empty list for every phase), `parkedCount`, the "Niet gemodelleerd" placeholder view and the parked badge on the Beheer rail. `geparkeerd` turned out to be entirely a frontend fiction — the live counts endpoint returns `wip` and `gereed` only, no backend code mentions the concept, and the mock counter credited it exclusively inside the `beyond` branch. It existed to give the one unmodelled phase something to show instead of WIP. Net 197 lines removed.

**R5.4 reports no Klaar figure, because it cannot be derived.** Klaar is computed as `gereed[predecessor] − wip − gereed`, which assumes finishing a phase means advancing to the next one. That holds everywhere except the transition out of R5.3, which has four end events and only one leading to R5.4; the other three return to R5.2, and one of them — a *vervroegde ingebruikname*, where part of the areaal goes into use while work carries on — means a project can legitimately complete the phase more than once. A number there would overstate R5.4's candidates in a way nothing on the screen could reveal, so R5.4 shows `—`, the same treatment R2.1 gets for having no predecessor. The behaviour is driven by a `multipleExits` flag on the phase rather than a literal phase code in the arithmetic.

**A live project shows its own RIP phase, not always R2.1.** ProjectDetail hard-coded the current phase for every live instance. That was true when it was written — R2.1 was the only process modelled — and deploying R2.2 through R6.1 falsified the premise while the constant stayed, producing three wrong things at once for a project sitting in R2.2.

**PA caching had never worked in either environment.** The misconfiguration was fixed operationally on ACC; three things in code let a total cache outage run for at least nine days unnoticed. The root cause of the silence is the instructive one: `connect()` was unbounded. The timeout wrapper guarded `get()` and `set()` but not the connect itself, and `node-redis` retries a failing socket internally rather than rejecting — so the `await` never settled. `/v1/health` now reports cache state, with a down cache visible without failing the health check.

**Three guards keep the changelog drawer a shim.** The drawer's lazy split is undone by three small edits that leave every behavioural test green, because none of them change what a user sees. The guard originally inspected only import *declarations*, so a bare dynamic import at module scope passed all three assertions while firing the fetch at module evaluation — and evaded `noUnusedLocals` by having no binding. A re-export with a module specifier was an equally static edge: adding one plus a consumer collapsed the output to a single 709 KB gzipped chunk, confirmed with a real build, where the split produces a 581 KB entry and a separate 129 KB changelog.

---

## v2026.09.2 — An 80% Branch Floor in Every Workspace (September 2026)

> Measured figures: [Coverage](testing/coverage.md).

**The backend-only coverage campaign extends to all five workspaces that have a test runner.** Fifty-three files were below 80% branch coverage; none are now. `@ronl/shared` has no test script and needs none — it is types plus two seed modules, with no functions and no branches.

**The new tests are behavioural rather than coverage-shaped**, and three themes recur. *Per-type render arms*: `DecisionViewer`, `CapacityClaimDocumentsViewer` and `RipFase1WipViewer` each carry their own copy of the same TipTap renderer, and each now gets a document exercising every node type the composer can emit. *Upstream absence*: a source answering with no `value` array, or a signal from a source this build has no label for, each has a fallback that now has a test saying what it is for. And *the difference between "we looked and found nothing" and "we could not look"* — Results, GereedschapSection and Home all render those distinctly, because a zero in place of a failed fetch is a wrong statement of fact rather than a neutral default.

**The EU signaalbron moves to the EP Open Data API.** The source returned nothing on ACC for a reason outside this repository: `www.europarl.europa.eu` is CDN-fronted with undocumented bot mitigation that answered ACC's outbound range with an empty `202 text/html`. That passes `res.ok`, so the empty body parsed to zero items and the source reported success while contributing nothing — starving both the Ongefilterd browse and the six-hourly curation cron. Measured from inside the App Service in one run: both RSS URLs returned 202 with zero bytes, while `data.europarl.europa.eu` returned 200 with 211 KB of Atom.

Three things the live feed decided that the specification would not have. The parliamentary term is not always 10, because the window covers documents *updated* rather than only published — so the RSS-era pattern hardcoding `-10-` had silently dropped every older-term document. Amendment refs carry extra segments and are excluded deliberately, an amendment being a fragment of a document with no `doceo` page of its own. And the type now comes from the work-type vocabulary rather than the ref prefix, which had never learned `QOB`. Two trade-offs are recorded rather than discovered later: entries are English only, since they arrive `xml:lang="en"` and `Accept-Language` is ignored, while the `doceo` link stays Dutch because the document itself is translated even when its metadata is not; and press releases are gone, the API having no equivalent endpoint for what is a communications product rather than legislative data.

**The release runbook stopped contradicting itself about which sites redeploy.** It stated the same fact twice and disagreed: a callout listed all four ACC workflows as path-filtered — the stated justification for the entire per-scope versioning scheme — while a step fifty-five lines below said frontend, pa-demo and public-site trigger on push to `acc` with no `paths:` filter. The callout was right, and a third of that sentence had been wrong on every backend release since the filters went in. The duplicate was deleted rather than corrected, because fixing the wrong copy in place would have left the duplication that produced it.

**The supply-chain audit runs on every pull request** — see [Supply-Chain Pinning](../../contributing/supply-chain.md). The `pull_request` trigger was filtered to `acc` and `main`, so a stacked pull request matched no trigger, accumulated no audit, and reported `CLEAN` with zero checks: ready-looking and not ready. When the parent merged and GitHub retargeted it, the required audit was missing and the pull request blocked permanently, because retargeting emits no `pull_request` event. `push` keeps its filter — there is no reason to audit a push to a feature branch.

---

## v2026.09.1 — The Ladder Reaches R6.1, and the 28 Roles It Needed (September 2026)

**Five more phases adopted, then four more: R2.3 through R4.1, and R5.1, R5.2, R5.4 and R6.1.** Eleven phases modelled at the close of this release, with the Faseladder reading 7 / 12 deelprocessen inzetbaar after the first batch. No source change was needed beyond the catalogue itself — the endpoints, readiness rule and progression generalised in v2026.09.0 already cover any modelled phase. Each was verified off the engine before adoption rather than taken from the deploy pull requests.

**113 of the ladder's 201 user tasks were unreachable.** The process models address tasks to 34 candidate groups; the Keycloak realm defined six. `GET /v1/task` passes the caller's realm roles to Operaton as `candidateGroups`, so a task whose groups all fall outside them is filtered out before it reaches the client — not "cannot claim", not listed at all. The gap grew down the ladder: R4.1 onward was majority-invisible and R5.2 showed 9 of its 36 tasks. Nothing caught it because the surfaces used most do not take that path — the Faseladder and its WIP/Gereed lists filter on the municipality process variable and never look at candidate groups. **Only the local seed realm is changed here; ACC and production run their own realms, so the roles have to be created there too.**

**Rollen & rechten describes roles that exist.** Of seven `rip-*` entries in the description map, exactly one described something real, while five of the six realm `rip` roles had no description at all. The map is maintained additively: an entry for something that appears in no list simply never renders, whereas a missing one degrades the page to a bare identifier.

**Browse each signaalbron's raw feed, unfiltered.** An Ongefilterd segment sits beside Gecureerd and Inbox, showing the tab's own sources with no query applied. The data path already existed end to end — `GET /pa/feed` reads `q` as `string | null`, every source client defaults it to null, and that blank path is what the curation cycle itself runs on. What was missing was any way to reach it: `runSearch` returned early on an empty string, so a blank search showed nothing rather than everything. Where the segment appears is derived rather than listed, so a future source tab gets it for free and agenda — a monitoring tab with no feed — never does.

**The Ongefilterd count reads as a cap, not a total.** The number on the segment was a page size wearing the clothes of an answer: Politiek showed 60 and the other signaalbronnen 30, not because the feeds hold that many but because the view asks for 30 per source and politiek has two. It now follows the convention the Inbox segment already had — `60+` / `30+` when capped, with a banner carrying the real total. Two judgements are pinned by tests: a full page counts as capped even when the total is unknown, because TK returns `total: null` for multi-term queries and a null must never be read as "nothing more"; and the total is shown only when every source reported one, since a partial sum would look authoritative without being so.

**Vite 5 → 6** across frontend, pa-cockpit, pa-demo and public-site, closing a security advisory open since 29 August. Build-time only — nothing Vite-related ships in the deployed bundle.

---

## v2026.09.0 — Finishing a Phase Makes the Next One Ready (September 2026)

**Completing R2.1 did nothing for R2.2.** `getReadyProjects` read only the mock portfolio, so a completed live instance never entered it — and in the mock data a project at ladder position 1 can never be *wachtend*, which is what R2.2's ready list requires. Both routes to a ready project were closed.

**The rule comes from the phase specs: a completed instance of phase N makes its project ready to start the next modelled phase after N.** Every phase's entry criterion names the previous phase's exit artefact, several verbatim, so the ladder is strictly linear. R5.3 was the exception and the reason `previousModelledPhase` exists rather than `RIP_PHASES[i-1]`: R5.4 enters on *"Oplevering areaal na R5.3"*, so R5.3 happens — but at the time it had no overzichtsplaat, no process model and no observable exit, so skipping it was an assertion the code had to surface rather than assume.

**`businessKey` identifies the project's journey rather than one instance.** The originating R2.1 run mints it and every later phase inherits it. It flows through both RIP list builders, and `useRipPhaseReadiness` excludes candidates whose key already has an active or completed instance of this phase. A candidate whose predecessor carries no key is kept deliberately — offering a possibly-duplicate start is recoverable, silently dropping a project from the board is not.

**A caller-supplied business key survives instead of being overwritten.** `addTenantToProcessVariables` minted a fresh `businessKey` on every process start, unconditionally, discarding whatever the caller sent. It was invisible because the key it produced looked exactly like the one it threw away — and harmless while every instance stood alone. It stops being harmless the moment two instances need to be recognisably related: with the overwrite in place each RIP phase got its own key, nothing was related to anything, and the R2.2 Starten tab kept offering projects that were already running. Honouring a supplied key is safe, because `businessKey` grants no access — tenant isolation runs on the municipality variable taken from the token, which an added test asserts still holds.

**RIP phase endpoints take a phase code instead of assuming R2.1.** Deploying `RipR22Process` exposed how much of the live data path was pinned to R2.1 by a literal: the Faseladder badge and per-phase counts generalised for free from the catalogue, but the WIP and Gereed lists, the portfolio's live rows and the command palette read `RipR21Process` or `R2.1` directly, so R2.2 rendered mock data beside a *Gedeployed* badge. `resolvePhaseKey` separates two failure modes an empty list would conflate — `404 UNKNOWN_PHASE` for a code the catalogue does not carry, `409 PHASE_NOT_MODELLED` for a known phase with no process yet. A caller must be able to tell "no process deployed" from "deployed and idle".

**R2.2 maps to `RipR22Process` in the phase catalogue.** The process was deployed on the engine but `RIP_PHASE_KEYS` carried R2.2 with no `processDefinitionKey`, and that single omission broke the chain at both ends: the deployment-status endpoint builds its query from this list, so the engine was never asked about `RipR22Process`, and `getPhaseDeployStatus` requires the field before it can match a returned key. R2.2 rendered as *In ontwerp* and the Faseladder read 1 / 12.

**The untenanted start-form fallback sees a text-typed error body.** `getByKeyWithTenantFallback` decides whether to retry against the untenanted path by matching Operaton's *"No matching process definition with key"* wording in `error.response.data.message`. `getDeployedStartForm` is the only caller passing `responseType: 'text'`, and axios disables JSON parsing of the error body when `responseType` is set — so the body arrived as an unparsed string, `.message` was `undefined`, the guard rethrew, and the fallback could never fire. Every process deployed without a tenant answered `404 FORM_NOT_FOUND` to any caller carrying one: on ACC, 21 of 23 latest-version definitions, including `AwbShellProcess` behind the citizen Kapvergunning form. The existing fallback test mocked the error body as an already-parsed object, which is why the suite stayed green while the path was dead.

**A disabled button on the infra board now looks disabled.** `.cwd-v2 .v2-btn` set `cursor: pointer` unconditionally and no `:disabled` rule existed anywhere in the stylesheet, so a disabled button rendered in full accent pink with a hand cursor — indistinguishable from a live one, on every screen using the shared v2 chrome.

---

## v2026.08.36 — ValidSign Phase-Approval Signing (August 2026)

> Developer detail: [ValidSign phase-approval signing](validsign-signing.md).

**A project leader signs the phase-exit approval without leaving the Infra-board.** The task panel's actions section becomes three-way: an unclaimed task shows the claim button, a claimed signature-bearing task shows the signing panel, and everything else keeps the form it had. The whole feature is opt-in from the process model — it activates on a user task carrying `ronl:signatureRef`, and returns nothing for a task without it, which is every ordinary task. The Linked Data Explorer sets that one attribute on the task that closes R2.1; everything else is implemented here.

**Live signing is behind three locks, because the licence has no sandbox.** The ValidSign API key is account-wide and production-only, so a misconfigured environment must not be able to fire a real request. Stub mode must be off, an API key present, **and** `DEPLOYMENT_ENV` named in `VALIDSIGN_LIVE_TIERS` — which is empty by default, so no tier signs for real until one is deliberately named. It is an allowlist rather than a hardcoded exclusion of acceptance: adding `acceptance` makes ACC sign exactly as production does.

**Two of the five routes sit outside JWT, and neither is an oversight.** ValidSign's cloud posts the callback with no bearer token, so it is verified by a shared secret; the stub ceremony loads in an iframe, which cannot carry one either. Stub package ids were sequential, which on any internet-reachable deployment would let someone enumerate values and approve a phase-exit another person was mid-way through signing. They are random UUIDs now, making the ceremony URL a capability, and both pre-auth routes share a rate limiter keyed on client IP rather than the attacker-controlled secret header.

**Completion is one idempotent path with two racing callers.** The webhook and a poller both drive it: archive the signed PDF and the evidence summary into the project's eDOCS workspace, then complete the Operaton task. The poller is not belt-and-braces — ValidSign's cloud cannot reach a developer's localhost, so during local work the callback never arrives at all. Which header carries the callback key is still unconfirmed with ValidSign; the route expects `x-validsign-secret`, and if the platform sends the OneSpan-conventional one instead, every callback 401s silently because the poller completes the task anyway.

**Documents come from one intermediate representation.** A deployed template plus the instance's process variables render to an IR, from which Markdown and PDF are emitted separately, so the archived copy and the signed artifact cannot drift apart. `rip-pdp` moved off a hardcoded switch that restated, as TypeScript string literals, content the templates already define.

**Six design claims proved wrong under live testing** — against production ValidSign, live eDOCS and a real browser. The ceremony iframe loaded the app's own landing page, because a relative stub path resolved against the board's origin; `helmet`'s global `X-Frame-Options` then refused to frame it at all; the panel could never observe success, so a completed signature looked stalled; the first real signature archived nothing, from two separate defects; stub documents were 27-byte strings that uploaded perfectly and would not open; and package creation had no guard, so a second call could put a second signature request into a real person's inbox, which cannot be recalled. Each is marked in the design as a correction rather than quietly rewritten.

**The signer's identity was not arriving.** Package creation takes the name and email from the caller's Keycloak token, and a real token carried no email claim and no name claim at all — so creation would have refused for every user, working exactly as designed and useless. Three protocol mappers are now added by a tracked, idempotent script that touches only the Admin REST protocol-mappers endpoint. A partial realm import cannot do this safely: `SKIP` skips an existing client entirely and `OVERWRITE` replaces the whole definition.

**The end-to-end guard now refuses before a package is requested**, not after. It checked the ceremony URL, which only exists once the package exists — so running the journey against a live backend still created a real package that then sat unsigned against the licence. The guard stopped the signature but not the request that costs something.

---

## v2026.08.35 — Two Advisories Closed (August 2026)

`uuid` and `@anthropic-ai/sdk` advisories closed through the security fast-lane, which clears the 14-day cooldown for known advisories.

---

## v2026.08.34 — CI Follow-Ups Closed, and OIDC Ruled Out (August 2026)

> Pipeline detail: [CI/CD](cicd.md) · [Supply-chain gate](../../contributing/supply-chain.md).

**The backend deploy scripts run anywhere, and fail fast on a dead session.** Both were Ubuntu-specific; the portable path falls back to the bsdtar bundled at `System32\tar.exe`, because Info-ZIP's `zip` cannot be installed on a managed Windows laptop.

**The SCM basic-auth hypothesis is disproved — OIDC is not needed.** The standing theory for why a workflow-based App Service deploy could not be made to work was that `azure/webapps-deploy` authenticates over SCM basic auth, which Azure now disables by default, and that the route forward was an app registration with a federated credential. Tested against a real failed run, that turned out not to be the cause. The follow-up list records the disproof rather than carrying a plausible diagnosis forward as if it were established.

**The supply-chain register was reconciled with the workflows.** After the v7 action upgrades landed in v2026.08.33, `SECURITY-PIPELINE.md` still listed the superseded v4 digests for `actions/checkout`, `actions/setup-node` and `actions/upload-artifact`, and every gate stayed green throughout — which is exactly the drift its own *"What the audit cannot see"* section predicts. A quieter second drift came with it: `setup-node` had gone from ×8 to ×9 when the config-validator step was added, and the `renovate@44.50.3` pin that step introduced was missing from the table entirely. A count is as easy to falsify as a digest, and neither the audit nor review catches it.

**Two further register corrections.** The deploy scripts were described as *deliberately gitignored*; `.gitignore` carries the pattern, but two of the three were committed before it and remain tracked, since an ignore rule does not untrack an existing file. And `node-version` no longer floats uniformly: eight workflows request `20` while the config validator requests `24`, because `renovate@44.50.3` declares `engines.node ^24.11.0` and npm accepts the mismatch with a warning rather than refusing.

**`renovate.json` is validated by the audit gate**, as a second step in the same job so it needs no ruleset change, under `if: always()` so a zizmor failure cannot hide a broken configuration behind it. Each remaining open follow-up now points at its tracking issue.

---

## v2026.08.33 — The Action Majors, Verified by the Gate They Upgrade (August 2026)

> Pipeline detail: [Supply-chain gate](../../contributing/supply-chain.md).

Three Renovate pull requests, each held for the full 14-day cooldown, moved the pinned first-party actions to their current majors: `actions/checkout` to `3d3c42e5` (v7.0.1) across nine workflows, `actions/setup-node` to `820762786` (v7.0.0) across eight, and `actions/upload-artifact` to `043fb46d` (v7.0.1) in the two backend workflows. Each digest moved together with its `# vX.Y.Z` comment, which is what makes a pin readable rather than merely immutable.

This closes the Node-runtime deprecation. The pinned v4 actions targeted a Node version the runner had begun force-upgrading; v7 declares node24 natively. Pinning had deliberately frozen those versions in place, and upgrading them was kept as separate work so that a broken deploy would be attributable to one change or the other rather than to both at once.

The `checkout` upgrade also covers `zizmor.yml`, which made it the one upgrade whose failure would have been self-obscuring — a broken checkout inside the audit gate breaks the mechanism that would otherwise report it. The gate passed on all three merges, so the upgrade is verified by the thing it upgrades.

---

## v2026.08.32 — CI Work Gets Its Own Changelog Type (August 2026)

Pipeline and supply-chain work had no home in the changelog, so it landed as a chore, filed next to housekeeping — when it is the one category whose commits change how everything else is built and shipped. `ci` is now a changelog type in its own right.

It is also a release scope, and deliberately **not** a deployable one: a CI-scoped release bumps the root version only. Bumping a package version for pipeline work would trip that package's path-filtered workflow and deploy code that had not changed.

---

## v2026.08.31 — The Gate Gets Teeth: 49 Findings to Zero (August 2026)

> Pipeline detail: [Supply-chain gate](../../contributing/supply-chain.md) · [CI/CD](cicd.md).

**Every action reference is now an immutable commit digest.** All 27 `uses:` references across eight workflows were pinned, each at its then-current major so the change stayed behaviour-preserving. A tag can be moved; a digest cannot — and the Static Web Apps deploy action referenced here publishes one ref as *both* a 2021 tag and a 2024 branch head, 3.5 years apart, across nine references in four deploy pipelines.

**Credentials are no longer left in the workspace.** Before this, `actions/checkout` wrote a live `GITHUB_TOKEN` into `.git/config`, which was then mounted into a closed-source third-party container. `persist-credentials: false` is now set everywhere. Token scope drops to read-only by default, with write granted only to the six jobs that comment on pull requests, and none at all to the three that only tear down a preview environment.

**A blocking audit gate enforces it.** The `audit` job runs zizmor on every pull request and on pushes to `acc` and `main`, pinned to an exact tool version rather than the action's default of `latest` — a supply-chain gate that pulled an unpinned tool would defeat itself. Together with an `acc` ruleset requiring a pull request and a passing check, the workflow became enforcement rather than advice: the check alone would still have let a direct push bypass it.

**Renovate keeps the pins alive.** Its configuration had to land *before* the app was installed, because Renovate reads configuration only from the default branch. Updates are held for fourteen days so vendors and researchers have time to find problems, with one deliberate exception — security advisories bypass the wait entirely, which is the clause most cooldown policies omit and the reason such policies get switched off mid-incident.

**The register was corrected on one important point.** It had implied CI deploys the backend. It does not: the backend workflows build, test and upload an artifact with no deploy step at all.

Squash and rebase merging were disabled repo-wide, leaving merge commits only — changelog entries name commits by SHA, and both alternatives rewrite those hashes, rebase deceptively so since it preserves the commit count while replacing every hash. Releases consequently land through a pull request rather than a local fast-forward. The lockfile's `engines` were brought into line with `package.json`, committed as its own change rather than riding along in an unrelated one.

---

## v2026.08.30 — Guards for the Duplication the Extraction Did Not Reach (August 2026)

The investigation changed its own framing twice. Three of the four listed duplications turned out to be **required copies rather than decay**: the demo never imports the caseworker stylesheet, so the package must carry its own rule for every class its components render, or the demo renders unstyled. The answer was therefore to make divergence detectable, not to remove it.

**The five brand colours are pinned across all four files** — two stylesheet root blocks and two build-config fallbacks. One fact, four hand-maintained copies, previously with nothing keeping them in step. **Every rendered class must be styled in both sheets**, so a package-owned component that grows a new class fails the guard rather than letting the demo silently render unstyled. Both guards strip CSS comments before matching, because a class named only inside a comment would otherwise count as defined — a hole that a later task in the same plan would have opened by adding prose comments naming real selectors.

**The demo's auth adapter is pinned, including where it correctly differs** from the frontend's. The two differ in exactly two places and both differences are right, so the test pins the differences too rather than asserting a false equivalence.

Stylesheet citations now cite by anchor rather than line number, after an eleven-line comment inserted near the top of a shared stylesheet shifted every citation below it — one of them landing mid-declaration inside an unrelated rule.

---

## v2026.08.29 — The Session Seam Goes Back to the Host (August 2026)

> Test detail: [PA cockpit — tests](testing/dashboards/pa-cockpit.md).

The package had hardcoded five facts belonging to a host application: two session-storage key names, an identity-provider literal and two router paths. That protocol is a house convention shared by five files in the caseworker frontend — the cockpit was its sixth participant, and extraction had stranded it outside the app that owns the convention. Session controls are now handed back: optional login and logout callbacks are added to the host contract and both hosts wired to supply them, the cockpit's three control sites key off those callbacks, and `logout` leaves the auth contract once nothing calls it. Each step leaves all five workspaces green.

**The parallel-run flakiness was timeouts, not shared state.** The frontend suite is green in five consecutive parallel runs on an idle machine and produces 8–16 failures under concurrent load — every one of them a timeout at Vitest's 5000ms default, which none of the four Vitest workspaces had overridden. The affected file set tracks machine load rather than any property of the tests, which is what ruled out contention. `testTimeout` is now 20s in all four.

**Every workspace gained a `test:serial` script.** The repo runs two test runners behind one command shape — the backend on Jest, the other four on Vitest — so any serial flag a caller reaches for is right in four places and wrong in the fifth, and Jest rejects the Vitest ones outright. A named script per workspace means the runner's identity stops being something the caller has to know.

Two guard residuals closed: a decoy function declared in an inner scope could disarm the modes rule for a whole file while compiling with zero type and lint errors, and the auth-path guard's needle was quote-wrapped so a double-quoted path or a template literal walked straight past it.

---

## v2026.08.28 — The Fork Is Deleted (August 2026)

**The demo renders from the package, and the vendored copy is gone** — 44 files and 1.1 MB of byte-identical cockpit, together with the manifest, sync script, byte-level drift checker and the workflow that ran it. That deletion is what the whole extraction was for. The demo now supplies its own host adapter rather than overlaying files, which is the seam the vendored fork existed to discover.

**The bundle gate had silently no-opped on Windows.** Both bundle-check scripts guarded their entry point by comparing a module URL against the process argument; on Windows that argument is a drive-letter path with backslashes, so the comparison never held. The gate exited zero having checked nothing, and the build passed. Both scripts run as the last step of every build for two public, unauthenticated sites, checking for auth libraries, telemetry and backend origins — on Windows, none of that had ever been checked.

`pa-cockpit` was wired into the CI path filters and the release scoping, without which a change to the cockpit would trigger nothing and version nothing. The demo now starts alongside the other dev servers, which matters once a cockpit change affects both apps. Deny-by-default section filtering and the user forward were pinned by regression tests, and the demo gained its own changelog panel rather than a vendored stand-in.

---

## v2026.08.27 — The Cockpit Becomes `@ronl/pa-cockpit` (August 2026)

> Developer detail: [PA-Cockpit package](pa-cockpit-package.md).

Thirteen tasks against an approved design, in an order that is load-bearing: pure data and mode config first so later tasks have something to import, the API services next because they carry the auth seam and nothing else, then the views, then the modes context, and the shell last since it carries all five seams.

**The host declares what it provides.** The package publishes the interface a host must satisfy to mount the cockpit — auth and tenant services, plus the components the shell renders but does not own. The shell takes those seams as a **required** prop rather than an optional one, so a host cannot silently omit a seam and discover it at runtime. Auth and tenant resolve through configured getters inside functions, so a refreshed token is never captured by value and left stale.

**One `PaSectionsRouter` replaces a fourteen-export surface.** The frontend's section router and the demo's carried byte-identical id groupings, an identical panel dispatch and an identical remount branch — section-id grammar about the package's own ids, not host knowledge. Exporting fourteen components and asking every host to hand-maintain that grammar would have kept the vendored fork's most-duplicated behaviour, merely formalised.

The rail and command palette now derive from the mode set the host injects, which is what lets the demo present a curated subset without the package knowing anything about curation. The notifications panel dropped Tailwind for scoped `pac-*` rules, using the literal Tailwind-computed values rather than the nearest design token so the rendered result stays pixel-identical.

The frontend deliberately does not type-check between two of these tasks. That was stated up front in the plan so an implementer would not try to repair it early and fight the migration.

---

## v2026.08.26 — A Social Card, and the Tenant Config That Should Never Have Shipped (August 2026)

**18 KB of internal multi-tenant configuration was being deployed to the public demo.** Because the asset vendor root was the public directory, vendoring the tenant config shipped real contact details, non-public sections, entries explicitly flagged as not public, and the very IOU sections the demo deliberately drops. Nothing in the demo ever fetched it; its only consumer was a drift test, which now reads the frontend copy directly.

**The demo gained an Open Graph social card** — 1200×630, with a full OG and Twitter meta block and a description tag it never had. The part needing care is the origin: a static `index.html` cannot know its own deploy target, and the OG specification requires absolute URLs because scrapers do not resolve relative paths. The page is authored against production and a build plugin rewrites the URL and image to whichever origin is being built; without it, an acceptance deploy would advertise production assets.

**The E2E suite runs in the acceptance deploy workflow** — the first Playwright suite in this repository to run in CI at all. It is the only proof of two of the four no-Live layers: that the live toggle is actually hidden in a real browser's cascade, and that the page issues no network request. The demo needs no backend, database or Keycloak; Playwright starts its own dev server and that is the whole environment.

**The mock-only environment invariant is now actually guarded.** The existing lock test only ever proved the test environment file, because Vitest's mode is always `test` — nothing read the production or acceptance files, so deleting a mock flag from either would have left every check green. A new test asserts across all four environment files that the three mock flags are true and the API URL absent, verified red then green.

The floating assistant toggle turned out to be a one-way trap rather than a dead control: clicking it set the open flag, which both hid the button and rendered a null shim, leaving nothing able to unset it. The backend-request guard now compares against the run's own origin instead of hardcoding localhost, which had produced two false failures against the acceptance site. A curated executive-summary changelog replaced the placeholder, covering the CalVer releases in eight themed entries rather than re-listing every commit.

---

## v2026.08.25 — The Demo Bar Retired, the Theme Applied at Runtime (August 2026)

The role selector had existed in three places — the demo bar, Beheer → Rollen & rechten, and Dossierbeheer's inert vendored role bar — plus two separate resets. Role switching now lives only on Rollen & rechten, and reset only in Dossierbeheer's own mock banner.

**The cockpit was silently rebranding itself orange.** Its stylesheets read theme custom properties with Flevoland blue and magenta as *fallbacks*, which apply only while those properties are undefined — and the vendored global stylesheet set them to generic RONL blue and orange at the root, satisfying the fallback. The theme is now applied at runtime on the document element, which is how the real tenant service solves it for every tenant, and wins the cascade over an inherited value.

**Every monitor icon 404ed on two sections.** A vendored component reads 14 icons from a hard-coded path rather than an import, so a manifest that discovers files by following imports could never find them. A second asset root now sits alongside the source manifest. Tailwind, PostCSS and Autoprefixer were vendored at the exact versions the frontend pins, fixing three visual bugs caused by utility classes never being processed at all, and a double scrollbar was removed by capping the root to the viewport in a column flexbox.

Deploy workflows for `acc.plato.open-regels.nl` and `plato.open-regels.nl` landed alongside a vendor-drift workflow, triggered on frontend source pushes rather than demo ones since the deploy workflows are path-filtered to the demo package and would never see an edit to the origin the copy tracks.

---

## v2026.08.24 — A Public, Mock-Only PA Cockpit (August 2026)

> User guide: [PA-Cockpit demo](../user-guide/pa-demo.md) · Test detail: [PA-demo suite](testing/pa-demo.md).

A showcase instance of the Public Affairs cockpit on an unauthenticated public site, with no option to switch to Live. Mock mode was already a working demo driven by the same mutation actions live uses, so the work was packaging and severing auth rather than building demo behaviour.

**It shipped as a vendored copy deliberately ahead of extracting the package, not after it.** An extraction has to commit to an interface, and nothing outside `packages/frontend` had ever consumed the cockpit — so building a real second consumer first made that boundary empirical instead of imagined, and left the shipping cockpit alone during a 342-commit promotion.

**Sections are curated by a deny-by-default allow-list**: 21 static ids plus the data-driven dossiers sentinel, with five dropped ids, reconciled one-to-one against the real modes config's 26 rail items. The filter is applied at the data source rather than at the router, because the command palette calls the section list directly with no props — filtering anywhere else would have missed it.

**No-Live is enforced twice over.** `staticwebapp.config.json` ships a CSP with `connect-src 'self'`, so the browser refuses any outbound request the demo's code might someday make. The stronger layer is a build-time bundle gate that scans every built `.js` file for auth libraries, telemetry and the real backend origins and fails the build if any appear — proving the URL is not in the bundle to be requested at all. Dossierbeheer's own switch-to-live button is suppressed separately: a visitor clicking it mid-demo would have flipped the cockpit to live against a backend that does not exist, in front of the audience the demo exists to persuade.

Selecting a role rewrites the shim's synthetic Keycloak roles array and derives capabilities through the product's own `deriveDossierRole`, so capability chips, editor lock hints and every disabled action follow, with no vendored file touched. Four positions are offered with the broadest as the default — a visitor should see the whole product before being shown what a narrower role loses. Profiel and Rollen & rechten are demo-owned pages rather than reused caseworker ones, and five Playwright tests drive the journey end to end with no backend, database or Keycloak.

---

## v2026.08.23 — Mock Mode Made Real, and the Throttle That Looked Like an Outage (August 2026)

> Test detail: [PA cockpit — tests](testing/dashboards/pa-cockpit.md).

### Mock mode becomes a working demo, driven end to end

Mock mode stopped being a read-only snapshot: curating a signal moves the rail badges and the move survives a reload, an ignored signal stays ignored, and *Reset demodata* restores every source to its fixture baseline. Every signaalbron now carries a watchlist orphan that can be linked to a dossier, and the demo counts are no longer identical across sources. `PA_USE_MOCK` was dropped — nothing read it.

Two Playwright specs now drive the cockpit: `pa-mock-journey.spec.ts` against the real store with no mocking, and `pa-live-authoring.spec.ts` against the live backend and a real database. Every mock-mode defect fixed in this window was invisible to the unit suites by construction — a saved-search write that was a bare `return;`, a confirm that built an object and discarded it, notifications hardcoded to empty — because a component test mocks the very seam that was broken.

### The shipped rate limit was below what the cockpit costs to use

One short authoring journey measures 21 requests to `/v1/pa/*` against a 100/minute per-IP budget, so two specs back to back exhausted it, and the UI rendered the resulting 429 as *"Kon dossiers niet laden"* — indistinguishable from a backend that is down. The default is now 1000/minute, and `e2e/helpers/rate-limit.ts` fails a test with a message naming the throttle rather than retrying past it.

### Mocks that could not pass vacuously

`expectMockNamesRealExports` originally compared a mocked path against the mock — itself — and would have passed no matter what; it was caught by injecting a bogus export and noticing the assertion failed to fail. Both `mockModule` helpers now require `importActual`/`requireActual`, the PA mocks are built on the real modules rather than replacing them, and a parity-checked stub for the `usePaData` context fails loudly when a member is added to one side and not the other.

### Data-integrity and feed fixes

Deleting a dossier now takes its signals and zoekcriteria with it. A created dossier is on the overview by the time you arrive there. TK is fetched one term at a time so multi-term criteria stop aborting, an empty cached feed is no longer served for the rest of its TTL, and the rail's confirmed counter no longer freezes at mount.

---

## v2026.08.22 — EU Feed Recovery and One Switch for the Cockpit (August 2026)

**The mock/live toggle is now one switch for the whole cockpit**, and demo data stopped leaking into the live database — neither the demo taxonomy nor demo dossiers are seeded there any more.

**Half the plenary feed was missing.** EU refs are now recovered from the guid, restoring it. Europarl receives a `User-Agent` and an empty `202` is no longer read as a feed; EP motions that arrive once per political group are collapsed into a single signal; EP press releases are surfaced and `commissie` is populated for EU items. The raw EU feed can now be searched from the cockpit directly.

**Inbox badges stay current** instead of freezing at page load, and every badge is populated on mount from a single counts request.

M2M decision checks became environment-aware, and the local client secret is read from the realm export rather than from `.env`.

---

## v2026.08.21 — Backend Coverage, and Nine Test Files That Never Compiled (August 2026)

> Test detail: [Backend suite](testing/backend.md) · [Writing tests](testing/writing-tests.md).

**Backend test files made modules so their globals stop colliding.** Nine test files had no top-level `import` or `export`, which makes each a global script to TypeScript, so every top-level declaration landed in the global scope: `mockAxios` collided across five files, `Mod` and `freshModule` across six each. The suite passed locally for weeks because ts-jest caches type diagnostics per file; the first CI run on a cold runner failed immediately. Adding `export {};` to each scopes them.

**Backend branch and function coverage lifted above 80% for every file.** This is the release that took `utils/` from 43.47% statements and 6.54% branches — long documented as an accepted artifact, with `config.ts` at 0% and `logger.ts` mocked everywhere — to **100% across all four metrics**, `tls-bootstrap.ts` included. Backend coverage overall moved from 94.28/73.54/94.13/95.69 to 98.35/91.49/96.65/98.75.

**Required-env checks now actually fire**, and `/v1/health` reports the deployment tier. A seed dossier without an owner is now a compile error, `inferType` was extracted from four routers into one tested helper, and local M2M targets the Docker Operaton so its route script runs locally.

---

## v2026.08.20 — Every Deploy Gated on Its Tests (August 2026)

### Backend and frontend deploys now run the suites

Public-site was the only package whose pipeline could block a deploy. Backend CI linted and built but never ran its 1145 Jest tests; frontend CI ran neither lint nor test, going straight from `npm ci` to `vite build` to deploy. For those two, `npm test` was a manual discipline enforced by review rather than an automated gate. The backend workflows gain a Jest step beside their existing linter, and the frontend workflows gain a linter, the Vitest suite, and the performance budget as a step of its own.

### The simEngine budget moved rather than moved up

`simEngine.ts` carries a real budget: `run(cfg)` must process the default 3,150-application population in under 250ms, and its source comment is emphatic that the threshold must not be loosened — the intended remedy is a web worker, not a bigger number. The problem was never the threshold but what the assertion measured. On a contended host it was observed at 302ms, then 837ms, then 1297ms; inside a full `npm test`, where Vitest saturates every core with 130 parallel files, even the fastest of three CPU-time samples came out at 468ms, against ~100ms in isolation. Wiring the CI gate would have made that a permanently red pipeline. The assertion now lives in `simEngine.perf.test.ts`, still asserting `< 250ms`, run by `npm run test:perf` with file parallelism disabled and gated as its own CI step. `ChangelogPanel.test.tsx` was the other casualty of the same contention — 15s timeout, observed at 22s — raised to 60s, since a timeout catches a hang rather than asserting a speed.

### Two Vitest config defects, and a lint-staged blind spot

`setupFiles` resolved against the process cwd rather than the config file, so the single-file command documented on the [Testing](testing/overview.md) page failed from the repo root and worked only from inside the package. `coverage.reportOnFailure` is now set in both frontend and public-site, so a red run keeps its coverage figures instead of discarding them exactly when they are wanted. And `lint-staged` had globs for frontend, backend and shared but none for `packages/public-site`, so a staged public-site source file got neither ESLint nor Prettier at commit time — `pre-push` always caught it, but a local commit could carry it.

---

## v2026.08.19 — DMN Downloads + Tenant-Mandatory Deployment Closed Out (August 2026)

### DMN source files downloadable from the public rule catalogue

The public site now joins the Linked Data Explorer's published-DMN list onto Regelcatalogus services and offers the DMN 1.3 XML as a download row in each rule's Technical details. A new `getPublicDmnsByService()` in `lde.service` fetches `/v1/dmns` for the RONL graph, groups the result by service URI, caches for five minutes, and returns an empty map on failure so the catalogue still renders when LDE is unreachable; the relative `xmlUrl` is resolved against the configured API URL rather than concatenated, which is what keeps `/v1` from doubling. `SPARQL_ENDPOINT` is now exported from `regelcatalogus.service` so LDE is queried against the same graph instead of a second copy of the URL. Regel items carry `dmns` only when LDE knows the service, so unmatched services simply render no download row; `TechDetails` takes an optional `downloads` prop rendering a "download DMN (xml)" row inside the existing key/value table, with several DMNs for one service stacking under one key. Because the link points straight at LDE, the saved filename comes from its `Content-Disposition`, which uses the Operaton decision key — where that key is a generated GUID (the HvA export) the download name differs from the displayed title, an accepted gap since the real fix belongs at the source deployment rather than here.

### Tenant-mandatory deployment: the design plan executed against a real two-tenant Operaton

The release that motivated all of this: starting `RipR21Process` (at the time still named `RipPhase1Process`) from Beheer → R2.1 → Starten failed with "is niet gevonden", even though the Faseladder's own deploy-status check correctly showed it as deployed. The root cause was `startProcess` calling only Operaton's untenanted `/process-definition/key/{key}/start` shorthand, which Operaton only resolves against definitions deployed with no tenant-id — but this process is now deployed with a native tenant-id. The fix tries the tenant-scoped start endpoint first and falls back to the untenanted one only on Operaton's specific "no matching process definition" response, so every process deployed before this point keeps working unchanged.

That fix was followed by a full design and implementation plan (all 53 `OperatonService` Operaton calls read and categorized) for closing the two remaining tenant-scoping gaps, redeploying the five active process bundles under their correct tenants, and standing up a single-source-of-truth E2E test bundle at `linked-data-explorer/e2e-fixtures/<tenant>/`, replacing two pre-existing, already-diverged "examples" locations. Executed against a real, live, two-tenant Operaton instance rather than unit mocks alone, it surfaced two further genuine regressions only once real cross-tenant traffic was exercised for the first time: a cross-tenant process-start lookup bug, and Operaton's DMN business-rule-task tenant resolution requiring an explicit `camunda:decisionRefTenantId` override for shared decision tables once the calling process itself becomes tenant-scoped — both confirmed via a live, throwaway empirical spike before being applied for real.

Concretely, this release also: renamed the process key from `RipPhase1Process` to the self-describing `RipR21Process`, matching the Faseladder's own R2.1 stage code, end to end across the shared `RIP_PHASE_KEYS` catalog, both backend query filters, the frontend's start action, and every asserting test; fixed `startProcess` and `getDeployedStartForm` to discover a process's actual deployed tenant via Operaton's unscoped list endpoint rather than assuming it matches the caller's own tenant, which broke `AwbZorgtoeslagProcess` — always handled under the toeslagen tenant by design, callable by citizens of any tenant; closed a cross-tenant data leak in `GET /v1/rip/phases/deployment-status` and `/v1/rip/phases/counts`, which queried Operaton with no tenant filter at all — `getPhaseInstanceCounts` in particular counted every running instance of a process-definition key globally, almost certainly the mechanism behind an earlier-observed Portfolio/Faseladder discrepancy, fixed by threading the caseworker's tenant through Operaton's native `tenantIdIn` filter; and fixed two more untenanted-key lookups, `getBoardOwner` (degraded silently to "untagged" via a try/catch, quietly breaking the Beheer archive's board split) and `getDeployedStartForm` (threw outright, breaking the citizen-facing "start a new case" flow), both now sharing the tenant-scoped-then-fallback helper `startProcess` established.

### E2E hardening, reporting UX, and an accessibility correction

`global-setup.ts` now queries Operaton directly for the five processes the E2E suite requires and fails fast with a specific message — which key, which tenant, what to do — before any test runs, rather than a mismatch surfacing as a confusing failure deep inside an unrelated spec; it verifies only, never deploys. Separately, the Operaton-history cleanup prompt is consolidated from one confirmation per business key (a dozen instances meant a dozen `[y/N]` prompts) to a single prompt covering all pending keys at once, and Playwright's HTML report now opens automatically after every run instead of relying on a `show-report` hint that could resolve to the wrong path (it's computed relative to the npm workspace's internal working directory, not the shell the command was typed in). `linked-data-explorer`'s E2E fixture sub-processes were also renamed with an `E2E` suffix to give them their own process-definition keys, distinct from the general-purpose seeded examples sharing the same BPMN process id.

Finally, the accessibility statement's claim that every interactive element gets a 2px black-and-yellow focus indicator was corrected — an earlier release (`2026.08.1`) had already changed form-field focus to black-and-blue on request, but the statement was never updated to match; confirmed directly against the shipped CSS and reworded rather than reverted, since the blue was a deliberate change.

## v2026.08.18 — Regelsimulatie: a Deterministic Budget-Exhaustion Simulator (August 2026)

### The simulation engine

A new, deterministic, pure-TypeScript engine ports the Flevoland home-battery subsidy's budget-exhaustion simulation: entitlement rules, amount calculation, split/merged budget pools with a 1 October boundary and year-to-year carry-over, first-come-first-served allocation with no back-fill once a pool seals, and two counterfactual re-runs isolating how much of the unpaid total is attributable to an information-request delay versus a successful appeal. Twenty-two tests cover determinism, amount boundaries, entitlement precedence, resolver sealing and priority ordering, full-run bookkeeping invariants, the budget-year-is-submission-year rule, both counterfactuals, and a performance budget (under 250ms for the default 3,150-application population). A review found the port's appeal-displacement attribution logic — which appeal "displaced" a given application — actually diverges from the reference implementation: the reference compares against a field that's never set on the object type involved, making that branch permanently dead code there, while the port's version can correctly pick the nearest-preceding appeal winner instead of always the pool's overall minimum. Confirmed with the project owner as intended behaviour rather than a bug to revert; it only affects which application id is shown in one caption, not totals or payment outcomes, and is now disclosed in a code comment with a test proving the two strategies diverge.

### UI: RegelSimulatie section, chart, and presentational primitives

The section shell ties the engine to a header, a collapsible scenario-parameter panel of fifteen sliders, a playback control bar, and a two-column card layout, recomputing the simulation only when a parameter actually changes, never while scrubbing the timeline. `SimChart` renders the saw-tooth budget-over-time chart as hand-rolled SVG with no charting library — free vs. reserved budget, split and merged pot phases, exhaustion markers, and the current-day indicator — alongside `SimMissedPanel`, the "Geldige aanvragen die misliepen" panel with three filters (RFI priority-shift, successful appeal, all unpaid) over a per-application timeline. The smaller presentational primitives (`SimPot`, `SimOutcomeRow`, `SimTweak`) and a dedicated `simFormat.ts` module (extracted from `SimPot.tsx` after it broke Vite's react-refresh assumption that a component file exports only components) round out the surface, ported unchanged and scoped under the existing `.cwd-v2` design tokens with no new colours. The feature is wired into the V2 shell as a new Simulatie mode between Zoeken and Beheer, with a Regelsimulatie rail item gated behind both a per-item auth requirement and a separate tenant-visibility gate.

### Review fixes: a slider freeze, persistence scoping, and a rename

The final whole-branch review found a genuine multi-second main-thread freeze while dragging a parameter slider at settings the UI itself exposes (population or RFI chance near their max) — every drag step fired a full engine run synchronously — fixed by decoupling a slider's visual position from when its value actually commits, on release rather than on every step. The review also added a missing `type="button"` attribute and accessible slider labels, corrected a silent trailing-zero formatting divergence and an unclamped restored-from-storage scenario value, and separately fixed the persisted playback day: it had shared one localStorage key with the scenario parameters, so a caseworker could land on a fully-played-through simulation (day 719/719) left behind by an earlier visit. Scenario parameters stay under the shared key — there's no per-user meaning to a set of sliders — but the playback day now lives under a key scoped by the caseworker's stable Keycloak `sub`, so a different caseworker, or the same one on a first visit, always starts at day 0. The rail label was also renamed from the generic "Regelsimulatie" to the specific "Subsidie thuisbatterij," since the Simulatie mode is deliberately built to hold more than one simulation later and needs a name that won't collide with an equally generic sibling.

## v2026.08.17 — Faseladder Content Correction: Rule Sets Per Competent Authority (August 2026)

The public site's "Verifiëren & live" pipeline stage note claimed a citizen always sees one environment behind which sit exactly two rule sets from two competent authorities. Corrected to "one or more rule sets from corresponding competent authorities" — not every deployment involves exactly two authorities.

## v2026.08.16 — Herkomst Polish: Scroll, Citations, and Prerendering (August 2026)

Following the Herkomst provenance page introduced in `2026.08.15`, four fixes tightened it up. Selecting a concept, drilling into a chip, clicking a trail segment, or "Begin opnieuw" could each change which concept's trace is shown without the page scrolling, leaving the new concept's trail bar and header off-screen if the reader was scrolled deep into a long trace; the jump buttons' existing scroll-to-id helper was extracted into a shared `herkomstScroll.ts`, which `HerkomstExplorer` now calls on every concept change. `/herkomst` was in the sitemap `urls` array but, unlike every other content route (berichten, nieuws, producten, regels, processen), had no `writeRoute()` call, so a crawler that doesn't execute JS got the homepage's title and description via Azure's SPA `navigationFallback` instead of Herkomst's own — its title, description, and crawlable summary are now sourced directly from `herkomstData.ts`/`herkomstConcepts.ts`, verified against a real `build:acc` output. Three legal citations were also corrected against the content owner's sources: the Leeftijd concept's Wet op de zorgtoeslag citation (art. 1 lid 1 onder b → onder c), and the BSN and Datum berekening concepts' `wet.tekst` fields, which had been paraphrases and are now exact statutory quotes with corrected `bron` references. Finally, `HerkomstExplorer.tsx`'s plain-function export `nextTrail` — which broke Vite's react-refresh assumption that a component file exports only components — was moved into its own `herkomstTrail.ts` module with its own test.

## v2026.08.15 — Social Card + the Herkomst Provenance Page (August 2026)

### Sitewide Open Graph / Twitter social card

Sitewide `og:*`/`twitter:` meta tags were added to `index.html`, plus a 1200×630 `og-open-regels.png` asset, per the design handoff's social card addition — confirmed sitewide rather than per-page is correct, since the prerender script only ever swaps `<title>`/`<meta name="description">` and never touches `og:*`/`twitter:` tags, so every prerendered route already carries the same card.

### Herkomst: tracing a concept from statute to screen

A new provenance feature, Herkomst, walks a citizen-facing question back to its legal source. `HerkomstTrace` is the core component — an eight-step, two-track grid tracing a concept from quoted legal text (Wet- & Regelgeving) to the question a citizen sees on screen (Gebruikers), row-aligned step for step, handling both chain-end cases (no-DMN concepts render an explanatory fallback line; concepts with nothing left to derive from render "einde van de keten" instead of chips). `HerkomstChip` is the clickable concept chip used throughout — either a button drilling into another concept, or a plain leaf chip carrying its own inline definition — and `HerkomstBackground` renders the grey background band below the trace: the four-stage pipeline, the (a)/(b)/(c) concept chain with its catalogue band, and the open/gesloten standards list. `HerkomstExplorer` ties it together, owning the drill-down trail state: selecting a concept in the list resets it, drilling into a chip pushes onto it (a no-op if already on that concept), trail segments truncate to that depth, and "Begin opnieuw" resets to the first concept. The page itself wires all six components together at `/herkomst`, with a breadcrumb, page head, jump links, a nav item after Gegevenswoordenboek, and a `HERKOMST_PATH` constant mirroring the existing `WOORDENBOEK_PATH` pattern. Content — four concepts (Leeftijd, Geboortedatum, Datumberekening, BSN), each with quoted legal text, annotation, rule, DMN expression and citizen-facing copy — was ported byte-identical from the design handoff's hand-authored reference content, independently verified via a field-by-field deep-equal check rather than visual proofreading alone; styling was ported into `pub.css` with every `.k-` class prefix renamed to `.pub-herkomst-` to match the codebase's convention.

A final whole-branch review caught three gaps a task-scoped review couldn't have: the deliberate accessibility improvement associating track headers with their cells used `aria-labelledby` on plain `<div>`s, which ARIA prohibits on the `role=generic` a bare div computes to — likely never reaching assistive tech, fixed by adding `role="group"` to all eight cells; `/herkomst` was never registered in the sitemap/prerender pipeline, since no single task had that file in scope; and the drill-down trail was a bare div where the spec required a real breadcrumb `nav` landmark. A second CSS-scoping gap slipped through the initial port too: the task brief covered renaming the reference stylesheet's hyphenated component classes but not its space-descendant-combinator rules, so bare global `h1`–`h4`/`p` selectors and a global `.pub-nav a` override (from the reference prototype's own internal preview-shell nav) collided with the real site's styling — fixed by scoping headings/paragraphs under a new `.pub-herkomst-k` page-root class and deleting the four unused nav rules. Separately, a test asserting the trail's no-op guard actually exercised the wrong interaction path (a nav-list click rather than a chip drill-down) and would still pass with the guard deleted; the trail-update logic was extracted as a pure, directly-unit-tested function, `nextTrail`.

## v2026.08.14 — Build Fixes: Rollup CJS Interop and a ChangelogPanel Matcher (August 2026)

Two real build/tooling bugs were fixed. `vite build` goes through Rollup directly rather than `vite dev`'s esbuild pre-bundler, and Rollup by default only runs CommonJS→ESM interop on `node_modules/**`; since `@ronl/shared` resolves to a relative workspace path (`../shared/dist`), Rollup parsed it as plain ESM, found no literal `export` keyword, and reported every named value import (`RIP_PHASE_KEYS`) as not exported. This only ever surfaced once `vite build --mode acceptance` actually ran in CI, since local dev used an already-fixed dev-server path (`optimizeDeps.include`); both `build:acc` and `build:prod` are now verified to succeed with `RIP_PHASE_KEYS` actually present in the emitted bundle. Separately, `ChangelogPanel`'s version-button matcher used a bare `.includes()` check that became ambiguous once double-digit CalVer patches existed — `v2026.08.1` is a string-prefix of `v2026.08.10` through `v2026.08.13`, so clicking one version's button could resolve to the wrong entry. Fixed with a `versionButtonName()` helper using a negative-lookahead regex to require an exact patch-number boundary.

## v2026.08.13 — Faseladder: Rail Stats for Mijn dag, Portfolio, and Beheer (August 2026)

Continuing the twelve-phase RIP ladder work begun in `2026.08.4`, the app shell's left rail now shows real numbers per mode instead of only navigable links: Mijn dag gets Taken vandaag / Urgent-te laat / Mijn projecten counts; Portfolio gets stage-grouped phase counts plus Overgangen (Wacht op start) and Gezondheid (groen/geel/rood) breakdowns; and Beheer's phase items gain WIP/geparkeerd count badges and a muted style for undeployed phases. A new pure-function `rail-stats` module computes each mode's rail content from already-fetched mock and live data, matching the pattern every other Infra-board component already uses. Comparing the deployed app against design screenshots also caught Beheer's rail phase list still rendering as one flat list, missing the R2–R6 stage headers Portfolio's rail already had, and Portfolio's rail still carrying a static "Alle projecten" link the design no longer calls for (the top-nav Portfolio tab already routes there directly) — both were corrected. A more serious gap: the new rail stats were rendering for anonymous visitors, showing live-looking project numbers beside a "please log in" main pane; all four rail-stat blocks are now gated behind login, matching the rest of the shell.

## v2026.08.12 — Faseladder: Numbered-List Styling Restored (August 2026)

Tailwind's Preflight base reset strips list-style and margin/padding from every `ol`/`ul` app-wide. The Beheer phase detail page's "Wat er gebeurt bij starten" side panel never got counter-restoring CSS for its numbered steps and definition list, so it silently rendered as plain unnumbered running text instead of the design's numbered list and label/value rows — fixed with the missing restoration CSS.

## v2026.08.11 — Faseladder: Portfolio, Mijn dag, and the Project Stepper Move onto the Real Ladder (August 2026)

Portfolio's Gantt timeline and per-fase Kanban board now iterate the real twelve-phase catalogue, grouped by stage, instead of the old six-phase mock model — backed by a rebuilt mock Gantt and status model spanning all twelve real phases with stage-grouped durations and a deterministic status generator, replacing the old flags-override mechanism. Mijn dag's "Mijn projecten" cards now show each project's real current RIP phase instead of the old mock label, and the project detail page's phase stepper renders all twelve real RIP phases (R2.1–R6.1) instead of six mock ones. With all three surfaces off the real ladder, the superseded six-phase `PHASES` model and the `phaseLabels` prop threading it through Portfolio, Mijn dag, and the stepper were retired entirely.

## v2026.08.10 — Faseladder: Geparkeerde Projecten Page (August 2026)

The R5.3 "Geparkeerde projecten" placeholder in Beheer, part of the twelve-phase RIP ladder work begun in `2026.08.4`, is now built out: a new `getMockGeparkeerdRows` selector lists the projects currently parked at that phase, each with its health status and a link back to the full project.

## v2026.08.9 — Faseladder: Phase Catalogue Grows to Twelve Phases (August 2026)

Matching an updated design handoff, the RIP phase ladder grew from 9 phases across 4 stages to 12 phases across 5 stages (R2.1–R6.1): R5.2 became a real modelled phase (Directievoering en toezicht), and R5.3 is a new unmodelled placeholder (built out the following release). The frontend/backend-shared `RIP_PHASE_KEYS` list grew to match, mock projects now hash directly across all twelve real phases instead of going through the old legacy-bucket lookup table, and the Faseladder/PhaseDetail test suite was updated for the grown catalogue.

## v2026.08.8 — Faseladder: WIP and Gereed Tabs on the Phase Detail Page (August 2026)

The Beheer phase detail page gained WIP and Gereed tabs showing real R2.1 process instances alongside mock rows, backed by a new `getWipStepInfo`/`countReworkLoops` pair deriving a running instance's current step and rework count from its Operaton activity history, and a `usePhase1Completed` hook feeding the Gereed tab's live rows. Both tabs were then routed through the hook layer with proper loading/error/empty states and a retry option, live "Producten" document-progress computation, a complete Gereed summary line, and automatic refetch after starting a new instance; the mock row selection for both tabs was deduplicated into `infra-board.data.ts` against the existing phase-counts logic so the two can't drift apart. Two real bugs were fixed along the way: the WIP tab could flag a running instance as "blocked" after its very first pass through a step with no rework loop at all, now only flagging blocked once an activity has genuinely executed more than once; and the Gereed tab's live-row map used a shorthand fragment that can't carry a `key` prop, switched to an explicit keyed `Fragment`. The now-superseded `RipFase1WipSection`/`RipFase1GereedSection` sections on the caseworker dashboard were retired.

## v2026.08.7 — Faseladder: the Phase Detail Page (August 2026)

A new PhaseDetail page — header, side panel, and a Starten tab for beginning a new process instance — is now wired into the rail, the section router, and the Faseladder overview, so clicking a phase row opens its detail page; the old `RipFase1Section`, including a dead import, dispatch branch, and rail item still referencing it, was retired. New `getReadyProjects`/`getOutOfSequenceProjects` selectors back the Starten tab's eligibility checks, and each phase in the catalogue now names its `kredietBeslisser` where a krediet decision applies. Comparing against the design handoff's screenshots also caught the Gereed/Klaar KPI logic computing backwards — the "gereed" condition checked for projects *before* a phase instead of past it, feeding wrong figures into every downstream Klaar calculation — fixed and cross-checked phase by phase against the reference for an exact match; "Fasen in uitvoering" now shows total WIP across all phases rather than a phase count capped at 9, "Klaar om te starten" totals Klaar across every non-beyond phase, zero-value Klaar cells render "—" consistently, and the WIP column is relabelled "WIP / Geparkeerd" with geparkeerd counts for beyond phases. A separate runtime bug was also fixed: Vite doesn't apply CJS→ESM interop to workspace-linked packages like `@ronl/shared` unless they're in its dependency optimizer, so the first genuine runtime import from it (`RIP_PHASE_KEYS`) failed silently with no build-time error, producing a blank white page — fixed by adding `@ronl/shared` to `optimizeDeps.include`.

## v2026.08.6 — Faseladder: the Overview Page and Live Phase Counts (August 2026)

A new Faseladder overview — the Beheer landing page, one row per RIP phase grouped by stage, with live/mock combined counts and deploy status — is now wired into the rail, section router, and ⌘K command palette. It's backed by a new backend endpoint, `GET /v1/rip/phases/counts`, and a matching `OperatonService.getPhaseInstanceCounts` for live per-phase WIP/Gereed instance counts, plus a new `rip-phase-counts` module holding the "Klaar" (ready-to-start) formula per phase and a `combinePhaseCounts` helper merging mock and live counts while keeping the live subset alongside for annotation. The mock portfolio also grew to 42 projects and gained the RIP-ladder fields the overview needs.

## v2026.08.5 — Faseladder: Deployment Status and the Phase Catalogue (August 2026)

The first structural piece of the twelve-phase RIP ladder: a new `rip-phases.catalog` module holds the phase/stage data plus a `getPhaseDeployStatus` helper (`gedeployed` / `ontwerp` / `onbekend`) used across the Beheer surface, backed by a new backend endpoint, `GET /v1/rip/phases/deployment-status`, and a matching `OperatonService.getDeployedProcessKeys`. A new shared mapping from RIP phase codes to their Operaton process-definition keys is the single source of truth for which phases have a real process behind them, and a `useDeployedProcessKeys` hook exposes it to the frontend.

## v2026.08.4 — Faseladder: Friendlier Deployment Error (August 2026)

Starting a RIP Fase 1 instance against an environment where the process isn't deployed now shows a clear, specific message instead of a raw engine error — the first fix in what grew into the twelve-phase RIP ladder work carried through `2026.08.13`.

## v2026.08.3 — Public Site: Footer Version/URL and a Facet-Group Border Fix (August 2026)

The footer's site line was hardcoded to `publiek.open-regels.nl` (prod) on every environment; it's now driven by a per-environment `VITE_SITE_URL` (dev shows `localhost:5175`, ACC `acc.publiek.open-regels.nl`, prod `publiek.open-regels.nl`), rendered as a link to that origin, and now also shows the current release — the public-site package version, injected via a Vite `define` (`__APP_VERSION__`) — so the footer always matches the latest public-site changelog entry. Separately, the Verfijn filter groups (Soort / Bron / Voor wie) are `<fieldset>`s whose CSS only set a bottom separator and never reset the browser's default fieldset box border, so each rendered inside a grooved border with a notch around its legend; the fieldset defaults are now reset so only the intended separator shows.

## v2026.08.2 — Public Site: Section Pages Seed from Prerendered Data (August 2026)

The Berichten, Nieuws, Producten & Diensten, and Procesbibliotheek section pages now seed their list from the data the prerender already embeds per route, instead of rendering a "Laden…" placeholder and then fetching — content is present on first client render, removing the loading flash that grows in and shifts the footer, the same layout shift the Regelcatalogus fix in `2026.08.1` removed there. The raw→`PublicHit` mapping is extracted from `SectionIndex` into a shared `mapToHits()` so the prerender and the page produce identical items from one source; a cold load with no embedded blob still falls back to fetching through it.

## v2026.08.1 — Public Site: Focus Ring, Prerendered Seeding, CSP and Deploy Fixes (August 2026)

Following the public site's launch in `2026.08.0`, this release closes out several review and deploy findings. The search boxes and the Regelcatalogus dienst-filter dropdown showed a thick yellow focus ring (the Rijkshuisstijl `--ro-focus` token); swapped for the brand blue (`--ro-link`) on form-field `:focus-visible`, keeping the 2px dark outline plus a 4px ring so WCAG 2.4.7 (Focus Visible) is preserved — link and button focus styling is unchanged. The Regelcatalogus page now seeds from the prerender's embedded per-route JSON (`<script>`, `<`-escaped) via a pure reader instead of showing a "Laden…" placeholder and re-fetching, removing the layout shift behind the page's live CLS. Two deploy-blocking bugs were also fixed: the Regelcatalogus org-card logos are `<img>`s served from the RONL knowledge-graph host (`api.open-regels.triply.cc`), but the site's CSP `img-src` was `'self' data:` only, so the browser silently blocked every logo — the host was added, guarded by a test parsing the shipped SWA config's CSP; and `staticwebapp.config.json` lived at the package root but the deploy workflow uploads only `packages/public-site/dist` with `skip_app_build`, so Azure never saw it — no SPA `navigationFallback` (deep-link refresh 404s), no CSP/security headers, no `mimeTypes` overrides — fixed by moving it into `public/` so Vite copies it into `dist`. The Playwright config now also honours an `E2E_BASE_URL` env var to run the suite against an already-deployed URL (used to verify the public site against live ACC) instead of only the local dev server.

## v2026.08.0 — Public Site Launched: an Unauthenticated Regelcatalogus, Search, and Content Site (August 2026)

### A new package with no auth dependencies

`packages/public-site` is a new Vite/React/TypeScript workspace package with a dev server on `:5175` and, deliberately, no `keycloak-js`, no `@azure/msal`, no `@ronl/shared`, and no Tailwind — a new `scripts/check-bundle.mjs` bundle-cleanliness gate scans every built `.js` file for forbidden strings (Keycloak, MSAL, oidc-client, analytics libraries) and fails the build if any are found, wired into `build`/`build:acc`/`build:prod` as their last step, so the "no auth" boundary is enforced mechanically rather than by convention. See [Public Site](../user-guide/public-site.md) for the reader-facing tour.

### Federated search and the Regelcatalogus

A new backend `search.service` aggregates berichten, nieuws, producten, Regelcatalogus services, and LDE process bundles into one cached, server-side searchable index, replacing the design prototype's browser-side search, which doesn't scale past a few hundred items — proxied through a new `lde.service` that filters the process-bundle list to `status active` and `boardOwner` `caseworker`/`untagged` only, so internal boards and non-active drafts stay caseworker-only. A `slugify` utility generates deterministic slugs for rule-catalogue services (which have no natural short id), used identically on both backend (building the index) and frontend (building matching links) so the two can never disagree. The Results page implements federated search with all filter state (`q`/`soort`/`bron`/`doelgroep`/`sort`) living in the URL via `useQueryState`; facet counts come from the server, computed on the query before that facet's own filter is applied, so checking a box never makes its own count disappear. The Regelcatalogus page mirrors the caseworker version with four tabs — Organisations (with logos), Services, Rules (accordion per service, count and list from the same query, with per-rule drill-down into decision-logic descriptions added during review), and Concepts (every row linking out to Skosmos) — and review also fixed the accordion needing two clicks to switch services (the browser's native `<details open>`/`onToggle` toggling fought the React-driven `open` prop; now fully React-controlled via `onClick`+`preventDefault`) and the tab state resetting on every switch (both the open accordion and the Concepts dienst filter are now lifted into the parent component). A generic `SectionIndex` page covers the four content types with no dedicated page of their own (berichten, nieuws, producten, processen — regel has the Regelcatalogus instead).

### Woordenboek, Toegankelijkheid, Open Data, and content pages

Woordenboek is a pure Skosmos iframe embed (with a `title` attribute, a visible "open in new tab" fallback, and `src` following the language switch) — which required a separate infrastructure fix: `skosmos.open-regels.nl` was importing `basic_security_headers`, setting `X-Frame-Options: DENY` and blocking iframe embedding from every origin, including this page and the caseworker app's Gegevenswoordenboek; replaced with a dedicated `skosmos_security_headers` snippet dropping the blanket header in favour of a CSP `frame-ancestors` allow-list scoped to the origins that actually embed it. Detail is the generic per-type detail page for all five content types, with a collapsed-by-default technical-details section showing the exact `GET /v1/public/...` path for that item; Toegankelijkheid is a static accessibility statement (WCAG 2.1 AA target, stated in both languages), and Open Data lists the real `/v1/public/*` GET endpoints. A typed client for `/v1/public/*` backs every page, with dual-runtime base-URL resolution (browser via `import.meta.env`, the Node prerender script via `process.env`) and a 404-vs-throw split between list and per-item lookups; i18n dictionaries (NL/EN, structurally enforced to declare the same keys) and five section definitions cover everything searchable — the data dictionary is deliberately excluded, since it has no search type or detail route of its own.

### Prerendering, deploy, and end-to-end coverage

A post-build step fetches real content through the same `lib/api.ts` the app itself uses and writes a static, crawlable HTML fragment per section/detail route into `dist/`, plus `sitemap.xml` and `robots.txt` (`/zoeken` and `/woordenboek` are excluded from the sitemap by design); a duplicate `<meta description>` bug from an earlier version of this step, where the per-page description was inserted without removing the shell's generic one, was fixed before it ever shipped. `azure-publicsite-acc.yml`/`-prod.yml` mirror the frontend's branch-triggered Azure Static Web App deploy pattern, with `staticwebapp.config.json` carrying no `routes`/`allowedRoles` block at all — matching every "no auth" requirement elsewhere in this release — and `public-site` was added to the root `npm run dev` alongside backend and frontend. The backend's CORS allow-list and `.env.example` template were also found, via the E2E suite's first live run, to be missing the public-site dev port entirely, which would have blocked every fetch from a fresh checkout. A Playwright suite covers the full search → filter → detail → back journey, a deep link with filters pre-applied, a keyboard-only path, and three axe-core accessibility scans (home/results/detail) — 6/6 passing against real backend data during review — alongside a guard test that introspects the real Express router (not a mock) to assert `/v1/public/*` stays GET-only and unauthenticated, so a future change adding a write verb or auth middleware fails immediately rather than shipping unnoticed. Other review-driven fixes folded into this release: organisation logos on the Regelcatalogus Organisaties tab (the data was already fetched and unused), a fix for `sort:'date'` in the search index only partitioning dated-vs-undated items rather than comparing actual date values, an `ACC`-only `PUBLIC_SHOW_WIP_PROCESSES` escape hatch for previewing `wip` process bundles (still gated on `boardOwner`, off by default, must stay off in production), and a `scrollbar-gutter: stable` fix for horizontal layout jitter between routes of different heights.

## v2026.07.0 — CalVer Adopted + Playwright E2E Harness (July 2026)

### Versioning switches from SemVer to CalVer

`bump-release` now computes the next version as `YYYY.MM.patch` from the current date — patch increments on a same-month follow-up release, resets to 0 on the first release of a new month — matching the scheme already adopted by the CPSV Editor and Linked Data Explorer repos. This is a version-string convention only: no git tags and no other change to the release workflow. Historical SemVer entries (`3.9.6` and earlier are the last of that line — actual releases stopped at `3.9.5`) are left as-is; `2026.07.0` is the first release cut under the new scheme.

### Playwright E2E harness, and two deep journeys against a real Operaton

`@playwright/test` is now wired up under `packages/frontend/e2e/`, with a `globalSetup` that checks the frontend, backend, and the sibling Linked Data Explorer backend are all reachable before any test runs — failing fast with the exact start commands rather than a confusing mid-test connection error. A new `operaton` service in `docker-compose.yml` (H2 file-based DB, host port 8081) gives the suite a real, disposable Process Engine to exercise, and `npm run dev`'s `docker:check` step was extended to verify it alongside Postgres and Keycloak.

Two "deep journey" specs run a full roundtrip against that container rather than mocking the engine: a Kapvergunning request submitted via `AwbShellProcess`, DMN-evaluated, claimed and completed as a caseworker task, advancing to and completing a follow-up caseworker task, leaving zero open tasks or instances in Operaton; and a second journey for a Zorgtoeslag claim via `AwbZorgtoeslagProcess`, which also doubles as a tenant-isolation spot-check — confirming a Flevoland caseworker cannot see a task routed to the toeslagen processing authority while a toeslagen caseworker can, a genuine server-side security boundary rather than an assumption. Optional Operaton history cleanup runs from Playwright's `globalTeardown` rather than the test bodies themselves, since worker child processes don't forward the CLI's real TTY stdin needed for the interactive confirmation prompt.

Two real bugs came out of running these specs for real: parallel Playwright workers creating identically-named tasks for the same caseworker could race and steal each other's task mid-flight, causing a genuine Operaton save conflict (fixed by pinning `workers: 1`); and the pending-cleanup tracking file was being deleted unconditionally after its confirmation prompt regardless of the answer given, so a declined entry lost its tracking entirely while its Operaton history was never actually deleted — three real leftover entries had to be purged manually before the fix, after which only confirmed-and-deleted entries are dropped from the file.

### Login/redirect matrix found two real gaps, and fixing them caused a regression

A new login/redirect matrix spec (one test per Flevoland role) and a `ProtectedRoute` spec surfaced two real gaps: a fresh page load of a protected route — URL bar, bookmark, or refresh — always redirected to `/` even with a live Keycloak SSO session, because `keycloak.init()` was only ever called inside `AuthCallback.tsx` and `ProtectedRoute` checked `keycloak.authenticated` synchronously with no initialization of its own; and `/dashboard/caseworker` was not wrapped in `ProtectedRoute` at all, so a citizen navigating there directly just stayed. Both were fixed: `services/keycloak.ts` now exports `initializeKeycloak()`, an idempotent wrapper memoizing the first `keycloak.init()` call, which `ProtectedRoute` awaits on mount; `/dashboard/caseworker` is now wrapped identically to `/dashboard/citizen` (accepted trade-off: `CaseworkerDashboardV2`'s public "zoeken" mode for unauthenticated visitors is no longer reachable, since the route now redirects before the component mounts).

Fixing that pair introduced a real regression, caught by manual testing rather than by the automated suite: the first version of `initializeKeycloak()` memoized whichever options its first caller passed for the life of the page, so visiting `/dashboard/caseworker` while logged out and then choosing "Login met DigiD" got back the already-resolved `false` from `ProtectedRoute`'s earlier check-SSO call instead of triggering a real login — the DigiD redirect never fired. Fixed by always using a fixed check-SSO init and triggering every real login redirect through an explicit `keycloak.login(...)` call, which carries none of `.init()`'s "only once" restriction.

!!! note "Also shipped in v2026.07.0"
    `TakenInbox`'s success message now actually renders after task completion (a same-render state-batching bug meant the confirmation banner was gated behind a branch that had already flipped away by the time it painted). Dossierbeheer's `actionError` banner now also renders in the edit view, not only the overview. `AuditSection`'s load-on-mount effect is now gated behind the admin role check, so a non-admin user no longer triggers an `/admin/audit` fetch that only the render was previously hiding from them. `scripts/check-deps.sh` now compares `package-lock.json` content against an install-time snapshot instead of mtimes, since `git checkout`/`merge --ff-only` bump a tracked file's mtime on disk even when its content is unchanged.

## v3.9.5 — Frontend Test-Coverage Backlog Closed (July 2026)

### P7–P11: the frontend test-coverage campaign started in v3.9.4 reaches 100% file coverage

Building on the service-layer-through-SSE-chat phases from v3.9.4, this release works through the remaining shared component surface: the full `components/CaseworkerDashboard/` section-component library reused across `CaseworkerDashboardV2`, `InfraBoardDashboard`, and `PADashboardV2` (small/medium files, then the larger ones, closing that folder out entirely); the `dossierbeheer` PA-authoring surface (`DossierEditor`, `TemplateGallery`, `ArchiveDialog`, and the `Dossierbeheer` container); `LoginChoice`, `AuthCallback` (including its medewerker-vs-citizen IdP branches and role-to-dashboard fallback logic), and `ChangelogPanel`; and finally the command-palette/dock/section-router shell components shared across all four dashboards. Statement coverage rises from 46.59% to 83.39% across 888 tests, closing the entire phase-1-through-11 backlog: every component and page in the frontend now has at least a test file. Per-phase detail is intentionally not itemized here; see the dedicated frontend testing page.

Two real, documented-not-fixed gaps came out of this work and were fixed in the following release: `AuditSection`'s load-on-mount effect had no role guard of its own (only the rendered UI was gated), and Dossierbeheer's `actionError` banner only rendered in the overview branch, so a failed save while still in the editor set the error state but never showed it. A genuine test-flakiness issue was fixed along the way too — `ChangelogPanel.test.tsx` renders the full real `changelog-data.ts` dataset (60+ entries), which could cross the 5s default Vitest timeout under full-suite CPU contention; fixed with a per-file `testTimeout: 15000` rather than trimming the fixture.

### Release tooling and line-ending hygiene

The `bump-release` skill now fast-forwards `acc` onto the working branch and deletes it by default once the version-bump commit lands, stopping (rather than forcing) on a diverged `acc` and still asking separately before pushing to origin. A `.gitattributes` file now pins tracked text files to LF: on Windows checkouts with `core.autocrlf=true`, git was silently rewriting committed LF files to CRLF on disk on every checkout, bumping mtimes even with unchanged content, which produced false positives in both `check-deps.sh`'s staleness check and the pre-push hook's `prettier --check`.

## v3.9.4 — Frontend Testing Infrastructure Introduced (July 2026)

### RTL, jsdom, and msw wired up; the P1–P6 coverage backlog closed

The frontend previously had two pure-logic test files and no way to render a component at all. This release adds React Testing Library, jsdom, and msw, fixes Vitest's coverage config to report across the whole `src` tree instead of only executed files, and aligns `npm test` with the backend's coverage-by-default convention. A new `docs/TESTING-FRONTEND.md` documents the conventions, layer-by-layer patterns, and a prioritized coverage backlog.

That backlog is then worked through phase by phase: the service layer (`services/*.ts`, including the largest, `pa.api.ts`, with its ~35 exports across mock and live branches); the `useProfielData` hook and `PaDataProvider`'s write-then-selective-refetch pattern; small reusable components (`AltchaWidget`, `DecisionViewer`, `ProcessStartFormViewer`, `PersonalDataPanel`, `TimeLine`); pure logic and config modules across infra-board, caseworker-v2, woo, and login-choice (including a seeded-PRNG-generated 218-row register in `woo.data.ts`); the five dashboard containers, scoped to auth/access gates and the highest-value form flow per container rather than exhaustive coverage; and finally the SSE streaming chat client, mocked by driving the `ReadableStream` reader directly rather than fighting msw's streamed-response API. Overall statement coverage rises from 1.6% to 26.33% across 303 tests, and a follow-up pass (`P1b`) covers the remaining ~40 `businessApi` methods plus every previously-untested PA/Woo/Caseworker-V2/InfraBoard section component, reaching 46.59% across 466 tests.

Two real findings surfaced along the way and were noted for later fixing: `PADashboardV2`'s `switchMode` restores the last section visited per mode rather than always resetting to a default, and `Dashboard.tsx`'s permit submission is a two-step flow where the child form's own success screen fires before the container's tab switch. A genuine bug was fixed directly: `BronnenSection`'s `PersonalFeedLink` rendered a `<div>` inside a `<p>`, which browsers can't nest — they silently close the paragraph early — caught via `validateDOMNesting` warnings while writing its test file.

## v3.9.3 — Notificaties: Team Watches Fixed, Modal Renamed, Explainer Page Added (July 2026)

### Team-scoped Zoekcriteria watches were silently inert

`computeNotifications`' watch query required `user_id IS NOT NULL`, but the taxonomy seed rows behind team-scoped Zoekcriteria have no `user_id` — they're shared, unowned filters. Toggling their WatchBell persisted `notify=true` but could never produce a Meldingen entry, with nothing in the UI indicating the bell was inert. `PATCH /v1/pa/searches/:id` now detects an unowned row and, instead of writing `notify` on the shared row, finds or creates a personal watch derivative (`source_search_id` pointing at the team row) that `computeNotifications` can actually match against; `GET /v1/pa/searches` reflects the caller's own derivative state for the bell instead of the dead shared flag.

### Meldingen becomes Notificaties, with an explainer page

The slide-over notification panel is renamed from "Meldingen" to "Notificaties" throughout, and its Beheer → Monitoring nav item moved from directly under Zoekcriteria to directly under Curatiepijplijn (order is now Signaalbronnen, Zoekcriteria, Curatiepijplijn, Notificaties). A new read-only Notificaties page, sibling to the existing Curatiepijplijn and Afwegingskader spec pages, documents how the WatchBell &amp; Meldingen layer actually works — trigger points, `matchWatch`, the `UNIQUE(user_id, signal_id)` dedup, and the team-search-to-personal-derivative rule above — and is automatically picked up by the ⌘K command palette. It's purely additive documentation with no change to notification runtime behaviour.

## v3.9.2 — Dossier-Editing Security Fixes + Notification Reliability (July 2026)

### Two privilege-escalation holes closed in dossier editing

The dossier edit endpoint checked the publish flag against a user's publish rights, but never validated or gated a status change at all. A pa-author — who can edit but not publish — could archive any live dossier by sending a status change directly, bypassing the admin-only archive route and its required legal-retention metadata, and could unpublish any already-published dossier, since the publish guard only ever fired in one direction. Both are closed by adding a status whitelist and an archive-permission guard, and by making the publish guard compare against the dossier's *current* value so both publishing and unpublishing now require the same publish rights.

### Editing a published dossier no longer requires re-publish rights

A separate, related bug: a plain edit-only save always resent the dossier's current `gepubliceerd` value. For any already-published dossier this tripped the backend's publish guard for a pa-author, surfacing as a misleading connectivity error — and since every seeded dossier ships published, this locked pa-authors out of editing anything at all. `gepubliceerd` is now omitted from the save payload entirely unless the user is actually publishing, since the backend already treats a missing field as "no change."

### Notifications now recompute on watch toggle, and WatchBell is hardened

Toggling a watch's notify flag — a Zoekcriteria bell, or a dossier's watch-everything bell — never itself recomputed notifications; an already-confirmed signal that newly matched sat silently undelivered until some unrelated later event forced a full rescan and dumped the whole backlog at once. A `watch-toggle` trigger point added to `computeNotifications` in both `PATCH /v1/pa/searches/:id` and `POST /v1/pa/dossiers/:id/watch` now surfaces the backlog the moment the watch actually turns on. On the frontend, both WatchBell call sites had been calling the API client directly instead of going through `PaDataProvider`, so the Meldingen badge never refetched after a toggle even though the backend had already recomputed — fixed by routing all three watch mutations through `PaDataProvider`, mirroring the existing `confirmSignal`/`linkSignalDossier` pattern. WatchBell was also missing an in-flight guard, so a rapid double-click could fire two overlapping requests whose local-state flips canceled out visually while the server converged on a different state than what the bell displayed; it now disables itself via a busy flag (or a per-row busy set on the saved-searches list) while a toggle is in flight.

### Other fixes and coverage

The archive route's metadata guard checked for a missing `reason` before validating its type, so a non-string value passed the missing-value check and then crashed the request — and with no async-error middleware in this backend, the crash never reached the client as an error response, it just hung; an explicit type guard now returns the intended 400. Dossier deletion previously ran two independent, unlinked database statements, so a failure between them could delete a dossier but leave its version history behind — and because dossier IDs are deterministic, a later dossier recreated under the same name could silently inherit that orphaned history as its own; both deletes now run inside a single transaction. The live signal feed's source filter had no branch for `eu` at all, so a personal search scoped to EU alone silently returned zero results; the existing EU feed client is now wired into the live endpoint the same way the curation cycle already uses it. Dossierbeheer's narrative fields (waarom nu / waarover / ons verhaal) are stored as Markdown but were rendered as plain text on the Issuekaart, showing literal `##` headers and `**bold**` asterisks; it now uses the same `react-markdown` + `rehype-sanitize` pipeline as the editor's own preview.

Backend test coverage also rose sharply in this release: `pa-dossiers.db.ts` (table creation, seed-to-Markdown conversion, the relative-time formatter used on every dossier card) went from 43.75% to 98.75% statement coverage; `curation.service.ts`'s notification-age-label and document-reference-lookup helpers, previously only reachable incidentally through the full curation pipeline, are now directly asserted against every branch; and `pa-dossiers.routes.ts` gained coverage for previously-untested error and validation branches across most of its mutation routes.

## v3.9.1 — eDOCS AI Assistant MCP Source (July 2026)

### `EdocsMcpProvider` — a fifth AI Assistant source

`EdocsMcpProvider` added as a fifth AI Assistant source (`edocs`, displayed first — left of Process Engine). Unlike every other MCP source, its subprocess calls this backend's own `/v1/edocs/*` HTTP surface — the same routes `scripts/test-edocs-live.sh` already proves working — rather than the OpenText eDOCS DM server directly, so `EdocsService` stays the single place that knows eDOCS' auth and API quirks. It authenticates via a `client_credentials` flow against Keycloak using a new, dedicated `edocs-mcp-client`, kept separate from the existing `copilot-studio-edocs` client (which has its own unrelated, unresolved custom-connector OAuth constraints).

Four tools exposed, scoped strictly to the routes proven live: `workspace_list`, `workspace_documents`, `document_profile`, `document_versions`. No tool was added on the basis of the OpenAPI spec alone — there is deliberately no `document_list` / browse-by-author tool, since browsing documents outside a workspace has no live-tested backend route yet. See [MCP AI Assistant — eDOCS tools](mcp-ai-assistant.md#edocs-tools-edocs) for the full architecture.

Also: `GET /v1/edocs/status` now includes `baseUrl` alongside the existing `library`/`stubMode`/`reachable`/`authenticated` fields.

!!! note "Also shipped in v3.9.1"
    WatchBell &amp; Meldingen — per-user notifications for watched dossiers and searches. A PA-Cockpit feature with no developer-page surface in this section; see the Features changelog for v3.9.1.

## v3.9.0 — Doccle Integration + eDOCS Live-Fixes (July 2026)

`/v1/doccle` routes added, mirroring the eDOCS integration pattern (stub mode, JWT-gated, reachability-only health check). See [Doccle — Live Testing](testing/doccle-live-testing.md).

Five live-verified eDOCS bugs fixed against a real DM server (multipart upload shape, `APP_ID` default, mandatory `UV_AFD_NAAM`, workspace-search parsing, the `getWorkspaceDocuments` endpoint) — full detail already tracked in [eDOCS — Live Testing](testing/edocs-live-testing.md).

## v3.7.3 — Backend Test-Coverage Campaign (July 2026)

A two-phase coverage campaign (~667 → 829 tests) brought every backend feature area under test for the first time, including the standalone MCP servers (`mcp-servers/lde`, `mcp-servers/triplydb`). See [Testing — Backend unit &amp; integration tests](testing/overview.md).

## v3.5.5 — Dev Tooling: Dependency Preflight Check (July 2026)

`npm run dev` now runs a `deps:check` preflight (`scripts/check-deps.sh`) before the Docker check — fails fast with a clear "run `npm install`" message instead of a `MODULE_NOT_FOUND` crash mid-boot when dependencies drift after a `git pull`. It compares `package-lock.json`'s mtime against the `node_modules/.package-lock.json` install marker npm writes after every install; advisory only, it never installs anything on its own. See [Local Development — Start development servers](local-development.md#start-development-servers).

## v3.4.1 — AI Assistant: Model Retirement Fix (June 2026)

Anthropic retired the dated `claude-sonnet-4-20250514` / `claude-opus-4-20250514` snapshots, which started returning a live `404 not_found_error` from the API on their retirement date. `AnthropicLlmProvider`'s model registry now uses non-expiring aliases (`claude-sonnet-4-6`, `claude-opus-4-8`) instead of dated snapshots. Provider errors (retired model, auth, rate limit, overload) are now translated to a clean, code-driven Dutch message instead of surfacing the raw Anthropic API payload. See [LLM Provider Architecture — Registered providers](llm-provider-architecture.md#registered-providers).

## v3.1.0 — Caseworker Dashboard: V1 Retired (June 2026)

Following the V2 shell's introduction (see v3.0.0–v3.0.6 below), `/dashboard/caseworker` now serves V2 exclusively — the V1 three-zone shell and its now-orphaned section components were deleted, and the temporary `/dashboard/caseworker/v2` redirect route was removed in favour of the canonical `/dashboard/caseworker` path.

## v3.0.8 — Security Hardening: Public Write Endpoints (June 2026)

### ALTCHA proof-of-work + upload/rate-limit hardening

Following [work item #33](https://git.open-regels.nl/showcases/iou-architectuur/-/work_items/33) — public routes `/use-case`, `/upload-file`, and `/feedback` accepted requests with no auth, rate limiting, or CAPTCHA — the gaps were closed:

- **ALTCHA proof-of-work** added to `POST /use-case` and `POST /feedback` — visitors must complete a SHA-256 PoW puzzle (`GET /v1/public/altcha/challenge`, max 50,000 iterations, 10-minute expiry, via `altcha-lib`) before a GitLab work item is created. `ALTCHA_HMAC_KEY` configures the HMAC secret; when unset, the check bypasses gracefully so development environments without the key are not blocked. `/upload-file` is intentionally excluded — it's a pre-upload step, not the final submission gate.
- **Upload type whitelist** tightened on `POST /upload-file`: only images, PDF, plain text, Word/ODT, Excel, and XML are accepted, with MIME type and file extension checked independently to block extension spoofing.
- **Rate limit** on public write endpoints reduced from the global 100 req/min to 10 req per 15 minutes per IP, with standardised `RateLimit-*` response headers.
- **Build:** backend `tsconfig.json` upgraded from CommonJS/Node10 to `module: node16` / `moduleResolution: node16` — enables subpath-exports resolution and aligns TypeScript's module semantics with the Node.js runtime. See [TypeScript path aliases](backend-development.md#typescript-path-aliases).

---

*The following gap versions (v3.1.1–v3.1.2, v3.2.0–v3.2.1, v3.3.0–v3.4.0, v3.4.2, v3.5.0–v3.5.4, v3.6.0–v3.6.1, v3.7.0–v3.7.2, v3.8.0–v3.8.3) shipped PA-Cockpit, Woo-dashboard, or Infra-board feature work only, with no developer-perspective architecture change — see the Features changelog for those versions.*

---

## v3.0.7 — Production Cutover (May 2026)

### Production brought to parity with ACC

PROD (previously v2.9.2) brought up to the ACC line. Operationally notable:

- **PROD backend workflow fix.** `.github/workflows/azure-backend-prod.yml` corrected to delete the `@ronl/shared` workspace dependency from the deploy `package.json` before `npm install --production` (`npm pkg delete dependencies.@ronl/shared`) and to copy `shared/dist` into `node_modules/@ronl/shared/` with the correct nesting — matching the ACC workflow. The previous PROD workflow produced a non-functional zip.
- **New PROD App Service settings.** `ANTHROPIC_API_KEY` (required — the backend aborts at startup without it), plus the MCP/TriplyDB/CPRMV/LDE, GitLab, eDOCS, and `REDIS_URL` settings. See [Environment Variables](../reference/environment-variables.md).
- **PROD Keycloak realm sync.** The nine Management Capacity Claim roles and associated clients/mappers imported into the PROD realm.
- **Frontend env.** `.env.production` / `.env.acceptance` are force-tracked in the repo and travel with the merge; `VITE_LDE_API_URL` points at the standalone LDE backend, not the business API.

!!! warning "LDE backend is a separate deployment"
    The Procesbibliotheek section calls the standalone LDE backend (`backend.linkeddata.open-regels.nl`) directly from the browser, not via the business API. That backend has its own ACC/PROD environment split and its own CORS allowlist. Each new frontend origin (e.g. `https://mijn.open-regels.nl`) must be added to the LDE backend's allowlist or the Procesbibliotheek section fails with a CORS error while the rest of the dashboard works. See [Troubleshooting — Procesbibliotheek CORS](troubleshooting.md#procesbibliotheek-cors-error).

## v3.0.0–v3.0.6 — V2 Caseworker Dashboard cutover (April–May 2026)

### V2 caseworker dashboard becomes the default

`/dashboard/caseworker/v2` now serves the V2 shell. The V1 three-zone shell will be retired; `/dashboard/caseworker/v2` will redirect to the canonical route for one release to catch stale bookmarks. New surface:

- 3-mode information architecture (Werk · Zoeken · Beheer) replacing the flat ~25-item left panel — `pages/caseworker-v2/modes.config.ts`
- ⌘K command palette (`CommandPalette.tsx`) — any section in two keystrokes, filtered by the same visibility gate as the rail
- Right-side assistant dock (`AssistantDock.tsx`) — replaces the full-screen chat tab; conversation persisted to `sessionStorage`
- Single `isRailItemVisible(item, ctx)` predicate used by both rail and palette; `requiredRoles` / `requiredOrgTypes` capability on `RailItem`
- Defence-in-depth gate in `SectionRouter` via `findGateFor()` + `<NoAccessPanel>` — gated sections cannot leak via deep-link or palette
- `SectionErrorBoundary` — a render error in one section no longer takes down the shell

See [Caseworker Dashboard (V2)](../features/archive/caseworker-dashboard-v2.md).

### DvTP consent flow (v3.0.1)

`DvtpStartSection` / `DvtpTakenSection` added under Werk → DVTP, gated to `municipality` org types. Starts the `DvtpToestemmingGevenProcess` BPMN via `ProcessStartFormViewer`. `dvtp` feature flag added to `tenants.json`.

### Management Capacity Claim (v3.0.2)

`ManagementCapacityClaimProcess` BPMN + `/v1/hr-capacity/*` routes (`capacity.routes.ts`). `CapacityClaimSection` (manager-gated), `CapacityClaimArchiefSection`, inline `CapacityClaimDocumentsViewer`. Nine new realm roles. Role-based `candidateGroups` task queue filtering.

### Nieuws RSS feed migration → revert

`nieuws.service.ts` was migrated to the Rijksoverheid `/api/rss?query=` JSON API and then reverted to the legacy `feeds.rijksoverheid.nl/nieuws.rss` subdomain due to upstream technical issues. Cold-cache failure handling hardened: a 200 with zero parsed items is now treated as a failure rather than caching an empty list.

---

## v2.9.7 — Feature Release (April 3, 2026)

### AI Assistant — CPRMV Legislation Provider

`CprmvMcpProvider` added to the MCP registry. Connects to the CPRMV HTTP MCP server at `acc.cprmv.open-regels.nl/mcp` using `StreamableHTTPClientTransport` — a remote HTTP endpoint, not a subprocess. Enabled via `CPRMV_MCP_ENABLED=true`; URL overridable via `CPRMV_URL`.

Three tools exposed: `rules_rules__rule_id_path__get` (retrieve rules from BWB, CVDR, or EU CELLAR by rule ID path), `ref_ref__referencemethod___reference__get` (resolve rules by Juriconnect reference), `celex_cellar_by_celex__celexid___language___format__get` (look up EU CELLAR publications by CELEX id).

`config.cprmv` added to `Config`: `enabled` (`CPRMV_MCP_ENABLED`, default `false`), `url` (`CPRMV_URL`).

### AI Assistant — LDE Process Library Provider

`LdeMcpProvider` added. Spawns a custom `lde-mcp` stdio subprocess (`src/mcp-servers/lde/index.ts` in dev, `dist/mcp-servers/lde/index.js` in prod) that connects directly to the LDE `lde_assets` PostgreSQL database. Enabled via `LDE_MCP_ENABLED=true` and `LDE_DATABASE_URL`.

Six tools: `bundle_list`, `bundle_get` (deployed BPMN bundles with forms, documents, subprocesses, and DMN keys), `form_list`, `form_get` (full Camunda Form JSON schema), `document_list`, `document_get` (zones and bindings).

SSL handled by stripping `sslmode` from the connection URL and passing `ssl: { rejectUnauthorized: true }` to the pg `Pool` constructor directly — avoids the pg-connection-string `sslmode=require` deprecation warning.

`config.lde` added to `Config`: `enabled` (`LDE_MCP_ENABLED`, default `false`), `databaseUrl` (`LDE_DATABASE_URL`).

### AI Assistant — LLM Provider Architecture

`LlmProvider` interface introduced in `src/services/llm/LlmProvider.ts`. Decouples the agentic loop from any specific SDK — `mcpChat.service.ts` has no direct dependency on Anthropic or OpenAI. Provider-agnostic types: `AgentMessage`, `AgentToolUse`, `AgentToolResult`, `LlmStreamParams`, `LlmTurnResult`.

`LlmRegistry` singleton maps model IDs to their owning provider. `getAvailableModels()` returns only models from providers where `isAvailable()` is `true`.

`AnthropicLlmProvider` registered with three models: `claude-sonnet-4-20250514`, `claude-opus-4-20250514`, `claude-haiku-4-5-20251001`. Enabled when `ANTHROPIC_API_KEY` is set.

`OpenAILlmProvider` registered with `gpt-4o` and `gpt-4o-mini`. Enabled when `OPENAI_API_KEY` is set.

`GET /v1/mcp/models` added — returns all available models with `providerId` and `providerDisplayName`. Used by the frontend model selector dropdown.

`POST /v1/mcp/chat` body extended with `modelId: string` — required field; returns `400 INVALID_REQUEST` when absent.

Frontend: model selector dropdown rendered below the subtitle in the AI Assistant header. Hidden when only one model is available. First available model pre-selected on mount.

### Caseworker Dashboard — Procesbibliotheek

New `procesbibliotheek` section added to the Home tab for all tenants whose `leftPanelSections.home` includes the entry (currently Utrecht, Amsterdam, Rotterdam, Den Haag, Flevoland). Publicly accessible (`isPublic: true`).

Fetches deployed BPMN bundles from the LDE public API (`VITE_LDE_API_URL/bundles/public`). A dedicated `ldeApi` Axios instance is used — no Keycloak `Authorization` header is sent. Cards show process name, `bpmnProcessId`, status badge (WIP/Actief/Concept), role badge (Standalone/Subprocess), and deployment date; expand to reveal forms, documents, DMN keys, and deployment ID.

`ProcessBundle`, `BundleDeployedForm`, `BundleDeployedDocument` types exported from `api.ts`. `VITE_LDE_API_URL` added to all env files and `vite-env.d.ts`.

---

## v2.9.6 — Enhancement (April 2, 2026)

### IOU — Gebruiksscenario indienen — UX improvements

Sub-step number badges in step 6 (Concrete Example) changed from filled blue circles (`bg-blue-600 rounded-full`) to slate rounded squares (`bg-slate-500 rounded-md`), eliminating the visual collision with the section header badges which share the same shape and colour. The size was reduced from `w-6 h-6` to `w-5 h-5` to keep them visually subordinate to the section headers, and `font-mono` applied so the counter numerals read as distinct from section numbers.

Step 6 now has a remove button per row — only rendered when more than one step is present to prevent accidental full deletion. The button turns red on hover to signal destructive intent.

Step 9 (Existing Materials) gains an optional file attachment zone below the existing material checkboxes — drag-and-drop or file picker, any file type, up to 5 files at 10 MB each.

### Backend — new endpoint

`POST /v1/public/upload-file` added to `public.routes.ts`. Accepts a single file of any type via `multipart/form-data` (field name `file`), uploads it to the GitLab project uploads API using `GITLAB_TOKEN`, and returns the GitLab-generated markdown reference (`{ success: true, data: { markdown } }`). Uses a dedicated `uploadAny` multer instance without the image-only `fileFilter` used by the `/feedback` route.

The `/use-case` submission remains plain JSON (`Content-Type: application/json`). Attachments are pre-uploaded one-by-one via `POST /v1/public/upload-file` before the issue is created; the returned markdown references are appended as a `## Bijlagen · Attachments` section in the issue body. This avoids a multer v2 `req.body` field-parsing failure that occurred when text fields were submitted alongside files in `multipart/form-data` — text fields arrived as `undefined` regardless of file presence.

### Backend — development noise fix

`ExternalTaskWorker.asyncResponseTimeout` reduced to 5 000 ms when `NODE_ENV !== 'production'` (was 20 000 ms). The long-poll window exceeded the TCP keep-alive timeout on the network path between the local dev machine and the remote Operaton VM, causing repeated `ECONNRESET` poll errors in the development log. The worker still runs locally; only the poll window is shortened.

---

## v2.9.5 — Feature Release (April 1, 2026)

### Caseworker Dashboard — IOU tab (Flevoland)

New **IOU** top-nav tab added, tenant-scoped to the `flevoland` tenant via `tenants.json → leftPanelSections.iou`. The tab is visible without authentication; submission sections require login. Four sections:

| Section | Auth required | Description |
|---|---|---|
| Gebruiksscenario indienen | Yes | 10-section submission form (title, submitter, description, current situation, desired outcome, concrete example, legislation, affected parties, existing materials, priority). POSTs to `POST /v1/public/use-case`; organisation pre-filled as "Provincie Flevoland". |
| Feedback geven | Yes | Feedback form with submitter info, description, and screenshot upload — paste (Ctrl+V), drag-and-drop, or file picker; up to 5 images at 10 MB each. POSTs to `POST /v1/public/feedback`. |
| Actieve zaken | No | Read-only list of open GitLab issues via `GET /v1/public/use-cases?state=opened`. Expandable cards rendered with `react-markdown` + `remark-gfm`; parsed sections: Indiener table, Beschrijving, and Gewenst resultaat. |
| Archief | No | Same component as Actieve zaken with `state=closed`. |

The IOU badge count on the top-nav **IOU** tab is populated by `IouZakenSection` via an `onCountChange` callback — identical pattern to the task count badge on the **Projecten** tab.

`IouZakenSection` is shared by both list views; the `WORK_ITEM_FIELDS` constant controls which markdown sections are extracted and displayed per card. Main content area overflow corrected from `flex-col` to `block` so all long-form sections scroll correctly.

To enable the IOU tab for another tenant, add an `iou` key with the four section entries to that tenant's `leftPanelSections` in `tenants.json`. No code changes are required.

### Backend — IOU public endpoints

`GET /v1/public/use-cases` added to `public.routes.ts`. Lists GitLab issues for `GITLAB_PROJECT_PATH`; supports `?state=opened` (default) or `?state=closed`; returns up to 100 items sorted by `created_at` descending. Returns `iid`, `title`, `state`, `created_at`, `updated_at`, `web_url`, `labels`, `assignees`, and `description` per item. No authentication required.

`POST /v1/public/feedback` added to `public.routes.ts`. Accepts `multipart/form-data` with fields `name`, `org`, `role`, `contact`, `description`, and up to 5 image files under the field name `screenshots`. Each image is first uploaded to the GitLab project uploads API; the returned markdown references are embedded in the issue body. Uses `multer` in-memory storage with a per-file 10 MB limit and an image-only `fileFilter`. No authentication required.

Both endpoints require `GITLAB_TOKEN`, `GITLAB_BASE_URL`, and `GITLAB_PROJECT_PATH` to be set. Missing configuration returns `503 GITLAB_NOT_CONFIGURED`.

See [IOU GitLab Integration](iou-gitlab-integration.md) for full setup instructions, environment variable reference, and the curl verification steps.

---

## v2.9.4 — Feature Release (March 30, 2026)

### AI Assistant — Multi-Source MCP Registry

`McpClientService` singleton replaced by `McpRegistry` — a provider registry that manages multiple independent MCP sources. Each provider connects, exposes a curated set of tools, and contributes a section to the composite system prompt independently. A provider failure does not block other providers.

`McpProvider` interface introduced: `id`, `displayName`, `description`, `connect()`, `disconnect()`, `getToolDefinitions()`, `callTool()`, `isConnected()`, `systemPromptContribution()`.

`OperatonMcpProvider` replaces `McpClientService` — identical stdio subprocess behaviour, 15-tool `ALLOWED_TOOLS` curation gate preserved.

`TriplyDbMcpProvider` added — spawns the bundled `triplydb-mcp` stdio server; connects to the RONL SPARQL endpoint (`stevengort/RONL`). Exposes 11 tools: `dmn_list`, `dmn_get`, `dmn_chain_links`, `dmn_enhanced_chain_links`, `dmn_semantic_equivalences`, `organization_list`, `service_list`, `rule_list`, `concept_list`, `service_rules_metadata`, `sparql_query`. Enabled via `TRIPLYDB_MCP_ENABLED=true`.

`McpRegistry.getToolDefinitions(providerIds?)` and `callTool()` accept an optional provider ID filter. `buildSystemPrompt(providerIds?)` assembles a composite prompt from only the selected connected providers. `getProviderMeta()` returns metadata and connection status for all registered providers.

`POST /v1/mcp/chat` extended with `sources: string[]` — provider IDs selected by the user for the session. `GET /v1/mcp/sources` added — returns provider metadata and connection status.

Frontend: source selector toggle buttons rendered below the message history. All connected sources pre-selected by default; offline providers shown greyed-out. Send button and textarea disabled when no sources are selected. Header subtitle shows active source display names dynamically.

Markdown rendering added to assistant bubbles via `react-markdown` + `@tailwindcss/typography` prose classes. In-progress streaming bubble also renders Markdown incrementally.

---

## v2.9.3 — Feature Release (March 26, 2026)

### Caseworker Dashboard — Berichten & Regelcatalogus

- Berichten endpoint switched from hardcoded seed data to the Provincie Flevoland RSS feed (`flevoland.nl/Content/Pages/Loket?rss=news`) — same axios/regex pattern as the Nieuws service, 10-minute cache TTL.
- HTML entities decoded server-side (`nbsp`, `amp`, `euro`, `lt`, `gt`, `quot`); action link populated from RSS `<link>` element as "Lees meer".
- `getBerichtById()` now reads from the live cache instead of the removed `SEED` constant; `/berichten` and `/berichten/:id` routes made async.
- `BerichtenSection` footer row now renders `item.action` as a "Lees meer →" anchor, matching the `NieuwsSection` pattern.
- Berichten section moved above Nieuws in `leftPanelSections.home` for all tenants in `tenants.json`.
- Regelcatalogus default active tab changed from `diensten` to `organisaties`.

### Caseworker Dashboard — Producten & Diensten Catalogus

- New "Producten & Diensten" section added to the Flevoland tenant home panel — publicly accessible without login.
- Backend service fetches the Provincie Flevoland SC4.0 product feed (`flevoland.nl/loket/loketoverview?sc40=true`) — XML parsed server-side with no additional dependency, 30-minute cache TTL.
- New `GET /v1/public/producten-diensten` endpoint; returns `id`, `title`, `description`, `url`, `audience`, `onlineAanvragen`, and `modified` per item.
- `ProductenDienstenCatalogus` component: expandable 2-column card grid styled after `RegelCatalogus`, with free-text search and audience filter (Alle / Ondernemer / Particulier).
- Cards show audience badges and an "Online aanvragen" badge where applicable; expanded card links directly to the product page on flevoland.nl.
- Stats row shows total visible product count and number of online-aanvraagbare items.
- Main content area overflow corrected from `overflow-hidden` to `overflow-y-auto` — all sections with long content lists are now fully scrollable.

### AI Assistant — SSE Streaming

- `POST /v1/mcp/chat` replaced with SSE streaming — `Content-Type: text/event-stream`, headers flushed immediately, `X-Accel-Buffering: no` set for Caddy; three event types: `status` (tool call starting), `delta` (text token), `done` (loop complete).
- `client.messages.stream()` used in place of `messages.create()`; text deltas emitted immediately on all rounds so the user sees tokens arrive in real time.
- Tool result payloads capped at 12,000 characters before being added to the messages array — prevents prompt-too-long errors on multi-round queries that return large Operaton JSON responses.
- Timeout raised to 240s for the SSE endpoint.
- `POST /v1/mcp/chat` excluded from audit log middleware alongside `GET /v1/admin/audit`.
- `AbortController` threaded through the streaming loop and tool execution: fires on client disconnect and on timeout.
- `businessApi.mcp.chatStream()` async generator in `api.ts` replaces the axios POST — refreshes Keycloak token first, then consumes the SSE `ReadableStream` line-by-line and yields typed `McpChatStreamEvent` objects.
- `McpChatSection`: in-progress assistant bubble updates token-by-token on `delta` events with a blinking cursor; status line above the typing dots shows the active tool name (e.g. `Calling deployment_list…`) between rounds; Clear chat aborts any in-flight stream; `AbortController` cancelled on unmount.

---

## v2.9.2 — Refactor (March 23, 2026)

### Regelcatalogus — tab order

Tab order changed to **Organisaties → Diensten → Regels → Concepten**. The `TABS` array in `RegelCatalogus.tsx` was reordered; no data or API changes.

### Caseworker Dashboard — component extraction

`CaseworkerDashboard.tsx` reduced from ~2 500 lines to a pure shell responsible for auth state, tenant config, navigation state, and layout only — no domain logic remains in the page file. All sections extracted to `src/components/CaseworkerDashboard/`:

- `NieuwsSection`, `BerichtenSection` — own their fetch lifecycle; `PRIORITY_STYLES` and `TYPE_LABELS` moved into `BerichtenSection`
- `ArchiefSection` — owns task history fetch, grouping logic, variable cache, and expand state
- `OnboardingArchiefSection` — role-gated to `hr-medewerker`; owns completed onboarding list fetch and `DecisionViewer` expand state
- `RipFase1WipSection`, `RipFase1GereedSection` — role-gated to `infra-projectteam`; each owns its own project list fetch and viewer expand state
- `GereedschapSection` — owns all three status API calls (eDOCS, Operaton, external); `PLATFORM_TOOLS` constant moved out of the page file
- `TakenSection` — owns full task queue lifecycle including list fetch, select, claim, `TaskFormViewer` integration, and `onCountChange` callback for the top nav badge
- `HrOnboardingSection`, `RipFase1Section` — each owns its started/error state, eliminating the last uses of shared `actionMessage` state
- `AuditSection` — handles both `audit-overzicht` and `audit-details` tabs via `activeTab` prop, owns paginated fetch and load-more state
- `ProfielSection` — consumes `useProfielData` hook; owns `employeeIdInput` for manual ID lookup fallback
- `RollenSection` — consumes `useProfielData` independently; derives onboarding roles and access level display
- `useProfielData` hook introduced in `src/hooks/useProfielData.ts` — shared by `ProfielSection` and `RollenSection`
- `formatDate` extracted to `src/utils/formatDate.ts` and shared across components

---

## v2.9.1 — Feature Release (March 21, 2026)

### Archive — Completed tasks

**Archief** section added to the Projecten tab. Completed tasks are fetched from the Operaton historic task API (`GET /history/task?finished=true`) via the new `GET /v1/task/history` backend endpoint. The endpoint is tenant-scoped via the `municipality` process variable and registered before `/:id` to prevent route shadowing.

`OperatonService.getCompletedTasks(tenantId)` fetches up to 200 completed tasks sorted by `endTime` descending.

In the frontend, tasks are grouped by `processDefinitionKey` — identical to the active task queue: mono uppercase group headers, groups sorted by most recent `endTime`. Each task card shows name, completion date, and assignee. Expanding a card loads historic process variables via the existing `historicVariables` endpoint; variables are cached per `processInstanceId`.

`businessApi.task.history()` added to `api.ts` with `HistoricTask` type from `@ronl/shared`.

---

## v2.9.0 — Feature Release (March 20, 2026)

### Caseworker Dashboard — Gereedschap

New **Gereedschap** top-nav page added as a platform-scoped tab — not tenant-configured, visible to all authenticated caseworkers regardless of organisation.

Eight tool cards: CPSV Editor, CPRMV API, TriplyDB, Linked Data Explorer, Operaton Cockpit, eDOCS, SAP, KMS. Each active tool opens in a new browser tab; placeholder tools (eDOCS, SAP, KMS) show an orange **Binnenkort** badge with no open button. Operaton Cockpit and SAP are only visible to users with the `admin` role.

Live status widgets:

| Tool | Source |
|---|---|
| Operaton Cockpit | `GET /v1/health` — existing health endpoint |
| eDOCS | `GET /v1/edocs/status` — stub/live/offline |
| CPRMV API, TriplyDB, LDE | `GET /v1/health/external` — server-side HEAD requests to avoid CORS |

`GET /v1/health/external` added to `health.routes.ts`. It performs parallel HEAD requests (5-second timeout) to `acc.cprmv.open-regels.nl`, `api.open-regels.triply.cc`, and `acc.linkeddata.open-regels.nl`, returning `{ status: "up"|"down", latency: number }` per service.

Adding a new tool requires a single entry in the `PLATFORM_TOOLS` constant in `GereedschapSection.tsx`. No other code changes are required.

`businessApi.externalStatus()` added to `api.ts`. `businessApi.health()` error handling hardened to extract dependency data from axios 503 responses.

---

## v2.8.2 — March 19, 2026

### Audit log — database persistence fixes

`persistAuditLog()` in `audit.service.ts` refactored to pass an explicit named-parameter object to pg-promise instead of spreading `AuditLogEntry`. The spread caused pg-promise to throw `Property 'resourceType' doesn't exist` for any field not referenced in the SQL template (specifically `azp` added in v2.8.1), silently suppressing all audit log writes to the database on ACC.

`ipAddress` port stripping now applied in the explicit object — Azure App Service appends the port to `req.ip`, which is invalid for PostgreSQL `inet` type. This error was masked by the spread error and is now also fixed.

---

## v2.8.1 — March 19, 2026

### Audit log — M2M tenant fallback

`persistAuditLog()` now falls back to the `azp` claim when `tenantId` is absent, preventing a NOT NULL violation on `tenant_id` for service account tokens. The fallback is applied only at the point of DB persistence — `req.user.tenantId` is unchanged.

`jwt.middleware.ts` reverted: `tenantId` is set exclusively from the `municipality` claim. The earlier `azp` fallback on `req.user` caused `tenantMiddleware` to pass M2M tokens through to tenant-scoped routes, returning empty data instead of `MISSING_TENANT`.

`azp?: string` added to `AuditLogEntry` in `audit.types.ts` and to `AuthContext` in `auth.types.ts`. `azp` populated on `req.auth` in `jwt.middleware.ts` and passed through `createAuditLog()` — eliminates type casts in `audit.middleware.ts`.

---

## v2.8.0 — March 19, 2026
 
### M2M API — Operaton access
 
New `/v1/m2m/*` route group in `m2m.routes.ts` applies `jwtMiddleware` only — no `tenantMiddleware`. M2M clients are system actors not scoped to a single organisation, so tenant isolation is intentionally absent.
 
The full Operaton surface is exposed: process (list, start, status, variables, historic-variables, history, decision-document, start-form, variable-hints, delete), task (list, get, variables, form-schema, claim, complete), and decision (evaluate, get).
 
A `M2M_ALLOWED_OPERATIONS` constant at the top of `m2m.routes.ts` acts as a curation gate — comment out any entry to disable that operation with no other code changes required.
 
Dedicated Operaton instance supported via `OPERATON_M2M_BASE_URL`, `OPERATON_M2M_USERNAME`, `OPERATON_M2M_PASSWORD` — falls back to the shared instance when unset. On ACC, the M2M routes point at `operaton-doc.open-regels.nl`.
 
See [Operaton MCP Client](operaton-mcp-client.md) for the full setup, curl verification steps, and curation instructions.
 
### OperatonService — new public methods and constructor
 
`getUserTasks()` parameters made optional — `tenantId` omitted returns an unfiltered task list; existing callers with `tenantId` are unaffected.
 
`getTaskVariables(taskId)` added: resolves `processInstanceId` via `getTask()`, returns flattened process variables.
 
`listProcessInstances(params?)`, `queryProcessHistory(body)`, and `getDecisionDefinition(key)` added as thin pass-throughs to Operaton with no tenant filter, intended for M2M callers.
 
`OperatonService` constructor updated to accept optional `baseUrl`, `username`, and `password` parameters — the existing singleton instantiation is unchanged.
 
### Keycloak — operaton-mcp-client
 
New confidential client `operaton-mcp-client` registered in the `ronl` realm: service accounts enabled, Client Credentials grant only, audience mapper targeting `ronl-business-api`. No `municipality` or `organisation_type` claims — M2M client has no tenant context by design.
 
### Audit log — M2M tenant fallback
 
`extractUser()` in `jwt.middleware.ts` falls back to the `azp` claim when `municipality` is absent, preventing a NOT NULL violation on `tenant_id` for service account tokens. M2M audit entries record `tenant_id` as the Keycloak client ID (e.g. `operaton-mcp-client`).
 
---

## v2.7.0 — March 14, 2026
 
### eDOCS Service — Live Mode
 
`EdocsService` ported to `packages/backend/src/services/edocs.service.ts`: session token caching via `POST /connect`, automatic re-authentication on 401/403, `ensureWorkspace`, `uploadDocument`, `getWorkspaceDocuments`, and `healthCheck`. When `EDOCS_STUB_MODE=true` (default) all methods return realistic fake responses — the stub is fully transparent to callers.
 
`ExternalTaskWorker` ported to `packages/backend/src/services/externalTaskWorker.service.ts`: long-polling Operaton's external task API on topics `rip-edocs-workspace` and `rip-edocs-document`. The worker starts inside the `app.listen()` callback and stops cleanly on `SIGTERM`/`SIGINT`.
 
`edocs.routes.ts` rewritten to delegate to `EdocsService` — all four endpoints (`/status`, `/workspaces/ensure`, `/documents`, `/workspaces/:id/documents`) are now backed by the service rather than hardcoded stub responses.
 
`config.ts` extended with an `edocs` block reading `EDOCS_BASE_URL`, `EDOCS_LIBRARY`, `EDOCS_USER_ID`, `EDOCS_PASSWORD`, and `EDOCS_STUB_MODE`. `utils/errors.ts` added with the `getErrorMessage()` helper.
 
### Copilot Studio — eDOCS OAuth Connection
 
Keycloak client `copilot-studio-edocs` registered in `ronl-realm`: confidential, service accounts enabled, Client Credentials grant only, audience mapper targeting `ronl-business-api`. The OAuth 2.0 connection was verified end-to-end on ACC.
 
See [Copilot Studio — eDOCS OAuth Integration](copilot-studio-edocs.md) for the full setup, curl verification steps and Live Mode switch.

---

### v2.6.0 — Feature Release (March 13, 2026)

**RIP Phase 1 — Process Bundle (Flevoland)** 🏗️

- `RipPhase1Process` BPMN deployed: 17-step process covering intake → eDOCS workspace → intake meeting → intake report → approval loop → PSU → PSU report → risk file → PDP → approval loop → end.
- `RipProjectTypeAssignment` DMN maps `department` + `projectType` to `candidateGroups` (`infra-projectteam`) and `assignedRoles` (`infra-medewerker`). Hit policy FIRST; structured for per-role granularity in future iterations.
- Seven task forms: `rip-intake`, `rip-intake-meeting`, `rip-intake-report`, `rip-psu-organize`, `rip-psu-execution`, `rip-risk-file`, `rip-approval` (reusable at both approval gateways).
- Three document templates bundled in deployment: `rip-intake-report.document` (Column 2), `rip-psu-report.document` (Column 3), `rip-pdp.document` (Column 4).
- eDOCS integration via Operaton external task pattern — LDE backend worker polls topics `rip-edocs-workspace` (writes `edocsWorkspaceId`) and `rip-edocs-document` (writes `edocsIntakeReportId`, `edocsPsuReportId`, `edocsPdpId`). Stub mode (`EDOCS_STUB_MODE=true`) active by default.
- `EmployeeRoleAssignment` DMN updated: all `infrastructuur` department rules prepend `infra-projectteam` to `candidateGroups` so onboarded infrastructure employees can claim RIP tasks without a separate configuration step.

**RIP Phase 1 — Caseworker Dashboard** 🏛️

- Projecten → **RIP Fase 1 starten**: role-gated to `infra-projectteam`; starts `RipPhase1Process` with a single button; success state directs to Taken.
- Projecten → **RIP Fase 1 WIP**: lists all active `RipPhase1Process` instances for the municipality, enriched with `projectNumber`, `projectName`, `edocsWorkspaceId`, and start date. Expands to three collapsible document sections (Intakeverslag, PSU-verslag, Voorlopige Ontwerpuitgangspunten); documents not yet produced show "Nog niet beschikbaar".
- Projecten → **RIP Fase 1 gereed**: identical layout to WIP; shows completed instances with completion date via `GET /v1/rip/phase1/completed`.
- Document rendering reuses the TipTap/ProseMirror zone renderer from `DecisionViewer` with zone key normalisation (`signoff`/`signOff`, `contactInfo`/`contactInformation`).

**Backend — RIP Phase 1 Endpoints** ⚙️

- `GET /v1/rip/phase1/active` — lists active `RipPhase1Process` instances for the caseworker's municipality.
- `GET /v1/rip/phase1/:instanceId/documents` — returns all three document templates from the deployment bundle plus current process variables in a single response; absent documents return `null`.
- `GET /v1/rip/phase1/completed` — lists completed `RipPhase1Process` instances enriched with `endTime`.
- All three endpoints apply municipality-based tenant isolation consistent with all other process routes.
- eDOCS endpoints: `GET /v1/edocs/status`, `POST /v1/edocs/workspaces/ensure`, `POST /v1/edocs/documents`, `GET /v1/edocs/workspaces/:id/documents`.

**Keycloak — Flevoland RIP Roles** 🔑

- `infra-projectteam` and `infra-medewerker` realm roles added to `ronl-realm.json`.
- `test-infra-flevoland` test user added with roles `caseworker`, `infra-projectteam`, `infra-medewerker` and attributes `municipality=flevoland`, `employeeId=EMP-FLV-001`.

**Caseworker Dashboard — UX** ✨

- Procesgegevens panel restyled to match RIP WIP document sections — bordered card with consistent ▲/▼ toggle.
- `roleResult` intermediate DMN variable excluded from Procesgegevens display.
- RIP WIP zone key normalisation fixes crash when expanding Intakeverslag.

**Session Expiry Warning** ⏱️

- `SessionExpiryWarning` component mounted in the caseworker dashboard — polls token expiry every 15 seconds and shows a modal when fewer than 2 minutes remain.
- Modal offers **Sessie verlengen** (forces `updateToken`) and **Uitloggen**; unsaved form data is preserved when extending.
- Axios request interceptor upgraded to proactively call `updateToken(30)` before every API request; forces re-login if the SSO session is gone.

---

### v2.5.1 — Enhancement (March 12, 2026)

**Caseworker Dashboard — Changelog Panel** 📋

- Changelog panel button added to the caseworker dashboard header, mirroring the button already present on the login page.
- Button positioned to the right of the authenticated user block for consistent right-side placement.
- Accessible without login — visible to unauthenticated visitors alongside the public sections.

**Nieuws — Government.nl RSS Feed** 📰

- Nieuws endpoint switched from the Rijksoverheid JSON API to the Government.nl RSS feed (`feeds.rijksoverheid.nl/nieuws.rss`).
- RSS parsed server-side with no additional dependency — `axios` `responseType: text` with regex-based item extraction.
- Source attribution updated to Government.nl; CDATA and plain-text description fields both handled correctly.
- 10-minute cache TTL retained; stale cache returned on feed unavailability to prevent blank UI.

---

### v2.5.0 — Feature Release (March 12, 2026)

**Caseworker Dashboard — Regelcatalogus** 🔍

- New public section "Regelcatalogus" added to the Home tab — accessible without caseworker login.
- **Diensten tab:** Public services from the RONL knowledge graph displayed as expandable cards with full description and URI link; clicking "Toon concepten" navigates to the Concepten tab pre-filtered by that service.
- **Organisaties tab:** Implementing organisations with logo (TriplyDB assets API), homepage, and linked services.
- **Concepten tab:** NL-SBB concepts searchable by label, filterable by service; each concept has a direct link to the `skos:exactMatch` URI.
- **Regels tab:** Implementation rules grouped by service; searchable by rule name and description; groups expand automatically when searching; description expandable per rule.

**Backend — Regelcatalogus Endpoint** ⚙️

- `GET /v1/public/regelcatalogus` — no authentication required; returns services, organisations, concepts, and rules in a single response.
- Five parallel SPARQL queries against the RONL TriplyDB endpoint: `PublicService`, `PublicOrganisation`, competent authority links, NL-SBB concept traversal, and `cpsv:Rule` implementations.
- Organisation logos resolved via TriplyDB assets API to versioned CDN URLs.
- 5-minute in-memory cache per data slice; stale cache returned on TriplyDB failure to prevent blank UI.
- `RONL_SPARQL_ENDPOINT` environment variable added for overriding the default endpoint per deployment.

---

### v2.4.1 — Feature Release (March 11, 2026)

**Multi-Tenant Architecture — Organisation Types** 🏛️

- Platform extended beyond municipalities: provinces and national government agencies now supported as first-class tenant categories.
- New `OrganisationType` union type: `municipality | province | national` — shared across frontend, backend, and Keycloak (`@ronl/shared`).
- `organisationType` JWT claim added to all tokens via Keycloak protocol mapper (`organisation_type` user attribute).
- `organisationType` propagated through `AuthenticatedUser`, `JWTPayload`, and BPMN process variables.
- `TenantConfig` gains `organisationType` (required) and `organisationCode` (optional, for CBS PV codes, OIN, etc.); `municipalityCode` made optional.
- `tenants.json` extended with Provincie Flevoland (`province`, `PV24`) and UWV (`national`) as reference tenants.
- Backend error messages generalised: "municipality mismatch" → "organisation mismatch".
- PostgreSQL `tenants` table gains `organisation_type` and `organisation_code` columns.
- Keycloak realm: `organisation_type` attribute and protocol mapper added; test users for `flevoland` and `uwv` added.

---

### v2.4.0 — Feature Release (March 11, 2026)

**HR Onboarding Process** 👤

- `HrOnboardingProcess` BPMN deployed: collect employee data → DMN role assignment → HR review → notify employee.
- `EmployeeRoleAssignment` DMN maps `department` + `jobFunction` to `assignedRoles`, `candidateGroups`, and `accessLevel`.
- All user tasks use `candidateGroups="hr-medewerker"` — claim-first workflow identical to Kapvergunning.
- Process started with empty variables; first task (Collect employee data) appears in the task queue immediately.
- `hr-medewerker` realm role added; `test-hr-denhaag` and `test-onboarded-denhaag` test users added for Den Haag.
- `employeeId` protocol mapper added to `ronl-business-api-dedicated` client scope — injects `employee_id` user attribute as `employeeId` JWT claim.

**IT Handover Document** 📄

- `hr-it-handover.document` authored and bundled in `HrOnboardingProcess` deployment.
- Document linked via `ronl:documentRef` on `Task_NotifyEmployee` in `HrOnboardingProcess.bpmn`.
- Template includes medewerkergegevens, toegangsspecificaties, and step-by-step Keycloak account creation instructions for IT.
- Bindings cover `employeeId`, `firstName`, `lastName`, `municipality`, `department`, `jobFunction`, `assignedRoles`, `candidateGroups`, `accessLevel`, `startDate`.

**Caseworker Dashboard — HR Sections** 🏛️

- **Persoonlijke info → Profiel:** JWT identity card + onboarding data auto-fetched via `employeeId` claim; manual input fallback when claim absent.
- **Persoonlijke info → Rollen & rechten:** Assigned roles from completed onboarding process with access level description card.
- **Persoonlijke info → Medewerker onboarden:** Role-gated to `hr-medewerker`; starts `HrOnboardingProcess` with a single button; success state directs to task queue.
- **Persoonlijke info → Afgeronde onboardingen:** Role-gated to `hr-medewerker`; lists all completed `HrOnboardingProcess` instances for the municipality with name, employee ID, and completion date; expand to render IT handover document via `DecisionViewer`.
- `GET /v1/hr/onboarding/profile` — returns flattened historic variables for a completed onboarding by `employeeId` + municipality.
- `GET /v1/hr/onboarding/completed` — returns list of all completed onboarding instances enriched with `employeeId`, `firstName`, `lastName`.

**Caseworker Dashboard — UX Fixes** ✨

- Header user block shows `preferred_username`, LoA badge, and all role badges dynamically — supports multiple roles.
- Unauthenticated navigation to any top-nav page now defaults to the first section in the left panel, showing the login prompt immediately without a second click.
- Afgeronde onboardingen access restricted to `hr-medewerker` role — regular caseworkers see access-denied message.

---

### v2.3.0 — Feature Release (March 9, 2026)

**Citizen Dashboard — Document Template Viewer** 📄

- `DecisionViewer` now fetches `GET /v1/process/:id/decision-document` in parallel with historic variables. When a `DocumentTemplate` is bundled in the Operaton deployment, it is rendered as styled HTML — TipTap/ProseMirror JSON blocks converted to React elements, `{{variableKey}}` placeholders substituted from historic process variables. The letter layout (letterhead + contact information side-by-side, body, closing, sign-off, optional annex) mirrors the Document Composer canvas.
- Falls back to the v2.2.0 form-js readonly schema for process instances deployed before document templates were introduced.

**Backend — Decision Document Endpoint** ⚙️

- `GET /v1/process/:id/decision-document` — reads the `ronl:documentRef` attribute from the BPMN `UserTask` element via the process definition XML, fetches the named `.document` resource from the Operaton deployment bundle, and returns `{ success: true, template: DocumentTemplate }`.
- Tenant isolation applied via `municipality` variable — same pattern as `historic-variables`.
- Returns 404 `DOCUMENT_NOT_FOUND` when no `ronl:documentRef` is present or the `.document` resource is absent from the deployment bundle.
- Route ordering in `process.routes.ts` corrected: literal `/history` route and instance-ID sub-routes registered before definition-key sub-routes.

**LDE — BPMN Document Linking** 🔗

- `BpmnCanvas` properties panel writes `ronl:documentRef="<templateId>"` into the BPMN XML when a document template is linked to a `UserTask`.
- The `ronl` namespace (`http://ronl.nl/schema/1.0`) is declared on the BPMN `definitions` element.
- The linked document template is bundled as a `.document` JSON file in the one-click deployment alongside BPMN and `.form` files.

### v2.2.0 — Feature Release (March 5, 2026)

**Citizen Dashboard — Dynamic Start Form** 🌳

- Kapvergunning form replaced by `@bpmn-io/form-js` viewer — schema fetched live from the deployed process via `GET /v1/process/:key/start-form`.
- Form renders with `applicantId` and `productType` pre-populated as hidden initial data.
- On submit, form variables are passed directly to `POST /v1/process/:key/start` — no hardcoded field mapping.
- Falls back gracefully when no form is deployed (404/415).

**Caseworker Dashboard — Dynamic Task Forms** 🏛️

- `CaseReviewForm` and `NotifyApplicantForm` replaced by a single `TaskFormViewer` component.
- Form schema fetched per task via `GET /v1/task/:id/form-schema` with tenant isolation.
- Process variables pre-populated into the form at import time — caseworker sees current DMN decisions immediately.
- FEEL conditional visibility on the `tree-felling-review` form hides override fields unless caseworker selects Wijzigen.
- Falls back to a generic "Taak voltooien" button when no form is deployed (`status === 'no-form'`).

**Citizen Dashboard — Decision Viewer** 📋

- Completed applications in **Mijn aanvragen** show a **Bekijk beslissing** toggle.
- `DecisionViewer` fetches final variable state via `GET /v1/process/:id/historic-variables`.
- Readonly form renders `status`, `permitDecision`, `finalMessage`, `replacementInfo`, and `dossierReference` — caseworker-only fields excluded.
- Historic variables available immediately after process completion — no polling required.

**Backend — Form Schema Endpoints** ⚙️

- `GET /v1/process/:key/start-form` — fetches deployed start form schema; returns 415 `UNSUPPORTED_FORM_TYPE` for legacy HTML `formKey` deployments.
- `GET /v1/task/:id/form-schema` — fetches deployed task form schema with tenant isolation; treats Operaton 400 (no `formRef` set) as 404 `FORM_NOT_FOUND`.
- `POST /api/dmns/process/deploy` — deploys BPMN + subprocess BPMNs + Camunda Forms in one multipart request.

### v2.1.0 — Feature Release (March 3, 2026)

**AWB Kapvergunning Process** 🌳

- Full two-layer AWB process implementation. `AwbShellProcess` manages the procedural framework (Awb phases 1–6): identity recording, receipt acknowledgement with `dossierReference` and statutory 8-week deadline (Awb 4:13), admissibility check via `AwbCompletenessCheck` DMN (Awb 2:3), and citizen notification confirmation.
- `TreeFellingPermitSubProcess` handles the substantive decision: both `TreeFellingDecision` and `ReplacementTreeDecision` DMNs are always evaluated before the caseworker review task, giving the caseworker full context.
- `Sub_ResolveDecision` applies overrides when `reviewAction = "change"`. `camunda:historyTimeToLive` set to 365 days (shell) and 180 days (subprocess).

**Caseworker Task Queue — Claim-First Workflow** 🏛️

- All user tasks (`Sub_CaseReview`, `Task_Phase6_Notify`, `Task_RequestMissingInfo`) now use `camunda:candidateGroups="caseworker"` instead of `camunda:assignee`.
- Tasks appear as **Openstaand** in the task queue and require an explicit claim before the action form is displayed.
- Removed dead `Task_ExtractCompleteness` scriptTask from `AwbShellProcess` (had no incoming or outgoing flows, was never executed).

**Backend — Tenant Variable Serialisation** ⚙️

- Tenant middleware now stores plain scalar values.
- Process start routes wrap with `inferType()` before forwarding to Operaton.
- Resolves `Must provide 'null' or String value for value of SerializableValue type 'Json'` 500 error on `AwbShellProcess` start.

---

### Frontend — v2.0.1 — Feature Release (February 27, 2026)

**Caseworker login** 🏢

Added a dedicated caseworker login path to the MijnOmgeving landing page. A slate-coloured "Inloggen als Medewerker" button, visually separated from the three citizen IdP options by a "MEDEWERKERS" section divider, initiates the new flow. `AuthCallback` uses `check-sso` instead of `login-required`, so caseworkers with an active Keycloak SSO session bypass the login screen on subsequent visits. When a new session is required, `keycloak.login({ loginHint: '__medewerker__' })` redirects to Keycloak, where the custom `login.ftl` theme detects the sentinel and renders an indigo "Inloggen als gemeentemedewerker" context banner with "Medewerker portaal" as the page title.

### Frontend — v2.0.0 — Major Release (February 2026)

**Frontend Redesign** 🎨

- New landing page with identity provider selection (DigiD / eHerkenning / eIDAS)
- Custom Keycloak theme matching MijnOmgeving design
- Blue gradient header with rounded modern inputs
- Multi-tenant theming with CSS custom properties for runtime theme switching
- Dutch language support throughout authentication flow
- Mobile-responsive design for all screen sizes

**Authentication Flow** 🔐

- Identity Provider selection before Keycloak authentication
- DigiD, eHerkenning, and eIDAS support (infrastructure ready)
- Seamless redirect flow with `idpHint` parameter
- Session storage for IDP selection persistence
- Enhanced error handling and user feedback

**Infrastructure** 🏗️

- Azure Static Web Apps deployment with SPA fallback routing
- Custom Keycloak theme deployment to VM
- Theme volume mounting for ACC and PROD environments
- Version-controlled deployment configurations
- Manual deployment process for VM-hosted services

---

### Frontend — v1.5.0 — Feature Release (February 2026)

**Multi-Tenant Support** 🏛️

- Four municipalities supported: Utrecht, Amsterdam, Rotterdam, Den Haag
- Municipality-specific theming with custom colours and logos
- Tenant configuration via JSON for runtime theme switching
- Municipality claim in JWT tokens for backend tenant isolation
- Test users for each municipality with proper attributes

**Zorgtoeslag Calculator** 💰

- DMN-based zorgtoeslag (healthcare allowance) calculation
- Integration with Operaton BPMN/DMN engine
- Business rules evaluation via REST API
- Result display with matched rules and annotations
- Support for multiple requirement checks and income thresholds

**Security & Compliance** 🔒

- JWT audience validation for API security
- Role-based access control (citizen, caseworker, admin)
- Assurance level (LoA) claims for DigiD compliance
- Audit logging with 7-year retention
- BIO (Baseline Information Security) compliance ready

---

### Backend / Frontend — v1.0.0 — Initial Release (January–February 2026)

**Status:** Production  
**Released:** February 2026

**Backend Core**

- Secure Business API Layer for Dutch municipality government services
- OIDC Authorization Code Flow + PKCE via Keycloak 23
- Multi-tenant isolation for Utrecht, Amsterdam, Rotterdam, Den Haag
- JWT validation with JWKS caching (Redis)
- Zorgtoeslag calculation via Operaton BPMN/DMN
- Compliance-grade audit logging (PostgreSQL, 7-year retention)
- Rate limiting per IP and per tenant
- Helmet security headers (CSP, HSTS)
- Versioned REST API (`/v1/*`) following Dutch API Design Rules
- Deprecated `/api/*` routes with `Deprecation` headers

**Frontend Core** 🏗️

- Monorepo structure with frontend, backend, and shared packages
- React 18 + TypeScript frontend with Vite build
- Express + TypeScript backend with PostgreSQL
- Keycloak 23.0 for authentication and authorisation
- Operaton integration for BPMN/DMN execution

**Deployment** 🚀

- Azure Static Web Apps for frontend (ACC + PROD)
- Azure App Service for backend API
- VM-hosted Keycloak with separate ACC/PROD instances
- Caddy reverse proxy for SSL termination
- GitHub Actions for automated deployments
- Multi-tenant frontend theming via CSS custom properties
- Dynamic `tenants.json` configuration (no rebuild needed for theme changes)

**Supported municipalities**

Utrecht, Amsterdam, Rotterdam, Den Haag — each with isolated data, custom theme, role-based access, and dedicated audit logs.

**Technology versions**

| Component  | Version |
| ---------- | ------- |
| Node.js    | 20      |
| React      | 18      |
| TypeScript | 5.3     |
| Keycloak   | 23      |
| Express    | 4.18    |
| Vite       | Latest  |
| Caddy      | 2       |
| PostgreSQL | 16      |

---

## Roadmap

### Completed

| Feature                                                  | Version |
| -------------------------------------------------------- | ------- |
| Monorepo core architecture                               | v1.0.0  |
| Multi-tenant municipality support                        | v1.5.0  |
| Zorgtoeslag DMN calculator                               | v1.5.0  |
| IDP selection landing page                               | v2.0.0  |
| Custom Keycloak MijnOmgeving theme                       | v2.0.0  |
| DigiD / eHerkenning / eIDAS infrastructure               | v2.0.0  |
| Caseworker login with SSO session reuse                  | v2.0.1  |
| CI/CD Vite environment configuration                     | v2.0.2  |
| AWB Kapvergunning process (AwbShellProcess + subprocess) | v2.1.0  |
| Caseworker claim-first task queue                        | v2.1.0  |
| BPMN design criteria reference documentation             | v2.1.0  |
| Dynamic Camunda Forms — citizen start form               | v2.2.0  |
| Dynamic Camunda Forms — caseworker task forms            | v2.2.0  |
| Decision Viewer — citizen-facing historic variables      | v2.2.0  |
| Decision Document Viewer — DocumentTemplate rendering    | v2.3.0  |
| Backend decision-document endpoint                       | v2.3.0  |
| LDE BPMN document linking (`ronl:documentRef`)           | v2.3.0  |
| HR Onboarding Process (BPMN + DMN)                       | v2.4.0  |
| IT Handover Document template                            | v2.4.0  |
| Caseworker Dashboard — HR sections                       | v2.4.0  |
| Multi-tenant organisation types (province, national)     | v2.4.1  |
| `OrganisationType` claim in JWT                          | v2.4.1  |
| Caseworker Dashboard — Regelcatalogus                    | v2.5.0  |
| Backend Regelcatalogus endpoint (SPARQL + cache)         | v2.5.0  |
| Changelog Panel in caseworker dashboard header           | v2.5.1  |
| Nieuws — Government.nl RSS feed                          | v2.5.1  |
| RIP Phase 1 process bundle (Flevoland)                   | v2.6.0  |
| eDOCS integration — external task worker + stub mode     | v2.6.0  |
| RIP Fase 1 starten / WIP / gereed dashboard sections     | v2.6.0  |
| `infra-projectteam` and `infra-medewerker` realm roles   | v2.6.0  |
| Session expiry warning modal + proactive token refresh   | v2.6.0  |
| Audit log — database persistence (`audit_logs` table)    | v2.7.1  |
| Audit log tab in caseworker dashboard                    | v2.7.1  |
| Commercial organisation type + cross-tenant processing   | v2.7.3  |
| M2M API — `/v1/m2m/*` route group                        | v2.8.0  |
| `operaton-mcp-client` Keycloak client                    | v2.8.0  |
| Audit log — database persistence fixes                   | v2.8.2  |
| Gereedschap platform tools hub                           | v2.9.0  |
| Archief — completed task history                         | v2.9.1  |
| CaseworkerDashboard.tsx component extraction             | v2.9.2  |
| Berichten — live Provincie Flevoland RSS feed            | v2.9.3  |
| Producten & Diensten Catalogus (Flevoland)               | v2.9.3  |
| AI Assistant — SSE streaming + TriplyDB Knowledge Graph  | v2.9.3  |
| AI Assistant — Multi-Source MCP Registry (McpRegistry)   | v2.9.4  |
| TriplyDbMcpProvider + Knowledge Graph tools              | v2.9.4  |
| Source selector UI + Markdown rendering in chat bubbles  | v2.9.4  |
| IOU tab — GitLab integration (Flevoland)                 | v2.9.5  |
| `GET /v1/public/use-cases`, `POST /v1/public/feedback`   | v2.9.5  |
| IOU form UX — step badges, add/remove, file attachments  | v2.9.6  |
| `POST /v1/public/upload-file`                            | v2.9.6  |
| CPRMV Legislation Provider                               | v2.9.7  |
| LDE Process Library Provider                             | v2.9.7  |
| LLM Provider Architecture (LlmRegistry, OpenAI support)  | v2.9.7  |
| Procesbibliotheek section                                | v2.9.7  |
| V2 caseworker dashboard (3-mode shell, ⌘K, dock)         | v3.0.0  |
| Section gating (`requiredRoles`/`requiredOrgTypes`)      | v3.0.0  |
| `SectionErrorBoundary` per-section crash isolation       | v3.0.0  |
| DvTP consent flow (`DvtpToestemmingGevenProcess`)        | v3.0.1  |
| `dvtp` tenant feature flag                               | v3.0.1  |
| Management Capacity Claim process + 9 realm roles        | v3.0.2  |
| `/v1/hr-capacity/*` route group                          | v3.0.2  |
| Nieuws RSS feed migration → revert                       | v3.0.x  |
| V1 dashboard retired; V2 is the default route            | v3.0.x  |
| PROD brought to ACC parity (cutover)                     | v3.0.7  |
| RIP phase endpoints generalised off R2.1                 | v2026.09.0 |
| Phase progression: finishing a phase readies the next    | v2026.09.0 |
| RIP ladder complete — twelve of twelve deelprocessen      | v2026.09.3 |
| 80% per-file branch floor across all five workspaces     | v2026.09.2 |
| [Phase swimlanes derived from deployed BPMN](#v2026094-swimlanes-derived-from-deployed-bpmn-september-2026) | v2026.09.4 |
| Per-file branch floor enforced in CI, in all five runner configs | v2026.09.6 |
| Build provenance in the changelog panel and the public-site footer | v2026.09.6 |
| CI alignment closed — `acc` and `main` carry the same rules | v2026.09.7 |
| ValidSign callbacks accepted under `Basic` and `Bearer`  | v2026.09.8 |
| A new R2.1 project is named at start                     | v2026.09.8 |
| The install is checked against the lockfile before every push | v2026.09.8 |
| Public process library shows every deployed process      | v2026.09.9 |
| Build checks required on `acc`, filtered in a `changes` job | v2026.09.9 |
| Package-manager cooldown (`.npmrc`) and a pinned runner image | v2026.09.9 |
| Production promotion is one ordered run, backend first | v2026.09.10 |
| The backend deploys from CI over OIDC, installing from the lockfile | v2026.09.10 |
| A preview is opt-in, and can reach the acceptance backend | v2026.09.10 |
| Input and output concepts told apart on the public site | v2026.09.11 |
| [OpenAPI description published at `/v1/openapi.json`, held to the served routes by a test](../reference/api-specification.md) | v2026.09.12 |
| [Tenant access decided in one place, failing closed (`403 TENANT_MISMATCH`)](../features/authentication-iam.md#tenancy) | v2026.09.12 |
| An SBOM per release, and a daily dependency audit of `acc` and `main` | v2026.09.12 |
| [Entra ID sign-in for Provincie Flevoland, brokered by Keycloak](deployment/entra-id.md) | v2026.09.13 |
| [A swimlane task shows every document it carries](../user-guide/infra-board.md) | v2026.09.13 |
| The E2E fixture bundle deploys with one command | v2026.09.13 |
| [The Caseworker's Taken inbox shows where a task stands in its process — Awb stepper, steps per role, swimlane](../user-guide/caseworker.md) | v2026.09.14 |
| [Every operation documented, and every documented operation checked against a real response](../reference/api-specification.md) | v2026.09.14 |
| `/v1/m2m` restricted to allow-listed clients | v2026.09.14 |
| Link-preview cards per environment; acceptance kept out of search engines | v2026.09.14 |
| Every file at 85% branches or above, five points over the floor | v2026.09.15 |
| [Every error answered as RFC 9457 problem details; the problem-details rules gate](../features/api-design.md) | v2026.10.0 |
| [Besluitvorming onder gedelegeerde bevoegdheid — dashboard start, Lopende and Afgeronde besluiten](../user-guide/caseworker.md) | v2026.10.0 |
| [ValidSign signing in every task view, signing state per task](validsign-signing.md) | v2026.10.0 |
| [A process declares its own phases (`ronl:phases`)](../reference/bpmn-design-criteria.md) | v2026.10.0 |
| `/v1/m2m` on the main engine; history by `POST`; access labels refused | v2026.10.0 |
| [Citizen services derived from a registry and the deployments, enforced at start](../features/processes.md#citizen-services) | v2026.10.1 |
| [A landing page per single-board organisation at `/<id>`, with its own link preview](../user-guide/getting-started.md) | v2026.10.1 |
| [Gemeente Heusden and the Heusdenpas](../user-guide/citizen-portal.md) | v2026.10.1 |
| [People act in eDOCS as themselves; the assistant's eDOCS tools act as the caseworker](testing/edocs-live-testing.md) | v2026.10.1 |
| Background archiving records "namens" the employee | v2026.10.1 |
| [A board opens with the Flevoland account, and a refused board is explained](deployment/entra-id.md) | v2026.10.1 |
| Lockfile review required on `acc` | v2026.10.1 |
| [One process view for every dashboard — legend, marks and gateway shapes shared by the Caseworker and the Infra-board](frontend-development.md#the-process-view) | v2026.10.3 |
| [The Infra-board portfolio keeps projects waiting between phases](../user-guide/infra-board.md) | v2026.10.3 |
| [An offline assistant source is shown as offline; the assistant runs in the E2E suite on a stub model](mcp-ai-assistant.md) | v2026.10.4 |
| [Flevoland's palette for the Flevoland tenant, through shared tokens](../reference/municipality-themes.md) | v2026.11.0 |
| [Accessibility scans with axe-core on every page type](testing/e2e.md) | v2026.11.0 |
| [The process engine's REST API requires a login; reading and evaluating the rules stays public](deployment/operaton.md) | v2026.11.1 |
| [The Linked Data Explorer and the ttl-editor sign in through the RONL Keycloak: the `lde-author` role and their clients, by script](../reference/keycloak-realm.md) | v2026.11.2 |
| [Proces starten: a caseworker starts any process whose model names a group they hold (candidate starter groups), enforced at start](../features/processes.md#who-may-start-it) | v2026.11.3 |
| [A section for residents, with its own DigiD login, on a single-board landing page — first for Caribisch Nederland](../user-guide/getting-started.md#voor-inwoners) | v2026.11.3 |
| [The sign-in client accepts only its own redirect addresses, and PKCE is required](../reference/keycloak-realm.md#client-ronl-business-api) | v2026.11.5 |
| [BRP lookups by role or own record, with a `bsn` claim](../reference/brp-api-endpoints.md#authentication) | v2026.11.5 |
| [Citizens start only the processes the registry offers](../features/processes.md#citizen-services) | v2026.11.5 |
| [Infra-board tasks link their B and B+ documents from the eDOCS projectmap, and completion waits for them (`422 LINKED_DOCUMENT_MISSING`)](../user-guide/infra-board.md#documents-at-a-task) | v2026.11.6 |
| [The Woo-dashboard opens with the Flevoland account (`IOU_WOO`)](deployment/entra-id.md) | v2026.11.6 |
| [The backend deploys only from CI; the break-glass deploy scripts are retired](deployment/backend.md) | v2026.11.6 |
| [Node 24, so npm enforces the 14-day cooldown on every workstation, with a daily proof that it refuses](cicd.md#the-package-manager-cooldown) | v2026.11.7 |
| [A new direct dependency needs a register entry, and no lockfile version younger than 14 days merges](cicd.md#lockfile-review-what-a-lockfile-change-contains) | v2026.11.7 |
| [The backend and frontend published as container images on GHCR, with an SBOM and a signed provenance attestation](deployment/container-images.md) | v2026.12.2 |
| [One frontend build for every environment: the addresses come from `config.js` at start-up](deployment/frontend.md#runtime-configuration-configjs) | v2026.12.2 |
| [Pull requests into `acc` gated on the frontend's E2E suite, on a stack started on the runner](cicd.md#e2e-the-frontend-suite-on-every-pull-request-into-acc) | v2026.12.2 |
| [The public site and the catalogue API show the versions of a service's rules](../user-guide/public-site.md#versions-of-a-services-rules) | v2026.12.3 |
| [A project chooses its eDOCS case folder at the start of R2.1, from a versioned template Infra maintains](../user-guide/infra-board.md#the-case-folder-template) | v2026.12.4 |
| [The backend accepts only access tokens as bearer tokens](../features/authentication-iam.md#validating-a-token) | v2026.12.4 |
| [ACC Keycloak deployed by a pull-model reconciler on its own VM, with a gated admin console](deployment/keycloak.md) | v2026.12.4 |
| [ACC has its own Operaton engine, deployed by a reconciler; each environment links to its own engine](deployment/operaton.md) | v2026.12.5 |
| [The dependency gate checks the origin and hash of every npm package](cicd.md#lockfile-review-what-a-lockfile-change-contains) | v2026.12.5 |

!!! note "This table has a gap"
    Rows run from v1.0.0 to v3.0.7 and then jump to the September 2026 entries
    above. The CalVer releases in between — roughly v2026.07 through v2026.08.36
    — shipped without their roadmap-level items being recorded here. The
    [Changelog](#changelog) above is complete for that period; this table is not,
    and backfilling it accurately means re-reading forty-odd releases rather than
    guessing, so it is left visible rather than quietly patched.

---

### Planned

**Phase 2 — Identity Provider Activation (2026 Q2)**

Live DigiD integration with BSN-based citizen authentication. eHerkenning activation for business users. eIDAS support for EU residents. Full SAML federation with Dutch government identity infrastructure.

**Phase 3 — Extended Business Rules (2026 Q2–Q3)**

Additional DMN-based benefit calculations beyond zorgtoeslag. Parameterised rule sets loaded from TriplyDB. Integration with CPSV Editor published service definitions. Case management workflow with caseworker assignment and review.

**Phase 4 — BRP Integration (2026 Q3)**

Real-time citizen data retrieval from BRP (Basisregistratie Personen). Pre-populated forms using authenticated citizen profile. Timeline navigation for historische persoonsgegevens.

**Phase 5 — Audit & Compliance Dashboard (2026 Q4)**

Real-time audit log viewer for municipality administrators. Compliance reporting against BIO baseline. DPIA (Data Protection Impact Assessment) evidence export. Role-based access management UI.
