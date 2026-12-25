---
component: CPRMV
---

# API Endpoints

Interactive documentation is available at the live environments:

- **Production:** [https://cprmv.open-regels.nl/docs](https://cprmv.open-regels.nl/docs) (also [https://cprmv.open-rules.eu/docs](https://cprmv.open-rules.eu/docs))
- **Acceptance:** [https://acc.cprmv.open-regels.nl/docs](https://acc.cprmv.open-regels.nl/docs)

Responses from `/methods`, `/rules`, `/organisations` and `/services`, and errors from `/raw`, are plain text (`text/plain; charset=utf-8`) whatever the requested serialisation.

**Errors** answer with a status that says what went wrong; the body is the error text (`serve_api/src/utils/errors.py`):

| Status | When |
|---|---|
| `400` | a request the API does not support: an unsupported `format` on `/methods`, `/organisations` or `/services`; a version part of a rule set id that is neither a number nor `latest`; a juriconnect zichtdatum; a `page` or `page_size` out of range; a register that cannot answer the request when it was the one asked for |
| `401` | a method that needs an `x-api-key` header, called without one |
| `404` | something that does not exist: an id no method recognises, a path that matches no rule, a page past the last, an unknown version or method, a reference `/ref` does not support |
| `502` | the source failed, could not be reached, or answered with something the method cannot read |
| `504` | the source timed out |
| `500` | any other error |

**Browsers may call the API** from any origin (CORS): `Access-Control-Allow-Origin: *` for `GET` and `HEAD`, without credentials, with `Content-Disposition` exposed and a preflight cached for 86,400 seconds. `x-api-key` is not an allowed cross-origin request header, so the DSO methods are for server-side callers.

`/rules`, `/raw` and `/services` accept an optional `x-api-key` header. The API passes it on to a source that needs the caller's own key — today the DSO methods (see [Publication Repositories](../features/publication-repositories.md#dso-sttr)); the other sources need none. `/ref` takes no key.

---

## GET /

Returns the API title and the vocabulary and API version, which the API reads from `version` in `serve_api/pyproject.toml`.

**Response** (from `acc.cprmv.open-regels.nl`):

```json
{"CPRMV Rules Serve API": "0.4.4"}
```

---

## GET /health

Reports liveness and what the host runs. Every field is read when the request arrives; one that is not set, or is empty, is `null`.

**Response** (from `cprmv.open-regels.nl` on 25 December 2026):

```json
{"status": "ok", "version": "0.4.4", "environment": "stable", "release": "v2026.12.0",
 "build": {"sha": "d27f72654f5461f045af173d54170d81ea62631e", "run": "160"},
 "image": {"digest": "sha256:222a47bf114ab01dac0b5f5d2bffe20bce154ebfd76589a499b32e378333d483"}}
```

| Field | Source |
|---|---|
| `version` | the vocabulary and API version, as on `/` ([two version numbers](../developer/ci-cd.md#two-version-numbers)) |
| `environment` | `CPRMV_ENVIRONMENT`, set by the tier's Compose file: `acceptance` or `stable` |
| `release` | the release number in `serve_api/RELEASE` when the image was built, `vYYYY.MM.N` (`BUILD_RELEASE`): the last release the code is at or after, so a promotion without a release reports the previous number; `null` before the first release and in local builds |
| `build.sha`, `build.run` | the commit and CI run number the image was built from (`BUILD_SHA`, `BUILD_RUN`); `run` is a string |
| `image.digest` | the registry digest the VM runs (`CPRMV_IMAGE_DIGEST`) |

CI and the VMs compare `build.sha` with the commit they deploy ([VM Deployment](../developer/vm-deployment.md#what-health-proves)). Only `GET` is served: `HEAD /health` answers `405`.

The hosts also serve `/deploy-status.json`. That file comes from the VM, not from the API: see [VM Deployment](../developer/vm-deployment.md#reading-deploy-statusjson).

---

## GET /methods

Returns the Methods Knowledge Graph, loaded at start-up from `data/cprmvmethods.ttl` and `data/cprmv.ttl`.

**Query parameters:**

| Parameter | Type | Default | Values |
|---|---|---|---|
| `format` | string | `json-ld` | `json-ld`, `xml`, `turtle`, `ttl`, `n3`, `turtle2` |
| `method_name` | string | — | One method: its specification, as `/{version}/methods/{method_name}` gives it for the current version |

**Response:** Plain text in the requested RDF serialisation. Any other `format` value answers `400`, `{"detail":"format foo is not supported; use one of json-ld, xml, turtle, ttl, n3, turtle2"}`.

The graph lists the acknowledged methods per category (`cprmvmethods:rulemethods`, `publicationmethods`, `referencemethods`, `analysismethods`, `formalisationmethods`, `serialisationmethods`, `executionmethods`, …) and each method's definition. It is the committed `data/cprmvmethods.ttl`, which `make methods` generates from `rdf/0.4.4/`, merged with the vocabulary, so it holds the concept schemes `cprmv:MethodKinds` and `cprmv:Echelons` as well.

---

## GET /{version}/methods/{method_name}

Returns what a version of the vocabulary publishes about one method, so that the method IRIs in the ReSpec value lists (`https://cprmv.open-regels.nl/0.4.4/methods/…`) lead to the API. Takes `format` like `/methods`.

| `version` | Answered from |
|---|---|
| the API's own version, `0.4.4` | the loaded knowledge graph, as `/methods` |
| an earlier released version with a folder in `serve_api/data/`, today only `0.4.3` | a frozen copy of what that version published, `data/0.4.3/cprmvmethods.ttl` and `data/0.4.3/cprmv.ttl` |
| any other, e.g. `0.4.2` | `404`, `{"detail":"version 0.4.2 is not served"}` |

`method_name` is a method's local name, e.g. `bwb`, `iou-norms` or `core-api`, or its `cprmv:id`, e.g. `RegelSpraak` or `core.api`. Local names starting with `core` are looked up in that version's `cprmv-serve:` namespace (`https://cprmv.open-regels.nl/{version}/serve-api/`), the others in its `cprmvmethods:` namespace (`https://cprmv.open-regels.nl/{version}/methods/`). A name that is not in that version's knowledge, such as a misspelling, answers `404`, `{"detail":"no method nosuch in version 0.4.4"}`; a name that is mentioned but not described answers `404`, `{"detail":"method {name} is named in version 0.4.4, but not described"}`.

The response is **the method's own specification**: what the graph says about its IRI, following blank nodes. For `bwb` that is the bwb method (its kinds, its area `dct:spatial`, its XSLT), not the `repository-overheid-nl-bwb` instance; `roo` and `dso` give their own description.

In the `0.4.4` answer, a method also carries the settings of the methods it inherits from and some of the vocabulary's own annotations (for `bwb`, `rdfs:subClassOf cprmv:Method` and the `skos:prefLabel` "RuleMethod"): the API copies a parent's properties onto a method when it loads the methods, except `dct:spatial`, which is the method's own. The frozen `0.4.3` copy is not loaded that way.

---

## GET /rules/{rule_id_path}

Retrieves a rule or rule set from an official publication repository.

**Path parameters:**

| Parameter | Type | Constraints |
|---|---|---|
| `rule_id_path` | string | 10–500 characters. Format: `{RuleSetId}[, {RuleId1}[, {RuleId2}...]]`. May hold a slash, as a TOOI URI does (`{rule_id_path:path}`) |

**Query parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `path_delimiter` | string | `,` | Delimiter between identifiers in `rule_id_path` |
| `format` | string | `cprmv-json` | Output format: `cprmv-json`, `json-ld`, `xml`, `turtle`, `ttl`, `n3`, `turtle2`. Other values fall back to `cprmv-json`. |
| `_language` | string | `null` | Described as the output language (`nl` only); the value is not used. |
| `unformat` | string | `""` | `parse` pattern for structured extraction from `cprmv:definition`. Works with **any** `format` — the extracted values are added as triples on the rule. |
| `page` | integer | — | The page of parts, from 1 |
| `page_size` | integer | 100 when only `page` is given | Parts on a page, from 1 to 500 |

**Response:** Plain text in the requested format. The endpoint always returns a `cprmv:RuleSet` with at least the selected `cprmv:Rule` as its `cprmv:hasPart` — even when a specific sub-rule is requested — so RuleSet-level properties (method, validity, provenance) always travel with the rule. The output (and JSON dumps) are UTF-8 encoded.

In every format except `cprmv-json`, the output also describes the rule set's method: its IRI typed `cprmv:RuleMethod`, its other types and `cprmv:id`, a `cprmv:methodKind` for every kind it has (less a kind that is only broader than another it names), and the SKOS description of those kinds and their broader kinds (`rdf:type`, `skos:inScheme`, `skos:prefLabel`, `skos:definition`, `skos:broader`). The output therefore validates against the SHACL shapes without `cprmv.ttl` (see [CPRMV Vocabulary](cprmv-vocabulary.md#shacl-constraints)). For `BWBR0015703`, the method `cprmvmethods:bwb` has the kinds `cprmv:AnalysisMethod` and `cprmv:SerialisationMethod`; see [Output Formats](../features/output-formats.md). In the RDF formats, a source URL under `cprmv:isBasedOn` that is not a RuleSet is typed `frbr:Item`, the file the rule set was published as; `cprmv-json` gives the URL only.

**Paging.** `page` and `page_size` page the parts of the rule or rule set the path ends at, in the order the method built them; without either the answer holds every part. Every answer states the number of parts: `total` in `cprmv-json`, `hydra:totalItems` in the RDF formats. A page links to the first, previous, next and last page — as the fields `page`, `page_size`, `first`, `previous`, `next` and `last` in `cprmv-json`, as a `hydra:view` (`hydra:PartialCollectionView`) in the RDF formats, and in a `Link` header with `rel` `first`, `prev`, `next` and `last`. The links are relative to `/rules` with the same path and parameters. A page past the last answers `404` with `total` and a link to the `last` page.

**Error responses:**

```json
{"error": "No supported publication repository use identifiers with the format of the given Ruleset Id."}
```

with `404` when no publication method recognises the Rule Set ID, and the text `No rules found for given path...` with `404` when the rule set is found but the path matches no rule. A version part of the id that is neither a number nor `latest` (`BWBR0015703_2025-07-01_x`) answers `400`; a source that fails answers `502` or `504`.

**Supported Rule Set ID formats:** See [ID Formats](id-formats.md). Besides BWB, CVDR and EU CELLAR: DMN 1.3 decision models on `operaton.open-regels.nl` (by decision key, or by deployment and resource), norms from the IOU Norms API, organisations from the Register van Overheidsorganisaties, and STTR decision models from the DSO (with `x-api-key`).

---

## GET /raw/{rule_id_path}

Returns the original publication behind a rule set, untransformed, as a download. Only the rule set id counts; any rule path after it is ignored.

**Path and query parameters:** `rule_id_path` and `path_delimiter` as for `/rules`.

**Response:** the file, `application/octet-stream`, with `Content-Disposition: attachment; filename="{RuleSetId}"` (the id as given, no extension) — for BWB the `toestand` XML. If the id is not recognised or the download fails, the body is `{"error retrieving raw Rule Set publication": "…"}` as text, with the status of the error: `404` for an id no method recognises, or a method with no raw publication of its own (`This method has no raw publication to retrieve.`), `502` or `504` when the source fails.

The source URL is the method's `cprmv-serve:repository-publication-location-format` (see [ID Formats](id-formats.md)).

---

## GET /organisations

Lists the organisations in the organisation registers the instance supports, a page at a time. Each register is read through its own method, of kind `cprmv:OrganisationRegister`; the API itself knows no register. Today the ROO catalogue (`roo-catalogus`) answers it: ROO's list with TOOI's begin and end dates (see [Publication Repositories](../features/publication-repositories.md#register-van-overheidsorganisaties-roo)).

**Query parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `q` | string | — | Part of the organisation's name, in any case |
| `id` | string | — | One organisation, by the IRI its register gives it |
| `valid_on` | string | today | The date the catalogue is valid on, `YYYY-MM-DD` |
| `register` | string, repeatable | every organisation register | Read only this register method, by its id, such as `roo-catalogus`. With exactly one, the filters it declares (`cprmv-serve:filter`, see `/methods/{name}`) may be used as further parameters; ROO declares `type` and `code` |
| `page` | integer | 1 | The page, from 1 |
| `page_size` | integer | 100 | Organisations on a page, from 1 to 500 |
| `format` | string | `cprmv-json` | `cprmv-json` or an RDF format (`json-ld`, `turtle`, `n3`, `xml`, `ttl`, `turtle2`); any other answers `400` |

**Response.** Without `register=` the answer aggregates every organisation register; one that cannot answer the request is left out and listed under `skipped`, with its reason. `cprmv-json` gives `total`, `page`, `page_size`, links to the `first`, `previous`, `next` and `last` page, the `items`, and `skipped` when a register was left out; an item gives the organisation's `id` (its IRI), `name`, `type`, the `register` it comes from, and `rules`, a `/rules` path to the register's own record of it. The links are also in a `Link` header. The RDF formats give a `hydra:Collection` of one `cprmv:OrganisationCatalog` per register, with the same links. For one organisation (`id=`), the RDF formats describe it as CPOV (`cv:PublicOrganisation`) with what its register knows beyond the generic fields: for ROO, its homepage (`foaf:homepage`), a contact point (`cv:ContactPoint`) and its jurisdiction (`dct:spatial`).

**Response** (`/organisations?q=Utrecht&page_size=2`, from `cprmv.open-regels.nl` on 25 December 2026, shortened):

```json
{
    "total": 13,
    "page": 1,
    "page_size": 2,
    "first": "/organisations?q=Utrecht&page=1&page_size=2",
    "previous": null,
    "next": "/organisations?q=Utrecht&page=2&page_size=2",
    "last": "/organisations?q=Utrecht&page=7&page_size=2",
    "items": [
        {
            "id": "https://identifier.overheid.nl/tooi/id/gemeente/gm0344",
            "name": "gemeente Utrecht",
            "type": "https://identifier.overheid.nl/tooi/def/ont/Gemeente",
            "register": "roo-catalogus",
            "rules": "/rules/ROOURIhttps%253A%252F%252Fidentifier.overheid.nl%252Ftooi%252Fid%252Fgemeente%252Fgm0344"
        },
        …
    ],
    "skipped": [
        {"register": "roo", "reason": "This register does not list its catalogue."},
        {"register": "roo-uri", "reason": "This register does not list its catalogue."}
    ]
}
```

The `rules` path is percent-encoded twice: the server decodes `%2F` before routing, and the `ROOURI` method expects an encoded URI.

---

## GET /services

Lists the services in the service registers the instance supports, a page at a time, in the same way as `/organisations`. Each register is read through its own method, of kind `cprmv:ServiceRegister`. Today the DSO service register (`dso-service-register`) answers it, for one organisation: it reads that organisation's rule sets from the DSO, valid on the date, and groups them by activity, one service per activity (see [Publication Repositories](../features/publication-repositories.md#dso-sttr)).

**Query parameters:** `q`, `id`, `valid_on`, `register` (such as `dso-service-register`), `page`, `page_size` and `format` as for `/organisations`, and:

| Parameter | Type | Default | Description |
|---|---|---|---|
| `organisation` | string | — | The organisation whose services to list: its IRI, as an organisation register gives it (see `/organisations`), or another identifier the service register understands, such as an OIN for the DSO |

**Header:** `x-api-key`. The DSO service register needs `organisation=` and the caller's own DSO key, which it passes on to the DSO. Without a key it is left out and listed under `skipped`, or answers `401` when it was the register asked for.

**Response.** As for `/organisations`; an item also gives the organisation that is the service's competent authority and the ids of its rule sets. The RDF formats give a `hydra:Collection` of one `cprmv:ServiceCatalog` per register; each service is a `cpsv:PublicService` and names its competent authority with `cv:hasCompetentAuthority`.

**Response** without a key (`/services?organisation=https://identifier.overheid.nl/tooi/id/gemeente/gm0344`, from `cprmv.open-regels.nl` on 25 December 2026, links shortened):

```json
{
    "total": 0,
    "page": 1,
    "page_size": 100,
    "first": "/services?organisation=…&page=1&page_size=100",
    "previous": null,
    "next": null,
    "last": "/services?organisation=…&page=1&page_size=100",
    "items": [],
    "skipped": [
        {
            "register": "dso-service-register",
            "reason": "The DSO service register needs an x-api-key header, which it passes on to the DSO."
        }
    ]
}
```

---

## GET /ref

Resolves an external legal reference to a CPRMV API path and returns an HTTP redirect. The reference **method is auto-detected** — there is no `referencemethod` path segment.

**Query parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `reference` | string | `""` | The reference, in any supported format (auto-detected) |

**Supported reference formats:**

| Type | Example | Resolves to |
|---|---|---|
| CPRMV API rule id path | `https://cprmv.open-regels.nl/rules/BWBR0015703/Artikel%2020/onderdeel%20a.` | a `/rules/` path |
| Juriconnect (`jci1.3` / `jci1.31`) | `jci1.31:c:BWBR0015703&artikel=20&o=a.` | a `/rules/` path |
| ELI → Formex 4 on EU CELLAR | `http://data.europa.eu/eli/reg/2018/1805/oj` | the EU CELLAR item (language `NLD`, format `fmx4`) |
| ELI for BWB / CVDR (experimental) | `https://wetten.overheid.nl/BWBR0015703/Artikel%2020/onderdeel%20a.` | a `/rules/` path |

**Response:** `307 Temporary Redirect`, or `404` with `{"error": "not a valid or supported reference..."}` if no method resolves the reference. A juriconnect reference with a zichtdatum (`z=`) answers `400`: it is not supported yet ([#85](https://github.com/open-regels/cprmv/issues/85)). The redirect carries none of the request's headers; a client sends its own, the `x-api-key` included, to the new location. `/ref` redirects only to a path on this API (not `//host`) or to an `http` or `https` URL on `publications.europa.eu` without user info, and never to a target with a backslash or a control character; a reference that a method resolves to anywhere else gets the same *not a valid or supported reference* answer as one that no method resolves. So does a malformed Juriconnect reference (see [Reference Resolution](../features/reference-resolution.md#juriconnect)).

**Supported reference types:** See [Reference Resolution](../features/reference-resolution.md).

---

## /mcp/

`serve.py` builds a **Model Context Protocol** server from the API's routes with FastMCP (`FastMCP.from_fastapi(app=app, name="CPRMV")`) after every route is registered, and mounts it on the API at `/mcp`. The endpoint is `/mcp/` (streamable HTTP): a request to `/mcp` is redirected, to an `http://` address ([open-regels/cprmv#2](https://github.com/open-regels/cprmv/issues/2)). On 24 November a `GET /mcp/` answered on all three hosts with the MCP error for a missing session, as the protocol prescribes.

---

## Static: /respec/

Serves the CPRMV specification as a static ReSpec HTML site, with one folder per version (`/respec/0.4.0/` … `/respec/0.4.4/`); `/respec/` itself opens 0.4.4. From 0.4.1 on, each version folder also holds a PDF (`cprmv.pdf`). Navigate to `/respec/` in a browser.
