---
component: CPRMV
---

# Architecture

The CPRMV API is a single-process FastAPI application. The application, its endpoints and the rule-path traversal live in `serve_api/src/serve.py`; the version, namespaces and parameter definitions are in `serve_api/src/utils/constants.py`, how a method's kinds are read in `serve_api/src/utils/method_kinds.py`, the status of each error in `utils/errors.py`, paging in `utils/paging.py`, the catalogues of `/organisations` and `/services` in `utils/registers.py`, and the instance overlay in `utils/instance.py`. Everything that is specific to a publication repository, a serialisation or a reference format lives in a method module under `serve_api/methods/`, which `serve.py` loads at startup.

---

## Request lifecycle

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI as FastAPI (serve.py)
    participant KG as Methods KG (rdflib Graph)
    participant Pub as Publication method (plugin)
    participant Repo as Publication repository
    participant XSLT as core_xml (lxml XSLT)

    Client->>FastAPI: GET /rules/{rule_id_path}
    FastAPI->>FastAPI: split rule set ID from path
    FastAPI->>KG: detect_publication(rulesetid)
    KG-->>FastAPI: acknowledged publication methods, in order
    FastAPI->>Pub: interpret_publication_id(rulesetid)

    alt index == 'latest'
        Pub->>Repo: SRU search (frbr_sru)
        Repo-->>Pub: valid-from date + index
    end

    Pub-->>FastAPI: publication (id parts, method module)
    FastAPI->>Pub: get_cprmv_rule_set_from_publication(g, publication)
    Pub->>Repo: download publication (core_web)
    Repo-->>Pub: publication XML (temp file)
    Pub->>XSLT: transform XML → CPRMV Turtle
    XSLT-->>FastAPI: Turtle parsed into rdflib Graph
    FastAPI->>FastAPI: find_rule_by_id_path(graph, path)
    FastAPI->>FastAPI: page_the_parts(graph, rule, page)
    FastAPI->>FastAPI: get_rule(graph, rule) or CBD serialisation
    FastAPI-->>Client: response (cprmv-json or RDF)
```

---

## Startup

When `serve.py` is imported it:

1. Builds an SSL context that adds the bundled certSIGN Web CA intermediate (`certs/certsign-webca.crt`) to the default trust store, and stores it as `app.SSL_CONTEXT`. `repository.officiele-overheidspublicaties.nl` leaves this intermediate out of its TLS handshake, so without it every download from that repository fails certificate verification.
2. Sets the Dutch locale (see [Locale](#locale)).
3. Creates the FastAPI `app`, whose lifespan also starts the MCP app once it exists (see [MCP](#mcp)). Its version is `VERSION` from `constants.py`, which reads `version` from `serve_api/pyproject.toml` (`0.4.4`) and refuses to start unless it is `MAJOR.MINOR.PATCH`. The image copies `pyproject.toml` next to `src/` for this. The `cprmv:`, `cprmvmethods:`, `cprmv-serve:` and `core-api:` namespaces are built from the same version.
4. Loads the frozen method knowledge of earlier versions (`load_frozen_methods`): every folder in `./data/` named `MAJOR.MINOR.PATCH`, other than the API's own version, is parsed into a graph of its own from its `cprmvmethods.ttl` and `cprmv.ttl`. Today that is `data/0.4.3/`. `/{version}/methods/{method_name}` answers from these graphs (see [API Endpoints](../reference/api-endpoints.md#get-versionmethodsmethod_name)).
5. Adds `CORSMiddleware`: any origin may read the API with `GET` and `HEAD`, without credentials, and `Content-Disposition` is exposed to the caller (see [API Endpoints](../reference/api-endpoints.md)).
6. Registers a middleware that keeps each request's headers in a context variable (`app.current_request_headers`). `/rules`, `/raw` and `/services` add the caller's `x-api-key` to it, so a method can pass the key on to its source; `/ref` does not use it.
7. Calls `configure(CPRMV_CONFIG_DIR)`: it parses `./data/cprmvmethods.ttl` into a new graph and merges `./data/cprmv.ttl` into it, giving `app.cprmvsettings["CPRMVMETHODS_KG"]`, the methods knowledge graph used at request time; applies the instance overlay when the environment variable `CPRMV_CONFIG_DIR` names a folder (see [Instance configuration](#instance-configuration)); calls `load_methods()` with the methods the instance supports and stores the instances in `app.cprmvmethods`; and states `cprmv-serve:instance cprmv-serve:supports` for each loaded method. It then prints a warning for each loaded method whose Python class stands for a kind (`PublicationMethod`, `ReferenceMethod`, `SerialisationMethod`, `OrganisationRegister`, `ServiceRegister`) that the method lacks in the knowledge graph (`unmatched_method_kinds`). The warning does not stop the start.
8. Builds the MCP server and mounts it at `/mcp` — last, after every route (see [MCP](#mcp)).

---

## Method plugins

`load_methods()` imports every `*.py` file in the `methods/` directory next to `src/` (skipping `__init__.py`). It adds both `src/` and `methods/` to `sys.path`, so method modules import each other by plain name (`from core_web import core_web`).

In each module it considers every class whose name starts or ends with the module name, and asks `get_method_config(name)` for its configuration. `get_method_config`:

1. Walks the list that `cprmvmethods:rulemethods` holds under `cprmv:acknowledged`.
2. Compares each method's `cprmv:id`, with `.` and `-` replaced by `_`, to the class name — `operaton.open-regels.nl` in RDF becomes `operaton_open_regels_nl` in Python.
3. On a match, copies the predicate-objects of the method's parent RDF types (except `rdf:type`, `dct:spatial` and `cprmv:` predicates, so not `cprmv:methodKind`: where a method applies is its own) onto the method node, following the type hierarchy upwards (bounded at ten), so a method's code reads its inherited settings from its own node.

A method's kinds are not copied but counted when needed: `method_kinds` in `utils/method_kinds.py` collects the `cprmv:methodKind` of the method and of every method node it is `a`, level by level, and adds every kind broader than those along `skos:broader`. `has_method_kind` asks whether a method has a kind.

A class with an acknowledged configuration is instantiated as `cls(app, config)`, where `config` is the method's node in the knowledge graph. A class without one is skipped silently. If the `methods/` directory is absent, the glob finds nothing and the API starts with no methods at all — `/` still answers, but no publication or reference can be resolved.

The Python classes mirror the RDF method hierarchy, in a class hierarchy of their own; where a class named after a kind and the method's kinds in the knowledge graph disagree, the start-up warning above says so:

| Module | Class | Inherits from | Role |
|---|---|---|---|
| `RuleMethod.py` | `RuleMethod` | — | Holds `app` and the method's `config` node |
| `PublicationMethod.py` | `PublicationMethod` | `RuleMethod` | Id normalisation, `interpret_publication_id`, `find_publication_version_valid_on_date`, `get_raw_publication`; reads `cprmv-serve:utilizes` to find the register it consults, a service register or an organisation register by the register's `cprmv:methodKind` |
| `Register.py` | `Register` | — | The interface `/organisations` and `/services` read a register through: `find` (a page of catalogue entries and the total), `count`, `describe` (more about one entry, for `id=`), `register_id` and `declared_filters` (`cprmv-serve:filter`) |
| `OrganisationRegister.py`, `ServiceRegister.py` | `OrganisationRegister`, `ServiceRegister` | `Register` | Base classes for registers of organisations and of services |
| `ReferenceMethod.py` | `ReferenceMethod` | `RuleMethod` | `parse_reference` (against `cprmv-serve:reference-format`), `transform_reference` |
| `SerialisationMethod.py` | `SerialisationMethod` | `RuleMethod` | `get_cprmv_rule_set_from_raw_publication` |
| `core_web.py` | `core_web` | `PublicationMethod` | Downloads the publication from `cprmv-serve:repository-publication-location-format`; the HTTP method and headers can be overridden |
| `core_api.py` | `core_api` | `core_web` | HTTP method and headers from the `core-api:` settings; passes the caller's `x-api-key` on where configured |
| `core_xml.py` | `core_xml` | `SerialisationMethod` | Runs the XSLT named in `cprmv-serve:xslt` from `./data/`, with file and network access disabled |
| `core_json.py` | `core_json` | `SerialisationMethod` | Turns JSON into a RuleSet, one `cprmv:Rule` per key |
| `frbr_sru.py` | `frbr_sru` | `core_web` | Finds the version in force on a date through an SRU service (`frbr-sru:` settings) |
| `bwb.py`, `cvdr.py`, `fmx4.py`, `dmn13.py` | `bwb`, `cvdr`, `fmx4`, `dmn13` | `core_xml` | One XSLT each |
| `sttr.py` | `sttr` | `dmn13` | STTR (DSO), with `sttr2cprmv.xsl` |
| `repository_overheid_nl.py` | `repository_overheid_nl_bwb`, `repository_overheid_nl_cvdr` | `frbr_sru` + `bwb` / `cvdr` | BWB and CVDR on repository.overheid.nl |
| `eucellar.py` | `eucellar_fmx4` | `core_web` + `fmx4` | Formex 4 from EU CELLAR |
| `operaton.py` | `operaton` | `core_web` + `dmn13` | A decision by key, date and version, looked up through the engine's `decision-definition` and `deployment` API (`cprmv-serve:operaton-engine-rest-url`); or a DMN file by deployment and resource id, recognised by its two UUIDs |
| `iou.py` | `iou_operaton`, `iou_norms` | `operaton`; `core_web` + `core_json` | Operaton and the Norms API in an IOU environment |
| `open_regels_nl.py` | `operaton_open_regels_nl`, `norms_backend_linkeddata_open_regels_nl` | `iou_operaton`, `iou_norms` | The IOU showcase at open-regels.nl |
| `roo.py` | `roo`, `roo_uri`, `roo_catalogus` | `OrganisationRegister` + `core_api` + `core_json` | Register van Overheidsorganisaties; `roo_catalogus` is the organisation register behind `/organisations` (`find`, `describe`) and names each organisation by its TOOI URI |
| `dso.py` | `dso`; `dso_service_register` | `core_api` + `sttr`; `ServiceRegister` + `core_api` + `core_json` | DSO decision models, and the DSO as the service register behind `/services` (`find`) |
| `cprmvapi.py` | `cprmvapi` | `ReferenceMethod` | The API's own `/rules` URLs |
| `juriconnect.py` | `juriconnect` | `ReferenceMethod` | Juriconnect 1.3 and 1.31 |
| `eli.py` | `elifmx4`, `elinl` | `ReferenceMethod` | ELI to Formex 4 on EU CELLAR; ELI on Dutch publications |

`METHODS.md` in the repository describes how to add a method: an RDF definition in `rdf/0.4.4/methods/<module>/method.ttl`, a Python module in `serve_api/methods/`, and `make methods` to regenerate `serve_api/data/` (see [Local Development](local-development.md#data-files)).

---

## Instance configuration

The catalog in `serve_api/data/`, generated from `rdf/<version>/`, is the standard. An instance may be given a folder of Turtle files, named by `CPRMV_CONFIG_DIR`, which `read_overlay` in `utils/instance.py` reads after the catalog:

- for each subject and property the overlay states, its values replace the catalog's;
- a subject with a `cprmv:id` the catalog lacks is a method of the instance's own;
- `cprmv-serve:instance` selects what the instance supports: by area (`cprmv-serve:selectsArea`, matched against a method's own `dct:spatial`), by name (`cprmv-serve:selectsMethod`), less `cprmv-serve:excludesMethod`.

`supported_methods` adds the instance's own methods and the API's core methods (the `cprmv-serve:` namespace, which have no area), and then every method a supported one needs: the methods it is `a` and the methods it `cprmv-serve:utilizes`, even an excluded one, with a warning. Without a selection the instance supports every method. A method that is not supported is not loaded, but stays in the catalog the instance serves. Neither tier sets `CPRMV_CONFIG_DIR`, so both support every method.

---

## Errors

`utils/errors.py` names the errors answered with a status other than `200`; the body of an error answer is what it was before. `ApiError` carries `http_status` (500), and its subclasses set it: `BadRequest` 400, `CannotAnswer` (a `BadRequest`: a register that cannot answer this request), `NotFound` 404, `MissingApiKey` 401, `SourceFailed` 502. `http_status_of` reads the status from the error: its `http_status`, else 504 for a timeout, 502 for any other failure to reach the source or an error status from it, and 500 for the rest.

The method modules import the file as `utils.errors` and `serve.py` as `.utils.errors`, so each class can exist twice. The status is therefore read from the attribute, never from the class, and a `CannotAnswer` is recognised by `is_cannot_answer`.

---

## Catalogues

`/organisations` and `/services` read the registers the instance supports through their method modules; the core knows no register. `registers_of_kind` (`serve.py`) lists the loaded methods of kind `cprmv:OrganisationRegister` or `cprmv:ServiceRegister` that have a `find`, in the order the method data acknowledges them. `answer_catalogue` reads the requested page from them with `read_catalogue` (`utils/registers.py`) and writes it as `cprmv-json` (`catalogue_json`) or as RDF (`catalogue_rdf`, a Hydra collection of one catalog per register). A register that raises `CannotAnswer` is left out of an aggregated answer and listed under `skipped`, or answered with `400` when it was the register asked for. For one entry (`id=`) the register's `describe` adds what it knows beyond the generic fields (see [API Endpoints](../reference/api-endpoints.md)).

---

## Publication detection

`get_rules` takes the rule set id from the rule id path (everything before the first delimiter) and calls `detect_publication(rulesetid)`. That walks the methods acknowledged under `cprmvmethods:publicationmethods`, in list order, and asks each loaded one to `interpret_publication_id`:

1. **Normalise.** `PublicationMethod.normalize_ruleset_id` appends `_now_latest` to an id without `_`, and turns a two-part id `X_{index}` into `X_na_{index}`.
2. **Match.** The normalised id is parsed against the method's `cprmv-serve:normalized-id-format`. Both that and `cprmv-serve:publication-id-format` must be configured.
3. **Resolve `latest`.** If the index is `latest`, the valid-on date is the id's date when it is an ISO date, otherwise today. The method's `find_publication_version_valid_on_date` returns the date and index of the version in force; `frbr_sru` asks the SRU service for it, the default implementation returns the valid-on date with index 1. The official id is then rebuilt from `publication-id-format`.
4. **Hook.** `interpret_publication` lets a method add id parts — `operaton` adds `deploymentid` and `resourceid`. `operaton` also overrides `interpret_publication_id`: an id that is not of the deployment form is read as a decision key and looked up in the engine.

The first method that returns a publication wins. `load_rule_set` then calls the method's `get_cprmv_rule_set_from_publication`, which fetches the raw publication into a temporary file, transforms it into the graph and deletes the file. Parse errors mentioning an unbound prefix are logged and ignored. The rule set id in the path is replaced by the resolved official id before traversal.

`/raw` follows the same detection, then returns the file from the method's `get_raw_publication` instead of transforming it.

---

## Reference resolution

`/ref` calls `detect_cprmv_serve_reference_method_and_transform(reference)`, which walks the methods acknowledged under `cprmvmethods:referencemethods` and takes the first non-empty `transform_reference` result:

- **`cprmvapi`** uses the default: parse against `{baseuri}/rules/{path}` and return `/rules/` plus the path with `/` replaced by `, `.
- **`juriconnect`** parses `jci1.{subversion}:c:BWB{bwbid}&{locatie-string}`, accepts subversion `3` or `31` and an 8-character id after `BWB`. Each `key=value` pair in the location string is mapped through `cprmv-serve:reference-mapping`: the valid-on key (`g`) sets the date, the seen-on key (`z`) sets the version index, and the remaining keys become path segments. The rule set id is formatted with the `normalized-id-format` of `repository-overheid-nl-bwb`; the date defaults to today and the index to `latest`. So `…&z=2025-07-01&g=2025-07-01` yields `BWBR0015703_2025-07-01_2025-07-01`.
- **`elifmx4`** returns `None` without a query unless the reference matches `ELI_REFERENCE` (`http://data.europa.eu/eli/[A-Za-z0-9._/-]+`) in full and its reference format: the reference goes into the SPARQL query as a literal, and the query is percent-encoded once, so escaping would not help. For a match it queries the EU CELLAR SPARQL endpoint and returns the first item URL.

`/ref` redirects to that result only when `is_safe_redirect` allows it: a path on this API (not `//host`) or an `http` or `https` URL on a host in `SAFE_REDIRECT_HOSTS` (`publications.europa.eu`) without user info, with no backslash or control character. Otherwise, as for an unrecognised reference, it answers *not a valid or supported reference*. The redirect carries no request headers.

---

## Rule graph traversal

`find_rule_by_id_path` splits the path by the delimiter and pops the first segment to find root rule nodes via `g.subjects(CPRMV.id, Literal(firstid, lang="nl"))`. It then calls the recursive `get_first_rule_by_Id_path_split_from_rule_as_root`, which:

1. Iterates the `cprmv:hasPart` RDF list of the current rule.
2. Strips non-alphanumeric characters from both the path segment and `g.value(rule, CPRMV.id)`.
3. On match, recurses with the remaining path.
4. If no direct match at this level, still recurses into sub-rules (depth-first skip — intermediate IDs can be omitted).

When the rule found is not the root, the root's `cprmv:hasPart` is replaced by a one-item list holding that rule, so the response is always the rule set with only the matched branch. `find_rule_by_id_path` returns the root and the rule the path ends at; a path that names no rule is answered with `404`.

`page_the_parts` (`utils/paging.py`) then counts the parts of that rule and, when `page` or `page_size` is given, keeps only the parts of the page asked for, in the order the method built them; a page past the last is answered with `404`, naming the total and the last page. The total and the links to the first, previous, next and last page go into the answer (fields in `cprmv-json`, Hydra in RDF) and into a `Link` header (see [Output Formats](../features/output-formats.md)).

For `cprmv-json`, `get_rule(g, rule)` recursively collects all predicate-object pairs for a rule node; for `cprmv:hasPart` it walks the RDF list and builds a nested dict keyed by `cprmv:id`. For other values the API recursively collects the object's own triples too (`cbd_cprmv_json`), so an object such as `cprmv:isOutputOf` arrives as a nested service object. For RDF formats, the response is the root's triples, following blank nodes (`iterative_cbd`), to which the API adds `rdf:type cprmv:RuleMethod` and the method's type and `cprmv:id` triples from the methods knowledge graph, a `cprmv:methodKind` for each kind the method has (`named_method_kinds`: less a kind that is only broader than another it names), and the SKOS description of those kinds and their broader kinds (`describe_method_kinds`), so the output satisfies the RuleSet, RuleMethod and method-kind SHACL shapes without `cprmv.ttl` (see [Output Formats](../features/output-formats.md#rdf-formats)).

---

## MCP

`serve.py` builds the MCP server last, at the end of the module: `FastMCP.from_fastapi(app=app, name="CPRMV")` after every route, served by `mcp.http_app(path="/")` and mounted on `app` at `/mcp`. `app`'s lifespan enters the MCP app's lifespan. The image serves `app` (`fastapi run src/serve.py`), so the MCP endpoint is `/mcp/` on every host; it answered on all three on 24 November 2026. A request to `/mcp` is redirected to `/mcp/`, with an `http://` scheme ([open-regels/cprmv#2](https://github.com/open-regels/cprmv/issues/2)).

---

## Static files

The `/respec` path is served as a static file directory mounted from `serve_api/respec/`, which holds the ReSpec HTML of the current version and versioned folders (`0.4.0/` … `0.4.4/`), from `0.4.1/` on each with a PDF (`cprmv.pdf`). `sh scripts/build-spec.sh` writes the current version's folder and the top level; the folders of earlier versions are never written (see [Local Development](local-development.md#the-respec-specification)). The Docker image includes the folder at build time.

---

## Locale

The Dockerfile installs the `nl_NL.UTF-8` locale and sets `LANG`, `LANGUAGE` and `LC_ALL` to it. `serve.py` sets `nl_NL.UTF-8` at startup, falls back to `nl_NL`, and otherwise prints a warning and keeps the system default. Whether the locale affects the `parse` module at all is an open TODO in the source.
