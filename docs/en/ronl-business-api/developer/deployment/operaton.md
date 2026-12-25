---
component: RONL Business API
---

# Operaton Deployment (VM)

Operaton is the BPMN/DMN execution engine. **Each tier has its own engine** ([#547](https://github.com/open-regels/ronl-business-api/issues/547)): what is deployed or started on ACC does not land in production's engine.

| | ACC — `acc.operaton.open-regels.nl` | PROD — `operaton.open-regels.nl` |
|---|---|---|
| VM | `vm-cprmv-acc`, next to ACC CPRMV and ACC Keycloak, behind CPRMV's Caddy | the production VM, behind its own [Caddy](caddy.md) |
| Engine | Operaton 2.1.5, pinned by digest | Operaton 1.0.0, pinned by digest |
| Database | PostgreSQL 16, its own container | H2, on a volume |
| Configuration | `deployment/operaton-acc/` | `deployment/vm/operaton/` |
| Deployed by | a reconciler on the VM, from what is merged into `acc` | hand |

The engine's REST API **requires a login** on both. Reading the rules and evaluating a decision stay public; everything else — cases, tasks, history, deploying — needs credentials of the caller's own ([#415](https://github.com/open-regels/ronl-business-api/issues/415)).

Production's engine is not upgraded further: moving it to a hosted engine is [#610](https://github.com/open-regels/ronl-business-api/issues/610), which replaces the upgrade once planned in [#423](https://github.com/open-regels/ronl-business-api/issues/423).

---

## Repository structure

```
deployment/operaton-acc/        # ACC, on vm-cprmv-acc
├── compose.yml                 # The engine and its PostgreSQL: the release
├── .env.example                # Two passwords, placed by vm/secrets.sh
├── operaton-acc.caddy          # The public site, for CPRMV's Caddy
├── reconciler/                 # reconcile.sh, its systemd timer, install.sh, bats tests
├── vm/                         # secrets.sh, accounts.sh, site.sh: the steps on the VM
├── owner.sh                    # The owner's script: passwords, switching ACC's backends
├── test/                       # compose and workflow tests, the site harness, bats tests
└── README.md                   # The runbook
deployment/vm/operaton/         # PROD, on the production VM
├── README.md                 # What is configured, the accounts, and the rollout runbook
├── prod/docker-compose.yml   # The engine as it runs on the VM
├── provision-accounts.sh     # Creates the service accounts and the read-only account
└── test/                     # A harness running the same engine and proxy locally
    ├── docker-compose.yml
    ├── Caddyfile
    ├── check-engine.sh       # 22 checks on the engine's permissions
    ├── check-allowlist.sh    # 57 checks on the proxy's public paths
    └── fixtures/             # One case process and one public decision
deployment/vm/caddy/
└── operaton-engine-rest.caddy  # The proxy rules for production's REST API
```

The production VM's copy is kept in step by hand: that VM is not under action control yet ([#196](https://github.com/open-regels/ronl-business-api/issues/196)). The engine's `.env` stays out of the repository through the `deployment/vm/**/.env` ignore rule.

---

## ACC: deployed by a reconciler

ACC's engine is deployed the way ACC Keycloak is (see [Keycloak deployment](keycloak.md#acc-deployed-by-a-reconciler)): a change to it is a merged pull request.

**The engine.** Operaton 2.1.5 on PostgreSQL 16, both pinned by digest, with authentication and authorization on from the first start. Both containers have memory limits, and the engine a CPU limit, because it shares the VM with ACC CPRMV and ACC Keycloak. The engine started empty: no cases or history were moved from the old shared engine; the Linked Data Explorer's ACC backend fills it with its E2E fixture bundle, all twelve RIP phases included.

**The reconciler.** A systemd timer runs it every 2 minutes as the user `operaton-acc`. It fetches `acc` from GitHub (nothing connects in) and deploys when the **release** — the content of `compose.yml` — changed; any other merge changes nothing on the VM.

- Each deploy dumps the database first, into `/opt/operaton-acc/backups/` (the newest five kept); without a dump nothing is deployed.
- The check after a deploy: both containers healthy, and the engine answering `401` without a login.
- A failed deploy puts the previous release back only when the Operaton image is identical and PostgreSQL keeps its major version; after any other image change it restores nothing and writes the hold file. A failed release is not tried again: the fix is a new commit, or a `retry`.
- It never starts a lower Operaton version, or a lower PostgreSQL major, on a database a newer one has used.
- Every run asks the engine for its version without a login. An engine that answers without one is stopped, also while the hold file exists.
- It never touches the site, Caddy, CPRMV or Keycloak, and never removes the database.

**The public site.** `operaton-acc.caddy` keeps the rule paths open — reading process, decision and decision-requirements definitions and deployments, and evaluating a decision — by forwarding them as the read-only account `publicReader`, so published links to rules keep working. Everything else needs the caller's own login. The rules for who sees what are the same as production's, and the harness holds the two site files equal.

**Status and checks.** The reconciler publishes its state at `https://acc.operaton.open-regels.nl/deploy-status.json`. `operaton-acc-site.yml` tests the reconciler and validates the site file with CPRMV's Caddy; `operaton-acc-status.yml` reads the status daily at 06:29 UTC and opens an issue when a deploy failed, the reconciler stopped, or the engine may be running without a login (see [CI/CD](../cicd.md)).

**Setting it up.** Three scripts under `vm/` — `secrets.sh` (the passwords), `accounts.sh` (the accounts) and `site.sh` (the site) — run on the VM through Azure, so no SSH is needed. `owner.sh` is the owner's script on their own machine: it generates the passwords, sends the VM steps, checks a login per account from outside, and switches the RBA or LDE backend on ACC to the engine or back. It prints no password. The accounts are `demo` for operators and scripts, a service account per ACC backend (`rbaBackendAcc`, `ldeBackendAcc`) and `publicReader`; the engine has no login lock ([#425](https://github.com/open-regels/ronl-business-api/issues/425)), so every password is long and generated.

The step-by-step runbook is `deployment/operaton-acc/README.md`.

---

## PROD: the engine

`prod/docker-compose.yml` names the image **`operaton/operaton:1.0.0`** — the version the VM runs — pinned by digest, `operaton/operaton:1.0.0@sha256:74659f07…`, so a re-pull cannot move it. The engine stores its data in H2 on a volume, and `JAVA_OPTS` switches on three settings:

| Setting | Effect |
|---|---|
| `-Doperaton.bpm.run.auth.enabled=true` | The REST API answers `401` without credentials (basic auth) |
| `-Doperaton.bpm.authorization.enabled=true` | The engine checks each account's permissions |
| `-Doperaton.bpm.run.cors.enabled=false` | The engine sends no CORS headers; the proxy answers CORS for the public paths only |

The tenant check stays on, its default: decisions are deployed without a tenant, so a tenant-scoped process can still reach them.

---

## PROD: accounts

`provision-accounts.sh` creates the accounts, idempotently: it adds only what is missing and never changes an existing password. It needs only POSIX `sh` and `curl`, and takes everything from the environment, so nothing secret or personal is in the file.

- **A service account per backend and tier**, in the engine's `operaton-admin` group. The RONL Business API and the Linked Data Explorer each call the engine as their own account.
- **Existing users** are added to `operaton-admin` by ID, given at run time.
- **`publicReader`**, a read-only account: `READ` on process, decision and decision-requirements definitions and on deployments, plus `CREATE_INSTANCE` on decision definitions, which is what evaluating a decision needs. It sees no cases and changes nothing.

Account IDs are camelCase because Operaton rejects dashes in them.

---

## PROD: what is public

The proxy rules in `operaton-engine-rest.caddy` decide what reaches the engine without credentials:

- **Reading the rules** — process, decision and decision-requirements definitions and their XML, deployments and their resources — and **evaluating a decision** are forwarded as `publicReader` when the request carries no credentials. Sub-resources that return instance data, such as statistics, are not public.
- **Every other request** is forwarded unchanged, so the engine answers `401` unless the caller sends its own credentials. A caller's own credentials are never replaced.
- **CORS** — `Access-Control-Allow-Origin: *`, without credentials — only on the public paths. The proxy removes any CORS header the engine sends, so a browser never sees the header twice.

See [Caddy](caddy.md#operaton) for how the rules are loaded.

---

## Integration with the Business API

The backend connects to its tier's engine with:

```bash
OPERATON_BASE_URL=<the engine's engine-rest URL>   # ACC: https://acc.operaton.open-regels.nl/engine-rest
OPERATON_USERNAME=<the backend's service account>
OPERATON_PASSWORD=<its password>
OPERATON_TIMEOUT=30000
```

On ACC and PROD `validateConfig` refuses to start without `OPERATON_USERNAME` and `OPERATON_PASSWORD`, so a missing credential stops the deploy instead of failing later in the background. Every engine call carries them: `OperatonService` (`packages/backend/src/services/operaton.service.ts`), the external-task worker, and the assistant's Operaton tools. Every value the service places in an engine URL path goes through `engineSegment()` (`packages/backend/src/utils/engine-segment.ts`), which encodes it and refuses `.` and `..`, because the backend's account has administrative rights.

The frontend links to its tier's engine too: the *Operaton Cockpit* card under Gereedschap opens `operatonUrl` from `config.js` (`OPERATON_URL` in the container image) — see [Frontend deployment](frontend.md#runtime-configuration-configjs).

---

## Deploying process models

Deploying is not public. Process and decision bundles are deployed from the Linked Data Explorer, which calls the engine as its own service account, or by an operator with an `operaton-admin` account.

**Each engine is deployed to separately.** A process model, form or decision deployed on ACC is not on production: deploy it to production's engine through production's Linked Data Explorer, before the promotion that needs it (the repository's promotion guide, `docs/promote-ACC-to-PROD.md` §4.4). What was on the shared engine before the split, the twelve RIP process models among them, is still on production's.

The E2E suite starts real process instances and completes real tasks, so it refuses to run against production unless `CONFIRM_PROD=1` is set.

---

## Changing the engine

**ACC:** change `deployment/operaton-acc/compose.yml` in a pull request into `acc`; the reconciler deploys it within minutes, and the engine restarts. An Operaton or PostgreSQL upgrade follows the runbook's *Upgrading* section; Renovate leaves Operaton's major and minor updates there alone. A change to the site, `security.txt` or the reconciler is merged first and then put on the VM with `vm/site.sh` or `install.sh`.

**PROD:**

1. Make the change in `deployment/vm/operaton/` and prove it with the harness in `test/` (`check-engine.sh`, `check-allowlist.sh`), which runs the same engine version and proxy.
2. Apply it on the VM by hand, following the README's runbook.
3. Check from outside, without credentials, that case data answers `401` and the rules still answer.
