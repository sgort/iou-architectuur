---
component: RONL Business API
---

# Keycloak Deployment (VM)

Keycloak runs in Docker, as two fully isolated instances on two VMs. Each has its own PostgreSQL database container (`postgres:16-alpine`, pinned by digest) and the custom RONL theme.

| | ACC — `acc.keycloak.open-regels.nl` | PROD — `keycloak.open-regels.nl` |
|---|---|---|
| VM | `vm-cprmv-acc`, next to ACC CPRMV, behind CPRMV's Caddy (since 22 December 2026) | the production VM (`open-regels.nl`), behind its own Caddy |
| Configuration | `deployment/keycloak-acc/` | `deployment/vm/keycloak/prod/` |
| Deployed by | a reconciler on the VM, from what is merged into `acc` — see [ACC: deployed by a reconciler](#acc-deployed-by-a-reconciler) | hand — see [PROD: deployed by hand](#prod-deployed-by-hand) |
| Image | Keycloak 23.0, pinned by digest | Keycloak 23.0 |

The theme exists once in the repository, in `keycloak-themes/ronl/`. The local stack loads it from there, the ACC reconciler puts it in place on the ACC VM, and on the production VM the `/opt/keycloak/themes` folder that its compose file mounts is filled from it by hand. Automating the production VM is [#196](https://github.com/open-regels/ronl-business-api/issues/196).

ACC's step-by-step runbook — the reconciler, its status, the hold file, recovery and installation — is `deployment/keycloak-acc/README.md` in the repository. This page summarises it.

<figure markdown style="width:100%; margin:0;">
  ![Screenshot: Keycloak Custom Theme Login Page](../../../../assets/screenshots/ronl-keycloak-digid-login.png)
  <figcaption>Custom RONL theme matching MijnOmgeving design with blue gradient header</figcaption>
</figure>

---

## Repository structure

```
ronl-business-api/
├── deployment/keycloak-acc/        # ACC, on vm-cprmv-acc
│   ├── compose.yml                 # Keycloak and its PostgreSQL; with the theme, the release
│   ├── .env.example                # the two passwords (placed by hand, mode 0600)
│   ├── keycloak-acc.caddy          # the site for CPRMV's Caddy, with the admin gate
│   ├── reconciler/                 # reconcile.sh, its systemd timer, install.sh, bats tests
│   ├── test/                       # compose and workflow tests, the site harness
│   └── README.md                   # the runbook
├── deployment/vm/keycloak/
│   └── prod/
│       ├── docker-compose.yml      # PROD configuration; mounts /opt/keycloak/themes
│       └── .env.example            # PROD environment template
├── keycloak-themes/
│   └── ronl/                       # Custom RONL theme — the one copy
│       └── login/
│           ├── login.ftl           # FreeMarker template
│           ├── theme.properties
│           ├── resources/css/
│           │   ├── flevoland-tokens.css  # Copy of Flevoland IT's token file
│           │   └── login.css       # Custom styles, on those tokens
│           └── messages/
│               └── messages_nl.properties
└── config/keycloak/
    └── ronl-realm.json             # Realm configuration (users, clients, mappers)
```

---

## Prerequisites

On the production VM (Ubuntu 24.04 LTS); the ACC VM is set up as CPRMV's — see [CPRMV VM deployment](../../../cprmv-api/developer/vm-deployment.md):

- Docker Engine 24+
- Docker Compose 2.x
- Domain `open-regels.nl` with DNS configured
- Ports 80 and 443 open
- Caddy running (see [Caddy Deployment](caddy.md))
- SSH access restricted to authorized IPs

---

## Custom RONL Theme

The RONL theme provides a consistent visual experience from the MijnOmgeving landing page through the authentication flow.

<figure markdown style="width:100%; margin:0;">
  ![Screenshot: the RONL-themed Keycloak login form, headed MijnOmgeving · Demo portaal van Open Regels, with username and password fields, Inloggen and Terug naar inlogkeuze, and no Flevoland (Entra ID) button](../../../../assets/screenshots/ronl-theme-consistency.png)
  <figcaption>The Keycloak login form in the RONL theme. It offers no Flevoland (Entra ID) button: Flevoland employees reach Entra ID through the landing page.</figcaption>
</figure>

### Theme Features

**Visual Design:**

- ✅ Flevoland's colours for every tenant: Keycloak has one client for all tenants and cannot tell them apart before sign-in, so the page uses Flevoland IT's semantic tokens (`flevoland-tokens.css`), with a header gradient from the brand primary to its active shade. The DigiD, eHerkenning and eIDAS buttons keep their own colours. The front end's *Verbinding maken...* screen uses the same blues
- ✅ Modern rounded input fields with focus states
- ✅ Custom styled buttons with hover animations
- ✅ Responsive mobile-first design
- ✅ Dutch language throughout
- ✅ Identity provider button styling (DigiD/eHerkenning/eIDAS)

**Technical:**

- ✅ FreeMarker templates for login flow
- ✅ Custom CSS with government colour schemes
- ✅ Dutch translations (messages_nl.properties)
- ✅ Optimised for accessibility (WCAG 2.1 AA)
- ✅ Caseworker context banner via `loginHint` sentinel detection
- ✅ "← Terug naar inlogkeuze" cancel link using `history.go(-2)`

### Theme Structure

```
ronl/login/
├── login.ftl                          # Main login template
├── theme.properties                   # Theme configuration; styles=css/flevoland-tokens.css css/login.css
├── resources/
│   └── css/
│       ├── flevoland-tokens.css       # Kept in step by `npm run sync:keycloak-tokens` and a test
│       └── login.css                  # Custom styles, semantic tokens only
└── messages/
    └── messages_nl.properties         # Dutch translations (40+ strings)
```

**Key CSS Components:**

```css
/* Blue gradient header */
#kc-header {
  background: linear-gradient(to right, #2563eb, #1d4ed8);
  color: white;
  padding: 2rem;
  text-align: center;
}

/* Rounded modern inputs */
.pf-c-form-control {
  border-radius: 0.5rem;
  border: 1px solid #e5e7eb;
  padding: 0.75rem 1rem;
}

/* Styled login button */
#kc-login {
  background: linear-gradient(to right, #3b82f6, #2563eb);
  border-radius: 0.75rem;
  padding: 0.875rem;
  font-weight: 600;
  transition: all 0.2s;
}
```

### Caseworker context banner

The `login.ftl` template distinguishes citizen and caseworker login using a sentinel value passed via Keycloak's `login_hint` parameter. When `AuthCallback.tsx` calls `keycloak.login({ loginHint: '__medewerker__' })`, Keycloak populates `login.username` with this sentinel before rendering `login.ftl`.

The template detects the sentinel at the top of the file:

```freemarker
<#assign isMedewerker = (login.username!'') == '__medewerker__'>
```

When `isMedewerker` is true:

- The page `<header>` section renders **"Medewerker portaal"** instead of the default "Inloggen" title
- An indigo context banner is rendered above the form:

```freemarker
<#if isMedewerker>
<div id="kc-context-banner" class="kc-context-medewerker">
    <!-- briefcase SVG icon -->
    Inloggen als gemeentemedewerker
</div>
</#if>
```

- The username `<input>` suppresses the sentinel so the caseworker sees an empty field:

```freemarker
<input ... value="<#if !isMedewerker>${(login.username!'')}</#if>" ... />
```

The corresponding CSS in `login.css`:

```css
#kc-context-banner {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.625rem 1rem;
  margin-bottom: 1.5rem;
  background: #f0f4ff;
  border: 1px solid #c7d7fd;
  border-radius: 8px;
  color: #3730a3;
  font-size: 0.875rem;
  font-weight: 500;
}
```

No JavaScript is involved — all detection and suppression happens server-side in FreeMarker before the HTML reaches the browser.

### Cancel link

Both citizen (test/fallback) and caseworker login forms include a "← Terug naar inlogkeuze" link below the submit button. It uses `history.go(-2)` to skip over the `/auth` intermediate route:

```freemarker
<div id="kc-cancel-container">
    <a id="kc-cancel" href="${client.baseUrl!'/'}"
       onclick="history.go(-2); return false;" tabindex="7">
        <!-- left-arrow SVG -->
        Terug naar inlogkeuze
    </a>
</div>
```

The `href` fallback (`client.baseUrl`) points to the frontend root URL configured in Keycloak Admin → Clients → `ronl-business-api` → Root URL. This is only used if JavaScript is disabled. The `history.go(-2)` skip is necessary because the browser history stack at this point is: `/ → /auth → [Keycloak]`, and `history.back()` would land on `/auth`, which immediately redirects back to Keycloak.

!!! note "When a theme change takes a restart"
    On the production VM a change to `.ftl` or `.css` files takes effect after a container restart; it does not need an image rebuild. On ACC the reconciler swaps the theme in place while Keycloak runs `start-dev`, without a restart.

---

## ACC: deployed by a reconciler

ACC Keycloak runs on `vm-cprmv-acc`, the VM that also runs ACC CPRMV, and is reached through CPRMV's Caddy. Nobody deploys it by hand: a merge into `acc` reaches the VM within minutes. The same model deploys the ACC process engine — see [Operaton deployment](operaton.md) — and follows CPRMV's framework for its own VM.

**A release is content, not a commit.** The release is the content of `deployment/keycloak-acc/compose.yml` and `keycloak-themes/ronl/`. A systemd timer runs the reconciler every 2 minutes as the system user `keycloak-acc`; it fetches `acc` from GitHub (nothing connects in) and deploys only when the release changed. Any other merge changes nothing on the VM.

- **Theme only**: the theme is swapped in place, with no restart and nobody signed out.
- **Anything else**: a `pg_dump` of the database first, into `/opt/keycloak-acc/backups/` (mode 0600, the newest five kept), then `docker compose up -d --wait`. If the dump fails, nothing is deployed. If Keycloak is recreated, everyone is signed out of ACC.
- **Verification**: both services healthy, the discovery document names the issuer `https://acc.keycloak.open-regels.nl/realms/ronl` (the check sends `X-Forwarded-Proto: https`), and the theme is in place.
- **A failed deploy** puts back the release that ran before only when the Keycloak image is identical and PostgreSQL stays on the same major version. After any other image change Keycloak may have migrated the database, so the reconciler restores nothing and writes the hold file itself.
- **The hold file** (`/opt/keycloak-acc/hold`) stops all deploys and restores while manual work is done; its first line is published in the status, so it carries an issue number and nothing else.
- **`retry <release>`** takes a failed release off the failed list; **`adopt <release>`** records that a release brought up by hand runs, after checking it is healthy. Both wait for a running reconcile, through the same lock.
- **It never touches CPRMV**, the site file or the admin allowlist; those stay manual.

The reconciler publishes its state at `https://acc.keycloak.open-regels.nl/deploy-status.json` — `running`, `waiting`, `failed`, `broken` or `held`, with the running release, its image digests and whether the installed reconciler matches the repository's. `.github/workflows/keycloak-acc-status.yml` reads it daily and opens an issue when something is off (see [CI/CD](../cicd.md)). `deployment/keycloak-acc/reconciler/install.sh` installs or updates the reconciler (user `keycloak-acc`, files under `/opt/keycloak-acc`).

**The admin gate.** The site file `deployment/keycloak-acc/keycloak-acc.caddy` lets the admin console, the admin API and the `master` realm answer only to the addresses on an allowlist kept on the VM. Everyone else gets 403; a path with a `;` path parameter, which could bypass the gate, gets 400 from everyone; and with the list missing or empty nobody gets in, so the gate fails closed ([#551](https://github.com/open-regels/ronl-business-api/issues/551)). Sign-in to `ronl` is never gated. The site file is changed in the repository, validated by CI against CPRMV's Caddy, and copied to the VM by hand. The gate covers ACC.

**The move.** On 22 December 2026 ACC Keycloak moved from the production VM to `vm-cprmv-acc`, with the same image, hostname and realm signing keys; `scripts/keycloak-compare-realms.sh` compared the two instances before DNS moved. The old VM's ACC Keycloak and `deployment/vm/keycloak/acc/` are removed ([#584](https://github.com/open-regels/ronl-business-api/pull/584)).

---

## PROD: deployed by hand

Production Keycloak runs on the production VM, from `deployment/vm/keycloak/prod/`, and is deployed by hand: copy the compose file and the realm file to the VM, create `.env` with the admin password (mode 0600), start it with `docker compose up -d`, and set the realm's login theme to `ronl` and its localization (`nl` default, `nl` and `en` supported) in the admin console. Test a change on ACC first, deploy during a maintenance window, and keep PROD's admin password separate from ACC's.

<figure markdown style="width:100%; margin:0;">
  ![Screenshot: Keycloak Admin Console Theme Configuration](../../../../assets/screenshots/ronl-keycloak-admin-theme-config.png)
  <figcaption>Keycloak Admin Console showing theme selection</figcaption>
</figure>

Moving production onto a reconciler as well is [#196](https://github.com/open-regels/ronl-business-api/issues/196).

---

## Realm import

The local stack and PROD's `docker-compose.yml` start Keycloak with `--import-realm` and mount `ronl-realm.json` into `/opt/keycloak/data/import/`. Keycloak imports the file only when the realm `ronl` does not exist yet — on a new environment's first start. ACC's `compose.yml` imports nothing: its realm came with its database when it moved. The file configures:

- **Realm `ronl`** with brute-force protection
- **Client `ronl-business-api`** (public, with PKCE and a redirect allow-list) and the machine-to-machine clients
- **Protocol mappers** for the tenant (`municipality`, `organisation_type`), the assurance level (`loa`), the realm roles, the citizen's `bsn`, the employee id and the signer's name and e-mail address
- **Realm roles** and **test users** with per-municipality attributes
- **Token lifespans:** access token 15 minutes, SSO session idle 30 minutes, SSO session max 10 hours

The full contents are listed in [Keycloak Realm Configuration](../../reference/keycloak-realm.md).

### Changing the realm on ACC and PROD

ACC and PROD are **not** re-imported after `config/keycloak/ronl-realm.json` changes. Once a realm exists, an import either skips what is already there or, with `--override true`, replaces the realm and discards what the environment configured by hand — redirect URIs, web origins, client secrets, the Entra identity provider, and the roles granted to employees.

Changes reach those realms through the admin REST API instead, with the idempotent scripts in `scripts/`:

| Change | Script |
|---|---|
| New realm roles, such as `rip-*` or `besluit-*` | `keycloak-add-rip-roles.sh`, with `ROLE_PREFIX` for roles other than `rip-` |
| The `email`, `given_name` and `family_name` token claims for ValidSign | `keycloak-add-token-claim-mappers.sh` |
| The Entra ID identity provider for Flevoland, with the token storage eDOCS needs: stored tokens, the `broker` `read-token` role in `default-roles-ronl`, and the `broker-roles` client mapper on `ronl-business-api` | `keycloak-add-entra-idp.sh` |
| The `lde-author` role and the clients `linked-data-explorer` and `ttl-editor`, with which the Linked Data Explorer and the ttl-editor sign in; optionally the `lde-e2e` client and user, and the `test-author-flevoland` account (see [Keycloak realm](../../reference/keycloak-realm.md#clients-added-by-script-linked-data-explorer-and-ttl-editor)) | `keycloak-add-lde-clients.sh` |
| The redirect URIs, web origins, post-logout URIs and PKCE requirement of `ronl-business-api` | `keycloak-restrict-rba-client.sh` |
| The `brp-raadpleger` role, its place in the `caseworker` composite, the `bsn` protocol mapper and the test citizens' `bsn` attribute | `keycloak-add-brp-raadpleger.sh` |
| The `lde-batch` realm role and the confidential `lde-batch` client, whose service account holds it, with which the Linked Data Explorer's nightly DSO map workflow signs in | `keycloak-add-dso-map-client.sh` |

```bash
# From a checkout of ronl-business-api, in Git Bash. Creates the five besluit-* roles;
# GRANT_USER empty grants them to nobody (its default, test-infra-flevoland, applies only to rip-).
KEYCLOAK_URL=https://acc.keycloak.open-regels.nl ROLE_PREFIX=besluit- GRANT_USER= \
  bash scripts/keycloak-add-rip-roles.sh
```

Each script prompts for the Keycloak admin password when `ADMIN_PASSWORD` is unset; `keycloak-add-rip-roles.sh`, `keycloak-add-entra-idp.sh`, `keycloak-add-lde-clients.sh`, `keycloak-restrict-rba-client.sh`, `keycloak-add-brp-raadpleger.sh` and `keycloak-add-dso-map-client.sh` also accept `--dry-run`. `keycloak-add-lde-clients.sh` needs `LDE_ORIGIN` and `TTL_ORIGIN` as well, and refuses its two test-account options, `--with-e2e` and `--with-test-author`, against production. It recognises production by the host name in `KEYCLOAK_URL`, `keycloak.open-regels.nl`, whatever else the URL carries — scheme, credentials, port, path, query, a trailing dot or letter case — and refuses them too when it can read no host, so the guard fails closed; an IP address is not recognised, so never point the script at production by address. `scripts/keycloak-add-lde-clients.test.mjs` tests the guard, in CI's `audit` job. Against ACC the scripts work only from an address on the ACC admin allowlist, since they use the admin API (see [the admin gate](#acc-deployed-by-a-reconciler)). Test users and per-user roles are added in the admin console. See [Entra ID — Rolling out to an environment](entra-id.md#rolling-out-to-an-environment) for the order in which to run them.

`keycloak-restrict-rba-client.sh` needs `RBA_ORIGINS`, exact origins without a path or wildcard, and after each change asks the authorization endpoint whether those origins and a foreign one are accepted and whether PKCE is required; `--probe` does only that, without an admin password. Run it with `--enforce-pkce` only once a frontend that sends PKCE is deployed on the tier, because Keycloak then refuses every sign-in without it. Run `keycloak-add-brp-raadpleger.sh` on a tier before a backend that checks the `bsn` claim reaches it.

`keycloak-compare-realms.sh` compares realm `ronl` on two instances through the admin API — signing keys, the realm's partial export with its identity providers, and per user the roles and provider links — read-only. It exits 0 with no differences, 1 with differences (printed per section) and 2 when a side could not be read, which is never reported as equal. It was the check before ACC Keycloak's DNS moved.

`keycloak-add-dso-map-client.sh` creates no user and no password, so it is meant for every environment, production included. It updates whatever exists in place and keeps the client secret Keycloak generated on an earlier run. The client carries its own realm roles mapper, because the `ronl` realm defines its own client scopes and the built-in `roles` scope cannot be counted on. It ends by signing in as the client, checking the token for what the Linked Data Explorer backend requires, and printing the client secret — run it in a terminal of your own, since that output is the only place the secret appears.

---

## Updating the Theme

When theme files change (CSS updates, translations, etc.):

### Step 1 — Update in repository

```bash
cd ~/Development/ronl-business-api

# On a feature branch: change the theme files
nano keycloak-themes/ronl/login/resources/css/login.css
# After a change to Flevoland IT's token file, refresh the theme's copy
npm run sync:keycloak-tokens

git add keycloak-themes/
git commit -m "style: update Keycloak theme styling"
git push origin <your-branch>   # then open a pull request into acc
```

A change under `keycloak-themes/` runs the acceptance frontend workflow, whose suite holds the theme's guard tests (`keycloak-theme.test.ts`, `css-hex.test.ts`), and on promotion the production frontend workflow, for the same reason. Neither ships the theme. On ACC the reconciler deploys it once the pull request is merged; on PROD it is deployed by hand after the promotion.

### Step 2 — Deploy to the production VM

On ACC there is nothing to do: the reconciler swaps the theme in place. On the production VM:

```bash
# Create new tarball
cd keycloak-themes
tar -czf ronl-theme.tar.gz ronl/

# Upload to VM
scp ronl-theme.tar.gz user@your-vm:/tmp/

# SSH into VM
ssh user@your-vm

# Extract and replace
cd /tmp
tar -xzf ronl-theme.tar.gz
sudo rm -rf /opt/keycloak/themes/ronl
sudo mv ronl /opt/keycloak/themes/
sudo chown -R 1000:1000 /opt/keycloak/themes/ronl
sudo chmod -R 755 /opt/keycloak/themes/ronl

# Restart Keycloak
cd ~/keycloak/prod
docker compose restart keycloak-prod

# Wait 30 seconds
sleep 30

# Test in browser (incognito mode)
```

**Note:** Keycloak caches themes. Always test in incognito/private browsing mode or clear browser cache.

---

## Backup

### Database Backup

On ACC the reconciler dumps the database before every deploy that restarts Keycloak, into `/opt/keycloak-acc/backups/` on the ACC VM (mode 0600, the newest five kept); a restore follows the runbook. That is a dump per deploy, not a scheduled backup.

On the production VM:

```bash
# Daily backup of PROD Keycloak database
docker exec keycloak-postgres-prod pg_dump -U keycloak keycloak \
  > /backup/keycloak-prod-$(date +%Y%m%d).sql
```

Store backups off-VM (e.g., Azure Blob Storage with a 30-day retention policy).

### Theme Backup

Theme files are version-controlled in the Git repository:
- `keycloak-themes/ronl/`

No separate backup needed—restore from Git if needed.

### Volume Backup

For complete binary backup of the PostgreSQL data volume:

```bash
# Weekly volume backup, on the production VM
docker run --rm \
  -v keycloak-prod-db-data:/data \
  -v /backup:/backup \
  alpine tar czf /backup/keycloak-prod-$(date +%Y%m%d).tar.gz /data
```

---

## Monitoring

### Health Checks

```bash
# ACC health
curl https://acc.keycloak.open-regels.nl/health/ready
curl https://acc.keycloak.open-regels.nl/realms/ronl/.well-known/openid-configuration

# PROD health
curl https://keycloak.open-regels.nl/health/ready
curl https://keycloak.open-regels.nl/realms/ronl/.well-known/openid-configuration
```

### ACC deploy status

```bash
curl -s https://acc.keycloak.open-regels.nl/deploy-status.json | jq
```

`keycloak-acc-status.yml` reads the same file daily. On the ACC VM the reconciler's log is `journalctl -u keycloak-acc-reconcile.service`.

### Container Status

```bash
# On the production VM
docker ps | grep keycloak
# Should show: (healthy) status

# Check resource usage
docker stats keycloak-prod --no-stream
```

### Log Monitoring

```bash
# View recent logs
docker compose logs keycloak-prod --tail 100

# Follow logs in real-time
docker compose logs keycloak-prod -f

# Check for errors
docker compose logs keycloak-prod | grep -i error
docker compose logs keycloak-prod | grep -i exception
```

---

## Troubleshooting

The commands below are for the production VM, whose containers are `keycloak-prod` and `keycloak-postgres-prod`. On ACC, start from the deploy status and the reconciler's journal: the containers there are `keycloak-acc` and `keycloak-acc-postgres`, and manual work starts with the hold file — see `deployment/keycloak-acc/README.md`.

### Theme not appearing in dropdown

**Symptoms:** Theme `ronl` not visible in Keycloak Admin Console theme dropdown.

**Cause:** Theme files not properly mounted or container not recreated.

**Solution:**

```bash
# Verify theme exists in container
docker exec keycloak-prod ls -la /opt/keycloak/themes/ronl/login/

# Should show: login.ftl, theme.properties, resources/, messages/

# If empty, check docker-compose.yml has volume mount
# Then recreate container
docker compose down
docker compose up -d
```

### Theme selected but not applied

**Symptoms:** Theme selected in Admin Console but still seeing default Keycloak theme.

**Cause:** Browser cache or theme not properly configured.

**Solution:**

```bash
# 1. Clear browser cache or use incognito mode
# 2. Verify theme is actually selected
# Admin Console → Realm Settings → Themes → Login Theme = ronl

# 3. Check theme files are valid
docker exec keycloak-prod cat /opt/keycloak/themes/ronl/login/theme.properties

# Should contain:
# parent=base
# import=common/keycloak
# locales=nl,en

# 4. Check logs for theme errors
docker compose logs keycloak-prod | grep -i theme
```

### CSS not loading

**Symptoms:** Login page shows but styling is broken.

**Cause:** CSS file permissions or path incorrect.

**Solution:**

```bash
# Check CSS file exists
docker exec keycloak-prod ls -la /opt/keycloak/themes/ronl/login/resources/css/login.css

# Check permissions (should be 644)
docker exec keycloak-prod stat /opt/keycloak/themes/ronl/login/resources/css/login.css

# If wrong, fix on VM:
sudo find /opt/keycloak/themes/ronl -type f -exec chmod 644 {} \;
docker compose restart keycloak-prod
```

### Caseworker banner not appearing

**Symptoms:** Caseworker login shows generic Keycloak form without the indigo banner or "Medewerker portaal" title.

**Cause 1:** Outdated `login.ftl` on the server — the sentinel detection code is missing.

**Solution:** Verify the installed template:
```bash
docker exec keycloak-prod grep -n 'isMedewerker' \
  /opt/keycloak/themes/ronl/login/login.ftl
# Should return line numbers for the assign and if blocks
```
If nothing is returned, redeploy the theme files and restart the container.

**Cause 2:** `sessionStorage` is not carrying `selected_idp = medewerker` to `/auth`.

**Solution:** Open DevTools → Application → Session Storage → `http://localhost:5173` (or the ACC URL). Confirm `selected_idp` equals `medewerker` before the `/auth` route is hit. If it is missing or a different value, the `startMedewerkerLogin` call in `LoginChoice.tsx` is not firing correctly — the top-bar **Inloggen** button and the board cards both go through it.

### Username field pre-filled with `__medewerker__`

**Symptoms:** The caseworker login form shows `__medewerker__` in the username field.

**Cause:** The `login.ftl` on the server does not include the sentinel suppression condition on the `value` attribute.

**Solution:** The input must use:
```freemarker
value="<#if !isMedewerker>${(login.username!'')}</#if>"
```
Ensure the deployed `login.ftl` matches the version in the repository and restart the container.

### Dutch translations not working

**Symptoms:** Theme applied but text still in English.

**Cause:** Locale not configured or messages file missing.

**Solution:**

```bash
# 1. Check messages file exists
docker exec keycloak-prod ls -la /opt/keycloak/themes/ronl/login/messages/messages_nl.properties

# 2. Verify realm localization settings
# Admin Console → Realm Settings → Localization
# - Internationalization: ON
# - Default Locale: nl
# - Supported Locales: nl, en (both checked)

# 3. Check user's browser language preference
# Browser should be set to Dutch (nl-NL) or accept Dutch as preferred language
```

### Container unhealthy after restart

**Symptoms:** Container starts but health check fails.

**Cause:** Database connection issues or Keycloak startup timeout.

**Solution:**

```bash
# Check database is running
docker ps | grep postgres-prod

# Check database logs
docker compose logs keycloak-postgres-prod --tail 50

# Check Keycloak logs for database connection errors
docker compose logs keycloak-prod | grep -i "database\|connection\|jdbc"

# If database is healthy, increase health check timeout
# In docker-compose.yml:
healthcheck:
  start_period: 90s  # Increase from 60s
```

### Realm not imported on first start

**Symptoms:** Keycloak starts but realm `ronl` doesn't exist.

**Cause:** Realm file not mounted or import flag missing.

**Solution:**

```bash
# Check realm file is mounted
docker exec keycloak-prod ls -la /opt/keycloak/data/import/

# Should show: ronl-realm.json

# Check command includes import flag
# In docker-compose.yml command section:
command:
  - start-dev
  - --import-realm  # Must be present

# Manually import if needed
docker exec keycloak-prod /opt/keycloak/bin/kc.sh import \
  --file /opt/keycloak/data/import/ronl-realm.json
```

---

## Security Considerations

### Production Hardening

For PROD deployment:

1. **Use production mode:** Change `start-dev` to `start` in docker-compose.yml
2. **Enable HTTPS:** Keycloak should be behind Caddy with SSL
3. **Strong passwords:** Use 32+ character random passwords for admin
4. **Restrict admin access:** Limit admin console access to specific IPs
5. **Enable MFA:** Configure TOTP for admin accounts
6. **Regular updates:** Keep Keycloak and PostgreSQL updated
7. **Audit logging:** Enable and monitor Keycloak admin events

### Network Security

- ✅ Keycloak not directly exposed (behind Caddy reverse proxy)
- ✅ PostgreSQL only accessible within Docker network
- ✅ No unnecessary ports exposed
- ✅ VM firewall configured (ports 22, 80, 443 only)
- ✅ SSH restricted to authorized IPs

### Secrets Management

- ❌ Never commit `.env` files to Git
- ❌ Never commit admin passwords to Git
- ✅ Store passwords in password manager (1Password, Bitwarden)
- ✅ Keep separate passwords for ACC and PROD
- ✅ Rotate passwords regularly (quarterly recommended)

---

## URLs

**ACC Environment:**

- **Admin Console:** https://acc.keycloak.open-regels.nl/admin — only from an address on the admin allowlist
- **Deploy status:** https://acc.keycloak.open-regels.nl/deploy-status.json
- **Health Check:** https://acc.keycloak.open-regels.nl/health/ready
- **Realm:** https://acc.keycloak.open-regels.nl/realms/ronl
- **OIDC Config:** https://acc.keycloak.open-regels.nl/realms/ronl/.well-known/openid-configuration
- **Test Login:** https://acc.mijn.open-regels.nl

**PROD Environment:**

- **Admin Console:** https://keycloak.open-regels.nl/admin
- **Health Check:** https://keycloak.open-regels.nl/health/ready
- **Realm:** https://keycloak.open-regels.nl/realms/ronl
- **OIDC Config:** https://keycloak.open-regels.nl/realms/ronl/.well-known/openid-configuration
- **Production Portal:** https://mijn.open-regels.nl

---

## Related Documentation

- [Authentication & IAM Features](../../features/authentication-iam.md) — Keycloak integration overview
- [Login Flow User Guide](../../user-guide/archive/login-flow.md) — End-user authentication experience
- [Frontend Development](../frontend-development.md) — Keycloak JS adapter integration
- [Deployment Overview](overview.md) — Full deployment architecture
- [Caddy Reverse Proxy](caddy.md) — SSL termination and routing

---

**Questions or issues?** See [Troubleshooting](../troubleshooting.md) or contact the infrastructure team.