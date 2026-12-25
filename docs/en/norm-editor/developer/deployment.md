---
component: Norm Editor
---

# Deployment

The Norm Editor runs locally with Docker Compose and in Azure on **Azure Container Apps**
behind an **Azure Application Gateway**. `deploy.sh` provisions the infrastructure with
**Bicep**; the GitHub Actions workflows of `open-regels/norm-editor` build the images and roll
them out. Two environments run it:

| Environment | Address | Runs |
|---|---|---|
| Acceptance | `https://acc.norm-editor.open-regels.nl` | The head of `acc`, after each push |
| Production | `https://norm-editor.open-regels.nl` | The `acc` commit last promoted to `main` |

---

## Local: Docker Compose

`docker compose up --build` brings up nginx, the web frontend, the backend, and the two
Python services (`nlp-api` and `rdf-api`) on a single host, reachable at `http://localhost`.
nginx (using `nginx/default.conf`) on port 80 is the entry point; the backend and the Python
services also publish their ports for debugging. Compose mounts `./nlp_api/API_NLP/models` at
`/mnt/models` into `nlp-api` and `backend` — the model files are not in the repository. This is
the setup described in [Local Development](local-development.md).

---

## Production: Azure Container Apps

```mermaid
graph TB
    Internet([Internet])
    APPGW[Application Gateway<br/>Standard_v2 · public IP<br/>:443 TLS · :80 → redirect to HTTPS]

    subgraph VNet["VNet 10.0.0.0/16"]
        subgraph appgw["appgw-subnet 10.0.0.0/24"]
            APPGW
        end
        subgraph aca["aca-subnet 10.0.2.0/23 — internal"]
            WEBAPP["web Container App<br/>nginx :80 + Vue 3 SPA :8080"]
            BACKEND[backend]
            NLP[nlp-api]
            RDF[rdf-api]
        end
    end

    SHARE[(Azure Files<br/>nlp-models)]

    Internet -->|HTTPS| APPGW
    APPGW -->|HTTP · Host = web FQDN| WEBAPP
    WEBAPP --> BACKEND
    WEBAPP --> NLP
    WEBAPP --> RDF
    SHARE -.->|/mnt/models| NLP
    SHARE -.->|/mnt/models| BACKEND

    style APPGW fill:#4a90e2,color:#fff
    style WEBAPP fill:#50c878
```

Key properties of the production topology:

- The **Container Apps Environment is internal-only**. None of the services are reachable from
  the internet directly.
- The **only** app with external ACA ingress is `web`, which runs an **nginx sidecar** in
  front of the static SPA build. The backend, nlp-api and rdf-api are internal only.
- The **Application Gateway** holds the public IP. Its port 443 listener terminates TLS with
  the certificate you supply; its port 80 listener answers with a permanent redirect to HTTPS,
  keeping path and query string. Traffic to the ACA internal load balancer travels over HTTP,
  with the `Host` header set to the `web` app's FQDN.
- In Azure, nginx uses `nginx/aca.conf`. At container start, `nginx/docker-entrypoint.sh`
  reads the runtime nameserver and the `ACA_DOMAIN` environment variable and substitutes them
  into the config; upstreams are resolved at request time via a variable, because ACA internal
  DNS is only available then.
- Every app runs one to three replicas. `backend`, `nlp-api` and `rdf-api` have a liveness
  probe on their `/health` route.

---

## Resources created by `deploy.sh`

`deploy.sh` runs a **subscription-scope** deployment (`az deployment sub create`) of
`infra/main.bicep`. That template creates two resource groups and deploys three modules into
them:

| Resource group | Name | Module |
|---|---|---|
| Environment | `{name}-{environment}-rg` (default `regels-acceptance-rg`) | `resources.bicep` — the application |
| General | `{name}-general-rg` (default `regels-general-rg`) | `container.bicep` — registry access; `dns.bicep` — the DNS zone |

`{name}` is `APP_NAME` and `{environment}` is `ENVIRONMENT` (see
[Environment Variables](../reference/environment-variables.md#deployment-deploysh-variables)).
Several environments share the general group, and with it the DNS zone.

| Resource | Group | Purpose |
|---|---|---|
| Virtual Network `{name}-vnet` | Environment | `appgw-subnet` (/24) and `aca-subnet` (/23, delegated to Container Apps) |
| NSG `{name}-nsg-appgw` | Environment | Allows gateway management, the Azure load balancer, and inbound HTTP (80) and HTTPS (443) |
| Public IP `{name}-appgw-pip` | Environment | Static Standard IP on the gateway |
| Application Gateway `{name}-appgw` (Standard_v2, capacity 2) | Environment | Public entry point; TLS termination and the HTTP → HTTPS redirect |
| Container Apps Environment `{name}-private-env` | Environment | Internal-only |
| Container App `web` | Environment | nginx + Vue 3 SPA — the only externally-reachable app |
| Container Apps `backend`, `nlp-api`, `rdf-api` | Environment | Internal only |
| Storage account with file share `nlp-models` (5 GiB) | Environment | The NLP models; see [The NLP model share](#the-nlp-model-share) |
| Key Vault | Environment | Registry username and password |
| Log Analytics Workspace `{name}-logs` | Environment | Container logs, 30 days' retention |
| Managed Identity `regelc-acr-pull` | General | Assigned `AcrPull` on the registry and attached to every Container App |
| DNS zone `DNS_ZONE_NAME` with its records | General | See [DNS](#dns) |

The **container registry** is not created: `container.bicep` is called with
`newOrExisting: 'existing'` and refers to the registry named by `REGISTRY_NAME`. The Container
Apps pull from it with the registry's username (`REGISTRY_NAME`) and password
(`REGISTRY_PASSWORD`).

Container sizes:

| Container App | CPU | Memory |
|---|---|---|
| `nlp-api` | 4 | 8 Gi |
| `backend` | 2 | 4 Gi |
| `rdf-api` | 1 | 2 Gi |
| `web` | 1 + 1 | 2 Gi + 2 Gi (nginx and SPA containers) |

The Triply key reaches the `backend` only: `rdf-api`, `nlp-api` and `web` get neither the key
nor its secret.

### DNS

`dns.bicep` creates a public DNS zone named `DNS_ZONE_NAME` in the general resource group, with a
`www` CNAME to the apex. Where the gateway's IP goes depends on the environment:

| `ENVIRONMENT` | Record | Web URL |
|---|---|---|
| `production` | A record on the apex (`@`) | `https://<zone>` |
| anything else | A record `acc` | `https://acc.<zone>` |

### Prerequisites

- Azure CLI (`az`), logged in, with rights to create resource groups and role assignments in
  the subscription (for example `Contributor` + `User Access Administrator`).
- `jq`, which `deploy.sh` uses to print the outputs, and `openssl`.
- A bash shell. On Windows use WSL: in Git Bash the folders that `issue-cert.sh` mounts in its
  container get a wrong path.
- An existing Azure Container Registry holding all five `interpretation-editor-*` images with
  the tag you deploy.
- Environment variables: `TRIPLY_KEY_R`, `REGISTRY_PASSWORD`, `REGISTRY_NAME`,
  `SSL_CERTIFICATE_DATA`, `SSL_CERTIFICATE_PASSWORD`, and `DNS_ZONE_NAME`. `deploy.sh` stops
  if any of the first five is missing; `main.bicep` has no default for `dnsZoneName`, and
  `deploy.sh` passes it only when `DNS_ZONE_NAME` is set.

---

## First deployment

The first deployment to a new domain takes four steps, in this order.

**1. Create the DNS zone.** `scripts/bootstrap-dns.sh` creates the resource group if it does not
exist, creates the zone in it, and prints the zone's nameservers. Use the general resource
group, where `dns.bicep` later manages the same zone:

```bash
RESOURCE_GROUP=regels-general-rg DNS_ZONE_NAME=example.com ./scripts/bootstrap-dns.sh
```

**2. Delegate the domain.** Set the four printed nameservers as NS records at your registrar,
and wait until `dig NS example.com +short` returns them.

**3. Issue the certificate.** `scripts/issue-cert.sh` obtains a Let's Encrypt certificate with a
DNS-01 challenge against the Azure zone and exports it as a PFX. `DOMAIN` is the address of the
environment — `example.com` for `production`, `acc.example.com` for any other — and
`RESOURCE_GROUP` the group of the DNS zone. Run inside `source` and `grep`, it sets
`SSL_CERTIFICATE_DATA` and `SSL_CERTIFICATE_PASSWORD` in your shell:

```bash
source <(DOMAIN=acc.example.com DNS_ZONE_NAME=example.com EMAIL=you@example.com \
  RESOURCE_GROUP=regels-general-rg ./scripts/issue-cert.sh | grep '^export SSL_')
```

On its first run it creates a service principal `certbot-<domain>`, grants it
`DNS Zone Contributor` on the zone, and caches its credentials in `certs/.certbot-sp.env`.
It then builds the image in `docker/certbot` (certbot with the `certbot-dns-azure` plugin)
and runs it, which requests a certificate for `DOMAIN` and `www.DOMAIN` and writes
`certs/cert.pfx`, protected by `PFX_PASSWORD` (a random one when unset). When the variables are
not set afterwards, run the script without `source` and `grep` to see why; run like that, it
prints the two `export` lines. To use an existing service principal instead, set
`SP_CLIENT_ID` and `SP_TENANT_ID` plus one credential: a client secret, a certificate
(`SP_CERTIFICATE_PATH`) or a federated OIDC token (`SP_FEDERATED_TOKEN` or
`SP_FEDERATED_TOKEN_FILE`), the form the certificate renewal from GitHub uses.

To renew by hand, re-run the same command — certbot skips issuance while the certificate has
more than 30 days left — and deploy again with the new PFX.

**4. Deploy.**

```bash
export TRIPLY_KEY_R=...
export REGISTRY_PASSWORD=...
export REGISTRY_NAME=...
export DNS_ZONE_NAME=example.com
# SSL_CERTIFICATE_DATA and SSL_CERTIFICATE_PASSWORD are set by step 3

IMAGE_TAG=<full sha> ./deploy.sh                          # acceptance (the default)
IMAGE_TAG=<full sha> ENVIRONMENT=production ./deploy.sh   # production, with its own certificate
```

On completion the script prints the Application Gateway's public IP, the web URL, and the DNS
zone's nameservers.

`IMAGE_TAG` defaults to `git rev-parse HEAD`, the full sha of the commit you have checked out.
Images exist only for commits of `acc`, tagged with their full sha: the workflow pushes only
full-sha tags, so a short hash or a release tag does not work, and never deploy `latest`.
Check that an image exists first:

```bash
az acr repository show-tags -n <registry> --repository interpretation-editor-gui --orderby time_desc --top 10 -o tsv
```

`deploy.sh` reads `PARAMETERS_FILE` but no longer passes it to the deployment; every parameter
goes on the command line. `infra/main.json` is an older compiled template that does not match
`main.bicep`; `deploy.sh` deploys `main.bicep` (`TEMPLATE_FILE`).

`deploy.sh` still sets the certificate from `SSL_CERTIFICATE_DATA`, so a manual deploy after a
renewal from GitHub needs a current certificate from `issue-cert.sh`; otherwise it puts the
older one back.

---

## Deploying from GitHub

Releases reach the environments through two branches of `open-regels/norm-editor`. `acc` is
the default branch and holds what acceptance runs; `main` holds what is released to
production. Both change through pull requests only, behind the required checks `test`,
`build`, `audit`, `scan`, `lockfile-review` and `requirements-review`, with merge commits only.

```mermaid
graph LR
    F[feature branch] -->|pull request| ACC[acc]
    ACC -->|push · ci.yml| ACCENV[build images ·<br/>roll out to acceptance]
    ACC -->|promotion pull request| MAIN[main]
    MAIN -->|push · deploy-production.yml| PROD[roll the same images<br/>out to production]

    style ACCENV fill:#f59e0b
    style PROD fill:#50c878
```

| Workflow | Trigger | What it does |
|---|---|---|
| `ci.yml` | pull request to `acc` or `main` | Check `test`: linters, unit tests, contract tests, the tests of the scripts, shellcheck and a secret scan of the full history. Check `build`: builds all five images and starts each one; the `nlp-api` image also runs its tests inside the image |
| `ci.yml` | push to `acc` | Runs the `test` jobs again, then builds all five images tagged with the full commit sha, starts each before pushing it, and rolls `regels-acceptance-rg` to that sha. Ends with a smoke test through the Application Gateway and by comparing one prediction of the real model with `nlp_api/API_NLP/prediction-baseline.json` |
| `deploy-production.yml` | push to `main` | Works out which `acc` commit the merge promoted, checks that its `ci.yml` run succeeded and that all five images exist, and rolls `regels-production-rg` to that sha. Nothing is rebuilt: production runs the exact images acceptance ran |
| `deploy-production.yml` | run by hand with a `sha`, from `main` | The rollback; see [Rolling back](#rolling-back) |
| `zizmor.yml` | every pull request; push to `acc` or `main` | Check `audit`: the workflows, the pinned versions and the lock files. On a pull request also `lockfile-review` and `requirements-review`: what it changes in the npm and Python packages |
| `semgrep.yml` | every pull request; push to `acc` or `main` | Check `scan`: Semgrep Code and Supply Chain |
| `sbom.yml` | push to `main`; a pull request that changes `versions.json`, `docs/sbom/` or the scripts that write it | Check `release-sbom`: every released component version has a list of its packages. Not required, and it does not stop a deploy |
| `dependency-audit.yml` | every day | Checks the packages of `acc` and `main` against known advisories, and opens an issue when one fails |
| `dependency-review.yml` | every quarter | Reports in an issue whether each direct dependency is still maintained |
| `renew-certificate.yml` | every Monday; by hand | Renews the certificates; see [Renewing the certificate](#renewing-the-certificate) |

**Rolling the images.** Both deploys run `scripts/roll-images.sh`, which points every Container
App of one environment at the images of one commit and waits until each new revision is
healthy: the backends first, `web` last. It changes the images only. Secrets, ingress, the
Application Gateway and its certificate stay as `deploy.sh` last left them, so a release needs
no PFX, Triply key or registry password, and an infrastructure change still goes through
`deploy.sh`. It also runs locally; `--dry-run` reads the apps and prints what it would change:

```bash
SUBSCRIPTION=<subscription id> scripts/roll-images.sh --dry-run regels-acceptance-rg <full sha>
```

**Promoting to production.** Open a pull request from `acc` to `main` and merge it with
*Create a merge commit*. The merge is the approval: `deploy-production.yml` starts by itself
and rolls out the `acc` commit that was merged, also when `acc` has moved on since.
`scripts/promotion-sha.mjs` checks first, and the run stops with the reason when a check fails:

| The run says | What to do |
|---|---|
| `acceptance is still running` | Wait for the `ci.yml` run of that commit to turn green, then re-run the failed production run |
| `did not succeed` or `there is no ci.yml run` | Re-run the `ci.yml` run of that commit, then the production run. That puts acceptance back on that commit, so if `acc` has moved on, promote the newer commit instead |
| `is not a merge commit` | The pull request was squashed or rebased, or somebody committed on `main`. Production stays as it is; bring the change to `acc` and promote with a merge commit |
| `is not on acc` or `differs from` | `main` received something other than `acc`. Bring that change to `acc` first, then promote again |
| `main has moved on since this run` | Something newer was merged to `main`. Look at the newest production run instead |

Only the newest production run can be re-run; an older one is refused, because it would take
production back to its own commit.

**Identities.** Each environment has its own user-assigned managed identity in its own resource
group, trusted through a federated credential for that GitHub environment. No client secret is
stored.

| | Acceptance | Production |
|---|---|---|
| Identity | `norm-editor-acc` in `regels-acceptance-rg` | `norm-editor-prod` in `regels-production-rg` |
| Federated credential | `github-acceptance` | `github-production` |
| Role on the registry | `AcrPush` (builds and pushes) | `AcrPull` (only reads the images) |
| Role on its own resource group | `Container Apps Contributor` | `Container Apps Contributor` |

The GitHub environment `acceptance` accepts `acc` only; `production` accepts `main` and `acc`,
because the certificate renewal uses both environments and its schedule runs from the default
branch. The setup commands are in the repository's `README.md`, *Deploying from GitHub*.

### Renewing the certificate

`renew-certificate.yml` runs every Monday and can be started by hand for one or both
environments. It reads the certificate the site serves. With fewer than 30 days left, or when
started with *force*, it runs `scripts/issue-cert.sh` in federated mode, as the environment's
identity, replaces `appGwSslCert` on the environment's Application Gateway, and checks that the
site serves the new certificate. The PFX and its password never reach the log
(`PRINT_EXPORTS=0`) and are deleted from the runner afterwards. For this the identities also
hold `DNS Zone Contributor` on the zone and `Network Contributor` on their resource group.

---

## Rolling back

A rollback puts production back on the images of an earlier release; nothing is built.

1. Find the full sha that production ran before: the commit of the release tag
   (`git rev-parse 2026.12.5^{commit}`), or the one the step *Work out the commit* names in an
   earlier run of *Deploy to production*. It is a commit of `acc`, not the merge commit on
   `main`, which has no images.
2. Open *Actions → Deploy to production → Run workflow*, choose `main` as the branch, and paste
   the sha.
3. Check the build line in the header of the production site: it shows the release and the
   commit of that time.

The run checks that the commit is on the history of `main` and that all five images are in the
registry, and stops before it changes anything when they are not. Only the images change:
settings, secrets, infrastructure, the NLP models and saved data stay as they are, and so do
`main` and `acc`. Repair the problem on `acc` and make a new release; until then, do not re-run
the last promotion's run, which would roll out the faulty release again.

---

## Releasing

A release is a state of `acc` that goes to production. Its name is `YYYY.MM.number`, kept in the
file `RELEASE` and in a git tag, separate from the SemVer versions of the components in
`versions.json`.

1. **A release pull request into `acc`** sets `RELEASE`, bumps the components that changed
   (`scripts/bump-version.mjs`) and writes an SBOM for each of them under `docs/sbom/`
   (`scripts/write-sbom.mjs` for `gui` and `backend`, `scripts/write-sbom.py` for `rdf-api` and
   `nlp-api`; `nginx` has none). The SBOM of a released version never changes.
2. **Acceptance.** The merge makes `ci.yml` build the images and roll them out; the header of the
   acceptance site shows the new release, commit and run.
3. **The promotion pull request**, `acc` → `main`, merged with a merge commit. `release-sbom` is
   not required, so look at all its checks before merging.
4. **Production.** `deploy-production.yml` rolls out the images acceptance runs; the production
   header then shows the same release, commit and run.
5. **The tag**, `YYYY.MM.number`, on the promoted `acc` commit — the second parent of the merge
   on `main` (`origin/main^2`). Until it exists, the changelog counts later `acc` commits as part
   of this release.
6. **The GitLab mirror.** `scripts/check-mirror.sh <release>` compares `acc`, `main` and the tag
   on GitLab with GitHub and prints the fast-forward pushes that are needed; it pushes nothing
   itself, and stops when GitLab has diverged.

The changelog the application shows is generated at build time; see
[Frontend](frontend.md#the-header).

---

## Migrating to rdf-api (one-time)

`rdf-api` replaces the `unwrap-api` and `wrap-up-api` apps. A Bicep deployment is incremental,
so removing those apps from the template does not delete them, and neither
`scripts/roll-images.sh` nor `scripts/update-revision.sh` can create the new app. An
environment that does not have `rdf-api` yet migrates once:

1. Roll out with a full `IMAGE_TAG=<full sha> ./deploy.sh`. Deploy the backend, gui and rdf-api
   images together: `/api/getTask` changed its response encoding, so an old GUI with the new
   backend breaks.
2. Verify loading and saving a task.
3. Delete the two old apps and their images: the Container Apps `unwrap-api` and `wrap-up-api`
   in the environment resource group, and, once verified, their repositories in the registry.

Acceptance and production both run `rdf-api`.

---

## Forcing a new revision

Azure Container Apps only pulls an image again when the container template changes. Every
deployment therefore sets a new **revision suffix**: `main.bicep` defaults `revisionSuffix` to
the deployment's UTC timestamp, and `REVISION_SUFFIX` overrides it (for example with a build id).
The suffix is lowercased and prefixed with `r`, because an ACA revision suffix must start with a
letter. `roll-images.sh` sets its own suffix per run.

To roll a new revision without a full Bicep deployment and without changing the image, use
`scripts/update-revision.sh`:

```bash
scripts/update-revision.sh backend                 # one app
scripts/update-revision.sh gui nlp-api             # gui, nginx and web all mean the web app
scripts/update-revision.sh all                     # every app
scripts/update-revision.sh --dry-run all           # print the az commands only
APP_NAME=regels-production scripts/update-revision.sh all
```

It runs `az containerapp update --revision-suffix` per app and builds or pushes nothing.
`APP_NAME` defaults to `regels-acceptance` and `RESOURCE_GROUP` to `{APP_NAME}-rg` — the
environment resource group `deploy.sh` creates. `REVISION_SUFFIX` defaults to the current UTC
timestamp.

---

## The NLP model share

The models are not baked into the `nlp-api` image. `resources.bicep` creates a storage account
with an Azure Files share `nlp-models` (SMB, 5 GiB), registers it in the Container Apps
Environment as storage `nlp-models` (read-write), and mounts it at `/mnt/models` in both
`nlp-api` and `backend`. `nlp-api` gets `MODEL_PATH=/mnt/models` and loads each model from a
directory of that name on the share — `bertje_2022_e4` (the default) and
`legal-bert-dutch-english`. A model directory missing from the share makes `/api/predict`
answer `500` with `Model does not exist on filesystem.` Upload the model directories to the
share before using the NLP assistance.

---

## The custom nginx image

Production uses `aca.conf` and the entrypoint substitution, so the nginx image carries the
Azure routing. `ci.yml` builds it, with the other four images, on every push to `acc`. By hand
it is needed only for a registry the workflow does not fill; tag it with the full commit sha,
because `deploy.sh` gives all five images the same tag:

```bash
docker build -t <registry>/interpretation-editor-nginx:<full sha> ./nginx
docker push <registry>/interpretation-editor-nginx:<full sha>
```

nginx itself answers `/api/test` with `ok`, which the workflows' smoke test calls through the
Application Gateway.

!!! warning "Keep the two nginx configs in sync"
    `nginx/default.conf` (local) and `nginx/aca.conf` (Azure) define the same routes in
    different upstream formats. Adding or changing a route means editing **both**; merged into
    `acc`, the change reaches acceptance with the next image.
