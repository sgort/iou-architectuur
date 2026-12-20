---
component: Linked Data Explorer
---

# Backend-architectuur

De backend is een Node.js/Express TypeScript-API. Het staat tussen de React-frontend en twee externe services: TriplyDB (SPARQL-kennisgraaf) en Operaton (DMN-uitvoeringsengine). De functies zijn SPARQL-queries uitvoeren, DMN-keten-orkestratie, variabelenmapping tussen ketenstappen en het proxyen van dynamische TriplyDB-endpointaanroepen.

---

<a id="api-versioning"></a>

## API-versiebeheer

| Omgeving | Basis-URL |
|---|---|
| Productie | `https://backend.linkeddata.open-regels.nl/v1` |
| Acceptatie | `https://acc.backend.linkeddata.open-regels.nl/v1` |

Alle endpoints volgen `/v1/*`, behalve `/v2/norms` en de beschrijving daarvan, `/v2/openapi.json`, die op dezelfde hosts `/v2` gebruiken. De releaseversie wordt in elke respons opgenomen via de `API-Version`-header — op het moment van schrijven (6 oktober 2026) `API-Version: 2026.10.1` op beide omgevingen, al kunnen de twee een release uiteenlopen — conform de Nederlandse API Design Rules API-20 en API-57 van de Overheid.

**Het contract is gepubliceerd.** `GET /v1/openapi.json` levert een OpenAPI 3.1-beschrijving van elke `/v1`-route, gebouwd uit `packages/backend/openapi/openapi.yaml`. `GET /v2/openapi.json` doet hetzelfde voor de `/v2`-routes, gebouwd uit `openapi/openapi.v2.yaml` (`OPENAPI_V2_JSON_PATH` in `openapi/document.ts`, gemount via de route-registry). Ze zijn de referentie voor de vorm van requests en responses; de pagina's [API Specification (v1)](../reference/api-specification.md) en [API Specification (v2)](../reference/api-specification-v2.md) tonen ze. Beide horen bij de vijf openbare mounts die aan elke origin worden geleverd (zie [Beveiliging](#beveiliging)), dus elke client kan ze lezen.

**Legacy-aliassen `/api/*`** werken nog voor achterwaartse compatibiliteit en sturen een `Deprecation`-header en een `Link`-header die de `/v1`-opvolger noemt. Ze verdwijnen in v2.0.0.

**`GET /`**, buiten `/v1`, retourneert API-metadata en een overzicht van de huidige en legacy-endpointpaden, inclusief de `documentation`-verwijzing naar `/v1/openapi.json`.

---

## Endpoints

### Health

```
GET /v1/health
```

Retourneert servicehealth: latency-checks van TriplyDB en Operaton, de SHACL-shapelagen die de validator heeft geladen, en **welke build draait**. Gebruikt door de verificatie na deployment in de deployworkflows en door de statusindicator van de frontend. De respons van productie op 19 september 2026:

```json
{
  "name": "Linked Data Explorer Backend",
  "version": "2026.09.5",
  "environment": "production",
  "build": {
    "sha": "ec4792f09c289f8fee6c68da5184fd775a27ccc9",
    "shortSha": "ec4792f",
    "run": "19",
    "isTracked": true,
    "label": "build ec4792f · #19"
  },
  "status": "healthy",
  "services": {
    "triplydb": { "status": "up", "latency": 98 },
    "operaton": { "status": "up", "latency": 105 }
  },
  "shacl": {
    "complete": true,
    "layers": {
      "cpsv-ap": { "label": "CPSV-AP 3.2.0", "loaded": true },
      "ronl-custom": { "label": "RONL Custom", "loaded": true },
      "cprmv": { "label": "CPRMV 0.4.1", "loaded": true }
    }
  },
  "documentation": "/v1/openapi.json"
}
```

`version` noemt de release; `build` noemt de commit en de workflowrun, gelezen uit het `deploy/build-info.json` dat de deployworkflow in het artefact schrijft. `build` geldt alleen als getrackt wanneer zowel `sha` als `run` aanwezig zijn — een ontbrekend of onleesbaar bestand meldt een lokale build en heeft nooit invloed op `status`.

`utils/buildInfo.ts` leest `build-info.json` **één keer, bij het laden van de module** — hetzelfde moment waarop `version` uit `package.json` wordt vastgelegd — zodat de twee niet van elkaar kunnen afwijken: een verouderd proces kan alleen de build melden waarmee het is gestart. Het lezen is bewust niet lui. Een zip-deploy overschrijft `build-info.json` terwijl het vorige proces nog draait en herstart het pas daarna, dus een lezing bij eerste gebruik liet het oude proces de nieuwe `build.sha` melden — een onterechte geslaagde controle in de deploy-gate, gezien bij de productiepromotie van v2026.09.6, waar `build.sha` de nieuwe commit toonde terwijl `version` nog 2026.09.5 was. Het vroege lezen sluit dat sinds v2026.09.7 uit. `/v1/openapi.json` en `/v2/openapi.json` blijven bewust lui (beide komen uit `createOpenApiRouter`, de v2-variant met `readOpenApiV2Document`): elk leest zijn document bij het eerste verzoek en cachet het, maar cachet geen mislukte lezing, zodat een document dat nog niet gebouwd is opnieuw wordt geprobeerd en als `500` zichtbaar wordt in plaats van als kapot te worden onthouden.

De deployworkflows wachten tot `build.sha` gelijk is aan de gedeployde commit en `shacl.complete` `true` is voordat ze slagen; zie [Post-deployment verification](deployment.md#post-deployment-verification).

Sinds v2026.12.3 bevat het antwoord ook `e2eFixtures` (schema `E2eFixturesStatus`): of de engine van ACC elke bundel uit `e2e-fixtures/` bevat ([#414](https://github.com/open-regels/linked-data-explorer/pull/414)). Het heeft vier velden: `state`, een van `off`, `checking`, `in-sync` of `failed`; `checkedAt`, wanneer de laatste controle klaar was, `null` vóór de eerste; `deployed`, de proceskeys en beslisbestanden die de laatste controle deployde; en `problems`, één regel per unit die mislukte. Het staat overal behalve op ACC op `off`, en het wordt alleen gemeld: het verandert `status` en de HTTP-code nooit. Zie [De e2e-fixtures-synchronisatie](#de-e2e-fixtures-synchronisatie-acc).

**Elk TriplyDB-endpoint wordt gecontroleerd** (sinds v2026.12.6). De check controleert het standaardendpoint (`TRIPLYDB_ENDPOINT`) en, wanneer een leesdoel is geconfigureerd, de endpoints voor DMN-discovery, RONL en facts, parallel aan de Operaton-check en elk hooguit vijf seconden. `services.triplydb.endpoints` geeft per endpoint `status`, `latency`, `url` en dataset; `services.triplydb.status` is `down` zodra één ervan down is.

**De HTTP-code.** Valt een van beide services uit, dan is `status` `degraded`, maar alleen bij Operaton down antwoordt de route `503`. Is alleen TriplyDB down, dan antwoordt hij `200`: dat schakelt de weergaven uit die eruit lezen, niet de API. Een TriplyDB-storing laat de deploy naar ACC of productie dus niet meer mislukken; de deployworkflows geven per uitgevallen endpoint een waarschuwing. Een Operaton-storing laat de deploy nog steeds mislukken.

```
GET /v1/health/ready
```

Gereedheid, sinds v2026.12.4 ([#422](https://github.com/open-regels/linked-data-explorer/issues/422)): `200` met `status: ready`, de versie en de build, zodra de backend requests bedient, dus na zijn migraties. De route doet geen uitgaande aanroep naar TriplyDB, Operaton, de database of de SHACL-shapes, zodat een CI-job of een containerprobe erop kan wachten met alleen een Operaton-engine. In het OpenAPI-contract heet hij `getReadiness`, met schema `Ready`; de healthcheck van het backend-containerimage roept hem aan.

### DMN deployen en evalueren (v2026.08.2)

```
POST /v1/dmns/deploy
POST /v1/dmns/evaluate/:decisionKey
```

Twee routes toegevoegd voor de DMN-tab van de CPSV Editor, die Operaton
voorheen rechtstreeks vanuit de browser aanriep — wat CORS blokkeert voor een
lokale ontwikkel-origin. De browser post naar deze routes; de backend praat
server-to-server met Operaton.

`deploy` accepteert ruwe DMN-XML en vereist geen vooraf geregistreerde
norm-identifier, zodat ook een geüpload of gegenereerd bestand zonder
registratie-entry gedeployed kan worden. De route is een dunne wrapper om
`operatonService.deployDrd()`.

`evaluate/:decisionKey` is een **ruwe passthrough**: het antwoord van Operaton
wordt byte-voor-byte en met dezelfde statuscode doorgegeven — de success-array of
het exception-object — en dus *niet* in de gebruikelijke
`{ success, data }`-envelope, omdat de aanroepende tab de JSON van Operaton
zelf leest. `evaluateRaw()` geeft ook de request-body ongewijzigd door en slaat
de type-inferentie over die `evaluateDecision()` voor zijn eigen (andere)
aanroepcontract toepast; de DMN-tab stelt de body al in Operaton-vorm samen, dus
opnieuw inpakken zou die dubbel verpakken.

Beide routes zijn beschreven in de [API Specification](../reference/api-specification.md).

Sinds v2026.11.2 hangt het gedrag van `deploy` af van wie hem aanroept. Met een token met `lde-author` (zie [Inloggen](#sign-in)) deployt hij zonder tenant, zoals voorheen. Zonder token maakt hij een **testdeploy** waar `TEST_DEPLOY_ENABLED=true` staat, en antwoordt hij overal elders `401 UNAUTHENTICATED`. Een token dat wel wordt meegestuurd maar ongeldig is of de rol mist, wordt geweigerd en niet als anoniem behandeld.

Een testdeploy gaat naar de Operaton-tenant `TestOnly`:

- hoogstens 10 per uur per clientadres, genomen uit de laatste `X-Forwarded-For`-waarde, die de front end van Azure toevoegt (`429 TEST_DEPLOY_RATE_LIMITED`). Alleen een testdeploy die doorgaat kost een slot: een DMN zonder decision (`400`) of met een key die al in gebruik is (`409`) kost er geen. De key-controle die over de `409` beslist, loopt vóór het slot, met één leesactie op de engine per decision key, en elke key wordt één keer opgezocht;
- een model met meer dan 25 decisions (`MAX_TEST_DEPLOY_DECISIONS`) wordt geweigerd met `400 INVALID_INPUT` vóór elke aanroep naar de engine, wat die controle begrenst; het grootste voorbeeldmodel heeft er 7 (sinds v2026.12.3, [#358](https://github.com/open-regels/linked-data-explorer/issues/358));
- een decision key die al buiten `TestOnly` bestaat, wordt geweigerd met `409 TEST_DEPLOY_KEY_EXISTS`; een key die alleen onder `TestOnly` bestaat, krijgt een nieuwe versie;
- de resourcenaam wordt teruggebracht tot zijn stam plus `.dmn`, zodat een anonieme aanroeper alleen een beslismodel kan deployen, nooit een proces;
- het antwoord bevat ook `tenantId` en `expiresAt`, en een opruimronde elk uur (`startTestDeployCleanup()` in `services/testDeploy.service.ts`) verwijdert elke `TestOnly`-deployment 48 uur na het deploymoment.

`evaluate/:decisionKey` blijft open. De route accepteert `?tenantId=TestOnly` om een testdeploy te evalueren, en antwoordt `400 INVALID_PARAM` voor elke andere tenant.

```
GET /v1/dmns/deploy/options
```

Open, zonder invoer. Antwoordt `{ testDeploy: { enabled, tenantId, ttlHours } }`, zodat de CPSV Editor en deze frontend een testdeploy kunnen aanbieden zonder build-time-instelling.

### DMN-discovery

```
GET /v1/dmns?endpoint={sparql_endpoint_url}
```

Bevraagt TriplyDB op alle `cprmv:DecisionModel`-resources op het opgegeven endpoint. Retourneert modellen met volledige variabelenlijsten en governance-/leveranciersmetadata. Per endpoint 5 minuten gecached.

Sinds v2026.11.0 kan elk model ook `requires` en `requiredBy` dragen: de services die zijn publieke dienstverlening met `dct:requires` declareert, en de services op hetzelfde endpoint die haar declareren. Elke entry is een `ServiceLink` — de service-URI, de `dct:title` (eerst een Nederlandse titel, dan een titel zonder taal, dan elke andere taal, zodat de naam tussen verversingen niet wisselt) en, als die service een DMN in de lijst heeft, de DMN-identifier — gesorteerd op URI. Een sleutel staat er alleen als de lijst niet leeg is, en een mislukte `dct:requires`-query laat beide weg in plaats van de lijst te laten mislukken. De koppelingen zijn alleen context; de backend handelt er niet naar.

```
GET /v1/dmns/:identifier?endpoint={url}
```

Retourneert volledige metadata voor een enkele DMN op basis van zijn `dct:identifier`-waarde.

```
GET /v1/dmns/enhanced-chain-links?endpoint={url}
```

Retourneert alle ketenkoppelingen inclusief zowel exacte identifier-matches als semantische `skos:exactMatch`-matches. Elke koppeling bevat een `matchType`-veld: `"exact"`, `"semantic"` of `"both"`.

```
GET /v1/dmns/semantic-equivalences?endpoint={url}
```

Retourneert alle variabelenparen uit verschillende DMNs die een `skos:exactMatch`-concept-URI delen.

```
GET /v1/dmns/cycles?endpoint={url}
```

Retourneert circulaire afhankelijkheden gedetecteerd via semantische koppelingen (3-hop-traversal).

### Chain-discovery

```
GET /v1/chains?endpoint={url}
```

Retourneert alle DMN-paren waarbij een outputvariabele van het ene model exact op identifier overeenkomt met een inputvariabele van een ander.

### Ketenuitvoering

```
POST /v1/chains/execute
```

Request body:

```json
{
  "chain": ["SVB_LeeftijdsInformatie", "SZW_BijstandsnormInformatie"],
  "inputs": { "geboortedatum": "1960-01-01" },
  "endpoint": "https://api.open-regels.triply.cc/..."
}
```

Voert de keten sequentieel uit, met flattening van outputs naar inputs tussen stappen. Retourneert resultaten per stap en de gecombineerde eindoutput. Een keten die halverwege faalt antwoordt met een problem-details-fout **en** behoudt het gedeeltelijke resultaat onder `data`, zodat de uitgevoerde stappen en hun outputs niet verloren gaan.

```
POST /v1/dmns/drd/deploy
```

Voegt gedeployde DMN's samen tot één DRD en deployt die naar Operaton. Vereist sinds v2026.11.2 `lde-author`. Zie [DRD-generatie](drd-generation.md).

### eDOCS

```
GET  /v1/edocs/status
```

Meldt of het OpenText eDOCS-documentmanagementsysteem bereikbaar is. Het is de enige eDOCS-route die over is: de schrijfacties naar eDOCS horen bij de RONL Business API, waarvan de external task worker de eDOCS-stappen van de RIP-modellen afhandelt, waaronder *Aanmaken projectmap eDOCS* van R2.1 (`rip-edocs-projectmap`). De LDE-backend had een eigen worker, geabonneerd op `rip-edocs-workspace` en `rip-edocs-document`; geen model gebruikte die topics nog en de worker van RBA is op dezelfde topics geabonneerd, dus v2026.12.3 heeft hem verwijderd ([#372](https://github.com/open-regels/linked-data-explorer/issues/372)). De drie schrijfroutes die er ook waren — `POST /workspaces/ensure`, `POST /documents` en `GET /workspaces/:workspaceId/documents` — hadden geen client, en v2026.11.2 heeft ze verwijderd. Het antwoord meldt of de stub-modus aan staat (`EDOCS_STUB_MODE=true`, de default), waarin de eDOCS-service nepdata teruggeeft in plaats van eDOCS aan te roepen.

Zie [eDOCS-integratie](edocs-integration.md), en de [API Specification](../reference/api-specification.md) voor request- en responsedetails.

### TriplyDB-proxy

```
POST /v1/triplydb/query
```

Request body:

```json
{
  "endpoint": "https://api.open-regels.triply.cc/...",
  "query": "SELECT ?s ?p ?o WHERE { ?s ?p ?o } LIMIT 5"
}
```

Voert een SPARQL-query uit tegen een door de aanroeper opgegeven endpoint. **Elke query die de Query Editor van de frontend verstuurt gaat hierlangs** — de editor haalt endpoints niet langer vanuit de browser op, en de vroegere fallback-proxy `api.allorigins.win` is verdwenen. Het endpoint passeert eerst de [uitgaande controle](#outbound-guard): het moet `https:` zijn, geen credentials bevatten en naar een openbaar adres verwijzen, anders antwoordt de route `400 INVALID_INPUT` voordat er een request wordt gedaan.

#### Publiceren (v2026.11.2)

```
GET  /v1/triplydb/publish-target
POST /v1/triplydb/publish
POST /v1/triplydb/update-service
POST /v1/triplydb/list-graphs
POST /v1/triplydb/test-connection
```

De CPSV Editor publiceert via deze routes (ttl-editor#234), zodat een TriplyDB-token nooit in een browser komt. De backend publiceert naar het account dat `TRIPLYDB_BASE_URL` en `TRIPLYDB_ACCOUNT` noemen, met `TRIPLYDB_API_TOKEN`; een instance, account of token van de aanroeper wordt genegeerd. Zonder account en token, of met een basis-URL die niet `https:` is op een host in `TRIPLYDB_ALLOWED_HOSTS`, start de backend gewoon en antwoorden deze routes `503`. Zijn account en token wel gezet maar wordt de basis-URL geweigerd, dan noemt de backend de reden bij het starten in een waarschuwing, *Publishing is off: TRIPLYDB_BASE_URL is refused*. Een afsluitende slash in `TRIPLYDB_BASE_URL` valt weg.

- `publish-target` is open en geeft `{ baseUrl, account }` terug, nooit het token. De CPSV Editor bouwt er zijn keuzelijst voor vereiste diensten mee.
- `publish` vereist `lde-author`. De route neemt `dataset`, `graph` (een IRI onder `https://regels.overheid.nl/graphs/`), `filename`, `ttl` en optioneel `logos` (gewone bestandsnamen met `data:image/`-URL's). Hij uploadt de Turtle in plaats van de eerdere graaf van de dienst (zie [hieronder](#de-eerdere-publicatie-vervangen)), daarna de logo's als assets, en synchroniseert dan de service van de dataset. Een mislukte upload, of een eerdere publicatie die niet vervangen kon worden, antwoordt `502` met de reden van TriplyDB: de `message` van een JSON-antwoord, alleen de statustekst bij een HTML-pagina zoals een gatewayfout, en andere tekst afgekapt op 200 tekens. Een mislukt logo of een mislukte service-synchronisatie laat de publicatie niet mislukken; die worden gemeld in `logos[].ok` en in `serviceUpdated` en `serviceError`, en een mislukt logo wordt gelogd met bestandsnaam en reden. Lukt het niet de publicatieconfiguratie op te bouwen, dan antwoordt de route `503` in plaats van het request te laten hangen. Elke poging schrijft één logregel met de gebruiker, organisatie, dienst, graaf, dataset en uitkomst. Het token staat in geen enkel antwoord en geen enkele logregel.
- `update-service`, `list-graphs` en `test-connection` vereisen `lde-author` en werken op het account van de server. Dataset- en servicenamen moeten de eigen regel van TriplyDB volgen, 1 tot 40 letters, cijfers of koppeltekens, wat een schrijfactie ook binnen het account houdt. `test-connection` antwoordt `404` alleen wanneer TriplyDB zegt dat de dataset niet bestaat, en `502`, met de status van TriplyDB, bij elke andere fout.

##### De eerdere publicatie vervangen

TriplyDB kan niet één graaf vervangen. Een upload onder een naam die al bestaat, komt terecht in een nieuwe graaf met `-1`, `-2` enzovoort achter de naam, en de overschrijfoptie van de API maakt de hele dataset leeg. `uploadTtl` in `services/triplydb.service.ts` werkt daarom in deze volgorde ([#480](https://github.com/open-regels/linked-data-explorer/issues/480)):

1. Upload de Turtle en volg de importtaak: elke seconde een vraag, ten hoogste 60 seconden lang.
2. Meldt de taak de gevraagde naam, dan was dit een eerste publicatie en gebeurt er verder niets.
3. Meldt de taak een genummerde naam, verwijder dan de oude graaf en hernoem daarna de nieuwe. Het hernoemen wordt twee keer geprobeerd.

Tot aan het verwijderen laat elke fout de eerdere publicatie staan, en de backend haalt de nieuwe graaf weer weg als de oude niet verwijderd kon worden. De `detail` van de `502` zegt wat TriplyDB nu bevat, of onder welke naam de nieuwe publicatie staat als het hernoemen mislukte. Publicaties van dezelfde graaf lopen binnen één backendproces na elkaar. Het id van een graaf wordt vóór elke verwijdering gecontroleerd, omdat een verwijdering zonder id alle grafen zou wissen.

Het antwoord op een gelukte publicatie heeft dezelfde vorm als voorheen. De backend vervangt alleen de graaf van de dienst die hij publiceert. Elke andere graaf laat hij staan, ook een graaf waarvan de naam op een nummer eindigt, want dat kan met opzet zijn.

#### Leesdoel (v2026.12.5)

```
GET /v1/triplydb/read-target
```

Uit welke TriplyDB de explorers en editors lezen ([#335](https://github.com/open-regels/linked-data-explorer/issues/335)). De route is openbaar en geeft de basis-URL, het account en drie SPARQL-endpoints die daaruit zijn opgebouwd: `dmnDiscovery`, `ronl` en `facts`. `TRIPLYDB_BASE_URL` en `TRIPLYDB_ACCOUNT` bepalen dus zowel lezen als publiceren; `TRIPLYDB_API_TOKEN` blijft alleen voor publiceren en staat nooit in het antwoord. Zonder account, of met een basis-URL die geen `https:` is of op een host buiten `TRIPLYDB_ALLOWED_HOSTS` staat, antwoordt de route `503` *TriplyDB not configured*. De route heeft een eigen router en een eigen registervermelding, zodat de rootpagina hem noemt ([#444](https://github.com/open-regels/linked-data-explorer/issues/444)); de verouderde alias `/api/triplydb` bedient hem niet. Ook `GET /v1/triplydb/assets` en het opzoeken van logo's gebruiken de geconfigureerde instance, en sturen niets naar een geweigerde.

### Normen

#### `GET /v2/norms`

```
GET /v2/norms?valid_on={YYYY-MM-DD}&rulesetid={ruleset}&cprmv_version={0.3.0|0.3.2|0.4.1}&endpoint={url}
```

De normen die gelden op `valid_on` (default: vandaag, Europe/Amsterdam), in CPRMV `0.4.1` tenzij een andere versie wordt gevraagd. Per regelset de regels van de laatste periode die op of vóór `valid_on` begint. Dezelfde envelop als v1 plus `valid_on`; `dataset_versions` is beperkt tot de geselecteerde perioden. Geïmplementeerd als `getNormsInForce` in `norms.service.ts` (de datumselectie draait in code, niet in SPARQL) en `norms.v2.routes.ts`; beschreven in `openapi/openapi.v2.yaml`, geserveerd op `/v2/openapi.json`. Zie het [stabiliteitscontract](../reference/api-stability.md#v2norms).

`/v1/norms` hieronder is uitgefaseerd (sunset 2028-11-01) en stuurt `Deprecation`-, `Sunset`- en `Link`-headers mee.

```
GET /v1/norms?endpoint={url}&rulesetid={ruleset}&applicable_date={YYYY-MM-DD}&cprmv_version={0.3.0|0.3.2|0.4.1}
```

Retourneert alle `cprmv:Rule`-paden en normen vanuit het geconfigureerde TriplyDB-endpoint in het publicatieformaat dat de normenpublisher van de SPARQL-editor consumeert. Elk regelobject spiegelt exact de vorm van `cprmv-example.json`: volledig-gekwalificeerde RDF/CPRMV-sleutels voor `type`, `id`, `definition` en `contains`; korte sleutels voor `situatie`, `norm`, `per`, `rulesetid`, `applicable_date` en `rule_id_path`. De volledig-gekwalificeerde sleutels dragen de namespace van de **geselecteerde `cprmv_version`** (zie hieronder).

Bovenliggende regels en hun `cprmv:contains`-kinderen worden geaggregeerd tot één geneste object per ouder. De invoegvolgorde van sleutels blijft consistent tussen runs:

```
type, id, definition, contains?, situatie?, norm?, per?, rulesetid, applicable_date, rulesetid_index, rule_id_path, rule_id_path_key
```

Drie velden zijn afgeleid van `rule_id_path` en emit JSON `null` wanneer het pad niet overeenkomt met de canonieke vorm `<rulesetid>_<YYYY-MM-DD>_<index>[, <rest>]`:

| Veld               | Bron uit `rule_id_path`                                     | Voorbeeld                              |
| ------------------ | ----------------------------------------------------------- | -------------------------------------- |
| `applicable_date`  | Het `_YYYY-MM-DD_`-segment                                  | `"2025-07-01"`                         |
| `rulesetid_index`  | Het integer na de datum                                     | `0`                                    |
| `rule_id_path_key` | Pad met datum en index verwijderd; stabiel over versies     | `"BWBR0002471, Artikel 2, lid 6"`     |

De responsenvelop draagt ook een `aggregations`-blok naast `rules`:

```
data: {
  total: <number>,
  aggregations: { norms_per_rulesetid: { "<rulesetid>": <count>, ... } },
  rules: [...]
}
```

Tellingen gelden over de gefilterde resultatenset, dus `total` is gelijk aan de som van alle `norms_per_rulesetid`-waarden. Gebruik dit om samenvattingen op regelset-niveau te renderen zonder opnieuw te tellen op de client.

**Datasetversiebeheer en HTTP-cacheheaders**

Elke BWB-regelset (BWBR0002471, BWBR0015703, …) draagt versiemetadata per regelset, gepubliceerd door de CPSV editor (zie [CPRMV RuleSet / Dataset-generatie](../../cpsv-editor/developer/cprmv-dataset-generation.md)). **Waar die metadata staat hangt af van `cprmv_version`:** voor `0.3.0`/`0.3.2` is het een `cprmv:Dataset`-resource (met `dct:issued` + `dcat:version`); voor `0.4.1` is er geen `cprmv:Dataset` en wordt het uit de `cprmv:RuleSet` gelezen (`cprmv:validFrom`, dat tevens als `published_at` dient — zie de tabel hieronder). Eén regelset kan meerdere records hebben — verschillende toepasselijke perioden van dezelfde wet (bijv. BWBR0015703 op `2025-01-01` en `2026-01-01`) zijn **gelijktijdig en even gezaghebbend**, geen concurrerende versies. Eén `/v1/norms`-respons kan meerdere regelsets bestrijken, elk met meerdere records; de envelop draagt daarom een `dataset_versions`-map gekeyd op `cprmv:rulesetId`, waarbij elke waarde een **lijst** met records is:

```json
"dataset_versions": {
  "BWBR0015703": [
    {
      "version": "2026-01-01",
      "published_at": "2026-05-15T06:57:21Z",
      "title": "Participatiewet"
    },
    {
      "version": "2025-01-01",
      "published_at": "2026-05-15T07:45:36Z",
      "title": "Participatiewet"
    }
  ],
  "BWBR0044894": [
    { "version": null, "published_at": "2026-05-15T07:45:36Z", "title": null }
  ]
}
```

De lijst is vooraf gesorteerd: **`version` aflopend met nulls achteraan, gelijke waarden gebroken door `published_at` aflopend**. Element `[0]` is de meest recente toepasselijke versie van die regelset.

Drie velden per entry:

| Veld           | Bron (0.3.x / 0.4.1)              | Opmerkingen |
| -------------- | --------------------------------- | ----------- |
| `version`      | `dcat:version` / `cprmv:validFrom` | **Nu voor elke regelset aanwezig.** Sinds v1.10.5 leidt de editor de versie van elke regelset af uit de BWB-datum die de eigen regels dragen (hun `ruleIdPath`), zodat ook niet-primaire regelsets zijn geversioneerd. (`null` blijft alleen over voor legacy-data die vóór die wijziging is gepubliceerd.) |
| `published_at` | `dct:issued` / `cprmv:validFrom`   | **0.3.x:** het publicatietijdstempel van het `cprmv:Dataset`-record — verandert bij elke (her)publicatie, het primaire signaal voor cachegeldigheid. **0.4.1:** er is geen `dct:issued`, dus `cprmv:validFrom` dient als `published_at` (zie de waarschuwing hieronder). |
| `title`        | `dct:title`                       | Alleen primaire regelset — de editor kent alleen de menselijke titel van het `legalResource` van de dienst. `null` voor niet-primaire regelsets. |

!!! warning "0.4.1-cachekanttekening"
    Op `/v1/norms` met `cprmv_version=0.4.1` is `published_at` gelijk aan `cprmv:validFrom` (de toepasselijke datum), niet aan een publicatietijdstempel. Een herpublicatie van een RuleSet **met dezelfde `validFrom`** maar gewijzigde regelwaarden verandert de ETag/`Last-Modified` **niet**, dus een client die een gecachete 0.4.1-respons revalideert, blijft `304 Not Modified` krijgen: de v1-ETag verandert pas als een latere periode wordt gepubliceerd. `/v2/norms` heeft deze kanttekening niet, omdat de ETag daar ook een digest van de gekozen regels tekent (`digestRules` in `utils/etag.ts`), zodat een correctie binnen een periode hem wijzigt. `0.3.x` heeft hem evenmin (`dct:issued` loopt op bij elke publicatie).

**CPRMV-versieselectie (`?cprmv_version=`)**

De optionele queryparameter `cprmv_version` selecteert welke CPRMV-vocabulaireversie het endpoint **bevraagt en uitlevert** — een van `0.3.0`, `0.3.2` of `0.4.1` (anders → `400 INVALID_PARAM`). Default is `0.3.0`, wat het historische gedrag behoudt. De gekozen waarde wordt teruggegeven in het envelopveld `cprmv_version`, en de volledig-gekwalificeerde regelsleutels (`type`, `id`, `definition`, `contains`) dragen de namespace van die versie:

| `cprmv_version` | Namespace gebonden aan `cprmv:` | Bron van metadata per regelset |
| --------------- | ------------------------------- | ------------------------------ |
| `0.3.0` (default) | `https://cprmv.open-regels.nl/0.3.0/` | `cprmv:Dataset` |
| `0.3.2` | `https://cprmv.open-regels.nl/0.3.2/` | `cprmv:Dataset` |
| `0.4.1` | `https://standaarden.open-regels.nl/standards/cprmv/0.4.1#` | `cprmv:RuleSet` |

Alle drie de versies dragen **platte `cprmv:Rule`-resources met identieke predicaten** (`id`, `definition`, `rulesetId`, `ruleIdPath`, `situatie`, `norm`), dus de regels-query is één vorm met een verwisselde namespace. De gekozen versie wordt doorgegeven aan de regels-query, de dataset-metadata-query (cache gekeyd op endpoint **+ versie**), de uitvoersleutels, het `cprmv_version`-veld en de ETag-signature — zodat verschillende versies nooit een cache-entry delen.

!!! warning "Gewijzigde semantiek"
    `cprmv_version` beschreef voorheen "het vocabulaire dat de backend spreekt, onafhankelijk van de data". Het weerspiegelt nu de **gevraagde** versie en daarmee de namespace van de geretourneerde data. Afnemers die op `0.3.0` vastzaten merken geen verschil (het is de default).

Wanneer **elke** rulesetid in de respons ten minste één `dataset_versions`-entry heeft, draagt de respons strong HTTP-cacheheaders:

```
ETag: "3c899856"
Last-Modified: Fri, 15 May 2026 07:45:36 GMT
Cache-Control: public, max-age=3600
```

De `ETag` is een opaque 8-hex-hash over elk `(version, published_at)`-paar in `dataset_versions` plus alle requestparameters die de vorm van het response beïnvloeden. Op `/v2/norms` tekent de ETag ook de gebruikte `valid_on`, een `api: 'v2'`-markering en een 16-hex-digest van de gekozen regels. `title` is bewust uitgesloten — uitsluitend informatief, en een titel-only-update zou hoe dan ook arriveren als een nieuwe `dct:issued`. `Last-Modified` is de maximum `published_at` over *alle* records in de respons (niet alleen de eerste per regelset), dus de `If-Modified-Since` van een afnemer retourneert pas `304 Not Modified` wanneer er niets in hun query opnieuw is gepubliceerd.

Conditionele requests worden gehonoreerd via Express's `req.fresh`:

```http
GET /v1/norms HTTP/1.1
If-None-Match: "3c899856"
```

Voor queries op een enkele rulesetid (`?rulesetid=<id>`) vindt de 304-check **vóór** de dure rules-SPARQL-query plaats — alleen de goedkope (gecachete) metadata-query draait voor een 304-respons. Voor multi-rulesetid-queries moet de rules-query eerst draaien om te weten welke rulesetid's in de respons verschijnen.

Wanneer **enige** rulesetid in de respons een versierecord mist (een `cprmv:Dataset` voor 0.3.x, een `cprmv:RuleSet` voor 0.4.1), wordt `Cache-Control: no-cache` gezet en worden `ETag` / `Last-Modified` weggelaten. Veilig-by-default: afnemers moeten altijd opnieuw ophalen totdat elke BWB die zij bevragen met ten minste één versierecord is gepubliceerd. Tijdens de periode van uitrol-vanaf-nul betekent dit dat caching geleidelijk in werking treedt naarmate er metadata wordt gepubliceerd.

Dataset-metadata wordt 60 seconden in-memory gecached, gekeyd op endpoint-URL **en `cprmv_version`** (zodat de `cprmv:Dataset`- en `cprmv:RuleSet`-metadata-queries nooit een cache-entry delen).

**Queryparameters** (alle optioneel, mogen worden gecombineerd):

| Parameter         | Beschrijving                                                                                                                                                          |
| ----------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `endpoint`        | SPARQL-endpoint-URL. Default `config.triplydb.endpoint` (`TRIPLYDB_ENDPOINT`) wanneer weggelaten, conform het patroon dat `/v1/dmns` gebruikt.                        |
| `rulesetid`       | Filter op exact-match van `cprmv:rulesetId` (bijv. `BWBR0015703`). Moet voldoen aan `/^[A-Za-z0-9_-]+$/`, anders wordt de request afgewezen met `400 INVALID_PARAM`.  |
| `applicable_date` | Filter op het gedateerde segment van `cprmv:ruleIdPath` (bijv. `2026-01-01` matcht paden die `_2026-01-01_` bevatten). Moet voldoen aan `/^\d{4}-\d{2}-\d{2}$/` of `400`. |
| `cprmv_version`   | CPRMV-vocabulaireversie om te bevragen en uit te leveren: een van `0.3.0`, `0.3.2`, `0.4.1` (anders `400 INVALID_PARAM`). Default `0.3.0`. Selecteert de `cprmv:`-namespace en het metadatamodel (`cprmv:Dataset` vs `cprmv:RuleSet`) — zie de subsectie **CPRMV-versieselectie** hierboven. |

Een `rulesetid` of `cprmv_version` die als array binnenkomt (`?rulesetid[]=X`) wordt afgewezen met `400 INVALID_PARAM`, op zowel `/v1/norms` als `/v2/norms`.

Gevalideerde filterwaarden worden server-side toegepast als SPARQL `FILTER`-clauses: exact-match op `?rulesetId` en `CONTAINS(STR(?ruleIdPath), "_<date>_")`. Filters worden pas geïnterpoleerd na het passeren van de regex-poort, waardoor SPARQL-injectie onmogelijk is.

**Voorbeeldrespons — platte regel** (meest voorkomend; geen `contains`-sleutel):

```json
{
  "success": true,
  "data": {
    "total": 1,
    "dataset_versions": {
      "BWBR0015703": [
        {
          "version": "2026-01-01",
          "published_at": "2026-05-15T06:57:21Z",
          "title": "Participatiewet"
        },
        {
          "version": "2025-01-01",
          "published_at": "2026-05-15T07:45:36Z",
          "title": "Participatiewet"
        }
      ]
    },
    "cprmv_version": "0.3.0",
    "aggregations": {
      "norms_per_rulesetid": {
        "BWBR0015703": 1
      }
    },
    "rules": [
      {
        "http://www.w3.org/1999/02/22-rdf-syntax-ns#type": "https://cprmv.open-regels.nl/0.3.0/Rule",
        "https://cprmv.open-regels.nl/0.3.0/id": "onderdeel a.",
        "https://cprmv.open-regels.nl/0.3.0/definition": "een alleenstaande van 18, 19 of 20 jaar: € 337,98;",
        "situatie": "een alleenstaande van 18, 19 of 20 jaar",
        "norm": "337,98",
        "rulesetid": "BWBR0015703",
        "applicable_date": "2025-07-01",
        "rulesetid_index": 0,
        "rule_id_path": "BWBR0015703_2025-07-01_0, Artikel 20, lid 1, onderdeel a.",
        "rule_id_path_key": "BWBR0015703, Artikel 20, lid 1, onderdeel a."
      }
    ]
  },
  "timestamp": "2026-05-14T14:00:00.000Z"
}
```

**Voorbeeldrespons — regel met geneste kinderen** (conditionele `contains`-map; alleen geëmit wanneer de ouder `cprmv:contains`-koppelingen naar subregels heeft):

```json
{
  "success": true,
  "data": {
    "total": 1,
    "dataset_versions": {
      "BWBR0015703": [
        {
          "version": "2026-01-01",
          "published_at": "2026-05-15T06:57:21Z",
          "title": "Participatiewet"
        },
        {
          "version": "2025-01-01",
          "published_at": "2026-05-15T07:45:36Z",
          "title": "Participatiewet"
        }
      ]
    },
    "cprmv_version": "0.3.0",
    "aggregations": {
      "norms_per_rulesetid": {
        "BWBR0015703": 1
      }
    },
    "rules": [
      {
        "http://www.w3.org/1999/02/22-rdf-syntax-ns#type": "https://cprmv.open-regels.nl/0.3.0/Rule",
        "https://cprmv.open-regels.nl/0.3.0/id": "onderdeel r.",
        "https://cprmv.open-regels.nl/0.3.0/definition": "inkomsten uit arbeid van een alleenstaande ouder ...",
        "https://cprmv.open-regels.nl/0.3.0/contains": {
          "onderdeel 1°.": {
            "http://www.w3.org/1999/02/22-rdf-syntax-ns#type": "https://cprmv.open-regels.nl/0.3.0/Rule",
            "https://cprmv.open-regels.nl/0.3.0/id": "onderdeel 1°.",
            "https://cprmv.open-regels.nl/0.3.0/definition": "hij de volledige zorg heeft voor een tot zijn last komend kind tot 12 jaar,"
          },
          "onderdeel 2°.": {
            "http://www.w3.org/1999/02/22-rdf-syntax-ns#type": "https://cprmv.open-regels.nl/0.3.0/Rule",
            "https://cprmv.open-regels.nl/0.3.0/id": "onderdeel 2°.",
            "https://cprmv.open-regels.nl/0.3.0/definition": "de periode van zes maanden, bedoeld in onderdeel n, is verstreken, en"
          }
        },
        "situatie": "inkomsten uit arbeid van een alleenstaande ouder ...",
        "norm": "173,87",
        "per": "maand, gedurende een aaneengesloten periode van maximaal 30 maanden, ...",
        "rulesetid": "BWBR0015703",
        "applicable_date": "2025-07-01",
        "rulesetid_index": 0,
        "rule_id_path": "BWBR0015703_2025-07-01_0, Artikel 31, lid 2, onderdeel r.",
        "rule_id_path_key": "BWBR0015703, Artikel 31, lid 2, onderdeel r."
      }
    ]
  },
  "timestamp": "2026-05-14T14:00:00.000Z"
}
```

!!! note "`contains` wordt door de huidige editor niet geproduceerd"
    De vorm met geneste kinderen hierboven wordt *alleen* gematerialiseerd wanneer er
    `cprmv:contains`-triples in TriplyDB aanwezig zijn. Sinds CPSV editor v1.10.5 worden die
    **niet** meer geëmit: geneste subclausules (opsommingsitems zoals *"onderdeel 1°./2°./3°."*)
    worden bij het importeren **in de `cprmv:definition` van de bovenliggende regel gevouwen**
    in plaats van als `cprmv:contains`-kinderen gepubliceerd. Het endpoint behoudt de
    `OPTIONAL { ?rule cprmv:contains … }`-tak voor achterwaartse compatibiliteit met eventuele
    legacy-data, maar de huidige acceptance/productie-responses zijn plat (de bovenliggende
    definitie draagt de volledige wettekst). Het veld `per` wordt eveneens alleen gevuld
    wanneer een `cprmv:per`-triple bestaat.

**Voorbeeldrequests:**

```
GET /v1/norms
GET /v1/norms?rulesetid=BWBR0015703
GET /v1/norms?applicable_date=2026-01-01
GET /v1/norms?rulesetid=BWBR0015703&applicable_date=2026-01-01
GET /v1/norms?cprmv_version=0.4.1
GET /v1/norms?cprmv_version=0.3.2&rulesetid=BWBR0015703
GET /v1/norms?endpoint=https://api.open-regels.triply.cc/datasets/stevengort/RONL/services/RONL/sparql
```

---

### Asset-opslag
```
GET    /v1/assets/bpmn
POST   /v1/assets/bpmn
DELETE /v1/assets/bpmn/:id
GET    /v1/assets/bpmn/by-bpmn-id/:bpmnProcessId

GET    /v1/assets/forms
POST   /v1/assets/forms
DELETE /v1/assets/forms/:id

GET    /v1/assets/documents
POST   /v1/assets/documents
DELETE /v1/assets/documents/:id
```

Persisteert BPMN-processen, formulierschema's en documenttemplates naar PostgreSQL. Lezen is open. Elke schrijfactie — de `POST`- en `DELETE`-routes en de deploymarkering, `PATCH /v1/assets/bpmn/:id/deploy` — vereist sinds v2026.11.2 `lde-author` (zie [Inloggen](#sign-in)). Alle routes retourneren `503 DB_NOT_CONFIGURED` wanneer `DATABASE_URL` ontbreekt. De upserts, de deploymarkering en het verwijderen van een ROPA-record valideren hun invoer voordat die Postgres bereikt, en antwoorden `400 INVALID_INPUT` met een detail dat elk afgekeurd veld noemt; de controles volgen de eigen constraints van de database, en een lege titel, id of naam wordt geweigerd op de velden die een record identificeren.

Een opgeslagen proces is uniek per organisatie en proces-id. `POST /v1/assets/bpmn` antwoordt `409 PROCESS_ID_TAKEN` wanneer een ander opgeslagen proces in dezelfde organisatie het `bpmnProcessId` al heeft, en schrijft niets; het probleem bevat `bpmnProcessId`, `organization` en `existing` (`id`, `name` en `status` van het proces dat het id heeft), zodat de Modeler kan aanbieden dat proces te vervangen of het nieuwe een ander id te geven. `GET /v1/assets/bpmn/by-bpmn-id/:bpmnProcessId` accepteert een optionele `?organization=` die het opzoeken tot één organisatie beperkt; een lege waarde betekent rijen zonder organisatie, en zonder de parameter tellen de rijen van elke organisatie mee. Zie [Asset-opslag](asset-storage.md) voor de service-architectuur en de [API Specification](../reference/api-specification.md) voor de vorm van requests en responses.

---

## Database

De backend verbindt met een PostgreSQL-database via een `pg.Pool`. De pool wordt geïnitialiseerd in `src/db/pool.ts` wanneer `DATABASE_URL` aanwezig is in de omgeving. Wanneer de variabele afwezig is, is `pool` `null` en retourneren alle asset-endpoints `503`.

Schemamigraties draaien automatisch bij opstart via `migrate()` in `src/db/migrate.ts`, aangeroepen vanuit `startServer()` via `migrateOrExit()` vóór `app.listen()`. Mislukken ze, dan logt `migrateOrExit()` *[DB] Database migrations failed; stopping* met de reden, de connectiestring vervangen door `[DATABASE_URL]`, en stopt het proces met exitcode 1. De migratie is idempotent: ze maakt tabellen en indexen alleen aan waar ze nog niet bestaan, en haar datastappen zijn veilig te herhalen. Voordat ze de unieke index op organisatie en proces-id aanmaakt, archiveert en verwijdert ze dubbele opgeslagen processen (zie [Asset-opslag](asset-storage.md#migraties)).
```
src/db/
├── pool.ts       — pg.Pool-initialisatie, error listener, null-if-unconfigured guard
└── migrate.ts    — idempotente DDL voor de negen tabellen en één view, ontdubbeling, unieke index
```

Zie [PostgreSQL-deployment](deployment-postgresql.md) voor Azure-provisioning.

---

## SPARQL-service

`sparql.service.ts` bouwt en voert alle SPARQL-queries uit tegen TriplyDB. Belangrijke functies:

```typescript
findAllDmns(endpoint: string): Promise<DmnModel[]>
findEnhancedChainLinks(endpoint: string): Promise<EnhancedChainLink[]>
findSemanticEquivalences(endpoint: string): Promise<SemanticEquivalence[]>
```

De query `findEnhancedChainLinks` gebruikt een `BIND(IF(...))`-patroon om elke koppeling te categoriseren als `exact`, `semantic` of `both`, en expandeert vervolgens `both`-entries na de query in twee afzonderlijke records. Dit is het mechanisme dat beschreven wordt in [Enhanced Validation](enhanced-validation.md).

`getServiceRequirements` haalt alle `dct:requires`-paren op het endpoint op in één query, die naast de geaggregeerde query voor de leveranciersaantallen draait. De functie ontdubbelt de paren en houdt per service de beste titel: `@nl`, dan zonder taal, dan elke andere taal. Een service met titels in meerdere talen levert één paar op, en de naam hangt niet af van de volgorde van de rijen. Koppelingen naar zichzelf vallen weg. `attachServiceLinks` zet daarna `requires` en `requiredBy` op elke DMN, gematcht op de service-URI. Net als de leveranciersaantallen valt de query bij een fout terug op een lege lijst.

Een aparte `norms.service.ts` handelt de `cprmv:Rule`-publicatieformaat-query af die `/v1/norms` ondersteunt. Hij bouwt de query dynamisch op — filter-clauses (rulesetid exact-match, applicable-date `CONTAINS`) worden pas geïnjecteerd na upstream regex-validatie — en aggregeert vervolgens ouder/kind-rijen tot geneste objecten met deterministische sleutelvolgorde die overeenkomt met `cprmv-example.json`. Hetzelfde bestand bevat de selectie voor `/v2/norms`: `selectInForce` kiest per regelset de laatste periode die op of vóór `valid_on` begint; `narrowDatasetVersions` beperkt `dataset_versions` tot de records van die periode; en `getNormsInForce` draait de v1-rules-query zonder datumfilter en past beide toe, zodat de datum nooit in SPARQL terechtkomt. Wat de twee routeversies delen — invoervalidatie, cacheheaders en de JSON-envelop — staat in `routes/norms.shared.ts`, zodat ze op die onderdelen niet uit elkaar kunnen lopen.

---

## Orchestratieservice

`orchestration.service.ts` voert sequentiële ketens uit:

1. Haal DMN-metadata op voor elke stap vanuit de SPARQL-service (gecached)
2. Gebruik voor de eerste stap de door de gebruiker opgegeven inputs
3. Bouw voor elke volgende stap inputs op door:
   - Alle outputs van eerdere stappen plat te maken tot één map
   - Voor semantische matches: hernoem outputvariabele-sleutels zodat ze overeenkomen met de verwachte input-identifiers
   - Te combineren met eventuele extra door de gebruiker opgegeven inputs
4. Roep `operaton.service.ts` aan voor elke stap
5. Accumuleer resultaten

Variabelen-flattening betekent dat een semantische keten zoals `heeftJuisteLeeftijd → leeftijd_requirement` transparant wordt overbrugd — de outputwaarde wordt doorgegeven onder de verwachte sleutel van de input.

---

## Operaton-service

`operaton.service.ts` roept de Operaton REST-API aan:

```
POST {OPERATON_BASE_URL}/decision-definition/key/{decisionRef}/evaluate
```

Request payload mapt naar het variabelenformaat van Operaton:

```json
{
  "variables": {
    "geboortedatum": { "value": "1960-01-01", "type": "String" }
  }
}
```

Voor DRD-uitvoering wordt hetzelfde endpoint gebruikt met de DRD-entry-point-identifier. Operaton handelt interne beslissingsafhankelijkheidsevaluatie af.

**Authenticatie.** De REST-API van Operaton vereist een login (sinds v2026.11.1). `utils/operaton-auth.ts` bouwt basic-auth-credentials uit `OPERATON_USERNAME` en `OPERATON_PASSWORD`, en de gedeelde axios-client stuurt ze bij elke aanroep mee; de healthcheck gebruikt dezelfde helper. Ontbreekt een van beide, dan wordt niets meegestuurd; daar rekenen lokale ontwikkeling en de tests op. Op ACC en productie weigert `validateConfig` te starten zonder beide.

**Waarden in het pad worden gecodeerd.** Elke waarde die in een URL-pad van de engine terechtkomt — de beslissingssleutel van beide evaluate-aanroepen, en de sleutel en definitie-id achter `fetchDmnXml` — gaat door `utils/engine-segment.ts`. `engineSegment()` percent-codeert de waarde, laat `:` leesbaar voor definitie-id's (`key:version:uuid`) en weigert een lege waarde, `.` en `..`. Express decodeert routeparameters voordat een handler ze ziet, dus zonder deze stap kon een request een ander engine-endpoint bereiken met de credentials van de backend.

---

## eDOCS-service

`edocs.service.ts` omhult de OpenText eDOCS REST-API. Hij authenticeert eenmaal via `POST /connect`, cachet het `X-DM-DST`-sessietoken en authenticeert automatisch opnieuw bij `401`/`403`. Belangrijke methoden:

```typescript
ensureWorkspace(projectNumber: string, projectName: string): Promise<EdocsWorkspaceResult>
uploadDocument(workspaceId: string, filename: string, contentBase64: string, metadata: EdocsDocumentMetadata): Promise<EdocsDocumentResult>
getWorkspaceDocuments(workspaceId: string): Promise<...>
healthCheck(): Promise<{ status: 'up' | 'down' | 'stub' }>
```

Wanneer `EDOCS_STUB_MODE=true`, retourneren alle methoden realistische nepdata en loggen zij wat zij zouden hebben gedaan. De stub is transparant voor alle callers.

---

## De e2e-fixtures-synchronisatie (ACC)

Sinds v2026.12.3 houdt de ACC-backend de Operaton-engine van ACC gelijk met `e2e-fixtures/` uit de repository, de bundels waartegen de E2E-suite van de RONL Business API draait ([#414](https://github.com/open-regels/linked-data-explorer/pull/414)). Drie modules doen dat:

- `services/e2eFixtures.units.ts` — `loadFixtureUnits()` leest `e2e-fixtures/manifest.json` in als **beslisunits** (de bestanden onder `sharedDecisions.files`), **procesunits** (één per procesitem van elke tenant, met de payload die de Modeler verstuurt: BPMN, subprocessen, en de formulieren en documenten waarnaar de BPMN's verwijzen) en de **externe decision keys** (`sharedDecisions.external`). De deploymentnaam van elke unit is `e2e-fixtures:<unit>:<sha12>`, de eerste 12 tekens van een SHA-256 over zijn bestanden met genormaliseerde regeleinden, de synchronisatieversie en, voor een proces, de board-eigenaar die uit zijn candidate groups wordt afgeleid. Een item dat niet te bouwen is, komt terug met een probleem in plaats van de andere tegen te houden.
- `services/processBundleDeploy.ts` — `deployProcessBundle()` deployt een procesbundel naar Operaton en legt hem vast in de asset-opslag. `POST /v1/dmns/process/deploy` en de synchronisatie roepen hem allebei aan, zodat ze op dezelfde manier deployen; validatie, de doelcontrole en het antwoord blijven in de route.
- `services/e2eFixtures.sync.ts` — `startFixtureSync()` voert de controle uit, met drie leesacties op de engine in `operaton.service.ts`: `latestProcessDeploymentName`, `hasDeploymentNamed` en `missingUntenantedDecisions`.

De controle deployt eerst de beslisunits, omdat de processen ze aanroepen, en dan de procesunits, één unit tegelijk:

- een **beslisunit** is gelijk wanneer er een deployment met zijn naam bestaat en elke key erin een definitie zonder tenant heeft; anders wordt hij zonder tenant gedeployd, zoals de DRD-deploy van een ingelogde auteur. Een nieuwere versie die iemand anders deployde, blijft staan;
- een **externe decision** (de zorgtoeslag-decision, die de CPSV Editor publiceert) wordt nooit gedeployd, alleen gecontroleerd: een ontbrekende key is een probleem;
- een **procesunit** is gelijk wanneer de laatste versie van zijn key onder zijn tenant uit een deployment met precies zijn naam komt; anders wordt hij gedeployd via `deployProcessBundle()`.

Een unit die mislukt, wordt gemeld en bij de volgende controle opnieuw geprobeerd. Zijn probleemregel noemt de unit en de fout van de engine, ingekort tot 300 tekens.

**Wanneer hij draait.** Alleen waar `E2E_FIXTURES_SYNC` gezet is, en dat is alleen ACC. De waarde moet de engine uit `OPERATON_BASE_URL` zijn (een slash aan het eind daargelaten), zodat een naar een andere omgeving gekopieerde instelling niet in een andere engine kan deployen: bij een verschil wordt niets gedeployd en is de status `failed`. Klopt het, dan controleert de backend één keer bij het starten, binnen de callback van `app.listen()` zonder die op te houden, en daarna elke 15 minuten. Een controle die nog loopt wanneer de volgende aan de beurt is, wordt niet twee keer gestart. De fixtures worden gelezen uit `E2E_FIXTURES_ROOT` als die gezet is, anders uit `<package root>/e2e-fixtures`, waar het ACC-deploypakket ze meebrengt, of anders uit `e2e-fixtures/` in een checkout van de repository.

**Wat hij meldt.** De status staat op [`/v1/health`](#health) als `e2eFixtures`: `checking` zolang een controle loopt (de vorige resultaten blijven zichtbaar tot hij klaar is), daarna `in-sync` of `failed`. De ACC-deployworkflow wacht op `in-sync`; zie [Deployment](deployment.md#post-deployment-verification).

---

## Logging

Gestructureerde logging met Winston en JSON-output; elke JSON-regel draagt een eigen `timestamp` (sinds v2026.11.3). Alle serviceaanroepen loggen op `[INFO]`-niveau met context (endpoint, querylengte, aantal resultaten, latency). Fouten loggen op `[ERROR]` met stack traces. Het loglevel is configureerbaar via de omgevingsvariabele `LOG_LEVEL`.

---

## Foutafhandeling

Elke fout die de API zelf produceert is een **RFC 9457 problem details**-respons, `application/problem+json`:

```json
{
  "type": "about:blank",
  "title": "Bad Request",
  "status": 400,
  "detail": "…",
  "instance": "/v1/dmns",
  "code": "INVALID_INPUT"
}
```

`code` is een extension member en het veld waarop aanroepers vertakken — `INVALID_INPUT`, `MALFORMED_BODY`, `PAYLOAD_TOO_LARGE`, `DB_NOT_CONFIGURED` enzovoort. `type` is `about:blank`, omdat er geen documentatiepagina per soort probleem bestaat en een URL die nergens heen wijst slechter zou zijn dan geen. `instance` is het requestpad zonder querystring. Succesresponses zijn ongewijzigd en houden `{ success: true, data }`.

Dit verving in v2026.09.5 vijf verschillende envelopes. `POST /v1/dmns/evaluate/:decisionKey` is de enige uitzondering: die geeft de eigen fouten van Operaton ongewijzigd door, omdat de aanroeper de JSON van Operaton leest.

`middleware/error.middleware.ts` is de centrale handler. Een body die niet te parsen is krijgt **400 `MALFORMED_BODY`**, een body boven de limiet van 10 MB **413 `PAYLOAD_TOO_LARGE`** met die limiet in het detail, en andere body-parserfouten de eigen status van de parser als `INVALID_BODY` — parserfouten worden herkend aan hun type, zodat een willekeurige fout met een `status`-eigenschap nog steeds 500 geeft in plaats van zelf een respons te kiezen. Stack traces en interne context bereiken de client nooit.

---

## Performance

**Doelen:**

| Operatie                | Doel     |
| ----------------------- | -------- |
| Ketenuitvoering         | < 1000ms |
| Health-checkrespons     | < 100ms  |
| DMN-lijstquery          | < 500ms  |
| API-responstijd (p95)   | < 200ms  |

**Productiebaselines (Heusdenpasketen, 3 DMNs):**

| Meting                                   | Waargenomen |
| ---------------------------------------- | ----------- |
| Volledige ketenuitvoering                | ~827ms      |
| Health-check (incl. TriplyDB + Operaton) | ~180ms      |
| DMN-discovery (SPARQL + parsing)         | ~350ms      |
| TriplyDB round-trip-latency              | 150–200ms   |
| Operaton per-DMN-uitvoering              | 80–120ms    |

---

## Beveiliging

**HTTP-headers** — [Helmet](https://helmetjs.github.io/) is geconfigureerd om uitgebreide beveiligingsheaders te zetten op alle responses, waaronder `Content-Security-Policy`, `X-Content-Type-Options`, `X-Frame-Options` en `Strict-Transport-Security`.

**CORS** — alleen origins die in `CORS_ORIGIN` staan zijn toegestaan. In productie is dit beperkt tot `https://linkeddata.open-regels.nl` en `https://cpsv.open-regels.nl`; acceptatie laat daarnaast beide omgevingen van de IOU-architectuurdocumentatie toe. Elke andere origin krijgt een gewone respons zonder `Access-Control-Allow-Origin`-header, die de browser vervolgens weigert — **behalve op de vijf openbare, alleen-lezen mounts**, `/v1/ropa/public`, `/v1/bundles/public`, `/v1/dso/map/public` (sinds v2026.12.0), `/v1/openapi.json` en `/v2/openapi.json`, die bewust elke origin toestaan voor `GET` en `OPTIONS`. `isPublicPath` herkent die mounts of een pad daaronder, nooit een zusterroute die alleen hetzelfde voorvoegsel deelt; zie [RoPA Records — de openbare routes](ropa-records.md#publieke-route).

<a id="sign-in"></a>**Inloggen** — sinds v2026.11.2 ([#163](https://github.com/open-regels/linked-data-explorer/issues/163)) vereisen de routes die gedeelde gegevens wijzigen een access token van de Keycloak-realm `ronl`, meegestuurd als `Authorization: Bearer`. `middleware/auth.middleware.ts` controleert het met `jsonwebtoken` en `jwks-rsa` tegen de gepubliceerde sleutels van de realm. Het token moet een access token zijn (`typ` `Bearer`; een ID-token draagt ook de realmrollen en wordt geweigerd), RS256-ondertekend door de realm, uitgegeven aan een client uit `AUTH_CLIENTS`, en de realmrol `lde-author` dragen. De default van `AUTH_CLIENTS` is `linked-data-explorer,ttl-editor,lde-e2e`, en op productie, waar geen `lde-e2e`-client bestaat, `linked-data-explorer,ttl-editor`.

- `requireAuthor` antwoordt `401 UNAUTHENTICATED` wanneer het token ontbreekt, ongeldig of verlopen is, en `403 FORBIDDEN` wanneer de rol ontbreekt. Kunnen de ondertekeningssleutels van de realm niet worden opgehaald (Keycloak onbereikbaar), dan antwoordt hij `503 AUTH_UNAVAILABLE` en logt hij een fout, want opnieuw inloggen helpt dan niet. Een token dat een sleutel noemt die de realm niet heeft (`SigningKeyNotFoundError`), is een `401`. jwks-rsa staat tien sleutelopvragingen per minuut toe, en alleen onbekende sleutel-ID's kosten er een; zijn ze op (`JwksRateLimitError`), dan wordt het token ook met `401` geweigerd en niet als storing gemeld, zodat tokens met verzonnen sleutel-ID's geen storing kunnen nabootsen (sinds v2026.12.3, [#358](https://github.com/open-regels/linked-data-explorer/issues/358)). Beide weigeringen worden op warn-niveau gelogd met de `kid` van het token; alleen een mislukte opvraging logt een fout.
- `requireBatch`, alleen gebruikt door de twee routes van de [DSO-kwaliteitskaart](dso-quality-map.md) onder `/v1/dso/map/runs`, doet dezelfde controle met een andere rol en client, standaard allebei `lde-batch` (sinds v2026.12.0). Een `lde-author`-token opent deze routes niet, en het token van de batch opent geen andere.
- `optionalAuthor`, alleen gebruikt door `POST /v1/dmns/deploy`, laat een request zonder `Authorization`-header anoniem door, maar controleert een header die wel aanwezig is precies zoals `requireAuthor` dat doet.

De gesloten routes zijn de deploys (`/dmns/drd/deploy` en `/dmns/process/deploy`), de schrijfacties op assets en RoPA, `DELETE /cache/clear` en de vier TriplyDB-schrijfroutes. Ze zijn gesloten op `/v1` en op de verouderde `/api/*`-aliassen, en `routes/write-auth.test.ts` controleert elke mount. Lezen, valideren, SPARQL-queries en ketenuitvoering blijven open. Het OpenAPI-document declareert een `bearerAuth`-schema op 19 operaties, waaronder de twee van de DSO-kwaliteitskaart. `KEYCLOAK_URL` is verplicht op ACC en productie; lokaal is de default `http://localhost:8080`.

**Invoervalidatie** — request-inputs worden gecontroleerd voordat een serviceaanroep wordt gedaan, en een afgekeurde invoer antwoordt `400 INVALID_INPUT` met de betrokken velden, in plaats van als 500 terug te komen uit een achterliggend systeem. De grootte van de request body is beperkt tot 10 MB.

<a id="outbound-guard"></a>**Uitgaande controle** — de backend vraagt nooit een host op die een aanroeper noemde zonder die te controleren (v2026.09.5, [#142](https://github.com/open-regels/linked-data-explorer/issues/142)). Er zijn twee lagen:

- **Bij de route** controleert `utils/outboundUrl.ts` elk door de aanroeper opgegeven SPARQL-endpoint — op `GET /norms`, de DMN-leesroutes, ketenuitvoering, de vendor-leesroutes, samengevoegde SHACL-validatie en `POST /triplydb/query` — en weigert het met `400 INVALID_INPUT` wanneer het geen `https:` is, credentials bevat of naar een intern adres verwijst. Interne adressen worden herkend in elke tekstuele IPv4- en IPv6-vorm, ook de IPv6-vormen waarin een IPv4-adres is opgenomen.
- **Bij het verbinden** levert `utils/outboundHttp.ts` de axios-client die elk request naar een door de aanroeper gekozen host gebruikt. De agents weigeren een naam die naar een intern adres *resolvet*, redirects worden opnieuw gecontroleerd, en de client zet `proxy: false`, omdat axios anders `HTTP(S)_PROXY` volgt met een tunnelagent die de controle overslaat.

`TRIPLYDB_ALLOWED_HOSTS` noemt de hosts waar de eigen TriplyDB van de backend, `TRIPLYDB_BASE_URL`, naar mag wijzen; die URL moet ook `https:` zijn, anders blijven publiceren, het leesdoel en het opzoeken van assets uit. Processen worden alleen naar de geconfigureerde Operaton gedeployd, via de gedeelde client, die inlogt met `OPERATON_USERNAME` en `OPERATON_PASSWORD` — een request kan de Operaton-URL niet meer opgeven en geen credentials meesturen. `ALLOW_LOCAL_ENDPOINTS=true` laat `http:` en lokale adressen toe voor lokale ontwikkeling, en staat nooit aan op ACC of productie.

**CSP-rapporten** — `POST /v1/csp-reports` ontvangt de Content-Security-Policy-schendingsrapporten van de frontend in beide formaten (`application/csp-report` en `application/reports+json`, tot 64 KB) en logt per schending één waarschuwingsregel. Er wordt niets opgeslagen.

**Omgevingsvariabelen** — alle gevoelige configuratie (TriplyDB-endpoint-URL's, Operaton API-URL's, CORS-origins, eDOCS-credentials) wordt opgeslagen in omgevingsvariabelen en nooit hardcoded. De Operaton-login: `OPERATON_USERNAME` en `OPERATON_PASSWORD`, verplicht op ACC en productie. Het inloggen: `KEYCLOAK_URL`, verplicht op ACC en productie, met `KEYCLOAK_REALM` en `AUTH_CLIENTS`; `TEST_DEPLOY_ENABLED` zet anonieme testdeploys aan. `E2E_FIXTURES_SYNC`, alleen op ACC gezet, zet [de e2e-fixtures-synchronisatie](#de-e2e-fixtures-synchronisatie-acc) aan, en `E2E_FIXTURES_ROOT` bepaalt waar die de fixtures leest. Het TriplyDB-account waaruit de backend leest en waarnaar hij publiceert: `TRIPLYDB_BASE_URL` en `TRIPLYDB_ACCOUNT`, met `TRIPLYDB_API_TOKEN` alleen voor publiceren, waarvan het token de backend nooit verlaat. `TRIPLYDB_ENDPOINT` is sinds v2026.12.5 optioneel: zonder waarde wordt het het DMN-discovery-endpoint van dat account. eDOCS-specifieke variabelen: `EDOCS_BASE_URL`, `EDOCS_LIBRARY`, `EDOCS_USER_ID`, `EDOCS_PASSWORD`, `EDOCS_STUB_MODE`.

**Foutresponses** — de centrale error handler schrobt stack traces en interne context voordat responses worden teruggegeven aan clients, om te garanderen dat geen implementatiedetails worden blootgelegd.

---

## Conformiteit met API Design Rules van de Nederlandse Overheid

De API volgt de [Nederlandse API Design Rules van de Overheid](https://publicatie.centrumvoorstandaarden.nl/api/adr/) voor interoperabiliteit en standaardisatie.

**Geïmplementeerde regels:**

| Regel  | Beschrijving                                    | Implementatie                          |
| ------ | ----------------------------------------------- | -------------------------------------- |
| API-20 | Major versie in URI                             | `/v1/*`- en `/v2/*`-endpoints          |
| API-57 | Versieheader in responses                       | `API-Version: <release>` op elke respons |
| API-16 | Gebruik OpenAPI voor documentatie               | OpenAPI 3.1-beschrijving (v2026.09.5)  |
| API-51 | Publiceer het OpenAPI-document op een vaste plek | `/v1/openapi.json` (v2026.09.5), `/v2/openapi.json` (v2026.10.1) |
| API-05 | Gebruik zelfstandige naamwoorden voor resources | `dmns`, `chains`, `health`             |
| API-54 | Meervoud/enkelvoud-naamgeving                   | Correct gebruik overal                 |
| API-48 | Geen trailing slashes                           | Afgedwongen in routing                 |
| API-53 | Verberg implementatiedetails                    | Schone service-abstracties             |

**Taalnotitie (API-04)** — technische endpoint-namen (`health`, `version`) volgen internationale conventie in het Engels. Business-resource-namen (`dmns`, `chains`) volgen de brondata. Nederlandse variabelennamen (bijv. `geboortedatum`) worden zoals zij zijn behouden vanuit de DMN-definities.

**Gecontroleerd in CI.** `npm run lint:openapi` bouwt beide gepubliceerde beschrijvingen, `openapi.json` en `openapi.v2.json`, en lint ze met Spectral tegen de NL API Design Rules 2.2.1 in beide backend-deployworkflows. Fouten volgen de problem-details-eisen van de regels (`nlgov:problem-*`). Waar de API van een regel afwijkt, is de uitzondering per pad vastgelegd in `openapi/.spectral.yaml` in plaats van globaal uitgezet. Een van die uitzonderingen is `nlgov:query-keys-camel-case` op `GET /v2/norms` (`openapi.v2.json#/paths/~1norms/get`): die houdt de snake_case-querysleutels van v1 aan en voegt `valid_on` in dezelfde stijl toe, in lijn met de snake_case-velden van het antwoord. De coverage-gate (`src/openapi/coverage.test.ts`) draait per major versie, dus elke route die onder `/v1` of `/v2` wordt geserveerd, moet in het document van die versie beschreven zijn, en elke beschreven operatie moet worden geserveerd.