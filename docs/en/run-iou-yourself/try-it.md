---
scope: cross-cutting
verified:
  date: 2026-12-17
  against:
    CPSV Editor: "e8eeda2"
    Linked Data Explorer: "99aa4fa"
---

# Try it on one machine

This page starts the whole stack on one machine, with the profile `own`: a local
Keycloak, Operaton and PostgreSQL next to the Linked Data Explorer and the CPSV
Editor. It is for evaluation. For a server with HTTPS, see
[Origins, Keycloak and settings](configure.md); before you publish the profile
`own`, read [Before production](operate.md#before-production).

## Before you start

- Docker with Compose v2.20 or later.
- Port 80 free, or another port (see [Port 80 taken?](#port-80-taken)).
- A way to generate secrets, such as `openssl`.

## Get the compose files

The stack lives in the Linked Data Explorer repository, in
[`deploy/compose/`](https://github.com/open-regels/linked-data-explorer/tree/main/deploy/compose):

```
git clone https://github.com/open-regels/linked-data-explorer.git
cd linked-data-explorer/deploy/compose
```

| File | What it is |
|---|---|
| [`compose.yaml`](https://github.com/open-regels/linked-data-explorer/blob/main/deploy/compose/compose.yaml) | The stack: Caddy, the backend, the explorer, the editor; profile `own` |
| [`compose.https.yaml`](https://github.com/open-regels/linked-data-explorer/blob/main/deploy/compose/compose.https.yaml) | Added on a server: Caddy on ports 80 and 443 for automatic HTTPS |
| [`.env.example`](https://github.com/open-regels/linked-data-explorer/blob/main/deploy/compose/.env.example) | Every setting, with the images pinned by tag and digest |
| [`Caddyfile`](https://github.com/open-regels/linked-data-explorer/blob/main/deploy/compose/Caddyfile) | One site per URL in `.env` |
| [`keycloak/ronl-realm.json`](https://github.com/open-regels/linked-data-explorer/blob/main/deploy/compose/keycloak/ronl-realm.json) | Realm `ronl` for the profile `own`: two public clients, role `lde-author` |
| [`postgres/init-databases.sh`](https://github.com/open-regels/linked-data-explorer/blob/main/deploy/compose/postgres/init-databases.sh) | Creates the databases `lde` and `operaton` on the first start |
| [`operaton-engine-rest.caddy`](https://github.com/open-regels/linked-data-explorer/blob/main/deploy/compose/operaton-engine-rest.caddy), [`operaton/provision-accounts.sh`](https://github.com/open-regels/linked-data-explorer/blob/main/deploy/compose/operaton/provision-accounts.sh) | Operaton's public read and evaluate paths, and its read-only account `publicReader`; both copied unchanged from the RONL Business API |

!!! note "Which version of the files"
    Take the compose files from the same release as the images you run: a new
    image version can need a new route or setting. The organisation guide names
    the repository's `v<version>` tag for this. The repository publishes no
    such tags yet; until it does, `main` carries the newest release.

## Fill in `.env`

```
cp .env.example .env
```

Replace every `change-me-...` value in `.env` with a secret of its own, for
example from `openssl rand -hex 24`. Use hex: `DATABASE_URL` carries a password,
so it must be URL-safe. The stack refuses to start the profile `own` while one of
its secrets is empty or still a `change-me-` placeholder: a one-shot container,
`preflight`, names each one it rejects.

The other defaults in `.env.example` work on one machine as they are:
`*.localhost` URLs, the profile's own Keycloak and Operaton, and IOU's public
TriplyDB read account, which needs no token.

!!! note "The image lines"
    `.env.example` pins the three images by tag and digest, but the pins it
    carries can be an acceptance build (`sha-<commit>`) or the previous release:
    the pins for a release land after it is published. To run a particular
    release, read its digests as under [Upgrading](operate.md#upgrading).

The profile `own` stores its passwords, accounts and realm on its **first** start
and does not read them again. Changing one in `.env` later does not change what is
stored; see [First start only](configure.md#first-start-only).

## Start the stack

```
docker compose --profile own up -d --wait
```

## Open the apps

- <http://lde.localhost>: the Linked Data Explorer (its API under `/v1` and `/v2`);
- <http://editor.localhost>: the CPSV Editor;
- <http://keycloak.localhost/admin>: Keycloak's admin console (the account
  `KEYCLOAK_ADMIN`);
- <http://operaton.localhost>: Operaton (the account `OPERATON_USERNAME`).

Browsers send every `*.localhost` name to this machine and treat it as a secure
context, so plain HTTP is enough here.

On `*.localhost` each name counts as a site of its own, so signing in may reload
the page or behave differently per browser. That is a limit of the evaluation
set-up; [Two origins](configure.md#two-origins) explains why.

### Port 80 taken?

Set `HTTP_PORT`, and add the port to every URL in `.env`:

```
HTTP_PORT=8090
LDE_URL=http://lde.localhost:8090
EDITOR_URL=http://editor.localhost:8090
LOCAL_KEYCLOAK_URL=http://${LOCAL_KEYCLOAK_HOST}:8090
LOCAL_OPERATON_URL=http://operaton.localhost:8090
```

Never write `:80` or `:443`: browsers leave the default port out of an origin,
and Keycloak, CORS and the redirect URIs compare origins exactly.

## Create a user and give it `lde-author`

The realm `ronl` starts without users. To sign in, create one and give it the
realm role `lde-author`. In the admin console (realm `ronl`):

1. **Users**, **Add user**.
2. On the user: **Credentials**, **Set password**.
3. **Role mapping**, **Assign role**, filter by realm roles, `lde-author`.

Or with `kcadm` in the profile's Keycloak container:

```
docker compose exec keycloak bash
K=/opt/keycloak/bin/kcadm.sh
$K config credentials --server http://localhost:8080 --realm master --user "$KEYCLOAK_ADMIN" --password "$KEYCLOAK_ADMIN_PASSWORD"
$K create users -r ronl -s username=jdoe -s enabled=true -s email=jdoe@example.org -s emailVerified=true -s firstName=J -s lastName=Doe
$K set-password -r ronl --username jdoe --new-password '<a password>' --temporary
$K add-roles -r ronl --uusername jdoe --rolename lde-author
```

A user without `lde-author` can sign in and read, but not change anything.

## Stop

```
docker compose --profile own down
```

Add `-v` to delete the data as well.
