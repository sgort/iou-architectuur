---
scope: cross-cutting
verified:
  date: 2026-12-27
  against:
    CPSV Editor: "d05e69d"
    Linked Data Explorer: "34e7ce7"
    RONL Business API: "cb8e1159"
---

# Proberen op één machine

Deze pagina start de hele stack op één machine, met het profiel `own`: een lokale
Keycloak, Operaton en PostgreSQL naast de Linked Data Explorer en de CPSV Editor.
Dat is bedoeld om te evalueren. Voor een server met HTTPS, zie
[Origins, Keycloak en instellingen](configure.md); lees
[Vóór productie](operate.md#voor-productie) voordat u het profiel `own`
publiceert.

## Voordat u begint

- Docker met Compose v2.20 of later.
- Poort 80 vrij, of een andere poort (zie [Poort 80 bezet?](#poort-80-bezet)).
- Een manier om geheimen te genereren, zoals `openssl`.

## De compose-bestanden ophalen

De stack staat in de repository van de Linked Data Explorer, in
[`deploy/compose/`](https://github.com/open-regels/linked-data-explorer/tree/main/deploy/compose):

```
git clone https://github.com/open-regels/linked-data-explorer.git
cd linked-data-explorer/deploy/compose
```

| Bestand | Wat het is |
|---|---|
| [`compose.yaml`](https://github.com/open-regels/linked-data-explorer/blob/main/deploy/compose/compose.yaml) | De stack: Caddy, de backend, de explorer, de editor; profielen `own` en `rba` |
| [`compose.https.yaml`](https://github.com/open-regels/linked-data-explorer/blob/main/deploy/compose/compose.https.yaml) | Toegevoegd op een server: Caddy op poort 80 en 443 voor automatische HTTPS |
| [`.env.example`](https://github.com/open-regels/linked-data-explorer/blob/main/deploy/compose/.env.example) | Elke instelling, met de images gepind op tag en digest |
| [`Caddyfile`](https://github.com/open-regels/linked-data-explorer/blob/main/deploy/compose/Caddyfile) | Eén site per URL in `.env` |
| [`keycloak/ronl-realm.json`](https://github.com/open-regels/linked-data-explorer/blob/main/deploy/compose/keycloak/ronl-realm.json) | Realm `ronl` voor het profiel `own`: publieke clients voor de explorer, de editor en RBA, en de rollen `lde-author`, `citizen`, `caseworker`, `admin` |
| [`postgres/init-databases.sh`](https://github.com/open-regels/linked-data-explorer/blob/main/deploy/compose/postgres/init-databases.sh) | Maakt bij de eerste start de databases `lde` en `operaton` aan |
| [`keycloak/rba-realm.sh`](https://github.com/open-regels/linked-data-explorer/blob/main/deploy/compose/keycloak/rba-realm.sh), [`postgres/rba-database.sh`](https://github.com/open-regels/linked-data-explorer/blob/main/deploy/compose/postgres/rba-database.sh) | Profiel `rba`: voegt de client, rollen en mappers van RBA toe aan een bestaande realm, en maakt de database van RBA aan met zijn tabel `audit_logs` |
| [`operaton-engine-rest.caddy`](https://github.com/open-regels/linked-data-explorer/blob/main/deploy/compose/operaton-engine-rest.caddy), [`operaton/provision-accounts.sh`](https://github.com/open-regels/linked-data-explorer/blob/main/deploy/compose/operaton/provision-accounts.sh) | De openbare lees- en evaluatiepaden van Operaton, en zijn alleen-lezen-account `publicReader`; beide ongewijzigd overgenomen uit de RONL Business API |

!!! note "Welke versie van de bestanden"
    Neem de compose-bestanden uit dezelfde release als de images die u draait:
    een nieuwe imageversie kan een nieuwe route of instelling nodig hebben. De
    organisatiehandleiding noemt hiervoor de tag `v<versie>` van de
    repository. De repository publiceert zulke tags nog niet; tot dat
    gebeurt, bevat `main` de nieuwste release.

## `.env` invullen

```
cp .env.example .env
```

Vervang elke waarde `change-me-...` in `.env` door een eigen geheim, bijvoorbeeld
uit `openssl rand -hex 24`. Gebruik hex: `DATABASE_URL` bevat een wachtwoord en
moet dus URL-veilig zijn. De stack weigert het profiel `own` te starten zolang een
van zijn geheimen leeg is of nog een placeholder `change-me-`: een eenmalige
container, `preflight`, noemt elk geheim dat hij afwijst.

De andere standaardwaarden in `.env.example` werken op één machine zoals ze zijn:
URL's op `*.localhost`, de eigen Keycloak en Operaton van het profiel, en het
openbare TriplyDB-leesaccount van IOU, dat geen token nodig heeft.

!!! note "De image-regels"
    `.env.example` pint de images op versie en digest, maar die versie
    kan de vorige release zijn: de pins voor een release komen pas nadat die is gepubliceerd. Wilt u een
    bepaalde release draaien, lees dan de digests ervan zoals beschreven onder
    [Upgraden](operate.md#upgraden).

Het profiel `own` slaat zijn wachtwoorden, accounts en realm op bij zijn **eerste**
start en leest ze daarna niet opnieuw. Wijzigt u er later een in `.env`, dan
verandert dat niets aan wat is opgeslagen; zie
[Alleen bij de eerste start](configure.md#alleen-bij-de-eerste-start).

## De stack starten

```
docker compose --profile own up -d
docker compose --profile own ps -a
```

Geen `--wait`: op een stack die al eerder draaide, kan die de eenmalige
container `operaton-accounts`, die klaar is, als mislukt melden; `ps -a` toont hem
als `Exited (0)`.

### Met RBA

Beslis eerst over `ANTHROPIC_API_KEY`, de sleutel voor de assistent van RBA: vul
die niet met een gegenereerde waarde, zoals u de `change-me`-geheimen vult. Zet uw
echte sleutel, of probeer RBA zonder sleutel met zijn stubmodel, zoals
[With RBA](https://github.com/open-regels/linked-data-explorer/blob/main/docs/organisation-guide.md#with-rba)
in de organisatiegids uitlegt (een server weigert die proefopzet). Vervang de
`change-me`-waarde van `RBA_DB_PASSWORD`, en start dan met beide profielen:

```
docker compose --profile own --profile rba up -d
docker compose --profile own --profile rba ps -a
```

Open ook <http://rba.localhost>. Om bij RBA in te loggen hebt u een gebruiker
nodig met de rol `caseworker` of `citizen` en het attribuut `municipality`; zie
[RBA users](https://github.com/open-regels/linked-data-explorer/blob/main/docs/organisation-guide.md#rba-users-caseworkers-and-citizens)
in de organisatiegids.

## De apps openen

- <http://lde.localhost>: de Linked Data Explorer (zijn API onder `/v1` en `/v2`);
- <http://editor.localhost>: de CPSV Editor;
- <http://keycloak.localhost/admin>: de beheerconsole van Keycloak (het account
  `KEYCLOAK_ADMIN`);
- <http://operaton.localhost>: Operaton (het account `OPERATON_USERNAME`).

Browsers sturen elke naam onder `*.localhost` naar deze machine en behandelen die
als een veilige context, dus gewone HTTP volstaat hier.

Op `*.localhost` telt elke naam als een eigen site, dus bij het inloggen kan de
pagina opnieuw laden of kan het gedrag per browser verschillen. Dat is een grens
van de evaluatie-opstelling; [Twee origins](configure.md#twee-origins) legt uit
waarom.

### Poort 80 bezet?

Zet `HTTP_PORT`, en voeg de poort toe aan elke URL in `.env`:

```
HTTP_PORT=8090
LDE_URL=http://lde.localhost:8090
EDITOR_URL=http://editor.localhost:8090
RBA_URL=http://rba.localhost:8090
LOCAL_KEYCLOAK_URL=http://${LOCAL_KEYCLOAK_HOST}:8090
LOCAL_OPERATON_URL=http://operaton.localhost:8090
```

Schrijf nooit `:80` of `:443`: browsers laten de standaardpoort weg uit een
origin, en Keycloak, CORS en de redirect-URI's vergelijken origins exact. Zet
`RBA_URL` met de poort, ook als u RBA niet draait.

## Een gebruiker aanmaken met `lde-author`

De realm `ronl` start zonder gebruikers. Om in te loggen maakt u er een aan en
geeft u die de realmrol `lde-author`. In de beheerconsole (realm `ronl`):

1. **Users**, **Add user**.
2. Op de gebruiker: **Credentials**, **Set password**.
3. **Role mapping**, **Assign role**, filter op realmrollen, `lde-author`.

Of met `kcadm` in de Keycloak-container van het profiel:

```
docker compose exec keycloak bash
K=/opt/keycloak/bin/kcadm.sh
$K config credentials --server http://localhost:8080 --realm master --user "$KEYCLOAK_ADMIN" --password "$KEYCLOAK_ADMIN_PASSWORD"
$K create users -r ronl -s username=jdoe -s enabled=true -s email=jdoe@example.org -s emailVerified=true -s firstName=J -s lastName=Doe
$K set-password -r ronl --username jdoe --new-password '<een wachtwoord>' --temporary
$K add-roles -r ronl --uusername jdoe --rolename lde-author
```

Een gebruiker zonder `lde-author` kan inloggen en lezen, maar niets wijzigen.

## Stoppen

```
docker compose --profile own down
```

Voeg `-v` toe om ook de gegevens te verwijderen. Met RBA:
`docker compose --profile own --profile rba down`; zonder `--profile rba` blijven
zijn containers draaien.
