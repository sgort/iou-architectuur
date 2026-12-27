---
scope: cross-cutting
verified:
  date: 2026-12-27
  against:
    CPSV Editor: "d05e69d"
    Linked Data Explorer: "34e7ce7"
    RONL Business API: "cb8e1159"
---

# IOU zelf draaien

Deze sectie is voor een organisatie die IOU zelf wil draaien, vanuit de
container-images die IOU publiceert, in plaats van de gehoste omgevingen van IOU
te gebruiken. Ze is geschreven voor wie de stack installeert en beheert: iemand
die thuis is in Docker, een reverse proxy en een identity provider.

De sectie volgt de aanpak van de repository van de Linked Data Explorer, waarin de
compose-stack staat
([`deploy/compose/`](https://github.com/open-regels/linked-data-explorer/tree/main/deploy/compose))
en de handleiding die erbij hoort
([`docs/organisation-guide.md`](https://github.com/open-regels/linked-data-explorer/blob/main/docs/organisation-guide.md)).
Deze pagina's leggen uit hoe de stack in elkaar zit, welke keuzes u maakt en welke
stappen u zet; voor lange lijsten, zoals alle instellingen of de definitie van de
realm, verwijzen ze naar die bestanden.

!!! note "Wat de stack vandaag omvat"
    De compose-stack draait de **Linked Data Explorer** en de **CPSV Editor**
    (de TTL-editor: zijn image, container en Keycloak-client heten
    `ttl-editor`).

    De **RONL Business API** komt erbij als u daarom vraagt, met het
    compose-profiel `rba` (`--profile rba`): zijn images
    `ghcr.io/open-regels/rba-backend` en `ghcr.io/open-regels/rba-frontend`, achter
    een derde origin, `RBA_URL`. Zonder dat profiel is de stack alleen de explorer
    en de editor. Deze pagina's beschrijven de vorm van de stack; voor de eigen
    inrichting van RBA (zijn gebruikers, tenants, een eerste proces en wat nog niet
    werkt) verwijzen ze naar de organisatiegids, en voor de tags en instellingen van
    zijn images naar het
    [document over de container-images](https://github.com/open-regels/ronl-business-api/blob/main/docs/container-images.md).

    CPRMV en de Norm Editor maken geen deel uit van deze stack en komen hier niet
    aan bod.

## De pagina's

| Pagina | Wat ze behandelt |
|---|---|
| [Proberen op één machine](try-it.md) | De stack met een lokale Keycloak, Operaton en PostgreSQL, op `*.localhost`, en een eerste keer inloggen |
| [Origins, Keycloak en instellingen](configure.md) | Twee origins en HTTPS op een server, eigen diensten gebruiken, de realm en de rol, de instellingen die u altijd zet |
| [Beheren en upgraden](operate.md) | Logs, upgraden naar een nieuwe versie, en wat u vóór productie aanpast |

## Wat draait waar

Caddy staat voor alles en publiceert één poort (80, of 80 en 443 met HTTPS). Elke
site op Caddy is een van de URL's die u in `.env` zet.

```mermaid
flowchart TB
    B["Browser"] --> C["Caddy<br/>één poort: 80, of 443 met HTTPS"]
    C -->|"LDE_URL: /v1, /v2, /api"| BE["lde-backend"]
    C -->|"LDE_URL: al het andere"| FE["lde-frontend"]
    C -->|"EDITOR_URL"| TE["ttl-editor"]
    subgraph RBA["profiel rba (naar keuze)"]
        RB["rba-backend"]
        RF["rba-frontend"]
    end
    C -->|"RBA_URL: /v1"| RB
    C -->|"RBA_URL: al het andere"| RF
    subgraph OWN["profiel own (om te evalueren)"]
        KC["Keycloak"]
        OP["Operaton"]
        PG[("PostgreSQL")]
    end
    C -->|"LOCAL_KEYCLOAK_URL"| KC
    C -->|"LOCAL_OPERATON_URL"| OP
    BE -->|"assets"| PG
    BE -->|"deployen, evalueren"| OP
    BE -->|"tokensleutels"| KC
    BE -->|"lezen, publiceren"| T["TriplyDB<br/>(extern, niet in de stack)"]
    RB -->|"eigen database"| PG
    RB -->|"processen, taken"| OP
    RB -->|"tokensleutels"| KC
    RB -->|"lijst van bundels"| BE
    OP --> PG
```

- **`LDE_URL`** bedient de explorer, met zijn backend op dezelfde origin: Caddy
  stuurt `/v1/*`, `/v2/*` en `/api/*` (verouderde aliassen die de explorer nog
  aanroept) naar `lde-backend`, al het andere naar `lde-frontend`.
- **`EDITOR_URL`** bedient de CPSV Editor. Die roept de LDE-backend aan op
  `LDE_URL`.
- **`RBA_URL`** (profiel `rba`) bedient de frontend van RBA, met de backend van
  RBA op dezelfde origin: Caddy stuurt `/v1/*` naar `rba-backend`, al het andere
  naar `rba-frontend`. Zet hem vóór de eerste start van Keycloak, ook als u RBA
  pas later aanzet; zie
  [RBA_URL before the first start](https://github.com/open-regels/linked-data-explorer/blob/main/docs/organisation-guide.md#rba_url-before-the-first-start)
  in de organisatiegids.
- **Het profiel `own`** voegt een Keycloak, een Operaton en een PostgreSQL toe
  (met een database voor de backend en een voor Operaton), elk achter een eigen
  site op Caddy. Ze zijn bedoeld om te evalueren; zie
  [Vóór productie](operate.md#voor-productie). Zonder het profiel gebruikt de
  stack de Keycloak, Operaton en PostgreSQL die u in `.env` noemt.
- **TriplyDB** zit nooit in de stack. De backend heeft een TriplyDB-account (of
  -endpoint) nodig om te starten; zie [TriplyDB](configure.md#triplydb).

| Container | Image | Luistert op |
|---|---|---|
| `lde-backend` | `ghcr.io/open-regels/lde-backend` | 8080 |
| `lde-frontend` | `ghcr.io/open-regels/lde-frontend` | 8080 |
| `ttl-editor` | `ghcr.io/open-regels/ttl-editor` | 8080 |
| `rba-backend` | `ghcr.io/open-regels/rba-backend` | 8080 (profiel `rba`) |
| `rba-frontend` | `ghcr.io/open-regels/rba-frontend` | 8080 (profiel `rba`) |

## De images

<figure class="iou-figure">
<svg class="iou-diagram" viewBox="0 0 760 688" role="img" aria-label="Elke repository publiceert zijn images; een organisatie draait ze alle drie"><defs><marker id="ghcr-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="d-head" d="M0 0L10 5L0 10z"/></marker></defs><text class="d-title" x="24" y="30">Elke repository publiceert zijn images; een organisatie draait ze alle drie</text><text class="d-quiet" x="24" y="50">De eigen Azure-omgevingen van IOU blijven ongewijzigd uit hun eigen workflows uitrollen</text><g class="d-line"><path d="M148 144V208" marker-end="url(#ghcr-arrow)"/><path d="M330 144V208" marker-end="url(#ghcr-arrow)"/><path d="M612 144V208" marker-end="url(#ghcr-arrow)"/><path d="M148 280V336" marker-end="url(#ghcr-arrow)"/><path d="M380 280V336" marker-end="url(#ghcr-arrow)"/><path d="M612 280V336" marker-end="url(#ghcr-arrow)"/><path d="M148 424V456" marker-end="url(#ghcr-arrow)"/><path d="M380 424V456" marker-end="url(#ghcr-arrow)"/><path d="M612 424V456" marker-end="url(#ghcr-arrow)"/><path d="M148 528V568" marker-end="url(#ghcr-arrow)"/><path d="M380 528V568" marker-end="url(#ghcr-arrow)"/><path d="M612 528V568" marker-end="url(#ghcr-arrow)"/></g><rect class="d-box" x="40" y="72" width="324" height="72" rx="8"/><text class="d-name" x="56" y="96">CI van de LDE-repository</text><text class="d-quiet" x="56" y="112">Bouwt lde-backend en lde-frontend</text><text class="d-quiet" x="56" y="128">Een push naar acc of main publiceert beide</text><rect class="d-box" x="396" y="72" width="324" height="72" rx="8"/><text class="d-name" x="412" y="96">CI van de TTL-repository</text><text class="d-quiet" x="412" y="112">Bouwt ttl-editor</text><text class="d-quiet" x="412" y="128">Een push naar acc of main publiceert hem</text><text class="d-quiet" x="156" y="170">publiceert</text><text class="d-quiet" x="338" y="170">publiceert</text><text class="d-quiet" x="620" y="170">publiceert</text><rect class="d-accent" x="24" y="176" width="712" height="120" rx="8"/><text class="d-name" x="346" y="198">GitHub Container Registry (GHCR)</text><rect class="d-box" x="40" y="208" width="216" height="72" rx="8"/><text class="d-name" x="56" y="232">lde-backend</text><text class="d-quiet" x="56" y="248">Tags: SHA, omgeving, versie</text><text class="d-quiet" x="56" y="264">SBOM, ondertekende herkomst</text><rect class="d-box" x="272" y="208" width="216" height="72" rx="8"/><text class="d-name" x="288" y="232">lde-frontend</text><text class="d-quiet" x="288" y="248">Tags: SHA, omgeving, versie</text><text class="d-quiet" x="288" y="264">SBOM, ondertekende herkomst</text><rect class="d-box" x="504" y="208" width="216" height="72" rx="8"/><text class="d-name" x="520" y="232">ttl-editor</text><text class="d-quiet" x="520" y="248">Tags: SHA, omgeving, versie</text><text class="d-quiet" x="520" y="264">SBOM, ondertekende herkomst</text><text class="d-quiet" x="156" y="318">ophalen op versie of digest</text><rect class="d-box" x="24" y="336" width="712" height="328" rx="8"/><text class="d-name" x="380" y="358" text-anchor="middle">Omgeving van de organisatie</text><rect class="d-box" x="40" y="368" width="680" height="56" rx="8"/><text class="d-name" x="56" y="392">Caddy als reverse proxy</text><text class="d-quiet" x="56" y="408">Twee origins: LDE_URL (de explorer, met zijn API op /v1, /v2, /api) en EDITOR_URL</text><rect class="d-box" x="40" y="456" width="216" height="72" rx="8"/><text class="d-name" x="56" y="480">lde-backend</text><text class="d-quiet" x="56" y="496">API; migraties bij het starten</text><text class="d-quiet" x="56" y="512">Backend van beide frontends</text><rect class="d-box" x="272" y="456" width="216" height="72" rx="8"/><text class="d-name" x="288" y="480">lde-frontend</text><text class="d-quiet" x="288" y="496">Explorer en Modeler</text><text class="d-quiet" x="288" y="512">config.js uit de omgeving</text><rect class="d-box" x="504" y="456" width="216" height="72" rx="8"/><text class="d-name" x="520" y="480">ttl-editor</text><text class="d-quiet" x="520" y="496">De regeleditor</text><text class="d-quiet" x="520" y="512">config.js uit de omgeving</text><text class="d-quiet" x="156" y="552">database, engine, data, inloggen</text><text class="d-quiet" x="388" y="552">inloggen</text><text class="d-quiet" x="620" y="552">inloggen</text><rect class="d-tint" x="40" y="568" width="680" height="80" rx="8"/><text class="d-name" x="56" y="590">Eigen of van IOU, per dienst gekozen</text><rect class="d-chip" x="56" y="600" width="152" height="32" rx="8"/><text class="d-ink" x="132" y="620" text-anchor="middle">PostgreSQL</text><rect class="d-chip" x="220" y="600" width="152" height="32" rx="8"/><text class="d-ink" x="296" y="620" text-anchor="middle">Keycloak-realm</text><rect class="d-chip" x="384" y="600" width="152" height="32" rx="8"/><text class="d-ink" x="460" y="620" text-anchor="middle">Operaton-engine</text><rect class="d-chip" x="548" y="600" width="152" height="32" rx="8"/><text class="d-ink" x="624" y="620" text-anchor="middle">TriplyDB-account</text></svg>
<figcaption>Van repository naar organisatie: de CI van elke repository publiceert zijn images op GHCR, en een organisatie haalt ze op en draait ze achter Caddy (de twee images van de RONL Business API, met het profiel `rba`, zijn niet getekend), met PostgreSQL, Keycloak, Operaton en TriplyDB van de organisatie zelf of van IOU.</figcaption>
</figure>

Alle vijf de images draaien als een gebruiker zonder rootrechten, bevatten geen
geheim en geen enkele hostnaam van IOU zelf, en halen elke instelling bij het
starten uit de omgeving. Eén image dient daardoor elke organisatie. De images zijn
openbaar: voor het ophalen is geen account nodig.

**Tags.** Elke image krijgt:

- `<versie>`, zoals `2026.12.7`: een release. Een versietag verschuift nooit.
- `sha-<volledige commit-sha>`: één commit.
- `stable` en `acc`: de nieuwste release en de nieuwste acceptatiebuild. Deze
  verschuiven; draai ze niet.

**Pin elke image op tag en digest**, als `<image>:<tag>@sha256:<digest>`. De
digest bepaalt wat er draait; de tag vertelt een lezer wat het is. De digest van
een tag leest u zo:

```
docker buildx imagetools inspect ghcr.io/open-regels/lde-backend:<tag>
```

Het label `org.opencontainers.image.revision` noemt de commit waaruit een image is
gebouwd; `org.opencontainers.image.version` noemt de versie (`<versie>` voor een
release, `<versie>-acc.<korte sha>` voor een acceptatiebuild).

**Controleer een image voordat u hem gebruikt.** Elke image heeft een SBOM en een
ondertekende build-provenance-attestatie. Met de GitHub CLI:

```
gh attestation verify oci://ghcr.io/open-regels/lde-backend@sha256:<digest> --owner open-regels
gh attestation verify oci://ghcr.io/open-regels/lde-frontend@sha256:<digest> --owner open-regels
gh attestation verify oci://ghcr.io/open-regels/ttl-editor@sha256:<digest> --owner open-regels
gh attestation verify oci://ghcr.io/open-regels/rba-backend@sha256:<digest> -R open-regels/ronl-business-api
gh attestation verify oci://ghcr.io/open-regels/rba-frontend@sha256:<digest> -R open-regels/ronl-business-api
```

Een gecontroleerde image is gebouwd door de workflow `images.yml` van
`open-regels/linked-data-explorer` (de twee LDE-images), `open-regels/ttl-editor` of
`open-regels/ronl-business-api` (de twee RBA-images).

De images van derden in `compose.yaml` (Caddy, en voor het profiel `own` Keycloak,
Operaton en PostgreSQL) zijn op dezelfde manier gepind, op versie en digest.

## Elke dienst: eigen of van IOU

De apps hangen af van vier diensten. Voor elk daarvan draait u een eigen exemplaar,
of gebruikt u dat van IOU.

**Diensten van IOU gebruiken vraagt eerst een inrichting door IOU voor uw
organisatie, en een beveiligingscontrole**: TLS op elke verbinding, een allowlist
van uw adressen, en scheiding van uw gegevens van die van andere organisaties
(Operaton-tenants, een eigen database, rollen en realmscheiding in Keycloak). Niets
daarvan is al ingericht voor een organisatie van buiten. Vraag het na voordat u
erop rekent.

In het bijzonder geeft IOU zijn realmrol `lde-author` niet uit: in de realm van
IOU laat die rol de houder ook gedeelde gegevens wijzigen via de door IOU gehoste
Linked Data Explorer. Welke realm of rol uw auteurs krijgen, en welke clients uw
backend vertrouwt (`AUTH_CLIENTS`), wordt in die inrichting besloten.

| Dienst | Eigen | Van IOU: wat voor u wordt ingericht |
|---|---|---|
| Keycloak | Elke Keycloak, of die van het profiel `own`; zie [Keycloak](configure.md#keycloak). Met `rba` ook de client, rollen en mappers van RBA | Clients voor uw twee origins; de realm, de rol en `AUTH_CLIENTS` worden besloten in de inrichting en de beveiligingscontrole |
| Operaton | Elke Operaton 2.x met zijn REST-API, en een account voor de backend; RBA gebruikt dezelfde engine en hetzelfde account | Een Operaton-account met een eigen tenant |
| PostgreSQL | Elke PostgreSQL (IOU draait 16), met een database en een rol die er eigenaar van is, en met `rba` nog een voor RBA; elke backend maakt bij het starten zijn tabellen aan, behalve `audit_logs` van RBA, die u op uw eigen PostgreSQL zelf aanmaakt ([RBA with your own services](https://github.com/open-regels/linked-data-explorer/blob/main/docs/organisation-guide.md#rba-with-your-own-services) in de organisatiegids) | Een database en een rol op de PostgreSQL van IOU, alleen bereikbaar over TLS vanaf uw adressen |
| TriplyDB | Een account op een willekeurige TriplyDB | Het lezen van de openbare datasets van IOU vraagt niets (de standaard in `.env.example`); publiceren naar die van IOU vraagt een account |

## Relatie met de PSA

De [Project Start Architectuur](../psa/index.md) laat de keuze waar IOU draait aan
uw organisatie; [hoofdstuk 9, Technische infrastructuur](../psa/09-technical-infrastructure.md)
beschrijft de referentie-inrichting van IOU en de besluiten die de infrastructuur
wel raken. Deze sectie is de route om de Linked Data Explorer, de CPSV Editor
en, als u wilt, de RONL Business API buiten die referentie te draaien.

Toets uw inrichting aan die besluiten. Kijk in het bijzonder naar AB-13, *de
engine is nooit van buitenaf bereikbaar*: in het profiel `own` bedient Caddy de
site van Operaton, en de paden van Operaton om de regels te lezen en een besluit te
evalueren zijn voor iedereen open (zie [Wat open blijft](operate.md#wat-open-blijft)).

De onderdeelpagina's beschrijven de apps zelf:
[Linked Data Explorer](../linked-data-explorer/index.md),
[CPSV Editor](../cpsv-editor/index.md) en
[RONL Business API](../ronl-business-api/index.md).
