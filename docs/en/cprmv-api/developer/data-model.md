---
component: CPRMV
---

# Data Model

The CPRMV API produces and consumes data conforming to the CPRMV vocabulary (`rdf/0.4.4/cprmv.ttl`), validated by the SHACL shapes in `rdf/0.4.4/cprmv.shacl.ttl`. The `rdf/` folder keeps one subfolder per version (`0.4.0/` … `0.4.4/`). The API's version, `version` in `serve_api/pyproject.toml`, names the folder `make methods` copies from and the version in every namespace below.

---

## Namespace

```
https://standaarden.open-regels.nl/standards/cprmv/0.4.4#
```

Prefix: `cprmv:`

---

## Core classes

Cardinalities are those of the SHACL shapes.

### cprmv:RuleSet

A bundle of rules that is the output of a deliberation in a public service's delivery. Subclass of `frbr:Endeavour` (FRBR Core, `http://purl.org/vocab/frbr/core#Endeavour`) — so a Work, Expression, Manifestation or Item —, `cv:Output` and `prov:Bundle`; not an `eli:LegalResource`. A RuleSet, being a `cv:Output`, is `cprmv:is_part_of` a `dcat:Dataset`.

| Property | Type | Cardinality | Notes |
|---|---|---|---|
| `cprmv:id` | `xsd:string` or `rdf:langString` | 1..* | Identifier |
| `cprmv:validFrom` | `xsd:date` | 1..1 | |
| `cprmv:validUntil` | `xsd:date` | 0..1 | |
| `cprmv:publishedOn` | `xsd:date` | 0..1 | |
| `cprmv:isOutputOf` | `cpsv:PublicService` | 1..* | Links to the service that produced this rule set |
| `cprmv:hasMethod` | `cprmv:RuleMethod` | 1..* | |
| `cprmv:hasPart` | `rdf:List` of `cprmv:Rule` | 1..* items | Range `rdf:List`; `cprmv:hasPartShape` checks that every item is a `cprmv:Rule` |
| `cprmv:isBasedOn` | `cprmv:RuleSet` or `frbr:Item` | 0..* | Subproperty of `frbr:relatedEndeavour` and `prov:wasDerivedFrom`; the `frbr:Item` is the file the rule set was published as |
| `cprmv:comment` | `xsd:string` or `rdf:langString` | 0..* | |

!!! note "Source provenance"
    A RuleSet from `/rules` does not name its source with `prov:wasDerivedFrom`: the
    original publication is available from `/raw` with the same rule set id, and its
    source URL follows from the method's configuration. The API no longer hands the
    stylesheets a `puburl`. Two exceptions: a RuleSet read from JSON (IOU Norms, ROO)
    points at the publication URL with `cprmv:isBasedOn`, typed `frbr:Item` in RDF, and the STTR stylesheet (DSO)
    still writes a `prov:wasDerivedFrom`, which, left without a URL, resolves to its
    base address `https://cprmv.open-regels.nl/0.4.4/methods/dso/`.

### cprmv:Analysis

Subclass of `cprmv:RuleSet`. A rule set produced by following an analysis method (e.g. Wetsanalyse/JAS).

### cprmv:DecisionModel

Subclass of `cprmv:RuleSet`. A rule set produced by following a formalisation method (e.g. DMN 1.3).

| Property | Type | Cardinality |
|---|---|---|
| `cprmv:hasAnalysis` | `cprmv:Analysis` | 0..* |

### cprmv:Rule

An individual rule within a rule set. Subclass of `prov:Entity`.

| Property | Type | Cardinality | Notes |
|---|---|---|---|
| `cprmv:id` | literal (lang-tagged in API output) | 1..* | Used for path navigation |
| `cprmv:definition` | literal | 0..1 | Natural language definition |
| `cprmv:postDefinition` | literal | 0..1 | |
| `cprmv:sourcequote` | `xsd:string` or `rdf:langString` | 0..* | |
| `cprmv:comment` | `xsd:string` or `rdf:langString` | 0..* | |
| `cprmv:isBasedOn` | `cprmv:Rule` | 0..* | |
| `cprmv:hasPart` | `rdf:List` of `cprmv:Rule` | 0..* | Sub-rules |

### cprmv:Parameter

Subclass of `cprmv:Rule`. A rule that represents a parameter value (e.g. income limit, threshold percentage).

### Other classes

`cprmv:Explanation`, `cprmv:Decision` and `cprmv:Case` are subclasses of `cprmv:Rule`; `cprmv:TestCase` is a subclass of `cprmv:Case`; `cprmv:TestSet` is a subclass of `cprmv:RuleSet`. The API does not produce them.

---

## RuleMethod and its kinds

`cprmv:RuleMethod` is the one class of rule methods, a subclass of `cprmv:Method`. `cprmv:Method` is one of three **instruments**: `cprmv:Instrument` — something used in relation to rules — has the subclasses `cprmv:Standard`, `cprmv:Tool` and `cprmv:Method`.

The kinds of rule method are not classes but SKOS concepts in the concept scheme `cprmv:MethodKinds`. A method states its kind or kinds with `cprmv:methodKind` (domain `cprmv:RuleMethod`, range `skos:Concept`); a method can have more than one.

| Kind | Broader kind | Refines from | Refines towards |
|---|---|---|---|
| `cprmv:AnalysisMethod` | — | Natural, Semantic, Ontologic | Natural, Semantic, Ontologic |
| `cprmv:FormalisationMethod` | — | Natural, Semantic, Ontologic, Logic | Logic, Operable |
| `cprmv:SerialisationMethod` | — | — | — |
| `cprmv:CodificationMethod` | — | Natural, Semantic, Ontologic, Logic | Operable |
| `cprmv:ExecutionMethod` | — | Natural, Logic, Operable | Operable |
| `cprmv:ExplanationMethod` | — | Natural, Semantic, Ontologic, Logic, Operable | Operable |
| `cprmv:TestMethod` | — | Operable | Support |
| `cprmv:PublicationMethod` | — | Natural, Semantic, Ontologic, Logic, Operable | Operable |
| `cprmv:ReferenceMethod` | `cprmv:PublicationMethod` | — | — |
| `cprmv:OrganisationRegister` | `cprmv:PublicationMethod` | — | — |
| `cprmv:ServiceRegister` | `cprmv:PublicationMethod` | — | — |

The eight kinds without a broader kind are the top concepts of the scheme; the other three are narrower than `cprmv:PublicationMethod` (`skos:broader`). The last two columns are the echelons (see below) a kind states with `cprmv:refinesFrom` and `cprmv:refinesTowards`.

The concrete methods are defined in `rdf/0.4.4/methods/<module>/method.ttl`, grouped into method modules (`cprmvmethods:module`, listing its methods with `cprmvmethods:hasMethods`), each method with a `cprmv:id` equal to its local name. A method is `a cprmv:RuleMethod` and can also be `a` another method node, whose settings and kinds it inherits: `cprmvmethods:bwb` states `cprmv:AnalysisMethod` and is `a cprmv-serve:core-xml`, which states `cprmv:SerialisationMethod`. The API counts a method's kinds through those method nodes and along `skos:broader` (`serve_api/src/utils/method_kinds.py`). The API loads only the methods that have a Python module (see [Architecture](architecture.md#method-plugins)).

Every method states where it is deemed applicable with `dct:spatial`, an IRI: the Netherlands (`http://publications.europa.eu/resource/authority/country/NLD`), the European Union (`…/country/EUR`) or the whole world (`http://sws.geonames.org/6295630/`). Unlike its settings, a method does not inherit `dct:spatial` from the method nodes it is `a`.

---

## Echelons

The echelons categorise rule sets in the context of service delivery. They are SKOS concepts in the concept scheme `cprmv:Echelons`, all top concepts: `cprmv:NaturalEchelon`, `cprmv:SemanticEchelon`, `cprmv:OntologicEchelon`, `cprmv:LogicEchelon`, `cprmv:OperableEchelon` and `cprmv:SupportEchelon`. There is no echelon class.

`cprmv:refinesFrom` and `cprmv:refinesTowards` (domain a `cprmv:RuleMethod` or a `skos:Concept`, range `skos:Concept`) name an echelon. Stated on a kind, they are the echelons methods of that kind can refine rule sets from and towards, as in the table above; a `cprmv:TestMethod`, for example, refines from `cprmv:OperableEchelon` towards `cprmv:SupportEchelon`. Stated on a method, they are the echelons that method refines between. No method definition in `rdf/0.4.4/methods/` states them.

---

## Registers and catalogs

| Class | Subclass of | Notes |
|---|---|---|
| `cprmv:OrganisationCatalog` | `cprmv:RuleSet` | Its `cprmv:hasMethod` must have the `cprmv:methodKind` `cprmv:OrganisationRegister` |
| `cprmv:AcknowledgedOrganisation` | `cprmv:Rule` | `cprmv:acknowledges` at least one `cv:PublicOrganisation` |
| `cprmv:ServiceCatalog` | `cprmv:RuleSet` | Its `cprmv:hasMethod` must have the `cprmv:methodKind` `cprmv:ServiceRegister` |
| `cprmv:AcknowledgedService` | `cprmv:Rule` | `cprmv:acknowledges` at least one `cpsv:PublicService` |

---

## RDF list structure for hasPart

`cprmv:hasPart` has the range `rdf:List` and uses standard RDF lists (`rdf:first` / `rdf:rest` / `rdf:nil`). The Python traversal in `get_rule` and `get_first_rule_by_Id_path_split_from_rule_as_root` walks these lists explicitly. The SHACL shape follows the same structure with a sequence path, `( cprmv:hasPart [ sh:zeroOrMorePath rdf:rest ] rdf:first )`, so every list item is checked to be a `cprmv:Rule` without a recursive list shape.

---

## Methods namespace

The methods registry uses four namespaces:

| Prefix | Namespace | Holds |
|---|---|---|
| `cprmvmethods:` | `https://cprmv.open-regels.nl/0.4.4/methods/` | Method definitions, modules and the value lists (`rulemethods`, `publicationmethods`, `referencemethods`, …) |
| `cprmv-serve:` | `https://cprmv.open-regels.nl/0.4.4/serve-api/` | API settings on method nodes, the `core-*` base methods, and the instance terms |
| `core-api:` | `https://cprmv.open-regels.nl/0.4.4/methods/core-api#` | Settings of API sources: `api-base-url`, `api-headers`, `http-method` |
| `frbr-sru:` | `https://cprmv.open-regels.nl/0.4.4/methods/frbr-sru/` | Settings of the FRBR SRU version lookup |

Key properties on method nodes:

| Property | Purpose |
|---|---|
| `cprmv-serve:publication-id-format` | Format of the official publication identifier |
| `cprmv-serve:normalized-id-format` | Normalised format used for parsing incoming ids |
| `cprmv-serve:repository-publication-location-format` | URL template for downloading the publication |
| `cprmv-serve:xslt` | File name of the XSLT in `serve_api/data/` |
| `cprmv-serve:utilizes` | The service or organisation register a method consults (DSO → DSO service register → ROO) |
| `cprmv-serve:reference-format` | Pattern a reference method parses references with |
| `cprmv-serve:key-id-format` | Operaton: the key-based id, `DMN1.3_{key}_{date}_{index}` |
| `cprmv-serve:operaton-engine-rest-url` | Operaton: the engine's REST address, for the decision-definition and deployment lookups |
| `cprmv-serve:filter` | A filter a register accepts on `/organisations` or `/services` when it is asked for by name, with its `cprmv-serve:name` and a `skos:definition` (ROO: `type`, `code`) |
| `cprmv-serve:reference-mapping` | List of key/label pairs for Juriconnect location strings, including `cprmv-serve:reference-mapping-valid-on` (`g`) and `cprmv-serve:reference-mapping-seen-on` (`z`) |
| `frbr-sru:url` | SRU search URL for resolving `latest` versions |
| `frbr-sru:response-from-date-term`, `frbr-sru:response-from-date-term-namespace` | Element in the SRU response holding the valid-from date |
| `frbr-sru:response-publication-location-term`, `frbr-sru:response-publication-location-term-namespace` | Element in the SRU response holding the publication location |

Settings defined on a parent method are copied onto the method that inherits them when the API loads it, so they are defined once per hierarchy.

The instance terms are API terms, not part of the vocabulary. An instance states them in its overlay (`CPRMV_CONFIG_DIR`, see [Architecture](architecture.md#instance-configuration)):

| Term | Purpose |
|---|---|
| `cprmv-serve:instance` | The API instance that serves this knowledge |
| `cprmv-serve:selectsArea` | An area (a value of `dct:spatial`) whose methods the instance supports |
| `cprmv-serve:selectsMethod` | A method the instance supports, whatever its area |
| `cprmv-serve:excludesMethod` | A method the instance does not support, even if selected |
| `cprmv-serve:supports` | Stated by the API for each method it has loaded |

---

## SHACL shapes

`rdf/0.4.4/cprmv.shacl.ttl` uses core SHACL only: no SPARQL constraints, and no shape that refers to itself. It defines node shapes for `cprmv:RuleSet`, `cprmv:DecisionModel`, `cprmv:Rule`, `cprmv:RuleMethod`, the two catalogs, `cprmv:Explanation`, and the test, case and decision classes, plus the property shapes `cprmv:hasPartShape` and the two `cprmv:acknowledges` shapes. They enforce the cardinalities listed above.

For the kinds and echelons there are three shapes instead of one per kind:

- **`cprmv:RuleMethodShape`** requires a `cprmv:id` and at least one `cprmv:methodKind`, and allows a `dct:spatial` that is an IRI; each kind must conform to `cprmv:MethodKindShape`, and each `cprmv:refinesFrom` or `cprmv:refinesTowards` on the method to `cprmv:EchelonShape`.
- **`cprmv:MethodKindShape`**, on every object of `cprmv:methodKind`: the kind, and every kind broader than it (a `skos:broader` path, not recursion), is in `cprmv:MethodKinds` and has a `skos:prefLabel` and a `skos:definition`; the echelons it refines from and towards conform to `cprmv:EchelonShape`.
- **`cprmv:EchelonShape`**, on every object of `cprmv:refinesFrom` and `cprmv:refinesTowards`: the echelon is in `cprmv:Echelons`.

The shapes check that a method's kinds and echelons are concepts in the right scheme. They do not check that a method's own echelons are among those its kinds allow. The catalog shapes require the method of an `cprmv:OrganisationCatalog` or `cprmv:ServiceCatalog` to have the kind `cprmv:OrganisationRegister` or `cprmv:ServiceRegister`.

The RuleSet shape allows `cprmv:isBasedOn` to a `cprmv:RuleSet` or an `frbr:Item` (`sh:or`).

`rdf/0.4.4/test.sh` validates the example data, the invalid examples in `testinvalid.ttl`, every method definition and sample API output for BWB, CVDR, DMN 1.3 and Formex 4 against them with pyshacl, and fails when a run does not give the number of results it expects: none, except six for the invalid examples. CI runs the same validation (`html/test/test_shacl.py`), and validates the API's own output against the shapes in the unit tests (`serve_api/test/unit/test_shacl_output.py`); see [Testing](testing.md#shacl-validation). The method definitions and examples use the kinds and echelons without describing them, so `cprmv.ttl` is passed to them as data. The API output carries the description of its kinds itself and is validated on its own.
