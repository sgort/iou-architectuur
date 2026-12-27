---
title: "11. Architectuurbesluiten en risico's"
scope: cross-cutting
verified:
  date: 2026-12-27
  against:
    CPSV Editor: "d05e69d"
    Linked Data Explorer: "34e7ce7"
    RONL Business API: "cb8e1159"
    Norm Editor: "39e840a"
    CPRMV: "d27f726"
---

# 11. Architectuurbesluiten en risico's

Dit hoofdstuk is de ruggengraat van de gids. Het besluitenregister bevat alle
besluiten die IOU heeft genomen, met hun laag en hun status. De andere
hoofdstukken verwijzen ernaar met het nummer. Neem het register over in uw eigen
PSA, vul het aan met uw afwijkingen, en neem de risico's over die voor u gelden.
Het [sjabloon](../../assets/downloads/psa-sjabloon-nl.zip) bevat dit register al,
met een lege tabel voor uw afwijkingen en twee kolommen bij de risico's voor uw
eigen afweging en maatregel.

Wat de lagen en de statussen betekenen, staat op de pagina
[Over deze PSA](index.md#drie-lagen).

## Besluitenregister

| ID | Besluit | Laag | Status | Toelichting |
|---|---|---|---|---|
| AB-01 | IOU neemt standaarden die nog in ontwikkeling zijn stap voor stap over, en geeft terug wat het daarbij leert. Een functie die een nieuwere versie nodig heeft, staat bewust uit tot die versie is uitgerold; de rest werkt door. | Kern | gerealiseerd | IOU en CPRMV groeien zo samen; voor DMN stelt IOU een Nederlands toepassingsprofiel voor, [DMN-AP NL](https://github.com/open-regels/ttl-editor/blob/main/docs/dmn-ap-nl-voorstel.md). Zie [Hoe IOU zich ontwikkelt](index.md#hoe-iou-zich-ontwikkelt). |
| AB-02 | Elke stap levert zijn product op in een open formaat; niets wordt overgetypt. | Kern | deels | Van dienstbeschrijving tot uitvoering klopt dit. De stap van juridische interpretatie (Norm Editor) naar dienstbeschrijving (CPSV Editor) gaat nog met de hand. |
| AB-03 | Gedeelde producten gebruiken CPSV-AP 3.2.0, CPRMV 0.4.4, BPMN 2.0, DMN 1.3, RDF/Turtle, SKOS/NL-SBB en ELI, BWB, CVDR en JuriConnect voor verwijzingen naar wetgeving. | Kern | deels | De CPSV Editor schrijft nog CPRMV 0.4.1. |
| AB-04 | Open source is de standaard (EUPL-1.2). Een gesloten product kan alleen achter een vervangbare koppeling. | Kern | deels | CPSV Editor, Linked Data Explorer, RONL Business API en CPRMV hebben EUPL-1.2; de Norm Editor heeft Apache-2.0. De RONL Business API vraagt een gesloten taaldienst (zie AB-31). |
| AB-05 | API's volgen de API Design Rules en hebben een OpenAPI 3.1-beschrijving die automatisch wordt gecontroleerd. | Kern | deels | RONL Business API en Linked Data Explorer wel. De Norm Editor heeft een OpenAPI 3.1-beschrijving die automatisch wordt gecontroleerd, maar volgt de API Design Rules nog niet; CPRMV nog niet: het beantwoordt fouten nu met een eigen status ([open-regels/cprmv#67](https://github.com/open-regels/cprmv/issues/67)), maar zijn OpenAPI-beschrijving wordt niet automatisch gecontroleerd. |
| AB-06 | Publieke dienstverlening wordt beschreven en gepubliceerd met de CPSV Editor. | Kern | gerealiseerd | |
| AB-07 | Regels worden vastgelegd in CPRMV: een regelset hoort bij een publieke dienst, verwijst naar de wet waarop hij berust, en heeft een geldigheidsperiode. | Kern | deels | De CPSV Editor koppelt een regelset aan de wet met een andere relatie dan CPRMV voorschrijft. CPRMV is nog een eerste openbare werkversie. |
| AB-08 | Processen worden ontworpen in de Linked Data Explorer en alleen via zijn backend uitgerold, als één bundel van proces, formulieren en documentsjablonen. | Kern | deels | Zo rolt de Linked Data Explorer uit, en alleen een medewerker met de rol voor auteurs mag dat; zonder inloggen kan buiten productie alleen een beslismodel worden proefuitgerold, in een afgescheiden testomgeving. Een uitrol buiten de Linked Data Explorer om vraagt een login op de engine, maar de backends loggen in met volledige beheerrechten (zie AB-13). |
| AB-09 | Beslismodellen worden gevonden met standaard SPARQL; regels worden afgenomen via de versie-2-API voor normen, met een vaste stabiliteitsbelofte. | Kern | gerealiseerd | De versie-1-API is uitgefaseerd en verdwijnt op 1 november 2028. |
| AB-10 | Elke gepubliceerde dienst staat in één eigen graaf per organisatie en dienst, op een vast adres. | Kern | gerealiseerd | Opnieuw publiceren vervangt de graaf. Een lijst noemt de eerdere versies van de regels; hun beschrijving blijft niet bewaard (risico R-06). |
| AB-11 | Gedeelde producten worden vóór publicatie gevalideerd tegen de SHACL-shapes van CPSV-AP, CPRMV en RONL; een fout blokkeert publicatie. Tijdens het opstellen is de controle een advies. | Kern | nog niet | De controle bestaat, maar blokkeert nooit. |
| AB-12 | Juridische interpretatie wordt vastgelegd in FLINT, gekoppeld aan de brontekst. De Norm Editor is IOU's gereedschap daarvoor. | Vervangbaar | deels | Twee van de zes onderdelen van de Norm Editor zijn nog niet gebouwd, en geen ander onderdeel leest FLINT al in. |
| AB-13 | Een Business API staat tussen elk portaal en de procesengine; de engine is nooit van buitenaf bereikbaar. | Kern | deels | De portalen lopen via de RONL Business API. De engine zelf is nog van buitenaf bereikbaar. Wie iets wil wijzigen of starten, moet nu inloggen; het lezen en uitvoeren van gepubliceerde beslisregels staat bewust open, via een account dat alleen mag lezen. |
| AB-14 | Processen en beslissingen draaien op een engine met de Camunda 7 REST-API; IOU kiest Operaton. | Vervangbaar | gerealiseerd | Camunda 7 Enterprise past; Camunda 8 vraagt een herbouw. |
| AB-15 | De organisatie reist mee met elke uitrol en elke zaak. Een beslismodel wordt één keer uitgerold en gedeeld; verschillen per organisatie staan in de beslistabel zelf. | Kern | gerealiseerd | |
| AB-16 | Gepubliceerde producten staan in een SPARQL 1.1-triplestore; IOU kiest TriplyDB. | Vervangbaar | gerealiseerd | **Onder herziening**: IOU overweegt Apache Jena Fuseki. |
| AB-17 | Backends accepteren tokens van één OIDC-uitgever, die de inlogvoorzieningen voor medewerkers en inwoners achter zich koppelt. Welk product de uitgever is, staat in AB-32. | Kern | deels | De RONL Business API en de Linked Data Explorer wel; de CPSV Editor heeft geen eigen backend en gebruikt die van de Linked Data Explorer. De backend van de Norm Editor controleert nog geen tokens (zie AB-20). |
| AB-18 | De backend bepaalt per zaak wie iets mag, en weigert bij twijfel: alleen de eigen organisatie of de aanvrager zelf. | Kern | gerealiseerd | In de RONL Business API. Wie een proces mag starten, kan in het procesmodel staan; de backend weigert dan anderen, en ook wanneer hij dat niet kan nagaan. Binnen de organisatie mag alleen wie het proces voor een taak noemt, of aan wie de taak is toegewezen, die taak oppakken, afronden, er documenten aan koppelen of ter ondertekening aanbieden; een taak die niemand noemt, wordt geweigerd ([ronl-business-api#517](https://github.com/open-regels/ronl-business-api/pull/517)). Systemen die namens zichzelf aanroepen, vallen buiten deze controle: zij horen bij geen organisatie en staan bij naam op een lijst van toegestane clients. Een inwoner start alleen diensten die voor inwoners bedoeld zijn, en zoekt in de BRP alleen zichzelf op; een behandelaar mag iedereen opzoeken. |
| AB-19 | Handelingen vragen een betrouwbaarheidsniveau: `basis` om een beslissing te laten berekenen, `midden` om een proces te starten. | Kern | deels | De controle werkt. Persoonsgegevens opzoeken in de BRP vraagt `hoog` voor de eigen gegevens en `substantieel` voor een behandelaar. DigiD en eIDAS zijn voorbereid maar uitgeschakeld; eHerkenning is er nog niet. |
| AB-20 | Elke schrijfactie in elk onderdeel is geauthenticeerd, geautoriseerd en vastgelegd. Publiceren gebeurt namens een bevoegde organisatie. | Kern | deels | De RONL Business API wel. De Linked Data Explorer en de CPSV Editor vragen voor schrijven een login met de rol voor auteurs, maar die rol geldt voor alle organisaties, en alleen publiceren wordt genoteerd, in het gewone log. De Norm Editor nog niet. |
| AB-21 | De ontwerptools zijn alleen voor medewerkers; inwoners en ondernemers komen alleen bij de portalen en de publieke site. | Kern | deels | De Linked Data Explorer en de CPSV Editor laten alleen medewerkers met de rol voor auteurs schrijven; buiten productie mag iedereen een beslismodel proefuitrollen. De Norm Editor dwingt het nog niet af (zie AB-20). |
| AB-22 | Publieke catalogi worden live uit de kennisgraaf gelezen, via een aparte publieke laag die alleen leest, zonder inloggen en met een limiet op het aantal verzoeken. | Kern | gerealiseerd | |
| AB-23 | Elk geauthenticeerd verzoek wordt vastgelegd in een aparte auditopslag. De bewaartermijn bepaalt u zelf. | Kern | deels | In de RONL Business API werkt de vastlegging, met twee uitzonderingen (R-16, R-17); een bewaartermijn wordt nog nergens toegepast. De Linked Data Explorer legt nog niets vast in een auditopslag. |
| AB-24 | Documenten blijven in het documentmanagementsysteem van de organisatie; de zaak bevat alleen een verwijzing. | Eigen keuze | gerealiseerd | |
| AB-25 | Elk onderdeel beheert zijn eigen gegevens; geen onderdeel leest de database van een ander. | Kern | deels | De RONL Business API leest nog rechtstreeks uit de database van de Linked Data Explorer: de bron waarmee zijn assistent de procesbibliotheek raadpleegt doet dat, en die bron staat op acceptatie en productie aan. De lijst van procesbundels haalt hij via de API van de Linked Data Explorer. |
| AB-26 | Gegevens blijven bij de bron: basisregistraties worden bevraagd, niet gekopieerd. | Kern | deels | De BRP wordt bevraagd via de Haal Centraal-API, maar in elke omgeving, ook productie, nog tegen een testvoorziening. Andere registraties zijn nog niet gekoppeld. |
| AB-27 | Het verwerkingsregister (AVG artikel 30) wordt per proces bijgehouden in de Linked Data Explorer en gepubliceerd. | Vervangbaar | gerealiseerd | U mag uw register ook elders bijhouden. |
| AB-28 | Elk IOU-onderdeel bouwt reproduceerbaar: niets wat een build ophaalt is ongepind, elke release heeft een CycloneDX-SBOM, updates wachten een vaste periode af, en de ICTU-richtlijn voor afhankelijkheden wordt wekelijks gemeten. | Kern | gerealiseerd | Alle vijf onderdelen. |
| AB-29 | Elk onderdeel heeft zelfstandige releases met kalenderversies; wijzigingen bereiken acceptatie en productie alleen via een pull request. | Kern | gerealiseerd | Alle vijf onderdelen. |
| AB-30 | Productie wordt geleverd via een standaard leverstraat met een kwaliteitspoort. | Kern | nog niet | Alle onderdelen leveren nu via het spoor voor snelle prototypes. |
| AB-31 | Een taalmodel-assistent is optioneel en de keuze van de organisatie. | Eigen keuze | nog niet | De RONL Business API start niet zonder sleutel voor een gesloten taaldienst; alleen een lokale proefopzet kan met een testmodel en een plaatshouder. |
| AB-32 | IOU kiest Keycloak als OIDC-uitgever. | Vervangbaar | gerealiseerd | De RONL Business API, de Linked Data Explorer en de CPSV Editor gebruiken Keycloak. Een andere uitgever die OIDC-tokens uitgeeft en de inlogvoorzieningen koppelt, kan; bijvoorbeeld Entra ID. |

## Afwijkingen vastleggen

Van een besluit in de laag **Kern** wijkt u niet af. Van een besluit in de laag
**Vervangbaar** mag u afwijken; leg elke afwijking in uw eigen PSA vast in deze
vorm. Het nummer begint met DEV (van *deviation*, Engels voor afwijking), in
beide taalversies van deze gids, zodat een afwijking overal hetzelfde nummer houdt:

| ID | Wijkt af van | Reden | Strijdig met principe | Kosten | Weg terug |
|---|---|---|---|---|---|
| DEV-01 | AB-14: Operaton | Bestaand contract en kennis bij het team voor Camunda 7 Enterprise. | AB-04: open source is de standaard. | Licentiekosten, afhankelijkheid van één leverancier, verbeteringen in Operaton komen niet vanzelf mee. | Beide volgen de Camunda 7 REST-API; overstappen vraagt opnieuw uitrollen, geen herbouw. |

Een afwijking op een besluit in de laag **Eigen keuze** bestaat niet: daar legt u
gewoon uw keuze vast, in het hoofdstuk waar die hoort.

## Risico's

Elk besluit dat IOU deels of nog niet heeft gerealiseerd, staat hieronder als
risico. Een beveiligingsgat dat nog openstaat, beschrijven we hier in algemene
termen, zonder link naar het issue; de link volgt zodra het gat is gedicht. Is een deel
van een gat gedicht terwijl het risico openblijft, dan linken we het issue van
dat deel en zeggen we erbij dat het risico open blijft.
Daarnaast staan er risico's die geen besluit raken maar wel voor elke
implementatie gelden. Neem over wat voor u geldt, en vul aan.

| ID | Risico | Raakt | Wat u ondertussen doet | Issue |
|---|---|---|---|---|
| R-01 | De procesengine is nog van buitenaf bereikbaar. Wijzigen vraagt een login, maar wie de inloggegevens heeft, komt buiten de controles van de Business API om bij de engine, en de backends gebruiken accounts met volledige rechten. Mislukte inlogpogingen van buitenaf kunnen de backends tijdelijk van de engine afsluiten. | AB-08, AB-13 | Plaats de engine in uw eigen netwerk zo dat alleen de backends hem bereiken. Geef elke backend een eigen account met alleen de rechten die hij nodig heeft. | [ronl-business-api#415](https://github.com/open-regels/ronl-business-api/issues/415) heeft alleen het deel gedicht waarvoor geen login nodig was; het risico blijft open |
| R-02 | De Norm Editor accepteert schrijfacties zonder dat vaststaat wie ze doet. De Linked Data Explorer en de CPSV Editor vragen een login met de rol voor auteurs, maar die rol is niet per organisatie, en wat een auteur doet wordt niet in een auditopslag vastgelegd. Buiten productie mag iedereen een beslismodel proefuitrollen in een afgescheiden testomgeving. | AB-17, AB-20, AB-21, AB-23 | Maak de Norm Editor alleen bereikbaar binnen uw netwerk, achter de inlogvoorziening van uw organisatie. Geef de rol voor auteurs alleen aan wie namens uw organisatie mag uitrollen en publiceren. | [linked-data-explorer#163](https://github.com/open-regels/linked-data-explorer/issues/163) en [ttl-editor#234](https://github.com/open-regels/ttl-editor/issues/234) hebben het deel voor de Linked Data Explorer en de CPSV Editor gedicht; het risico blijft open |
| R-03 | Toegang voor inwoners en ondernemers werkt nog niet echt: DigiD en eIDAS staan uit, eHerkenning ontbreekt, de BRP is een testvoorziening. Tot DigiD aan staat, is het burgerservicenummer in het token een testwaarde die op testaccounts is gezet. | AB-19, AB-26 | Beperk de ingebruikname tot fase 1. Plan de aansluiting op DigiD, eHerkenning en de BRP als eigen project vóór fase 2. | — |
| R-04 | Wat de CPSV Editor schrijft, wijkt af van CPRMV 0.4.4, en CPRMV is zelf nog een werkversie. Dat hoort bij hoe IOU en CPRMV samen groeien, maar het betekent dat gedeelde regels tussen versies kunnen verschillen. | AB-03, AB-07 | Valideer gepubliceerde regels tegen de CPRMV-shapes, volg de ontwikkeling van CPRMV, en geef wat u tegenkomt terug aan IOU. | — |
| R-05 | SHACL-validatie geeft alleen advies; een product met fouten kan worden gepubliceerd. | AB-11 | Spreek af dat niemand publiceert zolang de validatie fouten meldt. | — |
| R-06 | Een gepubliceerde dienstbeschrijving houdt geen geschiedenis bij: opnieuw publiceren vervangt de vorige versie. Wat blijft, is een lijst van de versies van de regels, met nummer, datum en uitrol. Dat raakt de Archiefwet. | AB-10 | Archiveer elke gepubliceerde versie zelf, met datum, in uw archiefvoorziening. | — |
| R-07 | Niet elk onderdeel voldoet aan de API-afspraken, en er is nog geen standaard leverstraat. | AB-05, AB-30 | Neem CPRMV en de Norm Editor op in uw eigen acceptatietest; neem geen release in productie zonder die test. | — |
| R-08 | De RONL Business API vraagt in elke omgeving een gesloten taaldienst. | AB-04, AB-31 | Beoordeel de taaldienst op AVG en verwerkersovereenkomst, of wacht tot hij optioneel is. | — |
| R-09 | Eén onderdeel leest rechtstreeks de database van een ander: de assistent van de RONL Business API leest, op acceptatie en productie, uit die van de Linked Data Explorer. Wijzigingen aan die database kunnen hem breken. | AB-25 | Neem beide onderdelen altijd samen op in uw acceptatietest. | — |
| R-10 | Er wordt geen bewaartermijn toegepast op auditgegevens. | AB-23 | Stel uw bewaartermijn vast en richt het opschonen zelf in. | — |
| R-11 | De juridische interpretatie wordt met de hand overgenomen in de dienstbeschrijving, en de Norm Editor is nog niet compleet. | AB-02, AB-12 | Leg vast wie de overname controleert, en hoe. | — |
| R-12 | De productie-engine draait nog op een ingebouwde bestandsdatabase, niet op een productiedatabase. Acceptatie heeft een eigen engine op PostgreSQL; de acceptatieomgeving van de Linked Data Explorer rolt daarin ook zelf testmodellen uit. Voor de productie-engine en de database van de Linked Data Explorer is geen back-up ingericht. | — | Richt in uw eigen omgeving een aparte engine per omgeving in, met een productiedatabase, back-up en een geteste herstelprocedure. | [ronl-business-api#547](https://github.com/open-regels/ronl-business-api/issues/547) heeft acceptatie een eigen engine gegeven; het risico blijft open |
| R-13 | Overstappen naar een andere triplestore of hosting vraagt aanpassingen in de code. De CPSV Editor en de Linked Data Explorer lezen de adressen van hun diensten uit instellingen; in de RONL Business API staan er nog enkele vast in de code. | AB-16 | Reken bij een andere triplestore of hosting op ontwikkelwerk, en neem dat op in de planning. | — |
| R-14 | Op test en acceptatie breekt de keten: de bestaande voorzieningen waaraan IOU koppelt (bijvoorbeeld documentbeheer, ondertekening, identiteitsbeheer, financiën) hebben vaak alleen een productieomgeving. Acceptatie toetst dan een nabootsing, of raakt productiegegevens. | — | Laat beheerders en leveranciers een test- en acceptatieomgeving inrichten voor elke gekoppelde voorziening (route 3 in [hoofdstuk 7](07-integration-architecture.md)). Tot die er is: toets met nabootsingen, en leg vast dat de echte koppeling pas in productie voor het eerst wordt gebruikt. | — |
| R-15 | Een beslismodel kan alle controles doorstaan en toch nooit de juiste uitkomst geven: DMN eist niet dat een model aantoont dat het werkt, en zegt niet hoe het naar de wet verwijst. | AB-03 | Test elk beslismodel met testgevallen vóór uitrol, ook op de uitkomsten die het moet kunnen geven. Volg de ontwikkeling van [DMN-AP NL](https://github.com/open-regels/ttl-editor/blob/main/docs/dmn-ap-nl-voorstel.md). | — |
| R-16 | Het token waarmee de RONL Business API namens een medewerker een gekoppelde voorziening aanroept, is nog niet afgeschermd van de browser van die medewerker. Handelingen bij die voorziening kunnen daardoor buiten de auditopslag om gaan, binnen de rechten die de medewerker daar zelf heeft. IOU heeft de oplossing gekozen; die is nog niet gebouwd. | AB-23 | Laat de gekoppelde voorziening zelf vastleggen wie wat doet, en geef de koppeling niet meer rechten dan ze nodig heeft. | Gemeld bij het onderdeel; link volgt na herstel |
| R-17 | Bij het opvragen van persoonsgegevens noemt de auditopslag van de RONL Business API niet altijd elke persoon naar wie werd gevraagd. Nu is het burgerservicenummer een testwaarde (R-03); met DigiD wordt het echt. | AB-23 | Laat de aansluiting op de BRP zelf vastleggen welke personen worden opgevraagd. | [ronl-business-api#477](https://github.com/open-regels/ronl-business-api/issues/477) heeft het deel gedicht waarin het portaal het burgerservicenummer in de browser liet zien; het risico blijft open |
| R-18 | Geen wijziging krijgt een tweede beoordelaar. Waar wijzigingen alleen via een pull request gaan, is geen goedkeuring van een ander nodig: één persoon schrijft een wijziging, keurt haar goed en zet haar door naar productie. Bij deze documentatie dwingt niets af dat een wijziging via een pull request gaat. De geautomatiseerde controles vangen veel af, maar geen fout die de schrijver zelf over het hoofd ziet. | AB-29, AB-30 | Laat elke release die u in productie neemt beoordelen door iemand die er niet aan schreef, als deel van uw eigen acceptatietest. | [iou-architectuur#147](https://github.com/sgort/iou-architectuur/issues/147) |
