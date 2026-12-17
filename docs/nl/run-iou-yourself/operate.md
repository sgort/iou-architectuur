---
scope: cross-cutting
verified:
  date: 2026-12-17
  against:
    CPSV Editor: "e8eeda2"
    Linked Data Explorer: "99aa4fa"
---

# Beheren en upgraden

Deze pagina behandelt het draaien van de stack zodra hij loopt: waar de logs staan,
hoe u naar een nieuwe versie gaat, en wat het profiel `own` vóór productie aan u
overlaat.

## Logs

Elke container logt naar zijn console:

```
docker compose logs -f lde-backend
```

Het compose-bestand roteert de logbestanden van Docker: 10 MB, drie bestanden per
container.

De backend schrijft daarnaast `logs/combined.log` en `logs/error.log`, die nooit
roteren. Het compose-bestand houdt ze in een bestandssysteem van 64 MB in het
geheugen: bij een herstart zijn ze weg, en de backend blijft bedienen als het vol
is. Gebruik de console-uitvoer.

## Upgraden

```mermaid
flowchart LR
    A["Kies een versie"] --> B["Lees en controleer<br/>elke digest"]
    B --> C["Werk de image-regels<br/>en de compose-bestanden bij"]
    C --> D["Maak een back-up<br/>van de database"]
    D --> E["pull, up -d"]
```

1. **Kies de nieuwe versie.** Lees de digest van elke image en controleer hem:

    ```
    docker buildx imagetools inspect ghcr.io/open-regels/<image>:<versie>
    gh attestation verify oci://ghcr.io/open-regels/<image>@sha256:<digest> --owner open-regels
    ```

2. **Wijzig de drie image-regels in `.env`** in
   `<image>:<versie>@sha256:<digest>`. Neem ook `compose.yaml`,
   `compose.https.yaml`, `Caddyfile` en `.env.example` uit dezelfde release (zie
   [Welke versie van de bestanden](try-it.md#de-compose-bestanden-ophalen)), en
   neem elke nieuwe instelling in `.env.example` over in uw `.env`: een nieuwe
   imageversie kan een nieuwe route of instelling nodig hebben.
3. **Maak een back-up van de database.** De backend voert zijn databasemigraties
   uit bij het starten; een mislukte migratie stopt de container en zegt in zijn
   log waarom.
4. **Ophalen en starten:**

    ```
    docker compose pull
    docker compose up -d
    ```

    Voeg `--profile own` toe als u dat gebruikt.

De Linked Data Explorer en de CPSV Editor worden los van elkaar uitgebracht, dus
hun versies verschillen.

## Vóór productie

### Wat het profiel `own` is

Het profiel `own` is bedoeld om te evalueren. Zoals het nu is:

- draait Keycloak in ontwikkelmodus (`start-dev`), op zijn eigen bestandsdatabase;
- gebruikt de backend het beheeraccount van Operaton (het enige andere account is
  het alleen-lezen-account `publicReader`);
- draait PostgreSQL mee in de stack, en maakt niets er een back-up van;
- is Keycloak 23 end of life en krijgt het geen beveiligingsupdates meer.

Een organisatie die haar eigen diensten in productie draait, richt ze goed in:
Keycloak in productiemodus op een echte database, met HTTPS; Operaton met een
serviceaccount voor de backend dat alleen heeft wat het nodig heeft; PostgreSQL met
back-ups en TLS. En ze bedient elke origin over HTTPS.

### Beheerinterfaces en `ADMIN_ALLOW`

Standaard luistert Caddy alleen op `127.0.0.1` (`HTTP_BIND`). Met
`HTTP_BIND=0.0.0.0` of `compose.https.yaml` bedient Caddy elke site aan iedereen
die de poort bereikt, ook een site op `http://*.localhost`: een client hoeft alleen
die `Host`-header te sturen. Twee delen van het profiel `own` horen daar niet:

- de beheerconsole van Keycloak (`/admin`, en de realm `master` onder
  `/realms/master`), alleen beschermd door `KEYCLOAK_ADMIN_PASSWORD`;
- de web-apps van Operaton (Cockpit, Tasklist, Admin) en zijn REST-API met
  inloggegevens, waar het beheeraccount dat ook de backend gebruikt processen kan
  deployen, en een proces code op de engine kan uitvoeren.

Daarom krijgt een client buiten `ADMIN_ALLOW` een 403 op de beheerconsole en de
master-realm van Keycloak, op de web-apps van Operaton, en op elk Operaton-verzoek
met inloggegevens. `ADMIN_ALLOW` neemt in `.env` CIDR's gescheiden door spaties,
zoals `ADMIN_ALLOW=192.0.2.0/24 2001:db8::/32` voor de netwerken van uw beheerders.
Niet gezet is het `private_ranges` (deze machine en privénetwerken); gezet maar
leeg laat het niemand toe.

De Keycloak-site weigert ook, met 400, elk pad dat een `;` bevat, gecodeerd of
niet: Keycloak negeert `;`-parameters in een pad, dus `/realms/master;x/...` zou
anders langs de afscherming de master-realm bereiken.

!!! note "De afscherming is zo goed als het adres dat Caddy ziet"
    Waar Docker het adres van de client niet bewaart (Docker Desktop, of een
    verbinding via de userland-proxy van Docker), lijkt elke client een privéadres
    en staat de afscherming voor allemaal open. Controleer dit van buiten de allowlist
    voordat u erop vertrouwt; een VPN voor de server heeft deze beperking niet. De
    sectie
    [Before production](https://github.com/open-regels/linked-data-explorer/blob/main/docs/organisation-guide.md#before-production)
    van de organisatiehandleiding noemt de `curl`-controles en de
    antwoorden die u kunt verwachten.

### Wat open blijft

Open voor iedereen, ook van buiten `ADMIN_ALLOW`:

- de realm `ronl`, die de apps en de backend gebruiken;
- de openbare paden van Operaton: de regels lezen (definities, hun XML,
  deployments) en een besluit evalueren. Caddy stuurt deze door als het
  alleen-lezen-account `publicReader`, met CORS alleen op die paden. Elk ander
  `/engine-rest`-pad vraagt de eigen inloggegevens van de aanroeper (zonder: 401).

Deze Operaton-regels zijn die waarmee de eigen productie-engine van IOU draait: het
bestand `operaton-engine-rest.caddy` is ongewijzigd overgenomen uit de RONL
Business API, waar een testharnas ze bewijst. De eenmalige container
`operaton-accounts` maakt `publicReader` en zijn rechten aan.

De backend bereikt Operaton rechtstreeks (`OPERATON_BASE_URL`), niet via Caddy, en
hangt dus niet af van de afscherming. Ook de CPSV Editor merkt er niets van: zijn browser
roept Operaton nooit aan, want deployen en evalueren gaan via de backend. Hij legt
alleen `<OPERATON_URL>/engine-rest/decision-definition/key/<key>/evaluate` vast in
de Turtle die hij publiceert, en dat is een van de openbare paden, dus de
gepubliceerde link werkt voor iedereen, zonder inloggegevens.

Weeg dit af tegen het besluit in de PSA dat de engine nooit van buitenaf
bereikbaar is (AB-13, in [hoofdstuk 9](../psa/09-technical-infrastructure.md)).
