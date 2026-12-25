---
component: CPRMV
---

# Rule Set ID Formats

Rule Set IDs passed to `/rules/{rule_id_path}` are offered to each acknowledged publication method in turn. `PublicationMethod.normalize_ruleset_id` (`serve_api/methods/PublicationMethod.py`) first canonicalises shortened forms; the result is then parsed against the method's `cprmv-serve:normalized-id-format`. The formats below are configured on the method nodes in `data/cprmvmethods.ttl`.

---

## Normalisation

| Incoming form | Normalised to | Example in → out |
|---|---|---|
| `{ID}` (no underscore) | `{ID}_now_latest` | `BWBR0015703` → `BWBR0015703_now_latest` |
| `{ID}_{INDEX}` (one underscore) | `{ID}_na_{INDEX}` | `CVDR712517_1` → `CVDR712517_na_1` |
| Any other form | unchanged | `BWBR0015703_2025-07-01_0` → unchanged |

`na` stands for "not applicable": the `{ID}_{INDEX}` form is the CVDR form, which has no date. When the index is `latest`, the date part is used as the valid-on date if it is a valid ISO date; otherwise (`now`) the valid-on date is today. The method then looks up the version valid on that date, and the official ID of the version found replaces the shortened form in the rule ID path.

The version part, `{index}`, is a number or `latest`. Any other value, such as a second date (`BWBR0015703_2025-07-01_2026-12-01`), answers `400`: `The version part "…" of … is not supported: use a number, or latest.`

---

## BWB

Method: `repository-overheid-nl-bwb`

**Publication ID format:** `BWB{rulesetid}_{date}_{index}`

**Normalised ID format (parsed):** `BWB{rulesetid}_{date}_{index}`

| Named field | Description |
|---|---|
| `rulesetid` | The BWB identifier without `BWB` prefix (e.g. `R0015703`) |
| `date` | Date of the consolidated version in `YYYY-MM-DD` format, or the valid-on date for `latest` |
| `index` | Publication index digit, or `latest` |

**Publication URL template:**

```
https://repository.officiele-overheidspublicaties.nl/bwb/BWB{rulesetid}/{date}_{index}/xml/BWB{rulesetid}_{date}_{index}.xml
```

**SRU URL template (`frbr-sru:url`, for `latest` resolution):**

```
https://zoekservice.overheid.nl/sru/Search?x-connection=BWB&operation=searchRetrieve
  &version=2.0&maximumRecords=1
  &query=dcterms.identifier=BWB{rulesetid}%20and%20overheidbwb.geldigheidsdatum={valid-on}
```

SRU response field for publication URL (`frbr-sru:response-publication-location-term`): `locatie_toestand` (namespace: `http://standaarden.overheid.nl/bwb/terms/`)

SRU response field for valid-from date (`frbr-sru:response-from-date-term`): `geldigheidsperiode_startdatum` (namespace: `http://standaarden.overheid.nl/bwb/terms/`)

The index of the version found is parsed from the publication URL with the publication URL template.

---

## CVDR

Method: `repository-overheid-nl-cvdr`

**Publication ID format:** `CVD{rulesetid}_{index}`

**Normalised ID format (parsed):** `CVD{rulesetid}_{date}_{index}`

| Named field | Description |
|---|---|
| `rulesetid` | The CVDR identifier without `CVD` prefix (e.g. `R712517`) |
| `date` | Valid-on date (for `latest` forms), `na` or `now` |
| `index` | Index digit or `latest` |

**Publication URL template:**

```
https://repository.officiele-overheidspublicaties.nl/cvdr/CVD{rulesetid}/{index}/xml/CVD{rulesetid}_{index}.xml
```

**SRU URL template:**

```
https://zoekservice.overheid.nl/sru/Search?x-connection=cvdr&operation=searchRetrieve
  &version=2.0&maximumRecords=1
  &query=dcterms.identifier=CVD{rulesetid}_*%20and%20overheidrg.inwerkingtredingDatum%3C={valid-on}
  %20sortby%20overheidrg.inwerkingtredingDatum/descending
```

SRU response field for publication URL: `publicatieurl_xml` (namespace: `http://standaarden.overheid.nl/sru`)

SRU response field for valid-from date: `inwerkingtredingDatum` (namespace: `http://standaarden.overheid.nl/cvdr/terms/`)

---

## EU CELLAR (Formex v4)

Method: `eucellar-fmx4`

**Publication ID format:** `CFMX4{rulesetid}_{docid}`

**Normalised ID format (parsed):** `CFMX4{rulesetid}_{docid}`

| Named field | Description |
|---|---|
| `rulesetid` | CELLAR resource UUID |
| `docid` | Document identifier within the CELLAR resource |

**Publication URL template:**

```
https://publications.europa.eu/resource/cellar/{rulesetid}/{docid}
```

No SRU / date-based resolution available.

---

## DMN 1.3 (Operaton, experimental)

Method: `operaton.open-regels.nl` (type `iou-operaton`)

**Key-based ID format:** `DMN1.3_{key}_{date}_{index}`

| Field | Meaning |
|---|---|
| `key` | the decision's key, the DMN's decision id; it may contain `_` and `R` |
| `index` | Operaton's version of that key, or `latest` |
| `date` | the day that version was deployed, in Dutch time |

`DMN1.3_{key}` gives the latest version, and `DMN1.3_{key}_{date}_latest` the latest version deployed by the end of that date; the rule set carries the id of the version found, so `DMN1.3_RONL_BijstandsnormBedragen` answers with the id `DMN1.3_RONL_BijstandsnormBedragen_2026-01-15_5`. A version deployed on another date than the one given answers `404`, naming its right id. Such an id survives a redeploy of the model. Only decisions deployed without a tenant are found.

The engine is the method's `cprmv-serve:operaton-engine-rest-url`. The method finds the version with `{engine}/decision-definition?key={key}&withoutTenantId=true`, then reads `{engine}/deployment/{id}` for its date and `{engine}/deployment/{id}/resources` for the DMN file.

**Deployment-based ID format:** `DMN1.3_{deploymentid}R{resourceid}_{date}_{index}`

**Normalised ID format (parsed):** `DMN1.3_{rulesetid}_{date}_{index}`

The deployment-based form is recognised by its two Operaton UUIDs; the `{rulesetid}` field encodes `{deploymentid}R{resourceid}`, which the `operaton` method module splits into `deploymentid` and `resourceid`. Its date and index are not used.

**Publication URL template:**

```
https://operaton.open-regels.nl/engine-rest/deployment/{deploymentid}/resources/{resourceid}/data
```

---

## IOU Norms

Method: `norms-backend.linkeddata.open-regels.nl` (type `iou-norms`)

**Publication ID format:** `IOU-NORMS_{rulesetid}_{date}`

**Normalised ID format (parsed):** `IOU-NORMS_{rulesetid}_{date}_{index}`

The date and index must be given but do not select a version (see [Publication Repositories](../features/publication-repositories.md#iou-norms-open-regelsnl)).

**Publication URL template:**

```
https://acc.backend.linkeddata.open-regels.nl/v2/norms/?rulesetid={rulesetid}&valid-on={date}
```

---

## ROO (Register van Overheidsorganisaties)

| Method | Publication ID format = normalised ID format | Publication URL template |
|---|---|---|
| `roo` | `ROO.{key}={rulesetid}_{date}_{index}` | `https://api-organisaties.overheid.nl/v1/overheidsorganisaties/identificatie-uitgebreid?{key}={rulesetid}` |
| `roo-uri` | `ROOURI{uri}_{date}_{index}` | `https://api-organisaties.overheid.nl/v1/overheidsorganisaties/{uri}` |
| `roo-catalogus` | `ROO_{date}_{index}` | `https://api-organisaties.overheid.nl/v1/overheidsorganisaties` |

`{key}` is an identification field such as `organisatiecode` or `oin`; `{uri}` is a URL-encoded TOOI URI. The date and index must be given but are not used.

The rule set of the whole register, `ROO_{date}_{index}`, names each organisation by its TOOI URI, in the order of those URIs, so `/rules/ROO_{date}_{index},<TOOI URI>` keeps meaning the same organisation; `/rules` accepts the slashes of the URI in its path. The same list, a page at a time and searchable, is `/organisations` (see [API Endpoints](api-endpoints.md#get-organisations)).

---

## DSO (STTR)

| Method | Publication ID format = normalised ID format | Publication URL template |
|---|---|---|
| `dso` | `DSO_{rulesetid}_{date}_{index}` | `https://service.omgevingswet.overheid.nl/publiek/toepasbare-regels/api/toepasbareregelsuitvoerengegevens/v1/toepasbareRegels/{rulesetid}/sttrBestand` |
| `dso-service-register` | `DSOService_{rulesetid}_{date}_{index}` | `https://service.omgevingswet.overheid.nl/publiek/toepasbare-regels/api/toepasbareregelsuitvoerengegevens/v1/toepasbareRegels/{rulesetid}` |

Both need the caller's DSO API key in the `x-api-key` header (see [Publication Repositories](../features/publication-repositories.md#dso-sttr)).
