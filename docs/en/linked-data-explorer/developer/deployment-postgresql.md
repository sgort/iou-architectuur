---
component: Linked Data Explorer
---

# PostgreSQL Deployment

The LDE backend requires a dedicated PostgreSQL Flexible Server for each environment. This is separate from the RONL Business API's `ronl-postgres-prod` instance — see [Infrastructure decisions](#infrastructure-decisions) for the rationale.

---

## Provisioning

### 1 — Create the Flexible Server

Create one server per environment in the Azure Portal or via CLI:

- ACC: resource group `RONL-Preproduction`
- PROD: resource group `RONL-Production`

Recommended tier: Burstable, 1–2 vCores.

### 2 — Create the database and user

Connect to the new server as the admin user and run:
```sql
CREATE USER lde_user WITH PASSWORD '<strong-password>';
CREATE DATABASE lde_assets OWNER lde_user;
GRANT ALL PRIVILEGES ON DATABASE lde_assets TO lde_user;
GRANT ALL ON SCHEMA public TO lde_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO lde_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO lde_user;
```

!!! warning "PostgreSQL 15+ public schema permissions"
    Azure PostgreSQL Flexible Server running PostgreSQL 15 or later revokes `CREATE` on the `public` schema from non-superusers by default. The `GRANT ALL ON SCHEMA public` statement is required — without it, the migration fails with `permission denied for schema public` and the backend crashes on startup.

### 3 — Configure App Settings
```bash
az webapp config appsettings set \
  --name ronl-linkeddata-backend-acc \
  --resource-group RONL-Preproduction \
  --settings \
    DATABASE_URL="postgresql://lde_user:<password>@lde-postgres-acc.postgres.database.azure.com:5432/lde_assets?sslmode=require"

```
```bash
az webapp config appsettings set \
  --name ronl-linkeddata-backend-prod \
  --resource-group RONL-Production \
  --settings \
    DATABASE_URL="postgresql://lde_user:<password>@lde-postgres-prod.postgres.database.azure.com:5432/lde_assets?sslmode=require"
```

`sslmode=require` is mandatory — Azure PostgreSQL Flexible Server enforces SSL.

### 4 — Deploy and verify

Merge a pull request into `acc`. The merge starts the ACC backend workflow, which builds and deploys the backend. On first startup `migrate()` creates all nine tables automatically — `process_definitions`, `form_schemas`, `document_templates`, `ropa_records`, `ropa_personal_data_fields`, `process_definitions_dedup_archive` and, since v2026.12.0, `dso_map_run`, `dso_map_item` and `dso_map_result` with the view `dso_map_latest` (see [DSO Quality Map](dso-quality-map.md#database)).

Check the App Service log stream for:
```
[DB] Migrations applied
Server started
```

On a database that holds two stored processes with the same organisation and process id, a warning precedes them: `[DB] Archived duplicate stored processes before enforcing uniqueness`, listing each archived row and the row kept in its place. The archived rows stay in `process_definitions_dedup_archive`; see [Asset Storage](asset-storage.md#migrations).

Then smoke-test the asset endpoints:
```bash
curl https://acc.backend.linkeddata.open-regels.nl/v1/assets/bpmn
curl https://acc.backend.linkeddata.open-regels.nl/v1/assets/forms
curl https://acc.backend.linkeddata.open-regels.nl/v1/assets/documents
```

All three should return `{"success":true,"data":[]}`.

---

## Troubleshooting

### `permission denied for schema public`

**Symptom:** Backend crashes on startup with:
```
error: permission denied for schema public
code: '42501'
```

**Cause:** Azure PostgreSQL Flexible Server (PostgreSQL 15+) does not grant `CREATE` on the `public` schema to non-superusers by default.

**Fix:** Connect as the admin user to `lde_assets` and run:
```sql
GRANT ALL ON SCHEMA public TO lde_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO lde_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO lde_user;
```

The third statement covers future tables created by migrations.

To find the server name:
```bash
az postgres flexible-server list \
  --resource-group RONL-Preproduction \
  --query "[].{name:name, host:fullyQualifiedDomainName}" \
  --output table
```

---

### SSL warning on startup

**Symptom:** Log line at startup:
```
Warning: SECURITY WARNING: The SSL modes 'prefer', 'require', and 'verify-ca' are treated
as aliases for 'verify-full'.
```

**Cause:** `pg-connection-string` v2.x warning about upcoming v3 SSL semantics. Not an error — the connection succeeds.

**Suppress (optional):** Change the connection string to use `sslmode=verify-full` explicitly:
```
DATABASE_URL=...?sslmode=verify-full
```

---

### `DATABASE_URL` not configured

**Symptom:** Log line at startup:
```
[DB] Skipping migrations — database not configured
```

The backend starts successfully but all `/v1/assets/*` endpoints return `503 DB_NOT_CONFIGURED`.

**Fix:** Add `DATABASE_URL` to the App Service Application Settings. The App Service restarts automatically when settings are saved.

---

### Health check fails after deploy (`503`)

**Symptom:** CI/CD health check step reports HTTP 503 after deployment.

**Most likely cause:** The backend is stopping on startup — the migrations failed before `app.listen()` was reached. Since v2026.12.4 `migrateOrExit()` logs *[DB] Database migrations failed; stopping* with the reason, the connection string replaced by `[DATABASE_URL]`, and exits with code 1. Check the App Service log stream for that line. A TriplyDB outage is not the cause: since v2026.12.6 it answers `200` with `status: degraded`; only Operaton down answers `503`.

To retrieve historical logs:
```bash
az webapp log download \
  --name ronl-linkeddata-backend-acc \
  --resource-group RONL-Preproduction \
  --log-file acc-logs.zip
```

---

## Infrastructure decisions

The LDE uses its own dedicated PostgreSQL Flexible Server rather than sharing the RONL Business API's `ronl-postgres` instance for three reasons:

1. **Domain isolation** — The RONL Business API's `audit_logs` database stores compliance-classified security data under a 7-year AVG/BIO retention policy. BPMN processes, form schemas, and document templates are authoring assets with entirely different lifecycle semantics. They must not share a database boundary.

2. **Operational independence** — The LDE and RONL Business API are deployed independently, live in different Azure resource groups, and serve different users. Their databases must be independently operable: independently backed up, scaled, and reset.

3. **No shared-database precedent** — The existing pattern is one service → one database → one scoped user. Introducing a second service connection to an existing database would require either sharing credentials or manually provisioning a second database user on a server that has no tooling for it.

---

## Related pages

- [Asset Storage](asset-storage.md) — write-through cache and hydration architecture
- [Local Development — PostgreSQL setup](local-development.md#postgresql-setup-local)
- [Backend Architecture](backend.md)
- [API Specification](../reference/api-specification.md) — request and response shapes for every asset route