---
scope: cross-cutting
verified:
  date: 2026-12-27
  against:
    CPSV Editor: "d05e69d"
    Linked Data Explorer: "34e7ce7"
    RONL Business API: "cb8e1159"
---

# Run IOU Yourself

This section is for an organisation that wants to run IOU itself, from the
container images IOU publishes, instead of using IOU's hosted environments. It is
written for the person who installs and runs the stack: someone at home with
Docker, a reverse proxy and an identity provider.

It follows the approach of the Linked Data Explorer repository, which holds the
compose stack ([`deploy/compose/`](https://github.com/open-regels/linked-data-explorer/tree/main/deploy/compose))
and the guide that goes with it
([`docs/organisation-guide.md`](https://github.com/open-regels/linked-data-explorer/blob/main/docs/organisation-guide.md)).
These pages explain the shape of the stack, the decisions you make and the steps
to take; for long lists, such as every setting or the realm definition, they link
to those files.

!!! note "What the stack covers today"
    The compose stack runs the **Linked Data Explorer** and the **CPSV Editor**
    (the TTL editor: its image, container and Keycloak client are called
    `ttl-editor`).

    The **RONL Business API** joins them when you ask for it, with the compose
    profile `rba` (`--profile rba`): its images `ghcr.io/open-regels/rba-backend`
    and `ghcr.io/open-regels/rba-frontend` behind a third origin, `RBA_URL`.
    Without that profile the stack is the explorer and the editor alone. These
    pages describe the stack's shape; for RBA's own set-up (its users, tenants, a
    first process and its current limits) they link to the organisation guide, and
    for its images' tags and settings to its
    [container images document](https://github.com/open-regels/ronl-business-api/blob/main/docs/container-images.md).

    CPRMV and the Norm Editor are not part of this stack and are not covered here.

## The pages

| Page | What it covers |
|---|---|
| [Try it on one machine](try-it.md) | The stack with a local Keycloak, Operaton and PostgreSQL, on `*.localhost`, and a first sign-in |
| [Origins, Keycloak and settings](configure.md) | Two origins and HTTPS on a server, using your own services, the realm and the role, the settings you always set |
| [Operate and upgrade](operate.md) | Logs, upgrading to a new version, and what to change before production |

## What runs where

Caddy sits in front of everything and publishes one port (80, or 80 and 443 with
HTTPS). Each site on Caddy is one of the URLs you set in `.env`.

```mermaid
flowchart TB
    B["Browser"] --> C["Caddy<br/>one port: 80, or 443 with HTTPS"]
    C -->|"LDE_URL: /v1, /v2, /api"| BE["lde-backend"]
    C -->|"LDE_URL: everything else"| FE["lde-frontend"]
    C -->|"EDITOR_URL"| TE["ttl-editor"]
    subgraph RBA["profile rba (opt-in)"]
        RB["rba-backend"]
        RF["rba-frontend"]
    end
    C -->|"RBA_URL: /v1"| RB
    C -->|"RBA_URL: everything else"| RF
    subgraph OWN["profile own (for evaluation)"]
        KC["Keycloak"]
        OP["Operaton"]
        PG[("PostgreSQL")]
    end
    C -->|"LOCAL_KEYCLOAK_URL"| KC
    C -->|"LOCAL_OPERATON_URL"| OP
    BE -->|"assets"| PG
    BE -->|"deploy, evaluate"| OP
    BE -->|"token keys"| KC
    BE -->|"read, publish"| T["TriplyDB<br/>(external, not in the stack)"]
    RB -->|"its own database"| PG
    RB -->|"processes, tasks"| OP
    RB -->|"token keys"| KC
    RB -->|"bundle list"| BE
    OP --> PG
```

- **`LDE_URL`** serves the explorer, with its backend on the same origin: Caddy
  sends `/v1/*`, `/v2/*` and `/api/*` (deprecated aliases the explorer still calls)
  to `lde-backend`, everything else to `lde-frontend`.
- **`EDITOR_URL`** serves the CPSV Editor. It calls the LDE backend at `LDE_URL`.
- **`RBA_URL`** (profile `rba`) serves RBA's frontend, with RBA's backend on the
  same origin: Caddy sends `/v1/*` to `rba-backend`, everything else to
  `rba-frontend`. Set it before Keycloak's first start, even if you switch RBA on
  later; see the organisation guide's
  [RBA_URL before the first start](https://github.com/open-regels/linked-data-explorer/blob/main/docs/organisation-guide.md#rba_url-before-the-first-start).
- **The profile `own`** adds a Keycloak, an Operaton and a PostgreSQL (with a
  database for the backend and one for Operaton), each behind its own Caddy site.
  They are for evaluation; see [Before production](operate.md#before-production).
  Without the profile, the stack uses the Keycloak, Operaton and PostgreSQL you
  name in `.env`.
- **TriplyDB** is never in the stack. The backend needs a TriplyDB account (or
  endpoint) to start; see [TriplyDB](configure.md#triplydb).

| Container | Image | Listens on |
|---|---|---|
| `lde-backend` | `ghcr.io/open-regels/lde-backend` | 8080 |
| `lde-frontend` | `ghcr.io/open-regels/lde-frontend` | 8080 |
| `ttl-editor` | `ghcr.io/open-regels/ttl-editor` | 8080 |
| `rba-backend` | `ghcr.io/open-regels/rba-backend` | 8080 (profile `rba`) |
| `rba-frontend` | `ghcr.io/open-regels/rba-frontend` | 8080 (profile `rba`) |

## The images

<figure class="iou-figure">
<svg class="iou-diagram" viewBox="0 0 760 688" role="img" aria-label="Each repository publishes its images; an organisation runs all three"><defs><marker id="ghcr-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="d-head" d="M0 0L10 5L0 10z"/></marker></defs><text class="d-title" x="24" y="30">Each repository publishes its images; an organisation runs all three</text><text class="d-quiet" x="24" y="50">IOU&#x27;s own Azure tiers keep deploying from their own workflows, unchanged</text><g class="d-line"><path d="M148 144V208" marker-end="url(#ghcr-arrow)"/><path d="M330 144V208" marker-end="url(#ghcr-arrow)"/><path d="M612 144V208" marker-end="url(#ghcr-arrow)"/><path d="M148 280V336" marker-end="url(#ghcr-arrow)"/><path d="M380 280V336" marker-end="url(#ghcr-arrow)"/><path d="M612 280V336" marker-end="url(#ghcr-arrow)"/><path d="M148 424V456" marker-end="url(#ghcr-arrow)"/><path d="M380 424V456" marker-end="url(#ghcr-arrow)"/><path d="M612 424V456" marker-end="url(#ghcr-arrow)"/><path d="M148 528V568" marker-end="url(#ghcr-arrow)"/><path d="M380 528V568" marker-end="url(#ghcr-arrow)"/><path d="M612 528V568" marker-end="url(#ghcr-arrow)"/></g><rect class="d-box" x="40" y="72" width="324" height="72" rx="8"/><text class="d-name" x="56" y="96">LDE repository CI</text><text class="d-quiet" x="56" y="112">Builds lde-backend and lde-frontend</text><text class="d-quiet" x="56" y="128">A push to acc or main publishes both</text><rect class="d-box" x="396" y="72" width="324" height="72" rx="8"/><text class="d-name" x="412" y="96">TTL repository CI</text><text class="d-quiet" x="412" y="112">Builds ttl-editor</text><text class="d-quiet" x="412" y="128">A push to acc or main publishes it</text><text class="d-quiet" x="156" y="170">publish</text><text class="d-quiet" x="338" y="170">publish</text><text class="d-quiet" x="620" y="170">publish</text><rect class="d-accent" x="24" y="176" width="712" height="120" rx="8"/><text class="d-name" x="346" y="198">GitHub Container Registry (GHCR)</text><rect class="d-box" x="40" y="208" width="216" height="72" rx="8"/><text class="d-name" x="56" y="232">lde-backend</text><text class="d-quiet" x="56" y="248">Tags: SHA, tier, version</text><text class="d-quiet" x="56" y="264">SBOM, signed provenance</text><rect class="d-box" x="272" y="208" width="216" height="72" rx="8"/><text class="d-name" x="288" y="232">lde-frontend</text><text class="d-quiet" x="288" y="248">Tags: SHA, tier, version</text><text class="d-quiet" x="288" y="264">SBOM, signed provenance</text><rect class="d-box" x="504" y="208" width="216" height="72" rx="8"/><text class="d-name" x="520" y="232">ttl-editor</text><text class="d-quiet" x="520" y="248">Tags: SHA, tier, version</text><text class="d-quiet" x="520" y="264">SBOM, signed provenance</text><text class="d-quiet" x="156" y="318">pull by version or digest</text><rect class="d-box" x="24" y="336" width="712" height="328" rx="8"/><text class="d-name" x="380" y="358" text-anchor="middle">Organisation environment</text><rect class="d-box" x="40" y="368" width="680" height="56" rx="8"/><text class="d-name" x="56" y="392">Caddy reverse proxy</text><text class="d-quiet" x="56" y="408">Two origins: LDE_URL (the explorer, its API on /v1, /v2, /api) and EDITOR_URL</text><rect class="d-box" x="40" y="456" width="216" height="72" rx="8"/><text class="d-name" x="56" y="480">lde-backend</text><text class="d-quiet" x="56" y="496">API; migrations at start-up</text><text class="d-quiet" x="56" y="512">Backend for both frontends</text><rect class="d-box" x="272" y="456" width="216" height="72" rx="8"/><text class="d-name" x="288" y="480">lde-frontend</text><text class="d-quiet" x="288" y="496">Explorer and Modeler</text><text class="d-quiet" x="288" y="512">config.js from environment</text><rect class="d-box" x="504" y="456" width="216" height="72" rx="8"/><text class="d-name" x="520" y="480">ttl-editor</text><text class="d-quiet" x="520" y="496">The rule editor</text><text class="d-quiet" x="520" y="512">config.js from environment</text><text class="d-quiet" x="156" y="552">database, engine, data, sign-in</text><text class="d-quiet" x="388" y="552">sign-in</text><text class="d-quiet" x="620" y="552">sign-in</text><rect class="d-tint" x="40" y="568" width="680" height="80" rx="8"/><text class="d-name" x="56" y="590">Its own or IOU&#x27;s, chosen per service</text><rect class="d-chip" x="56" y="600" width="152" height="32" rx="8"/><text class="d-ink" x="132" y="620" text-anchor="middle">PostgreSQL</text><rect class="d-chip" x="220" y="600" width="152" height="32" rx="8"/><text class="d-ink" x="296" y="620" text-anchor="middle">Keycloak realm</text><rect class="d-chip" x="384" y="600" width="152" height="32" rx="8"/><text class="d-ink" x="460" y="620" text-anchor="middle">Operaton engine</text><rect class="d-chip" x="548" y="600" width="152" height="32" rx="8"/><text class="d-ink" x="624" y="620" text-anchor="middle">TriplyDB account</text></svg>
<figcaption>From repository to organisation: each repository's CI publishes its images to GHCR, and an organisation pulls them and runs them behind Caddy (the RONL Business API's two images, with the profile `rba`, are not drawn), with its own or IOU's PostgreSQL, Keycloak, Operaton and TriplyDB.</figcaption>
</figure>

All five images run as a non-root user, contain no secret and none of IOU's own
hostnames, and take every setting from the environment at start-up. One image
therefore serves every organisation. The images are public: pulling needs no
account.

**Tags.** Each image gets:

- `<version>`, such as `2026.12.7`: a release. A version tag never moves.
- `sha-<full commit sha>`: one commit.
- `stable` and `acc`: the newest release and the newest acceptance build. These
  move; do not run them.

**Pin each image by tag and digest**, as `<image>:<tag>@sha256:<digest>`. The
digest decides what runs; the tag tells a reader what it is. Read the digest of a
tag with:

```
docker buildx imagetools inspect ghcr.io/open-regels/lde-backend:<tag>
```

The label `org.opencontainers.image.revision` names the commit an image was built
from; `org.opencontainers.image.version` names the version (`<version>` for a
release, `<version>-acc.<short sha>` for an acceptance build).

**Verify an image before you use it.** Each image carries an SBOM and a signed
build-provenance attestation. With the GitHub CLI:

```
gh attestation verify oci://ghcr.io/open-regels/lde-backend@sha256:<digest> --owner open-regels
gh attestation verify oci://ghcr.io/open-regels/lde-frontend@sha256:<digest> --owner open-regels
gh attestation verify oci://ghcr.io/open-regels/ttl-editor@sha256:<digest> --owner open-regels
gh attestation verify oci://ghcr.io/open-regels/rba-backend@sha256:<digest> -R open-regels/ronl-business-api
gh attestation verify oci://ghcr.io/open-regels/rba-frontend@sha256:<digest> -R open-regels/ronl-business-api
```

A verified image was built by the `images.yml` workflow of
`open-regels/linked-data-explorer` (the two LDE images), `open-regels/ttl-editor` or
`open-regels/ronl-business-api` (the two RBA images).

The third-party images in `compose.yaml` (Caddy, and for the profile `own`
Keycloak, Operaton and PostgreSQL) are pinned the same way, by version and digest.

## Each service: your own or IOU's

The apps depend on four services. For each one you either run your own, or use
IOU's.

**Using IOU's services first needs a set-up by IOU for your organisation, and a
security check**: TLS on every connection, an allowlist of your addresses, and
isolation of your data from other organisations' (Operaton tenants, a database of
your own, roles and realm separation in Keycloak). None of that is in place for an
outside organisation yet. Ask before you plan on it.

In particular, IOU does not hand out its realm role `lde-author`: in IOU's realm
that role also lets its holder change shared state through IOU's own hosted Linked
Data Explorer. Which realm or role your authors get, and which clients your
backend trusts (`AUTH_CLIENTS`), is decided in that set-up.

| Service | Your own | IOU's: what is set up for you |
|---|---|---|
| Keycloak | Any Keycloak, or the profile `own`'s; see [Keycloak](configure.md#keycloak). With `rba`, also RBA's client, roles and mappers | Clients for your two origins; the realm, the role and `AUTH_CLIENTS` are decided in the set-up and the security check |
| Operaton | Any Operaton 2.x with its REST API, and an account for the backend; RBA uses the same engine and account | An Operaton account with its own tenant |
| PostgreSQL | Any PostgreSQL (IOU runs 16), with a database and a role that owns it, and with `rba` another for RBA; each backend creates its tables at start-up, except RBA's `audit_logs`, which you create yourself on your own PostgreSQL (the guide's [RBA with your own services](https://github.com/open-regels/linked-data-explorer/blob/main/docs/organisation-guide.md#rba-with-your-own-services)) | A database and a role on IOU's PostgreSQL, reached over TLS from your addresses only |
| TriplyDB | An account on any TriplyDB | Reading IOU's public datasets needs nothing (the default in `.env.example`); publishing to IOU's needs an account |

## Relation to the PSA

The [Project Start Architecture](../psa/index.md) leaves the choice of where IOU
runs to your organisation; its
[chapter 9, Technical infrastructure](../psa/09-technical-infrastructure.md)
describes IOU's reference deployment and the decisions that do touch the
infrastructure. This section is the route for running the Linked Data Explorer,
the CPSV Editor and, if you want it, the RONL Business API outside that reference.

Check your set-up against those decisions. One to look at in particular is AB-13,
*the engine is never reachable from outside*: in the profile `own`, Caddy serves
Operaton's site, and Operaton's paths for reading the rules and evaluating a
decision are open to everyone (see [What stays open](operate.md#what-stays-open)).

The component pages describe the apps themselves:
[Linked Data Explorer](../linked-data-explorer/index.md),
[CPSV Editor](../cpsv-editor/index.md) and
[RONL Business API](../ronl-business-api/index.md).
