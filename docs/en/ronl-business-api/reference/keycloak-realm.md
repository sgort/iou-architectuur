---
component: RONL Business API
---

# Keycloak Realm Configuration

The `ronl` realm is defined in `config/keycloak/ronl-realm.json`. A Keycloak imports it when it starts with `--import-realm` and has no `ronl` realm yet: a fresh local Keycloak, or a new environment. An existing realm is not re-imported. ACC and PROD keep their own realms and are changed through scripts, not by importing the file again — see [Changing the realm](#changing-the-realm).

---

## Realm settings

| Setting | Value |
|---|---|
| Realm name | `ronl` |
| Display name | RONL - Regels Overheid Nederland |
| SSL required | External requests only |
| Registration | Disabled |
| Brute force protection | Enabled |
| Max failed attempts | 5 |
| Wait increment | 60 seconds |
| Max delta time | 12 hours |

---

## Token lifespans

| Token | Lifespan |
|---|---|
| Access token | 15 minutes (`accessTokenLifespan: 900`) |
| Access token (implicit flow) | 15 minutes |
| SSO session idle | 30 minutes (`ssoSessionIdleTimeout: 1800`) |
| SSO session max | 10 hours (`ssoSessionMaxLifespan: 36000`) |
| Offline session idle | 30 days |
| Auth code | 60 seconds |

---

## Client: `ronl-business-api`

| Setting | Value |
|---|---|
| Client ID | `ronl-business-api` |
| Client authentication | Off (public client) |
| Standard flow | Enabled |
| Implicit flow | Disabled |
| Direct access grants | Enabled |
| Service accounts | Disabled |
| PKCE | Required, `S256` (`pkce.code.challenge.method`) |
| Valid redirect URIs | `http://localhost:5173/*` in the export; ACC and PROD hold their own list |
| Valid post-logout redirect URIs | `+` (the redirect URIs) |
| Web origins | `+` (the origins of the redirect URIs) |

The client is public, so it has no secret: the redirect list and PKCE are what keep an authorization code from being used elsewhere. `scripts/keycloak-restrict-rba-client.sh` applies the same settings to a live realm. PROD allows its site and the Static Web App's default address, with web origins `+`. ACC allows the same two for its own tier plus a wildcard for pull request previews, and keeps web origins at `*`, because web origins take no pattern and `keycloak-js` exchanges the code from the preview's own origin. That wildcard is an accepted risk on ACC and the script refuses it for production. Both realms require PKCE.

---

## Protocol mappers

The following protocol mappers are configured on the `ronl-business-api-dedicated` client scope:

| Mapper name | Type | Token claim | Source attribute |
|---|---|---|---|
| `municipality` | User Attribute | `municipality` | `municipality` |
| `bsn` | User Attribute | `bsn` | `bsn` |
| `organisation_type` | User Attribute | `organisation_type` | `organisation_type` |
| `assurance_level` | User Attribute | `loa` | `assurance_level` |
| `mandate` | User Attribute | `mandate` | `mandate` |
| `realm_roles` | User Realm Role | `realm_access.roles` | Realm roles |
| `audience-mapper` | Audience | `aud` | Fixed: `ronl-business-api` |
| `employee_id` | User Attribute | `employeeId` | `employee_id` |
| `preferred_username` | User Property | `preferred_username` | `username` |
| `email` | User Property | `email` | `email` |
| `given_name` | User Property | `given_name` | `firstName` |
| `family_name` | User Property | `family_name` | `lastName` |

All mappers except `audience-mapper` have `id.token.claim`, `access.token.claim`, and `userinfo.token.claim` set to `true`; `audience-mapper` adds the audience to the access token only.
The `employeeId` claim is present only for users who have the `employee_id` attribute set (caseworkers and HR staff). It is used by the dashboard to auto-fetch onboarding data on login without requiring a manual ID input.

`email`, `given_name` and `family_name` identify the signer for ValidSign: without an `email` claim the backend refuses to create a signing package. ACC and PROD receive these three with `scripts/keycloak-add-token-claim-mappers.sh`.

---

## Machine-to-machine clients

Three confidential clients authenticate with a service account and no user:

| Client ID | Name | Description |
|---|---|---|
| `operaton-mcp-client` | Operaton MCP Client | Machine-to-machine client for MCP-based Operaton interaction via the RONL Business API |
| `edocs-mcp-client` | eDOCS MCP Client | Used by the AI Assistant's eDOCS MCP subprocess to call this backend's own `/v1/edocs/*` HTTP surface |
| `copilot-studio-edocs` | Copilot Studio — eDOCS | Machine-to-machine client for Microsoft Copilot Studio eDOCS POC |

---

## Clients added by script: `linked-data-explorer` and `ttl-editor`

Since v2026.11.2 the Linked Data Explorer and the ttl-editor sign their users in through this realm. What they need is not in the realm export: `scripts/keycloak-add-lde-clients.sh` adds it, from the definitions in `scripts/keycloak-lde-clients.json`. A local realm that has been imported again therefore needs the script again.

| Added | What it is |
|---|---|
| Realm role `lde-author` | May change the shared library of the Linked Data Explorer and the ttl-editor: save, delete, deploy and publish. The script grants it only to the two test accounts below |
| Client `linked-data-explorer` | Public client, standard flow only, PKCE with `S256`; redirect URIs, web origin and post-logout redirect from `LDE_ORIGIN` |
| Client `ttl-editor` | The same, from `TTL_ORIGIN` |
| Client and user `lde-e2e` | Only with `--with-e2e`: a confidential client with direct access grants, and a user holding `lde-author`, for the Linked Data Explorer's fixture deploy. Never on production |
| User `test-author-flevoland` | Only with `--with-test-author`: a Flevoland employee test account (`municipality = flevoland`, `organisation_type = province`, `assurance_level = hoog`) holding `lde-author`, for trying the author path by hand. Never on production |

Each of the two public clients carries its own `realm_roles`, `username` and `full name` mappers, so its tokens hold `realm_access.roles`, `preferred_username` and `name` whatever the realm's default client scopes are. The script creates what is missing and updates what exists in place, leaves a mapper added by hand alone, and accepts `--dry-run`. The two test accounts' passwords come from `LDE_E2E_PASSWORD` and `TEST_AUTHOR_PASSWORD`, prompted when unset, and are never stored in the repository; the script recognises production as `keycloak.open-regels.nl`.

The Linked Data Explorer's nightly DSO map workflow signs in with a client of its own, also added by script and not in the export: `scripts/keycloak-add-dso-map-client.sh` adds or updates the realm role `lde-batch` and the confidential client `lde-batch` (client credentials), whose service account holds that role. The client carries its own realm roles mapper, because the realm import does not contain the built-in `roles` client scope. The script creates no user and no password, so it is run against every environment, production included; it ends by signing in as the client and checking the token for what the Linked Data Explorer backend requires.

---

## Identity provider: `entra-flevoland`

An OIDC provider for Provincie Flevoland's Entra ID, configured by `scripts/keycloak-add-entra-idp.sh` rather than by the realm export, because it carries a client secret. Its mappers set `municipality = flevoland`, `organisation_type = province` and `assurance_level = substantieel`, and map the Entra app roles `IOU_ADMIN`, `IOU_USERS`, `IOU_PA`, `IOU_INFRA` and `IOU_WOO` to `admin`, `caseworker`, `public-affairs`, `infra-projectteam` and `woo-coordinatie`, on every login. The provider is hidden on the Keycloak login form (`hideOnLoginPage` in the provider's config, the key Keycloak 23 reads); Flevoland employees reach it through the landing page. It stores the Entra tokens it receives (`storeToken`, with `offline_access` in its default scope), so the backend can act in eDOCS as the person; the same script adds the `broker` client's `read-token` role to `default-roles-ronl` and the `broker-roles` client mapper to `ronl-business-api`. None of this is in the realm export. See [Entra ID](../developer/deployment/entra-id.md).

The export itself carries two SAML providers, `digid` (DigiD) and `eidas` (eIDAS), both disabled.

---

## Realm roles

The realm defines 62 roles.

### General

| Role | Description |
|---|---|
| `citizen` | Regular citizen using municipality services |
| `representative` | Representative acting on behalf of a citizen (with mandate) |
| `caseworker` | Municipality caseworker processing applications. A composite role: it includes `brp-raadpleger` |
| `brp-raadpleger` | May look up any person in the BRP; held by every caseworker through the `caseworker` composite |
| `admin` | Municipality administrator |
| `hr-medewerker` | HR department employee who manages staff onboarding |
| `infra-projectteam` | Infrastructure project team member — can claim RIP Phase 1 tasks |
| `infra-medewerker` | Infrastructure employee role assigned via HR onboarding DMN |
| `infra-zaakmap-beheer` | Infra-board: may change the eDOCS case folder template that new RIP projects start from (shown as *Zaakmap-sjabloon beheren*) |

### Management capacity claim

| Role | Description |
|---|---|
| `manager` | Line manager — can start a management capacity claim and prepare intake/staffing/hiring forms |
| `board-secretary` | Board Secretary — schedules capacity claims on the Board of Directors agenda |
| `board-director` | Board of Directors member — decides approval/rejection of capacity claims |
| `hrm-unit` | HRM unit — handles recruitment handover for approved staffing claims |
| `procurement-unit` | Procurement unit — handles procurement handover for approved hiring claims |
| `planning-control-officer` | Planning & Control officer — co-recipient of procurement handover |
| `financial-controller` | Financial controller — registers the financial reservation for approved claims |
| `hr-business-partner` | HR Business Partner — participates in the reconsideration meeting on rejected claims |
| `personnel-controller` | Personnel Controller — participates in the reconsideration meeting on rejected claims |

### Besluitvorming onder gedelegeerde bevoegdheid

One role per human lane of the process; see [Caseworker — Besluitvorming](../user-guide/caseworker.md#besluitvorming).

| Role | Description |
|---|---|
| `besluit-indiener` | Besluitvorming gedelegeerde bevoegdheid — Aanvrager / Indiener: bereidt het besluit voor en dient het in |
| `besluit-jurist` | Besluitvorming gedelegeerde bevoegdheid — Juridische Zaken / Compliance: toetst en adviseert |
| `besluit-bestuursautoriteit` | Besluitvorming gedelegeerde bevoegdheid — Bevoegde bestuursautoriteit: neemt geëscaleerde besluiten |
| `besluit-ondertekenaar` | Besluitvorming gedelegeerde bevoegdheid — Gemachtigde ondertekenaar: ondertekent het besluit via ValidSign |
| `besluit-registratie` | Besluitvorming gedelegeerde bevoegdheid — Registratie & Beheer: registreert en archiveert |

### Public Affairs and Woo

| Role | Description |
|---|---|
| `public-affairs` | Provincial Public Affairs adviser — access to the PA-cockpit |
| `pa-author` | PA Dossierbeheer — Auteur: maakt en bewerkt dossiers (create, edit) |
| `pa-editor` | PA Dossierbeheer — Redacteur: + sjablonen beheren en publiceren (templates, publish) |
| `pa-admin` | PA Dossierbeheer — Beheerder: + Archiefwet-archivering en definitief verwijderen (archive, delete) |
| `woo-coordinatie` | Woo-coördinator — beheert en verantwoordt Woo-verzoeken (Wet open overheid) |

### RIP

The candidate groups the RIP process models address their tasks to. A task list shows only the tasks addressed to a role the user holds.

| Role | Description |
|---|---|
| `rip-aandrager` | RIP Fase 1 (R2.1) — aandrager/indiener: levert het projectplan en intakeformulier aan |
| `rip-adviseur` | RIP — adviseur |
| `rip-adviseur-veiligheid-gezondheid` | RIP — adviseur veiligheid & gezondheid |
| `rip-ao` | RIP Fase 1 (R2.1) — ambtelijk opdrachtgever |
| `rip-beheerder` | RIP — beheerder |
| `rip-beheerder-assetmanagement` | RIP — beheerder assetmanagement |
| `rip-communicatieadviseur` | RIP — communicatieadviseur |
| `rip-concerndirecteur` | RIP — concerndirecteur |
| `rip-databeheerder` | RIP — databeheerder |
| `rip-deelnemers-evaluatie` | RIP — deelnemer evaluatie |
| `rip-deelnemers-psu` | RIP Fase 1 (R2.1) — deelnemers project start-up (PSU) |
| `rip-directievoerder` | RIP — directievoerder |
| `rip-financien` | RIP — financiën |
| `rip-infra-overleg` | RIP — Infra-overleg |
| `rip-inkoopadviseur` | RIP — inkoopadviseur |
| `rip-inkoopadviseur-werken` | RIP — inkoopadviseur werken |
| `rip-kosten-contractdeskundige` | RIP — kosten- en contractdeskundige |
| `rip-kostenadviseur` | RIP — kostenadviseur |
| `rip-kwaliteit` | RIP — kwaliteitstoetsing |
| `rip-manager-financien` | RIP — manager financiën |
| `rip-manager-pb` | RIP Fase 1 (R2.1) — manager planvoorbereiding |
| `rip-omgevingsmanager` | RIP — omgevingsmanager |
| `rip-ondersteuner` | RIP — ondersteuner |
| `rip-ontwerper` | RIP — ontwerper |
| `rip-opdrachtnemer` | RIP — opdrachtnemer (externe partij) |
| `rip-pkt` | RIP — projectkwaliteitsteam (PKT) |
| `rip-projectbeheersing` | RIP — projectbeheersing |
| `rip-projectleider` | RIP Fase 1 (R2.1) — projectleider |
| `rip-projectondersteuner` | RIP — projectondersteuner |
| `rip-team` | RIP Fase 1 (R2.1) — RIP-team |
| `rip-technisch-administratief-medewerker` | RIP — technisch-administratief medewerker |
| `rip-technisch-adviseur` | RIP — technisch adviseur |
| `rip-toezichthouder` | RIP — toezichthouder |
| `rip-vestigingsmanager` | RIP — vestigingsmanager |

---

## Test users

The export defines 33 test users, all with password `test123` and `assurance_level = hoog`. The `ronl-business-api` client allows direct access grants, so a test token can be requested with a username and password. The seven test citizens of `utrecht`, `amsterdam`, `heusden`, `bes`, `rotterdam`, `denhaag` and `flevoland` also carry the attribute `bsn = 999992235`; `test-citizen-uwv`, `-toeslagen` and `-unive` have none.

| Username | `municipality` | `organisation_type` | Realm roles |
|---|---|---|---|
| `test-citizen-utrecht` | `utrecht` | `municipality` | `citizen` |
| `test-caseworker-utrecht` | `utrecht` | `municipality` | `caseworker` |
| `test-citizen-amsterdam` | `amsterdam` | `municipality` | `citizen` |
| `test-caseworker-amsterdam` | `amsterdam` | `municipality` | `caseworker` |
| `test-citizen-heusden` | `heusden` | `municipality` | `citizen` |
| `test-caseworker-heusden` | `heusden` | `municipality` | `caseworker` |
| `test-citizen-bes` | `bes` | `municipality` | `citizen` |
| `test-caseworker-bes` | `bes` | `municipality` | `caseworker` |
| `test-citizen-rotterdam` | `rotterdam` | `municipality` | `citizen` |
| `test-caseworker-rotterdam` | `rotterdam` | `municipality` | `caseworker` |
| `test-citizen-denhaag` | `denhaag` | `municipality` | `citizen` |
| `test-caseworker-denhaag` | `denhaag` | `municipality` | `caseworker` |
| `test-hr-denhaag` | `denhaag` | `municipality` | `caseworker`, `hr-medewerker` |
| `test-onboarded-denhaag` | `denhaag` | `municipality` | `caseworker` |
| `test-citizen-flevoland` | `flevoland` | `province` | `citizen` |
| `test-caseworker-flevoland` | `flevoland` | `province` | `caseworker`, `besluit-indiener` |
| `test-hr-flevoland` | `flevoland` | `province` | `caseworker`, `hr-medewerker`, `board-secretary`, `board-director`, `hrm-unit`, `procurement-unit`, `planning-control-officer`, `financial-controller`, `hr-business-partner`, `personnel-controller` |
| `test-mngr-flevoland` | `flevoland` | `province` | `caseworker`, `manager` |
| `test-indiener-flevoland` | `flevoland` | `province` | `caseworker`, `besluit-indiener` |
| `test-besluit-flevoland` | `flevoland` | `province` | `caseworker`, `besluit-jurist`, `besluit-bestuursautoriteit`, `besluit-ondertekenaar`, `besluit-registratie` |
| `test-infra-flevoland` | `flevoland` | `province` | `caseworker`, `infra-projectteam`, `infra-medewerker`, `infra-zaakmap-beheer`, and all 34 `rip-*` roles |
| `test-infra-pl-flevoland` | `flevoland` | `province` | `infra-medewerker`, `infra-projectteam`, `rip-projectleider` |
| `test-infra-po-flevoland` | `flevoland` | `province` | `infra-medewerker`, `infra-projectteam`, `rip-projectondersteuner` |
| `test-infra-ao-flevoland` | `flevoland` | `province` | `infra-medewerker`, `infra-projectteam`, `rip-ao` |
| `test-infra-aandrager-flevoland` | `flevoland` | `province` | `infra-medewerker`, `infra-projectteam`, `rip-aandrager` |
| `test-infra-ontwerper-flevoland` | `flevoland` | `province` | `infra-medewerker`, `infra-projectteam`, `rip-ontwerper`, `rip-team`, `rip-kostenadviseur`, `rip-kosten-contractdeskundige` |
| `test-pa-flevoland` | `flevoland` | `province` | `public-affairs`, `pa-author`, `pa-editor`, `pa-admin` |
| `test-woo-flevoland` | `flevoland` | `province` | `woo-coordinatie` |
| `test-citizen-uwv` | `uwv` | `national` | `citizen` |
| `test-caseworker-uwv` | `uwv` | `national` | `caseworker` |
| `test-citizen-toeslagen` | `toeslagen` | `national` | `citizen` |
| `test-caseworker-toeslagen` | `toeslagen` | `national` | `caseworker` |
| `test-citizen-unive` | `unive` | `commercial` | `citizen` |
| `test-caseworker-unive` | `unive` | `commercial` | `caseworker` |

`test-hr-denhaag` is the primary HR test account — it holds the `hr-medewerker` realm role and can start onboarding processes and view the Afgeronde onboardingen archive. `test-onboarded-denhaag` simulates an employee who has already been onboarded; logging in with this account triggers an auto-fetch of the completed onboarding record for `emp-test-01`.

`test-hr-flevoland` is the Flevoland HR account for onboarding infrastructure employees, and also holds every role of the management capacity claim except `manager`; `test-mngr-flevoland` is the manager who starts a claim. `test-infra-flevoland` is a pre-configured infrastructure team member (`employeeId: EMP-FLV-001`) who can start and work through the RIP processes. `test-infra-pl-flevoland`, `test-infra-po-flevoland`, `test-infra-ao-flevoland` and `test-infra-aandrager-flevoland` (`EMP-FLV-011` to `EMP-FLV-014`) each hold one RIP role — projectleider, projectondersteuner, AO and aandrager — for the document flow in the Infra-board's tasks; `test-infra-ontwerper-flevoland` (`EMP-FLV-015`) holds the design and cost roles that work the other R2.2–R2.4 document tasks. None of the five holds `caseworker`, so each behaves as a RIP-only user does: the Infra-board and its document routes accept the Infra and RIP roles themselves, and an account with `caseworker` would hide a route that still asks for it. `docs/RIP-ROLE-VOCABULARIES.md` in the repository says which account works which document task. The accounts are in the export only: on an existing realm, ACC and PROD included, create or change them by hand.

For Besluitvorming onder gedelegeerde bevoegdheid, `test-indiener-flevoland` prepares a besluit and `test-besluit-flevoland` holds the four other lanes. `test-caseworker-flevoland`, the everyday Flevoland caseworker, can prepare a besluit too. Both besluit accounts have an e-mail address, which signing with ValidSign needs.

`test-pa-flevoland` opens the PA-cockpit and `test-woo-flevoland` the Woo board.

`test-citizen-bes` and `test-caseworker-bes`, for Caribisch Nederland, are the names its landing page at `/bes` pre-fills; the citizen carries the same test BSN as the other test citizens, `999992235`. They were added to the export in v2026.11.3, and only to the export: that release created neither of them in the ACC or PROD realm, and a local Keycloak whose realm is older than the file does not have them until it is re-imported (see [Changing the realm](#changing-the-realm)).

---

## Changing the realm

Editing `config/keycloak/ronl-realm.json` changes a **local** Keycloak, the next time it imports the file. An existing realm is not imported again, so start from an empty volume:

```bash
npm run docker:down:volumes && npm run docker:up
```

This also removes what was added to the local realm by hand or by script; run `scripts/keycloak-add-entra-idp.sh` again afterwards if you use the Entra provider locally. A local realm older than the file also lacks what the sign-in and the BRP route now rely on; re-import it, or run the two scripts below against `http://localhost:8080`.

**ACC and PROD are not re-imported.** An import either skips what already exists or overwrites whole definitions, discarding what those environments configured by hand — redirect URIs, web origins, client secrets, the identity provider, roles granted to employees. Their realms are changed through the admin REST API by idempotent scripts in `scripts/`:

| Change | Script |
|---|---|
| New realm roles | `keycloak-add-rip-roles.sh` — creates every role in the realm file whose name starts with `ROLE_PREFIX` (default `rip-`), and grants them all to `GRANT_USER` (default `test-infra-flevoland` for `rip-`, empty for any other prefix; empty grants nothing) |
| The ValidSign token claims | `keycloak-add-token-claim-mappers.sh` |
| The Entra ID identity provider, its token storage, the `read-token` default role and the `broker-roles` client mapper | `keycloak-add-entra-idp.sh` |
| The `lde-author` role and the clients for the Linked Data Explorer and the ttl-editor | `keycloak-add-lde-clients.sh` — with `LDE_ORIGIN` and `TTL_ORIGIN`; `--with-e2e` and `--with-test-author` add test accounts, refused against production |
| The redirect URIs, web origins, post-logout URIs and PKCE of `ronl-business-api` | `keycloak-restrict-rba-client.sh` — with `RBA_ORIGINS`; `--enforce-pkce` once a frontend that sends PKCE is deployed on the tier; `RBA_PREVIEW_PREFIX` adds the ACC preview wildcard and is refused on production; `--probe` only checks, `--dry-run` only prints |
| The `lde-batch` realm role and the confidential `lde-batch` client, whose service account holds it, for the Linked Data Explorer's nightly DSO map workflow | `keycloak-add-dso-map-client.sh` — creates no user or password, so it runs against every environment, production included; the client has its own realm roles mapper, because the realm import does not contain the built-in `roles` client scope; it ends by signing in as the client, checking the token, and printing the client secret; `--dry-run` only prints |
| The `brp-raadpleger` role, its place in `caseworker`, the `bsn` mapper and the test citizens' `bsn` | `keycloak-add-brp-raadpleger.sh` — refuses a `TEST_BSN` outside `99999xxxx`, keeps a `bsn` a user already has, and reads the realm back |

For the besluit roles, for example:

```bash
KEYCLOAK_URL=https://acc.keycloak.open-regels.nl ROLE_PREFIX=besluit- GRANT_USER= \
  bash scripts/keycloak-add-rip-roles.sh
```

Anything else — a new test user, a role for one particular user — is done in the admin console. See [Entra ID — Rolling out to an environment](../developer/deployment/entra-id.md#rolling-out-to-an-environment) for running the scripts.
