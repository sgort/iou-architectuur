---
scope: cross-cutting
verified:
  date: 2026-12-27
  against:
    CPSV Editor: "d05e69d"
    Linked Data Explorer: "34e7ce7"
    RONL Business API: "cb8e1159"
---

# Origins, Keycloak and settings

This page covers what you decide when the stack leaves one machine: the origins
the apps are reached at, HTTPS, which services are your own, the Keycloak realm,
and the settings you always set.

## Two origins

The Linked Data Explorer and the CPSV Editor are each built for the root path
`/`; neither runs under a sub-path. So each gets an origin of its own:

- **`LDE_URL`**: the explorer, with the LDE backend on the same origin. Caddy
  sends `/v1/*`, `/v2/*` and `/api/*` to the backend, everything else to the
  explorer.
- **`EDITOR_URL`**: the CPSV Editor. It calls the LDE backend at `LDE_URL`,
  cross-origin.
- **`RBA_URL`** (profile `rba`): RBA's frontend, with RBA's backend on the same
  origin (`/v1/*`). RBA's frontend also calls the LDE backend at `LDE_URL`,
  cross-origin.

The profile `own` adds `LOCAL_KEYCLOAK_URL` and `LOCAL_OPERATON_URL`. Every Caddy
site address is one of these URLs: an `http://` URL is served on its port; an
`https://` URL makes Caddy obtain and renew a certificate for its host.

### Keycloak on the same registrable domain

Both apps finish a sign-in with a silent check in a hidden frame on Keycloak. That
only works when the browser sends Keycloak's cookies into that frame, and it does
so without question when Keycloak and the app are the same site: for example
`keycloak.example.org` with `lde.example.org` and `editor.example.org`, all over
HTTPS.

A Keycloak on another domain, IOU's used from yours included, depends on
third-party cookies. Safari, Firefox's Total Cookie Protection and Chrome's
incognito mode block or partition those: the page may reload, or the sign-in may
not stick. So put Keycloak on the same registrable domain as the two apps.

### HTTPS on a server

1. Point DNS for every hostname at the server, and open ports 80 and 443.
2. In `.env`, use `https://` URLs without a port, all on one domain:

    ```
    LDE_URL=https://lde.example.org
    EDITOR_URL=https://editor.example.org
    RBA_URL=https://rba.example.org
    # with the profile own, also:
    LOCAL_KEYCLOAK_HOST=keycloak.example.org
    LOCAL_KEYCLOAK_URL=https://${LOCAL_KEYCLOAK_HOST}
    LOCAL_OPERATON_URL=https://operaton.example.org
    ```

    With the profile `own`, `KEYCLOAK_URL` and `OPERATON_URL` follow the `LOCAL_`
    ones. Without it, set `KEYCLOAK_URL` and `OPERATON_URL` to your services.

3. Start with
   [`compose.https.yaml`](https://github.com/open-regels/linked-data-explorer/blob/main/deploy/compose/compose.https.yaml)
   added. It publishes 80 and 443 (TCP, and UDP for HTTP/3) instead of the single
   `HTTP_PORT` mapping; Caddy needs port 80 for redirects and certificate
   challenges, and keeps its certificates in the `caddy-data` volume. It needs
   Docker Compose 2.24.4 or later.

    ```
    docker compose -f compose.yaml -f compose.https.yaml up -d
    ```

    Or put `COMPOSE_FILE=compose.yaml:compose.https.yaml` in `.env` and leave out
    the `-f` options. `HTTP_PORT` and `HTTP_BIND` then no longer apply.

Read [Before production](operate.md#before-production) before you do this with
the profile `own`.

**Your own proxy instead of Caddy?** Give it the same routes, pass the original
`Host` and `X-Forwarded-Proto`, and see [`PUBLIC_URL`](#public_url-behind-a-proxy)
below.

## Your own services instead of the profile

Without the profile `own`, the stack starts Caddy and the three apps only, against
the Keycloak, Operaton and PostgreSQL you name in `.env` (your own, or IOU's once
they are set up for you; see
[Each service: your own or IOU's](index.md#each-service-your-own-or-ious)):

```
KEYCLOAK_URL=https://keycloak.example.org
OPERATON_URL=https://operaton.example.org          # public base, without /engine-rest
OPERATON_BASE_URL=https://operaton.example.org/engine-rest
OPERATON_USERNAME=...
OPERATON_PASSWORD=...
DATABASE_URL=postgresql://lde:<password>@db.example.org:5432/lde?sslmode=require
```

Then start without the profile:

```
docker compose up -d
```

The `LOCAL_*` settings then only name two sites on Caddy that answer 502; leave
them as they are.

For RBA against your own services, see the organisation guide's
[RBA with your own services](https://github.com/open-regels/linked-data-explorer/blob/main/docs/organisation-guide.md#rba-with-your-own-services):
you create its database, its table `audit_logs` and its realm client yourself.

The two Operaton URLs have different jobs:

- **`OPERATON_BASE_URL`** is how the backend reaches the engine.
- **`OPERATON_URL`** is what the CPSV Editor records as a decision's evaluation
  endpoint (`<OPERATON_URL>/engine-rest/...`) in the Turtle it publishes. It
  should be a URL others can reach.

An Operaton of your own is any Operaton 2.x with its REST API, with an account for
the backend. A PostgreSQL of your own needs a database and a role that owns it;
the backend creates its tables at start-up. With `DATABASE_URL` empty, the
backend's asset storage (BPMN, forms, documents) is off.

### TriplyDB

There is no TriplyDB in the stack. The backend needs `TRIPLYDB_ACCOUNT` (or
`TRIPLYDB_ENDPOINT`) to start; `.env.example` reads IOU's public read account,
which needs no token.

With an account of your own on another TriplyDB:

- set `TRIPLYDB_BASE_URL` to its API and `TRIPLYDB_ACCOUNT` to your account;
- add that host to `TRIPLYDB_ALLOWED_HOSTS`: a TriplyDB call that carries a token
  goes only to those hosts;
- set `TRIPLYDB_API_TOKEN` to publish from the CPSV Editor. The token stays in the
  backend; no browser sees it. Without it, publishing answers 503 and reading
  still works.

## Keycloak

### What the backend accepts

The backend accepts a Bearer token on its state-changing routes (deploying,
saving assets, publishing) when the token:

- is signed by realm `KEYCLOAK_REALM` (default `ronl`) at `KEYCLOAK_URL`, with that
  exact URL as its issuer;
- was issued to one of `AUTH_CLIENTS` (its `azp`); default
  `linked-data-explorer,ttl-editor`;
- carries the realm role `lde-author`.

**The browser and the backend must reach Keycloak at the same URL**, because the
backend compares the token's issuer with `KEYCLOAK_URL`. In the profile `own`,
Caddy carries the Keycloak host as a network alias, so the backend reaches
Keycloak through Caddy at the URL the browser uses.

### Your own realm

The realm needs a realm role `lde-author` and two public clients,
`linked-data-explorer` for `LDE_URL` and `ttl-editor` for `EDITOR_URL`: standard
flow on, direct access grants off, PKCE method `S256`, with the app's origin as
redirect URI (`<origin>/*`), web origin and post-logout redirect URI. The realm
file
[`keycloak/ronl-realm.json`](https://github.com/open-regels/linked-data-explorer/blob/main/deploy/compose/keycloak/ronl-realm.json)
holds exactly this; you can import it, and Keycloak fills in `${LDE_URL}` and
`${EDITOR_URL}` from its environment on import. The organisation guide's
[Keycloak](https://github.com/open-regels/linked-data-explorer/blob/main/docs/organisation-guide.md#keycloak)
section lists every client setting.

With the profile `rba` the realm also needs RBA's client `ronl-business-api`, the
realm roles `citizen`, `caseworker` and `admin`, and RBA's token mappers; the realm
file holds them, and the guide's
[RBA's client and roles](https://github.com/open-regels/linked-data-explorer/blob/main/docs/organisation-guide.md#rbas-client-and-roles)
lists them.

Other client IDs? Set `LDE_KEYCLOAK_CLIENT_ID`, `EDITOR_KEYCLOAK_CLIENT_ID` and
`AUTH_CLIENTS` to match. Another realm name? Set `KEYCLOAK_REALM`.

The profile `own` imports the realm on Keycloak's first start only. Changed a URL
later? Change the client in the admin console, or start over with
`docker compose --profile own down -v`, which deletes all data.

Giving a user the role is described under
[Create a user and give it `lde-author`](try-it.md#create-a-user-and-give-it-lde-author).

### First start only

The profile `own` stores what `.env` gives it on its first start, in its volumes,
and does not read it again:

- the realm import and `KEYCLOAK_ADMIN_PASSWORD`;
- `OPERATON_USERNAME` and `OPERATON_PASSWORD` (Operaton's admin account, which the
  backend also uses) and `OPERATON_PUBLIC_READER_PASSWORD` (the read-only account
  `publicReader`);
- `POSTGRES_PASSWORD`, `LDE_DB_PASSWORD` and `OPERATON_DB_PASSWORD`, and with `rba`
  `RBA_DB_PASSWORD`.

Changing one of these in `.env` later does not change the stored one; the
containers that use it then fail to sign in. Change the password in the service
first (Keycloak's admin console, Operaton's admin app, `ALTER ROLE ... PASSWORD`
in PostgreSQL), then in `.env`, then run `docker compose --profile own up -d`.

## The settings

`compose.yaml` sets every container's environment from `.env`. The tables of every
setting are in the source:

- the LDE images: the Linked Data Explorer README,
  [Container images](https://github.com/open-regels/linked-data-explorer/blob/main/README.md#container-images);
- the CPSV Editor image: the CPSV Editor README,
  [Container image](https://github.com/open-regels/ttl-editor/blob/main/README.md#container-image);
- the RBA images: its
  [container images document](https://github.com/open-regels/ronl-business-api/blob/main/docs/container-images.md);
- what `compose.yaml` passes from `.env` to each container: the organisation
  guide,
  [The settings](https://github.com/open-regels/linked-data-explorer/blob/main/docs/organisation-guide.md#the-settings).

The frontend containers (`lde-frontend`, `ttl-editor`, and with the profile
`rba` `rba-frontend`) refuse to start while a required setting, such as
`OPERATON_URL`, is missing, and name it.

The compose file sets `DEPLOYMENT_ENV` to `prod` unless `.env` says otherwise.
Then the backend refuses to start without the Operaton credentials and
`KEYCLOAK_URL`, and does not trust IOU's test client. Test deploys without
sign-in (`TEST_DEPLOY_ENABLED`) stay off.

Three settings deserve a closer look, because they depend on how your
organisation reaches the stack.

### `CORS_ORIGIN`

The backend answers browser calls only from the origins in `CORS_ORIGIN`. The
compose file sets three: `LDE_URL`; `EDITOR_URL`, since the CPSV Editor
validates, deploys, evaluates and publishes through this backend; and `RBA_URL`,
since RBA's frontend reads the bundle list from it. Run the editor
on another origin, or point another app at this backend? Add its origin.

### `PUBLIC_URL` behind a proxy

`PUBLIC_URL` is where the backend is reached from outside; the OpenAPI documents
(`<LDE_URL>/v1/openapi.json` and `/v2/openapi.json`) name it as their server.
Caddy passes the original `Host` and `X-Forwarded-Proto`, so the backend would get
it right without; the compose file sets it to `LDE_URL` anyway, so a proxy in
between that rewrites `Host` (such as nginx with its default
`proxy_set_header Host $proxy_host`) cannot change it. It must be an origin:
`http` or `https`, no path; the backend refuses to start otherwise.

### The CSP report endpoint

The explorer sends a report-only Content-Security-Policy whose `connect-src`
admits `BACKEND_URL` and `KEYCLOAK_URL`. Browsers report violations to the backend
at `<LDE_URL>/v1/csp-reports`; that path is part of `/v1`, so Caddy already routes
it. It is not a setting. The backend logs each report.
