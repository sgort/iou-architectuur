---
component: RONL Business API
---

# Container Images

Since v2026.12.2 the backend and the frontend are also published as container
images on GHCR ([#553](https://github.com/open-regels/ronl-business-api/issues/553)):
for organisations that run RBA themselves, and for the
[E2E gate](../cicd.md#e2e-the-frontend-suite-on-every-pull-request-into-acc),
which tests the images rather than a dev server.

!!! info "The Azure tiers do not deploy these images"
    ACC, production and the pull-request previews keep their own builds: the
    backend on [Azure App Service](backend.md), the frontend on
    [Azure Static Web Apps](frontend.md). The images are an extra channel,
    built from the same commits.

The repository's own description of the images, their tags and every backend
setting is `docs/container-images.md`.

---

## The images

| Image | Contents | Port |
|---|---|---|
| `ghcr.io/open-regels/rba-backend` | `@ronl/backend` built, production dependencies only, with `@ronl/shared` | 8080 |
| `ghcr.io/open-regels/rba-frontend` | `@ronl/frontend`'s neutral image build, served by a small static server that writes `config.js` from the environment at start-up | 8080 |

Both are built on `node:24.23.0-slim`, pinned by digest, for `linux/amd64`, and
run as the unprivileged `node` user.

- **The backend image** installs the production dependencies from the lockfile,
  exactly as the Azure deploy package does. Only `/app/logs` is writable by the
  runtime user. Its build fails if the code or the OpenAPI document names an
  `open-regels.nl` tier host: every address arrives through the environment.
- **The frontend image** is built with `build:image`, whose addresses are
  `.invalid` placeholders. The server, `serve.mjs` (ttl-editor's), writes
  `config.js` from `API_URL`, `KEYCLOAK_URL`, `LDE_API_URL` and `OPERATON_URL` at start-up and
  refuses to start, naming the setting, when one is missing or not a valid
  address — see [Runtime configuration](frontend.md#runtime-configuration-configjs).
  Tenant paths such as `/amsterdam` open the right tenant, but the image serves
  them the root page, so a shared link shows the generic title and description
  ([#554](https://github.com/open-regels/ronl-business-api/issues/554)).

---

## Tags

`.github/workflows/images.yml` builds and smoke-tests both images on every pull
request into `acc` and `main`, and pushes nothing. On every push to `acc` or
`main` it publishes them with a BuildKit SBOM and a signed build-provenance
attestation, then pulls each back by digest and smoke-tests it again. Only the
publish job holds write permissions.

| Tag | Set by | Moves |
|---|---|---|
| `sha-<commit>` | every push to `acc` and `main` | never |
| `acc` | every push to `acc` | to the newest `acc` commit |
| `stable` | every push to `main` | to the newest `main` commit |
| `<version>` (`YYYY.MM.N`) | the first push to `main` with that root `package.json` version | never |

`scripts/image-tags.mjs` computes the tags; it is a byte copy of
linked-data-explorer's, held to it by a fingerprint. Pin a deployment by
digest, for example `ghcr.io/open-regels/rba-backend:2026.12.2@sha256:<digest>`.

---

## Verifying an image

The provenance attestation proves that an image was built by this repository's
workflow:

```sh
gh attestation verify oci://ghcr.io/open-regels/rba-backend@sha256:<digest> -R open-regels/ronl-business-api
```

---

## Settings

**The backend** refuses to start without `DATABASE_URL`, `OPERATON_BASE_URL`,
`OPERATON_USERNAME`, `OPERATON_PASSWORD`, `ANTHROPIC_API_KEY` and
`LDE_API_URL`, and without `CPRMV_URL` while `MCP_ENABLED` and
`CPRMV_MCP_ENABLED` are both `true`; it names the setting that is missing. The
Keycloak, JWT, CORS, Redis and proxy settings have defaults that suit a
developer's machine, not a container, so set them too. Every optional
integration — ValidSign, eDOCS, Doccle, the MCP sources, GitLab, the media
aggregator — stays off or runs as a stub until it is switched on. See
[Environment variables](../../reference/environment-variables.md).

The backend image does not create its `audit_logs` table ([#602](https://github.com/open-regels/ronl-business-api/issues/602)).

**The frontend** needs `API_URL`, `KEYCLOAK_URL`, `LDE_API_URL` and `OPERATON_URL` — the process engine's base URL, without `/engine-rest`, which the *Operaton Cockpit* card opens;
`KEYCLOAK_REALM` (default `ronl`) and `KEYCLOAK_CLIENT_ID` (default
`ronl-business-api`) are optional.

---

## Smoke tests

`scripts/smoke-backend.sh` and `scripts/smoke-frontend.sh` start an image and
check its health or its pages, the build it reports, the OpenAPI servers, that
the runtime user cannot change the application, and that a missing required
setting stops it with its name. The backend's smoke test is also a working
minimal environment: Postgres, the required settings, and every integration
stubbed.

---

## Running RBA yourself

The site's guide [Run IOU yourself](../../../run-iou-yourself/index.md)
describes how an organisation runs the IOU stack on its own infrastructure.
RBA is not yet part of the organisation compose stack it uses: adding it is
[linked-data-explorer#473](https://github.com/open-regels/linked-data-explorer/issues/473).
Until then, these images and the settings above are what an organisation starts
from.

---

## Related Documentation

- [Deployment overview](overview.md)
- [Backend deployment](backend.md)
- [Frontend deployment](frontend.md)
- [CI/CD](../cicd.md)
