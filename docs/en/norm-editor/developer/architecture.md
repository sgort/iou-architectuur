---
component: Norm Editor
---

# Architecture

The Norm Editor is a multi-service application. This page describes the services, how they
communicate, and the request routing that ties them together. For the production topology see
[Deployment](deployment.md).

---

## Services

```mermaid
graph TB
    Browser([Browser])
    NGINX[nginx]
    WEB[web · Vue 3 SPA]
    BACKEND[backend · Node/Express]
    NLP[nlp-api · Flask]
    RDF[rdf-api · Flask]
    TRIPLY[(TriplyDB)]

    Browser --> NGINX
    NGINX -->|/*| WEB
    NGINX -->|/api/predict| NLP
    NGINX -->|/api/process_graph| RDF
    NGINX -->|/api/process_and_save| RDF
    NGINX -->|/api/*| BACKEND
    BACKEND <-->|SPARQL + graph API| TRIPLY

    style WEB fill:#4a90e2,color:#fff
    style BACKEND fill:#50c878
    style NLP fill:#e17000,color:#fff
    style RDF fill:#ffd700
    style TRIPLY fill:#c0b3ff
```

| Service | Stack | Role |
|---|---|---|
| `nginx` | nginx | Single entry point; all routing lives here |
| `web` | Vue 3 + Quasar (SPA), Pinia, D3 | The editor UI |
| `backend` | Node.js, Express, `@triply/triplydb`, N3, SuperAgent | TriplyDB gateway: list/read/write sources and tasks |
| `nlp-api` | Python, Flask, HuggingFace Transformers, PyTorch | Token classification for act frames, over a registry of [selectable models](../features/nlp-assistance.md#choosing-a-model) loaded from mounted storage |
| `rdf-api` | Python, Flask, RDFLib, gunicorn | Editor JSON ↔ FLINT RDF, in both directions |

---

## Why a conversion service

The editor's in-memory model and the FLINT RDF model are different shapes. Rather than embed
RDF logic in the frontend, the project isolates it in one Python service built on RDFLib,
**rdf-api**, which holds both directions:

- `to_rdf.py` serialises an interpretation (as editor JSON) into FLINT RDF (TriG) for storage.
- `from_rdf.py` parses FLINT RDF (Turtle or TriG) back into editor JSON for loading.

The data the components share is written down once, in `contracts/`: the JSON Schema of the
task JSON (`editor-task.schema.json`), the RDF namespaces (`namespaces.json`) and an OpenAPI
description of the routes the GUI calls (`openapi.yaml`). Each is checked by tests. JSON → RDF
is tested against golden `.ttl` files with graph isomorphism, and a round-trip test sends every
example interpretation from JSON to RDF and back. The round trip is not lossless: the fields
that do not survive are listed in `contracts/README.md` and normalised away before comparing.
See [Backend & API services](backend-and-apis.md#the-conversion-round-trip).

---

## Request routing

nginx is the only component exposed to the browser. It routes by path prefix:

| Path | Upstream |
|---|---|
| `/api/process_graph` | rdf-api |
| `/api/predict` | nlp-api |
| `/api/process_and_save` | rdf-api |
| `= /api/test` | answered by nginx itself (`ok`) |
| `/api/*` | backend |
| `/*` | web (Vue 3 SPA) |

Routing is defined in two files that must be kept in sync:

| File | Used by | Upstream format |
|---|---|---|
| `nginx/default.conf` | Docker Compose (volume-mounted) | `service-name:port` |
| `nginx/aca.conf` | Azure (baked into the nginx image) | `service-name.{ACA_DOMAIN}` (full FQDN) |

In Azure, `nginx/docker-entrypoint.sh` substitutes the runtime nameserver and domain into
`aca.conf` at container start, and every `proxy_pass` resolves its upstream through a variable
so DNS is looked up at request time — required because ACA's internal DNS is only available
then. **Adding a new API route means editing both files**; merged into `acc`, the new
`aca.conf` goes into the nginx image that `ci.yml` builds and rolls out to acceptance.

---

## Configuration surface

Service endpoints (Triply, backend, and the two Python services) are provided through
environment variables; the frontend itself only calls relative `/api/*` paths. The canonical
values for local Docker Compose are in `docker-compose.yml`, those for Azure in
`infra/resources.bicep`; see the
[Environment Variables reference](../reference/environment-variables.md) for the full list.

The NLP models are not in the repository or in any image. `nlp-api` loads them from
`MODEL_PATH` (`/mnt/models`), which is a mounted directory in both setups:
`nlp_api/API_NLP/models` under Docker Compose, an Azure Files share in Azure (see
[Deployment](deployment.md#the-nlp-model-share)).

---

## Repositories

The component lives in a single repository,
[`open-regels/norm-editor`](https://github.com/open-regels/norm-editor) on GitHub, whose
default branch is `acc`. Its CI and deploys run there, on GitHub Actions (see
[Deployment](deployment.md#deploying-from-github)). GitLab `regels/editor` on the open-regels.nl
instance is a mirror without a pipeline, updated by hand at each release.

The repository has one directory per service — `gui/`, `backend/`, `nlp_api/` and `rdf_api/` —
plus `contracts/` (the schema, namespaces and OpenAPI description the components share) and
the `nginx/`, `infra/`, `docker/certbot/` and `scripts/` deployment assets. Each component has
its own `VERSION` file; `versions.json` lists them.
