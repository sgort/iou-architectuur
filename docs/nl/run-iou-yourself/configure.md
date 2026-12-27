---
scope: cross-cutting
verified:
  date: 2026-12-27
  against:
    CPSV Editor: "d05e69d"
    Linked Data Explorer: "34e7ce7"
    RONL Business API: "cb8e1159"
---

# Origins, Keycloak en instellingen

Deze pagina behandelt wat u beslist zodra de stack meer is dan één machine: de
origins waarop de apps bereikbaar zijn, HTTPS, welke diensten van uzelf zijn, de
Keycloak-realm, en de instellingen die u altijd zet.

## Twee origins

De Linked Data Explorer en de CPSV Editor zijn elk gebouwd voor het rootpad `/`;
geen van beide draait onder een subpad. Daarom krijgt elk een eigen origin:

- **`LDE_URL`**: de explorer, met de LDE-backend op dezelfde origin. Caddy stuurt
  `/v1/*`, `/v2/*` en `/api/*` naar de backend, al het andere naar de explorer.
- **`EDITOR_URL`**: de CPSV Editor. Die roept de LDE-backend aan op `LDE_URL`,
  cross-origin.
- **`RBA_URL`** (profiel `rba`): de frontend van RBA, met de backend van RBA op
  dezelfde origin (`/v1/*`). De frontend van RBA roept ook de LDE-backend aan op
  `LDE_URL`, cross-origin.

Het profiel `own` voegt `LOCAL_KEYCLOAK_URL` en `LOCAL_OPERATON_URL` toe. Elk
siteadres op Caddy is een van deze URL's: een `http://`-URL wordt op zijn poort
bediend; bij een `https://`-URL haalt Caddy een certificaat voor de host op en
vernieuwt het.

### Keycloak op hetzelfde registreerbare domein

Beide apps ronden het inloggen af met een stille controle in een verborgen frame
op Keycloak. Dat werkt alleen als de browser de cookies van Keycloak meestuurt in
dat frame, en dat doet hij zonder meer als Keycloak en de app dezelfde site zijn:
bijvoorbeeld `keycloak.example.org` met `lde.example.org` en `editor.example.org`,
alle over HTTPS.

Een Keycloak op een ander domein, ook die van IOU gebruikt vanaf het uwe, hangt af
van cookies van derden. Safari, Total Cookie Protection van Firefox en de
incognitomodus van Chrome blokkeren of partitioneren die: de pagina kan opnieuw
laden, of de inlog blijft niet hangen. Zet Keycloak dus op hetzelfde registreerbare
domein als de twee apps.

### HTTPS op een server

1. Laat DNS voor elke hostnaam naar de server wijzen, en open poort 80 en 443.
2. Gebruik in `.env` `https://`-URL's zonder poort, alle op één domein:

    ```
    LDE_URL=https://lde.example.org
    EDITOR_URL=https://editor.example.org
    RBA_URL=https://rba.example.org
    # met het profiel own ook:
    LOCAL_KEYCLOAK_HOST=keycloak.example.org
    LOCAL_KEYCLOAK_URL=https://${LOCAL_KEYCLOAK_HOST}
    LOCAL_OPERATON_URL=https://operaton.example.org
    ```

    Met het profiel `own` volgen `KEYCLOAK_URL` en `OPERATON_URL` de
    `LOCAL_`-waarden. Zonder het profiel zet u `KEYCLOAK_URL` en `OPERATON_URL` op
    uw eigen diensten.

3. Start met
   [`compose.https.yaml`](https://github.com/open-regels/linked-data-explorer/blob/main/deploy/compose/compose.https.yaml)
   erbij. Dat bestand publiceert 80 en 443 (TCP, en UDP voor HTTP/3) in plaats van
   de ene `HTTP_PORT`-koppeling; Caddy heeft poort 80 nodig voor redirects en
   certificaatcontroles, en bewaart zijn certificaten in het volume `caddy-data`.
   Het vraagt Docker Compose 2.24.4 of later.

    ```
    docker compose -f compose.yaml -f compose.https.yaml up -d
    ```

    Of zet `COMPOSE_FILE=compose.yaml:compose.https.yaml` in `.env` en laat de
    `-f`-opties weg. `HTTP_PORT` en `HTTP_BIND` gelden dan niet meer.

Lees [Vóór productie](operate.md#voor-productie) voordat u dit met het profiel
`own` doet.

**Een eigen proxy in plaats van Caddy?** Geef die dezelfde routes, geef de
oorspronkelijke `Host` en `X-Forwarded-Proto` door, en zie
[`PUBLIC_URL`](#public_url-achter-een-proxy) hieronder.

## Eigen diensten in plaats van het profiel

Zonder het profiel `own` start de stack alleen Caddy en de drie apps, tegen de
Keycloak, Operaton en PostgreSQL die u in `.env` noemt (uw eigen, of die van IOU
zodra ze voor u zijn ingericht; zie
[Elke dienst: eigen of van IOU](index.md#elke-dienst-eigen-of-van-iou)):

```
KEYCLOAK_URL=https://keycloak.example.org
OPERATON_URL=https://operaton.example.org          # openbare basis, zonder /engine-rest
OPERATON_BASE_URL=https://operaton.example.org/engine-rest
OPERATON_USERNAME=...
OPERATON_PASSWORD=...
DATABASE_URL=postgresql://lde:<wachtwoord>@db.example.org:5432/lde?sslmode=require
```

Start dan zonder het profiel:

```
docker compose up -d
```

De `LOCAL_*`-instellingen benoemen dan alleen nog twee sites op Caddy die 502
antwoorden; laat ze zoals ze zijn.

Voor RBA met uw eigen diensten, zie
[RBA with your own services](https://github.com/open-regels/linked-data-explorer/blob/main/docs/organisation-guide.md#rba-with-your-own-services)
in de organisatiegids: zijn database, zijn tabel `audit_logs` en zijn client in de
realm maakt u zelf aan.

De twee Operaton-URL's hebben elk een eigen taak:

- **`OPERATON_BASE_URL`** is de weg waarlangs de backend de engine bereikt.
- **`OPERATON_URL`** is wat de CPSV Editor vastlegt als evaluatie-endpoint van een
  besluit (`<OPERATON_URL>/engine-rest/...`) in de Turtle die hij publiceert. Het
  moet een URL zijn die anderen kunnen bereiken.

Een eigen Operaton is elke Operaton 2.x met zijn REST-API, met een account voor de
backend. Een eigen PostgreSQL heeft een database nodig en een rol die er eigenaar
van is; de backend maakt zijn tabellen aan bij het starten. Met een lege
`DATABASE_URL` staat de assetopslag van de backend (BPMN, formulieren, documenten)
uit.

### TriplyDB

Er zit geen TriplyDB in de stack. De backend heeft `TRIPLYDB_ACCOUNT` (of
`TRIPLYDB_ENDPOINT`) nodig om te starten; `.env.example` leest het openbare
leesaccount van IOU, dat geen token nodig heeft.

Met een eigen account op een andere TriplyDB:

- zet `TRIPLYDB_BASE_URL` op de API daarvan en `TRIPLYDB_ACCOUNT` op uw account;
- voeg die host toe aan `TRIPLYDB_ALLOWED_HOSTS`: een TriplyDB-aanroep met een
  token gaat alleen naar die hosts;
- zet `TRIPLYDB_API_TOKEN` om vanuit de CPSV Editor te publiceren. Het token blijft
  in de backend; geen browser ziet het. Zonder token antwoordt publiceren met 503
  en werkt lezen gewoon.

## Keycloak

### Wat de backend accepteert

De backend accepteert een Bearer-token op zijn routes die iets wijzigen (deployen,
assets opslaan, publiceren) als het token:

- is ondertekend door realm `KEYCLOAK_REALM` (standaard `ronl`) op `KEYCLOAK_URL`,
  met precies die URL als uitgever;
- is uitgegeven aan een van `AUTH_CLIENTS` (zijn `azp`); standaard
  `linked-data-explorer,ttl-editor`;
- de realmrol `lde-author` draagt.

**De browser en de backend moeten Keycloak op dezelfde URL bereiken**, omdat de
backend de uitgever van het token vergelijkt met `KEYCLOAK_URL`. In het profiel
`own` draagt Caddy de Keycloak-host als netwerkalias, zodat de backend Keycloak via
Caddy bereikt op de URL die de browser gebruikt.

### Een eigen realm

De realm heeft een realmrol `lde-author` nodig en twee publieke clients,
`linked-data-explorer` voor `LDE_URL` en `ttl-editor` voor `EDITOR_URL`: standard
flow aan, direct access grants uit, PKCE-methode `S256`, met de origin van de app
als redirect-URI (`<origin>/*`), web origin en post-logout-redirect-URI. Het
realmbestand
[`keycloak/ronl-realm.json`](https://github.com/open-regels/linked-data-explorer/blob/main/deploy/compose/keycloak/ronl-realm.json)
bevat precies dit; u kunt het importeren, en Keycloak vult bij het importeren
`${LDE_URL}` en `${EDITOR_URL}` in uit zijn omgeving. De sectie
[Keycloak](https://github.com/open-regels/linked-data-explorer/blob/main/docs/organisation-guide.md#keycloak)
van de organisatiehandleiding noemt elke clientinstelling.

Met het profiel `rba` heeft de realm ook de client `ronl-business-api` van RBA
nodig, de realmrollen `citizen`, `caseworker` en `admin`, en de tokenmappers van
RBA; het realmbestand bevat ze, en
[RBA's client and roles](https://github.com/open-regels/linked-data-explorer/blob/main/docs/organisation-guide.md#rbas-client-and-roles)
in de organisatiegids noemt ze.

Andere client-ID's? Zet `LDE_KEYCLOAK_CLIENT_ID`, `EDITOR_KEYCLOAK_CLIENT_ID` en
`AUTH_CLIENTS` passend. Een andere realmnaam? Zet `KEYCLOAK_REALM`.

Het profiel `own` importeert de realm alleen bij de eerste start van Keycloak.
Later een URL gewijzigd? Pas de client aan in de beheerconsole, of begin opnieuw
met `docker compose --profile own down -v`, wat alle gegevens verwijdert.

Hoe u een gebruiker de rol geeft, staat onder
[Een gebruiker aanmaken met `lde-author`](try-it.md#een-gebruiker-aanmaken-met-lde-author).

### Alleen bij de eerste start

Het profiel `own` slaat wat `.env` het geeft op bij zijn eerste start, in zijn
volumes, en leest het daarna niet opnieuw:

- de realmimport en `KEYCLOAK_ADMIN_PASSWORD`;
- `OPERATON_USERNAME` en `OPERATON_PASSWORD` (het beheeraccount van Operaton, dat
  de backend ook gebruikt) en `OPERATON_PUBLIC_READER_PASSWORD` (het
  alleen-lezen-account `publicReader`);
- `POSTGRES_PASSWORD`, `LDE_DB_PASSWORD` en `OPERATON_DB_PASSWORD`, en met `rba`
  `RBA_DB_PASSWORD`.

Wijzigt u er later een in `.env`, dan verandert de opgeslagen waarde niet; de
containers die hem gebruiken kunnen dan niet meer inloggen. Wijzig het wachtwoord
eerst in de dienst (de beheerconsole van Keycloak, de beheer-app van Operaton,
`ALTER ROLE ... PASSWORD` in PostgreSQL), dan in `.env`, en voer dan
`docker compose --profile own up -d` uit.

## De instellingen

`compose.yaml` zet de omgeving van elke container vanuit `.env`. De tabellen met
alle instellingen staan in de bron:

- de LDE-images: de README van de Linked Data Explorer,
  [Container images](https://github.com/open-regels/linked-data-explorer/blob/main/README.md#container-images);
- de image van de CPSV Editor: de README van de CPSV Editor,
  [Container image](https://github.com/open-regels/ttl-editor/blob/main/README.md#container-image);
- de images van RBA: het
  [document over de container-images](https://github.com/open-regels/ronl-business-api/blob/main/docs/container-images.md);
- wat `compose.yaml` vanuit `.env` aan elke container doorgeeft: de handleiding
  van de organisatie,
  [The settings](https://github.com/open-regels/linked-data-explorer/blob/main/docs/organisation-guide.md#the-settings).

De frontendcontainers (`lde-frontend`, `ttl-editor`, en met het profiel `rba`
`rba-frontend`) weigeren te starten zolang een verplichte instelling, zoals
`OPERATON_URL`, ontbreekt, en noemen die.

Het compose-bestand zet `DEPLOYMENT_ENV` op `prod`, tenzij `.env` iets anders zegt.
De backend weigert dan te starten zonder de Operaton-inloggegevens en
`KEYCLOAK_URL`, en vertrouwt de testclient van IOU niet. Testdeploys zonder
inloggen (`TEST_DEPLOY_ENABLED`) blijven uit.

Drie instellingen verdienen een nadere blik, omdat ze afhangen van hoe uw
organisatie de stack bereikt.

### `CORS_ORIGIN`

De backend beantwoordt browseraanroepen alleen van de origins in `CORS_ORIGIN`.
Het compose-bestand zet er drie: `LDE_URL`; `EDITOR_URL`, omdat de CPSV Editor via
deze backend valideert, deployt, evalueert en publiceert; en `RBA_URL`, omdat de
frontend van RBA er de lijst van bundels uit leest. Draait u de editor op een
andere origin, of laat u een andere app deze backend aanroepen? Voeg dan die origin
toe.

### `PUBLIC_URL` achter een proxy

`PUBLIC_URL` is waar de backend van buitenaf bereikbaar is; de OpenAPI-documenten
(`<LDE_URL>/v1/openapi.json` en `/v2/openapi.json`) noemen hem als hun server.
Caddy geeft de oorspronkelijke `Host` en `X-Forwarded-Proto` door, dus de backend
zou het ook zonder goed hebben; het compose-bestand zet hem toch op `LDE_URL`,
zodat een proxy daartussen die `Host` herschrijft (zoals nginx met zijn standaard
`proxy_set_header Host $proxy_host`) hem niet kan veranderen. Het moet een origin
zijn: `http` of `https`, zonder pad; anders weigert de backend te starten.

### Het CSP-rapportage-endpoint

De explorer stuurt een report-only Content-Security-Policy waarvan `connect-src`
`BACKEND_URL` en `KEYCLOAK_URL` toelaat. Browsers melden overtredingen aan de
backend op `<LDE_URL>/v1/csp-reports`; dat pad valt onder `/v1`, dus Caddy routeert
het al. Het is geen instelling. De backend logt elke melding.
