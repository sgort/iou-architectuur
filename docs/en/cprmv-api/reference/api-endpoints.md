---
component: CPRMV
---

# API Endpoints

Interactive documentation is available at the live environments:

- **Production:** [https://cprmv.open-regels.nl/docs](https://cprmv.open-regels.nl/docs) (also [https://cprmv.open-rules.eu/docs](https://cprmv.open-rules.eu/docs))
- **Acceptance:** [https://acc.cprmv.open-regels.nl/docs](https://acc.cprmv.open-regels.nl/docs)

Responses from `/methods` and `/rules`, and errors from `/raw`, are plain text (`text/plain; charset=utf-8`) whatever the requested serialisation. Errors are reported in the body with HTTP status `200`, except where noted ([open-regels/cprmv#67](https://github.com/open-regels/cprmv/issues/67)).

`/rules` and `/raw` accept an optional `x-api-key` header. The API passes it on to a source that needs the caller's own key — today the DSO methods (see [Publication Repositories](../features/publication-repositories.md#dso-sttr)); the other sources need none. `/ref` takes no key.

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

**Response** (from `acc.cprmv.open-regels.nl` on 8 December 2026):

```json
{"status": "ok", "version": "0.4.4", "environment": "acceptance", "release": "v2026.12.0",
 "build": {"sha": "ba31b3beb33d8578c5a4905696d40f9783293a6f", "run": "107"},
 "image": {"digest": "sha256:e03ecb18bfc8f0fde46c204329421298baccb946d22472c8775600b2c3d00c66"}}
```

| Field | Source |
|---|---|
| `version` | the vocabulary and API version, as on `/` ([two version numbers](../developer/ci-cd.md#two-version-numbers)) |
| `environment` | `CPRMV_ENVIRONMENT`, set by the tier's Compose file: `acceptance` or `stable` |
| `release` | the release number the image was built at, `vYYYY.MM.N` (`BUILD_RELEASE`, from `serve_api/RELEASE`); on acceptance, the last release its code is at or after; `null` before the first release and in local builds |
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
| `method_name` | string | — | Meant to select one method, as `/{version}/methods/{method_name}` does; on `/methods` every name answers `404` (see below) |

**Response:** Plain text in the requested RDF serialisation; `null` with status `200` for any other `format` value ([open-regels/cprmv#64](https://github.com/open-regels/cprmv/issues/64)).

The graph lists the acknowledged methods per category (`cprmvmethods:rulemethods`, `publicationmethods`, `referencemethods`, `analysismethods`, `formalisationmethods`, `serialisationmethods`, `executionmethods`, …) and each method's definition. It is the committed `data/cprmvmethods.ttl`, which `make methods` generates from `rdf/0.4.4/`, merged with the vocabulary, so it holds the concept schemes `cprmv:MethodKinds` and `cprmv:Echelons` as well.

`/methods` with a `method_name` answers `404` for every name, a valid one included: the route has no version, and `serve.py` looks the name up in the namespaces of version `None` (`{"detail":"no method bwb in version None"}`). Use `/{version}/methods/{method_name}`. Filed as [#75](https://github.com/open-regels/cprmv/issues/75).

---

## GET /{version}/methods/{method_name}

Returns what a version of the vocabulary publishes about one method, so that the method IRIs in the ReSpec value lists (`https://cprmv.open-regels.nl/0.4.4/methods/…`) lead to the API. Takes `format` like `/methods`.

| `version` | Answered from |
|---|---|
| the API's own version, `0.4.4` | the loaded knowledge graph, as `/methods` |
| an earlier released version with a folder in `serve_api/data/`, today only `0.4.3` | a frozen copy of what that version published, `data/0.4.3/cprmvmethods.ttl` and `data/0.4.3/cprmv.ttl` |
| any other, e.g. `0.4.2` | `404`, `{"detail":"version 0.4.2 is not served"}` |

`method_name` is a method's local name, e.g. `bwb`, `iou-norms` or `core-api`. Names starting with `core` are looked up in that version's `cprmv-serve:` namespace (`https://cprmv.open-regels.nl/{version}/serve-api/`), the others in its `cprmvmethods:` namespace (`https://cprmv.open-regels.nl/{version}/methods/`). A name whose IRI does not occur in that version's knowledge, such as a misspelling, answers `404`, `{"detail":"no method nosuch in version 0.4.4"}`.

The response is the description of one node whose type is that method, following blank nodes — for `bwb`, the configured instance `repository-overheid-nl-bwb`; for `iou-norms`, `norms-backend.linkeddata.open-regels.nl`; not the method itself. A name whose IRI occurs but that no node is typed by, such as `roo` or `dso`, returns the whole graph of that version with status `200` ([open-regels/cprmv#2](https://github.com/open-regels/cprmv/issues/2)).

In the `0.4.4` answer, the instance also carries the settings of the methods it inherits from and some of the vocabulary's own annotations (for `bwb`, `rdfs:subClassOf cprmv:Method` and the `skos:prefLabel` "RuleMethod"): the API copies a parent's properties onto a method when it loads the methods, and the frozen `0.4.3` copy is not loaded that way.

---

## GET /rules/{rule_id_path}

Retrieves a rule or rule set from an official publication repository.

**Path parameters:**

| Parameter | Type | Constraints |
|---|---|---|
| `rule_id_path` | string | 10–500 characters. Format: `{RuleSetId}[, {RuleId1}[, {RuleId2}...]]` |

**Query parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `path_delimiter` | string | `,` | Delimiter between identifiers in `rule_id_path` |
| `format` | string | `cprmv-json` | Output format: `cprmv-json`, `json-ld`, `xml`, `turtle`, `ttl`, `n3`, `turtle2`. Other values fall back to `cprmv-json`. |
| `_language` | string | `null` | Described as the output language (`nl` only); the value is not used. |
| `unformat` | string | `""` | `parse` pattern for structured extraction from `cprmv:definition`. Works with **any** `format` — the extracted values are added as triples on the rule. |

**Response:** Plain text in the requested format. The endpoint always returns a `cprmv:RuleSet` with at least the selected `cprmv:Rule` as its `cprmv:hasPart` — even when a specific sub-rule is requested — so RuleSet-level properties (method, validity, provenance) always travel with the rule. The output (and JSON dumps) are UTF-8 encoded.

In every format except `cprmv-json`, the output also describes the rule set's method: its IRI typed `cprmv:RuleMethod`, its other types and `cprmv:id`, a `cprmv:methodKind` for every kind it has (less a kind that is only broader than another it names), and the SKOS description of those kinds and their broader kinds (`rdf:type`, `skos:inScheme`, `skos:prefLabel`, `skos:definition`, `skos:broader`). The output therefore validates against the SHACL shapes without `cprmv.ttl` (see [CPRMV Vocabulary](cprmv-vocabulary.md#shacl-constraints)). For `BWBR0015703`, the method `cprmvmethods:bwb` has the kinds `cprmv:AnalysisMethod` and `cprmv:SerialisationMethod`; see [Output Formats](../features/output-formats.md).

**Error responses:**

```json
{"error": "No supported publication repository use identifiers with the format of the given Ruleset Id."}
```

when no publication method recognises the Rule Set ID, and the text `No rules found for given path...` when the rule set is found but the path matches no rule.

**Supported Rule Set ID formats:** See [ID Formats](id-formats.md). Besides BWB, CVDR and EU CELLAR: DMN 1.3 decision models on `operaton.open-regels.nl`, norms from the IOU Norms API, organisations from the Register van Overheidsorganisaties, and STTR decision models from the DSO (with `x-api-key`).

---

## GET /raw/{rule_id_path}

Returns the original publication behind a rule set, untransformed, as a download. Only the rule set id counts; any rule path after it is ignored.

**Path and query parameters:** `rule_id_path` and `path_delimiter` as for `/rules`.

**Response:** the file, `application/octet-stream`, with `Content-Disposition: attachment; filename="{RuleSetId}"` (the id as given, no extension) — for BWB the `toestand` XML. If the id is not recognised or the download fails, the body is `{"error retrieving raw Rule Set publication": "…"}` as text, with status `200`.

The source URL is the method's `cprmv-serve:repository-publication-location-format` (see [ID Formats](id-formats.md)).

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

**Response:** `307 Temporary Redirect`, or `{"error": "not a valid or supported reference..."}` if no method resolves the reference. The redirect carries none of the request's headers; a client sends its own, the `x-api-key` included, to the new location. `/ref` redirects only to a path on this API (not `//host`) or to an `http` or `https` URL on `publications.europa.eu` without user info, and never to a target with a backslash or a control character; a reference that a method resolves to anywhere else gets the same *not a valid or supported reference* answer as one that no method resolves. So does a malformed Juriconnect reference (see [Reference Resolution](../features/reference-resolution.md#juriconnect)).

**Supported reference types:** See [Reference Resolution](../features/reference-resolution.md).

---

## /mcp/

`serve.py` builds a **Model Context Protocol** server from the API's routes with FastMCP (`FastMCP.from_fastapi(app=app, name="CPRMV")`) after every route is registered, and mounts it on the API at `/mcp`. The endpoint is `/mcp/` (streamable HTTP): a request to `/mcp` is redirected, to an `http://` address ([open-regels/cprmv#2](https://github.com/open-regels/cprmv/issues/2)). On 24 November a `GET /mcp/` answered on all three hosts with the MCP error for a missing session, as the protocol prescribes.

---

## Static: /respec/

Serves the CPRMV specification as a static ReSpec HTML site, with one folder per version (`/respec/0.4.0/` … `/respec/0.4.4/`); `/respec/` itself opens 0.4.4. From 0.4.1 on, each version folder also holds a PDF (`cprmv.pdf`). Navigate to `/respec/` in a browser.
