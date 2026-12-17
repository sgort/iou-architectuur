---
scope: cross-cutting
verified:
  date: 2026-12-17
  against:
    CPSV Editor: "e8eeda2"
    Linked Data Explorer: "99aa4fa"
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

    The **RONL Business API** publishes container images as well
    (`ghcr.io/open-regels/rba-backend` and `ghcr.io/open-regels/rba-frontend`,
    since v2026.12.2), but it is **not in the compose stack yet**. Adding it is
    planned in
    [linked-data-explorer#473](https://github.com/open-regels/linked-data-explorer/issues/473).
    Until then this section describes no RONL Business API set-up; its
    [container images document](https://github.com/open-regels/ronl-business-api/blob/main/docs/container-images.md)
    lists the images' tags and settings.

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
    OP --> PG
```

- **`LDE_URL`** serves the explorer, with its backend on the same origin: Caddy
  sends `/v1/*`, `/v2/*` and `/api/*` (deprecated aliases the explorer still calls)
  to `lde-backend`, everything else to `lde-frontend`.
- **`EDITOR_URL`** serves the CPSV Editor. It calls the LDE backend at `LDE_URL`.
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

## The images

All three images run as a non-root user, contain no secret and none of IOU's own
hostnames, and take every setting from the environment at start-up. One image
therefore serves every organisation. The images are public: pulling needs no
account.

**Tags.** Each image gets:

- `<version>`, such as `2026.12.6`: a release. A version tag never moves.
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
```

A verified image was built by the `images.yml` workflow of
`open-regels/linked-data-explorer` (the first two) or `open-regels/ttl-editor`.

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
| Keycloak | Any Keycloak, or the profile `own`'s; see [Keycloak](configure.md#keycloak) | Clients for your two origins; the realm, the role and `AUTH_CLIENTS` are decided in the set-up and the security check |
| Operaton | Any Operaton 2.x with its REST API, and an account for the backend | An Operaton account with its own tenant |
| PostgreSQL | Any PostgreSQL (IOU runs 16), with a database and a role that owns it; the backend creates its tables at start-up | A database and a role on IOU's PostgreSQL, reached over TLS from your addresses only |
| TriplyDB | An account on any TriplyDB | Reading IOU's public datasets needs nothing (the default in `.env.example`); publishing to IOU's needs an account |

## Relation to the PSA

The [Project Start Architecture](../psa/index.md) leaves the choice of where IOU
runs to your organisation; its
[chapter 9, Technical infrastructure](../psa/09-technical-infrastructure.md)
describes IOU's reference deployment and the decisions that do touch the
infrastructure. This section is the route for running the Linked Data Explorer
and the CPSV Editor outside that reference.

Check your set-up against those decisions. One to look at in particular is AB-13,
*the engine is never reachable from outside*: in the profile `own`, Caddy serves
Operaton's site, and Operaton's paths for reading the rules and evaluating a
decision are open to everyone (see [What stays open](operate.md#what-stays-open)).

The component pages describe the apps themselves:
[Linked Data Explorer](../linked-data-explorer/index.md) and
[CPSV Editor](../cpsv-editor/index.md).
