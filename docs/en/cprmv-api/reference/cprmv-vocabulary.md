---
component: CPRMV
---

# CPRMV Vocabulary Reference

The CPRMV vocabulary is defined in `rdf/0.4.4/cprmv.ttl`, with SHACL shapes in `rdf/0.4.4/cprmv.shacl.ttl`, and published as the CPRMV specification at [cprmv.open-regels.nl/respec/](https://cprmv.open-regels.nl/respec/). This page provides a compact reference of the classes and properties relevant to the API's output.

**Vocabulary namespace:** `https://standaarden.open-regels.nl/standards/cprmv/0.4.4#`  
**Prefix:** `cprmv:`  
**Version:** 0.4.4  

Related namespaces used by the API: `cprmvmethods:` = `https://cprmv.open-regels.nl/0.4.4/methods/` (method definitions), `cprmv-serve:` = `https://cprmv.open-regels.nl/0.4.4/serve-api/` (API configuration properties) and `core-api:` = `https://cprmv.open-regels.nl/0.4.4/methods/core-api#` (settings of API sources). The version in each is the API's version, `version` in `serve_api/pyproject.toml`.

The API loads the vocabulary from `serve_api/data/cprmv.ttl`, a copy `make methods` takes of `rdf/0.4.4/cprmv.ttl`; `/methods` serves it.

---

## Classes

| Class                       | Subclass of                      | Description                                          |
| --------------------------- | -------------------------------- | ---------------------------------------------------- |
| `cprmv:RuleSet`             | `frbr:Endeavour`, `cv:Output`, `prov:Bundle` | A bundle of rules agreed on as the output of a deliberation in a public service's delivery. As an FRBR Endeavour it can be a Work, an Expression, a Manifestation or an Item. A RuleSet is **not** an `eli:LegalResource` — a formalisation (e.g. business rules) is not in itself a legal resource. |
| `cprmv:Analysis`            | `cprmv:RuleSet`                  | Rule set produced by an analysis method              |
| `cprmv:DecisionModel`       | `cprmv:RuleSet`                  | Rule set produced by a formalisation method          |
| `cprmv:TestSet`             | `cprmv:RuleSet`                  | Rule set of test cases defined following a test method |
| `cprmv:OrganisationCatalog` | `cprmv:RuleSet`                  | Catalog of officially acknowledged organisations that produce rule sets |
| `cprmv:ServiceCatalog`      | `cprmv:RuleSet`                  | Catalog of officially acknowledged public services in which rule sets are produced |
| `cprmv:Rule`                | `prov:Entity`                    | A part of a specification agreed on as the output of a deliberation; an individual rule within a rule set |
| `cprmv:Parameter`           | `cprmv:Rule`                     | A rule representing a parameter value                |
| `cprmv:AcknowledgedOrganisation` | `cprmv:Rule`                | The official acknowledgement of a `cv:PublicOrganisation` |
| `cprmv:AcknowledgedService` | `cprmv:Rule`                     | The official acknowledgement of a `cpsv:PublicService` |
| `cprmv:Explanation`         | `cprmv:Rule`                     | Explains a rule set or rule                          |
| `cprmv:Decision`            | `cprmv:Rule`                     | A rule defined following an execution method         |
| `cprmv:Case`                | `cprmv:Rule`                     | A list of decisions defined following an execution method |
| `cprmv:TestCase`            | `cprmv:Case`                     | A case defined for and following a test method       |
| `cprmv:Instrument`          | —                                | Something used in relation to rules: a method, standard or tool |
| `cprmv:Standard`            | `cprmv:Instrument`               | A standard used in relation to rules                 |
| `cprmv:Tool`                | `cprmv:Instrument`               | A tool used in relation to rules                     |
| `cprmv:Method`              | `cprmv:Instrument`               | A method used in relation to rules                   |
| `cprmv:RuleMethod`          | `cprmv:Method`                   | A rule method; its kinds are concepts, see [Method kinds](#method-kinds) |

The kinds of rule method and the echelons are not classes but SKOS concepts, in the concept schemes `cprmv:MethodKinds` and `cprmv:Echelons`; see [Concept schemes](#concept-schemes).

`frbr:` is FRBR Core, `http://purl.org/vocab/frbr/core#`: `frbr:Endeavour` is `http://purl.org/vocab/frbr/core#Endeavour`. `cprmv:Method` is labelled "Method".

---

## Properties

### On cprmv:RuleSet and cprmv:Rule

| Property          | Domain                                              | Range                          | Description                                               |
| ----------------- | --------------------------------------------------- | ------------------------------ | --------------------------------------------------------- |
| `cprmv:id`        | `cprmv:Rule` ∪ `cprmv:RuleSet` ∪ `cprmv:RuleMethod` | literal                        | Unique identifier (lang-tagged, used for path navigation) |
| `cprmv:hasPart`   | `cprmv:RuleSet` ∪ `cprmv:Rule`                      | `rdf:List`, whose members `cprmv:hasPartShape` requires to be `cprmv:Rule` | Ordered list of contained rules |
| `cprmv:isBasedOn` | `cprmv:RuleSet` ∪ `cprmv:Rule`                      | `cprmv:RuleSet` ∪ `cprmv:Rule`; for a RuleSet the shapes also accept the `frbr:Item` it was published as | Subproperty of `frbr:relatedEndeavour` and `prov:wasDerivedFrom` |
| `cprmv:comment`   | `cprmv:Rule` ∪ `cprmv:RuleSet` ∪ `cprmv:RuleMethod` | `xsd:string` or `rdf:langString` (SHACL) |                                                 |

### On cprmv:RuleSet only

| Property            | Range                | Description                       |
| ------------------- | -------------------- | --------------------------------- |
| `cprmv:validFrom`   | `xsd:date`           |                                   |
| `cprmv:validUntil`  | `xsd:date`           |                                   |
| `cprmv:publishedOn` | `xsd:date`           |                                   |
| `cprmv:isOutputOf`  | `cpsv:PublicService` | Inverse of `schema:serviceOutput` |
| `cprmv:hasMethod`   | `cprmv:RuleMethod`   |                                   |

### On cprmv:Rule only

| Property               | Range        | Description                      |
| ---------------------- | ------------ | -------------------------------- |
| `cprmv:definition`     | literal      | Natural language definition text |
| `cprmv:postDefinition` | literal      | Continuation of definition       |
| `cprmv:sourcequote`    | `xsd:string` or `rdf:langString` (SHACL) | Replicates (part of) the definition of the rule being extended |

### On cprmv:DecisionModel

| Property            | Range            | Description                      |
| ------------------- | ---------------- | -------------------------------- |
| `cprmv:hasAnalysis` | `cprmv:Analysis` | Subproperty of `cprmv:isBasedOn` |

### On cprmv:Explanation

| Property         | Range                          | Description                      |
| ---------------- | ------------------------------ | -------------------------------- |
| `cprmv:explains` | `cprmv:Rule` ∪ `cprmv:RuleSet` | The rule or rule set explained   |

### On cprmv:AcknowledgedOrganisation and cprmv:AcknowledgedService

| Property             | Range (SHACL)                                   | Description |
| -------------------- | ----------------------------------------------- | ----------- |
| `cprmv:acknowledges` | `cv:PublicOrganisation` / `cpsv:PublicService`  | The organisation or service the rule acknowledges |

### On cprmv:RuleMethod and the method kinds

| Property               | Domain                               | Range          | Description                                     |
| ---------------------- | ------------------------------------ | -------------- | ----------------------------------------------- |
| `cprmv:methodKind`     | `cprmv:RuleMethod`                   | `skos:Concept` | A kind of the method: a concept in `cprmv:MethodKinds`. A method can have more than one, and has the kinds broader than its own as well |
| `cprmv:refinesTowards` | `cprmv:RuleMethod` ∪ `skos:Concept`  | `skos:Concept` | An echelon (a concept in `cprmv:Echelons`). On a method: the echelon it refines rule sets towards. On a kind: an echelon methods of that kind can refine rule sets towards |
| `cprmv:refinesFrom`    | `cprmv:RuleMethod` ∪ `skos:Concept`  | `skos:Concept` | The same, for the echelon rule sets are refined from |

### Where a method applies

Every method in the method definitions states the area it is applicable in with `dct:spatial`, an IRI: `http://publications.europa.eu/resource/authority/country/NLD` (the Netherlands), `…/country/FRA` (France, for Legifrance), `…/country/EUR` (the European Union) or `http://sws.geonames.org/6295630/` (the Earth). The area is the method's own: the API does not copy it onto the methods built on it (`get_method_config` skips it). An instance can select the methods it supports by area; see [Architecture](../developer/architecture.md#instance-configuration).

---

## Concept schemes

### Method kinds

`cprmv:MethodKinds` holds the general kinds of `cprmv:RuleMethod`. Each kind is a `skos:Concept` with a `skos:prefLabel` and a `skos:definition`; the concrete methods are in the CPRMV methods vocabulary (`cprmvmethods:`).

| Kind                         | Broader                   | Refines from                                  | Refines towards              | Description |
| ---------------------------- | ------------------------- | --------------------------------------------- | ---------------------------- | ----------- |
| `cprmv:AnalysisMethod`       | —                         | Natural, Semantic, Ontologic                  | Natural, Semantic, Ontologic | Extends an existing rule through analysis, without formalising it entirely |
| `cprmv:FormalisationMethod`  | —                         | Natural, Semantic, Ontologic, Logic           | Logic, Operable              | Formalises a rule semantically as far as possible, interoperably |
| `cprmv:SerialisationMethod`  | —                         | —                                             | —                            | Meta method: serialising rules as a storable text file (XML, JSON, YAML, Turtle) |
| `cprmv:CodificationMethod`   | —                         | Natural, Semantic, Ontologic, Logic           | Operable                     | Codifies a rule into an executable form for specific systems |
| `cprmv:ExecutionMethod`      | —                         | Natural, Logic, Operable                      | Operable                     | Executes a rule in delivering a public service |
| `cprmv:ExplanationMethod`    | —                         | Natural, Semantic, Ontologic, Logic, Operable | Operable                     | Produces explanations of rules and rule sets |
| `cprmv:TestMethod`           | —                         | Operable                                      | Support                      | Defines test scenarios as test sets of test cases |
| `cprmv:PublicationMethod`    | —                         | Natural, Semantic, Ontologic, Logic, Operable | Operable                     | Publication of rule set definitions, apart from their execution |
| `cprmv:ReferenceMethod`      | `cprmv:PublicationMethod` | —                                             | —                            | Meta method: referencing rules and rule sets |
| `cprmv:OrganisationRegister` | `cprmv:PublicationMethod` | —                                             | —                            | Publishing a catalog of organisations |
| `cprmv:ServiceRegister`      | `cprmv:PublicationMethod` | —                                             | —                            | Publishing a catalog of services |

The eight kinds without a broader kind are the scheme's top concepts (`skos:topConceptOf`).

### Echelons

`cprmv:Echelons` holds the categories in which a rule set can be placed in the context of service delivery, loosely based on the theory of hierarchical, multilevel systems (Mesarovic, Macko, Takahara). Each echelon is a `skos:Concept` and a top concept of the scheme; there is no echelon class.

| Echelon                    | Tied to                                                          |
| -------------------------- | ---------------------------------------------------------------- |
| `cprmv:NaturalEchelon`     | Contract management: solutions as natural-language descriptions and visualisations |
| `cprmv:SemanticEchelon`    | Contract management: concepts and norms                          |
| `cprmv:OntologicEchelon`   | Contract management: information models of concepts and norms    |
| `cprmv:LogicEchelon`       | Contract management: logically formalised, operable models (decision and process models) |
| `cprmv:OperableEchelon`    | Operations: operable solutions followed in service delivery      |
| `cprmv:SupportEchelon`     | Support processes: evaluation of solutions                       |

---

## SHACL constraints

`rdf/0.4.4/cprmv.shacl.ttl` uses core SHACL only, without SPARQL constraints or shapes that refer to themselves. It constrains the output as follows:

- **`cprmv:RuleSetShape`** — `cprmv:id` (at least one), exactly one `cprmv:validFrom` (`xsd:date`), optional `cprmv:validUntil` / `cprmv:publishedOn`, optional `cprmv:isBasedOn` (`sh:or`: a `cprmv:RuleSet` or a `frbr:Item`), at least one `cprmv:isOutputOf` (`cpsv:PublicService`) and at least one `cprmv:hasMethod` (`cprmv:RuleMethod`). Through the shared property shape `cprmv:hasPartShape` — the sequence path `cprmv:hasPart / rdf:rest* / rdf:first` — a rule set must contain at least one member, and every member must be a `cprmv:Rule`.
- **`cprmv:RuleShape`** — `cprmv:id` (at least one), at most one `cprmv:definition` and one `cprmv:postDefinition`, `cprmv:hasPart` zero or more.
- **`cprmv:id`, `cprmv:comment` and `cprmv:sourcequote`** accept `xsd:string` or `rdf:langString`, where constrained.
- **`cprmv:RuleMethodShape`** — every `cprmv:RuleMethod` needs a `cprmv:id` and at least one `cprmv:methodKind`, and may state its area with `dct:spatial` (an IRI); each kind must conform to `cprmv:MethodKindShape`, and each `refinesTowards` and `refinesFrom` on the method to `cprmv:EchelonShape`.
- **`cprmv:MethodKindShape`** — on every object of `cprmv:methodKind`: the kind, and every kind broader than it (the path `skos:broader+`), is in `cprmv:MethodKinds` and has a `skos:prefLabel` and a `skos:definition`; the echelons it refines from and towards conform to `cprmv:EchelonShape`.
- **`cprmv:EchelonShape`** — on every object of `refinesFrom` and `refinesTowards`: the echelon is in `cprmv:Echelons`.
- **Catalogs** — the method of an `OrganisationCatalog` must have the `cprmv:methodKind` `OrganisationRegister`, that of a `ServiceCatalog` the kind `ServiceRegister`; `cprmv:acknowledges` is required on `AcknowledgedOrganisation` (`cv:PublicOrganisation`) and `AcknowledgedService` (`cpsv:PublicService`).

The shapes check that kinds and echelons are concepts in the right scheme, not that a method's own echelons are among those its kinds allow.

`rdf/0.4.4/test.sh` runs pyshacl over the example files, the invalid examples, the method definitions and stored API output, and fails when a run does not give the number of results it expects. CI runs the same validation in the `test` job: `html/test/test_shacl.py` over the examples, the method definitions and stored API output, and `serve_api/test/unit/test_shacl_output.py` over what the API answers. The API output names the kinds of its method and carries their SKOS description, so it is validated without `cprmv.ttl`, and it conforms.

---

## External standards alignment

| CPRMV class/property | Aligned standard                                         |
| -------------------- | -------------------------------------------------------- |
| `cprmv:RuleSet`      | `frbr:Endeavour`, `cv:Output`, `prov:Bundle`, `dcat:Dataset` member (`cprmv:is_part_of`) |
| `cprmv:isBasedOn`    | `frbr:relatedEndeavour`, `prov:wasDerivedFrom`          |
| `cprmv:isOutputOf`   | inverse of `schema:serviceOutput`, `prov:wasGeneratedBy` |

The full alignment table and rationale are in the [CPRMV specification](https://cprmv.open-regels.nl/respec/).
