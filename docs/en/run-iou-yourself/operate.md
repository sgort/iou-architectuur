---
scope: cross-cutting
verified:
  date: 2026-12-20
  against:
    CPSV Editor: "f0aea8a"
    Linked Data Explorer: "5118c17"
---

# Operate and upgrade

This page covers running the stack once it is up: where the logs are, how to move
to a new version, and what the profile `own` leaves for you to do before
production.

## Logs

Every container logs to its console:

```
docker compose logs -f lde-backend
```

The compose file rotates Docker's log files: 10 MB, three files per container.

The backend also writes `logs/combined.log` and `logs/error.log`, which never
rotate. The compose file keeps them in a 64 MB in-memory filesystem: they are lost
on a restart, and the backend keeps serving when it is full. Use the console
output.

## Upgrading

```mermaid
flowchart LR
    A["Pick a version"] --> B["Read and verify<br/>each digest"]
    B --> C["Update the image lines<br/>and the compose files"]
    C --> D["Back up<br/>the database"]
    D --> E["pull, up -d"]
```

1. **Pick the new version.** Read the digest of each image and verify it:

    ```
    docker buildx imagetools inspect ghcr.io/open-regels/<image>:<version>
    gh attestation verify oci://ghcr.io/open-regels/<image>@sha256:<digest> --owner open-regels
    ```

2. **Change the three image lines in `.env`** to
   `<image>:<version>@sha256:<digest>`. Take `compose.yaml`, `compose.https.yaml`,
   `Caddyfile` and `.env.example` from the same release too (see
   [Which version of the files](try-it.md#get-the-compose-files)), and carry any
   new setting in `.env.example` over to your `.env`: a new image version can need
   a new route or setting.
3. **Back up the database.** The backend runs its database migrations at start-up;
   a failed migration stops the container and says why in its log.
4. **Pull and start:**

    ```
    docker compose pull
    docker compose up -d
    ```

    Add `--profile own` if you use it.

The Linked Data Explorer and the CPSV Editor are released separately, so their
versions differ.

## Before production

### What the profile `own` is

The profile `own` is for evaluation. As it stands:

- Keycloak runs in development mode (`start-dev`), on its own file database;
- the backend uses Operaton's admin account (the only other account is the
  read-only `publicReader`);
- PostgreSQL runs with the stack, and nothing backs it up;
- Keycloak 23 is end of life and gets no security fixes.

An organisation that runs its own services in production runs them properly:
Keycloak in production mode on a real database, with HTTPS; Operaton with a
service account for the backend that has only what it needs; PostgreSQL with
backups and TLS. And it serves every origin over HTTPS.

### Admin interfaces and `ADMIN_ALLOW`

By default Caddy listens on `127.0.0.1` only (`HTTP_BIND`). With
`HTTP_BIND=0.0.0.0` or `compose.https.yaml`, Caddy serves every site to anyone
who reaches the port, an `http://*.localhost` site included: a client only has to
send that `Host` header. Two parts of the profile `own` do not belong there:

- Keycloak's admin console (`/admin`, and the `master` realm under
  `/realms/master`), protected by `KEYCLOAK_ADMIN_PASSWORD` alone;
- Operaton's web apps (Cockpit, Tasklist, Admin) and its credentialed REST API,
  where the admin account the backend also uses can deploy processes, and a
  process can run code on the engine.

So a client outside `ADMIN_ALLOW` gets 403 on Keycloak's admin console and master
realm, on Operaton's web apps, and on every Operaton request that carries
credentials. `ADMIN_ALLOW` takes space-separated CIDRs in `.env`, such as
`ADMIN_ALLOW=192.0.2.0/24 2001:db8::/32` for your administrators' networks.
Unset, it is `private_ranges` (this machine and private networks); set but empty,
it admits no one.

The Keycloak site also refuses, with 400, every path that contains a `;`, encoded
or not: Keycloak ignores `;` parameters in a path, so `/realms/master;x/...` would
otherwise reach the master realm past the gate.

!!! note "The gate is only as good as the address Caddy sees"
    Where Docker does not keep the client's address (Docker Desktop, or a
    connection through Docker's userland proxy), every client looks like a private
    address and the gate is open to all of them. Check from outside the allowlist
    before you rely on it; a VPN in front of the server does not have this limit.
    The organisation guide's
    [Before production](https://github.com/open-regels/linked-data-explorer/blob/main/docs/organisation-guide.md#before-production)
    lists the `curl` checks and the answers to expect.

### What stays open

Open to everyone, also from outside `ADMIN_ALLOW`:

- the realm `ronl`, which the apps and the backend use;
- Operaton's public paths: reading the rules (definitions, their XML,
  deployments) and evaluating a decision. Caddy forwards these as the read-only
  account `publicReader`, with CORS on those paths only. Every other
  `/engine-rest` path needs the caller's own credentials (without them: 401).

These Operaton rules are the ones IOU's own production engine runs with: the file
`operaton-engine-rest.caddy` is copied unchanged from the RONL Business API, where
a test harness proves them. The one-shot container `operaton-accounts` creates
`publicReader` and its permissions.

The backend reaches Operaton directly (`OPERATON_BASE_URL`), not through Caddy, so
it does not depend on the gate. The CPSV Editor is not affected either: its
browser never calls Operaton, since deploy and evaluate go through the backend. It
only records `<OPERATON_URL>/engine-rest/decision-definition/key/<key>/evaluate`
in the Turtle it publishes, and that is one of the public paths, so the published
link works for anyone, without credentials.

Weigh this against the PSA's decision that the engine is never reachable from
outside (AB-13, in
[chapter 9](../psa/09-technical-infrastructure.md)).
