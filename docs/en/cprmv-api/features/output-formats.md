---
component: CPRMV
---

# Output Formats

The `format` query parameter on `/rules/{rule_id_path}` selects the serialisation of the response. Seven values are accepted; any other value falls back to `cprmv-json`. Every format is returned with the media type `text/plain; charset=utf-8`.

The response is always rooted at the `cprmv:RuleSet`. When a path to a specific rule is given, that rule becomes the rule set's only `cprmv:hasPart`, so the rule set's own properties (method, validity, provenance) travel with it.

---

## cprmv-json (default)

A custom recursive JSON format produced directly from rdflib's graph traversal, not from RDF serialisation. The response is a nested dictionary that mirrors the `cprmv:hasPart` tree, starting at the rule set; each `cprmv:hasPart` entry is keyed by the sub-rule's `cprmv:id`:

```json
{
    "http://www.w3.org/1999/02/22-rdf-syntax-ns#type": "https://standaarden.open-regels.nl/standards/cprmv/0.4.4#RuleSet",
    "https://standaarden.open-regels.nl/standards/cprmv/0.4.4#id": "BWBR0015703_2025-07-01_0",
    "https://standaarden.open-regels.nl/standards/cprmv/0.4.4#validFrom": "2025-07-01",
    "https://standaarden.open-regels.nl/standards/cprmv/0.4.4#hasMethod": "https://cprmv.open-regels.nl/0.4.4/methods/bwb",
    "https://standaarden.open-regels.nl/standards/cprmv/0.4.4#hasPart": {
        "Artikel 20": {
            "http://www.w3.org/1999/02/22-rdf-syntax-ns#type": "https://standaarden.open-regels.nl/standards/cprmv/0.4.4#Rule",
            "https://standaarden.open-regels.nl/standards/cprmv/0.4.4#id": "Artikel 20",
            "https://standaarden.open-regels.nl/standards/cprmv/0.4.4#hasPart": {
                "lid 1": { ... }
            }
        }
    }
}
```

(Abridged: the rule set also carries `cprmv:isOutputOf` — expanded into the service object, its identifier and the authority that provides it — and source-specific identifiers.) Objects other than the `cprmv:hasPart` lists are expanded the same way into nested objects. All sub-rules contained via `cprmv:hasPart` RDF lists are recursively included. Predicate URIs are used as keys. The rule sets of the JSON methods (ROO, IOU Norms) name their method with `cprmv:hasMethod`, as the other methods do. The source URL under `cprmv:isBasedOn` is given as the URL.

Every answer also states `total`, the number of parts of the rule or rule set the path ends at. On a page (`page`, `page_size`), it also gives `page`, `page_size` and the links `first`, `previous`, `next` and `last` (`null` where there is no such page); see [API Endpoints](../reference/api-endpoints.md#get-rulesrule_id_path).

!!! note
    `unformat` works with **any** output format, not only `cprmv-json`. The values extracted by the `parse` pattern are added as additional triples on the selected rule, so they also appear in the RDF serialisations (`turtle`, `n3`, `json-ld`, …). In `cprmv-json` they appear as extra keys on the rule object.

---

## RDF formats

For all non-`cprmv-json` formats, the API serialises the rule set node's triples and, recursively, those of the blank nodes it points to — in effect its [Concise Bounded Description (CBD)](https://www.w3.org/Submission/CBD/) — using rdflib's serialiser:

| `format` value | Serialisation | Notes |
|---|---|---|
| `json-ld` | JSON-LD | |
| `turtle` | Turtle | Standard Turtle |
| `ttl` | Turtle | Alias for `turtle` |
| `turtle2` | Turtle | rdflib's alternative Turtle serialiser |
| `n3` | Notation3 | |
| `xml` | RDF/XML | |

The description (built by `iterative_cbd`) includes all triples directly about the rule set node and follows blank nodes, so the `cprmv:hasPart` RDF lists and the blank-node rules they contain are included. A source URL under `cprmv:isBasedOn` that is not a RuleSet is typed `frbr:Item`, the file the rule set was published as. The rule states its number of parts with `hydra:totalItems`, and on a page it has a `hydra:view` (`hydra:PartialCollectionView`) with `hydra:first`, `hydra:previous`, `hydra:next` and `hydra:last`.

The API also adds the rule set's `cprmv:RuleMethod`. For each `cprmv:hasMethod` object it copies the method's `rdf:type` and `cprmv:id` from the Methods Knowledge Graph, asserts `rdf:type cprmv:RuleMethod`, and names every kind the method has with `cprmv:methodKind` — the kinds it states, those of the method nodes it is `a`, less a kind that is only broader than another it names. It adds the SKOS description of those kinds and of their broader kinds. The output thus validates against the SHACL `RuleSetShape`, `RuleMethodShape` and `MethodKindShape` on its own, without `cprmv.ttl`. For `BWBR0015703_2025-07-01_0, Artikel 20, onderdeel a.` with `format=turtle` (`acc.cprmv.open-regels.nl`, prefixes renamed for reading):

```turtle
<http://cprmv.open-regels.nl/BWBR0015703-2025-07-01> a cprmv:RuleSet ;
    cprmv:hasMethod cprmvmethods:bwb ;
    cprmv:hasPart ( [ a cprmv:Rule ;
                cprmv:definition "een alleenstaande van 18, 19 of 20 jaar: € 337,98;"@nl ;
                cprmv:id "onderdeel a."@nl ] ) ;
    cprmv:id "BWBR0015703_2025-07-01_0"@nl ;
    cprmv:validFrom "2025-07-01"^^xsd:date .
    # … cprmv:isOutputOf and the BWB identifiers left out

cprmvmethods:bwb a cprmvmethods:module, cprmv-serve:core-xml, cprmv:RuleMethod ;
    cprmv:id "bwb"@nl ;
    cprmv:methodKind cprmv:AnalysisMethod, cprmv:SerialisationMethod .

cprmv:AnalysisMethod a skos:Concept ;
    skos:definition "A Rule Method with which an existing Rule is extended through analysis, …"@en ;
    skos:inScheme cprmv:MethodKinds ;
    skos:prefLabel "AnalysisMethod"@en .

cprmv:SerialisationMethod a skos:Concept ;
    skos:definition "A meta Rule Method with which an existing Rule is serialised as a textual file …"@en ;
    skos:inScheme cprmv:MethodKinds ;
    skos:prefLabel "SerialisationMethod"@en .
```

Here `cprmv:` is `https://standaarden.open-regels.nl/standards/cprmv/0.4.4#`, `cprmvmethods:` is `https://cprmv.open-regels.nl/0.4.4/methods/` and `cprmv-serve:` is `https://cprmv.open-regels.nl/0.4.4/serve-api/`. `cprmvmethods:bwb` states the kind `cprmv:AnalysisMethod`; it has `cprmv:SerialisationMethod` through `cprmv-serve:core-xml`.

`cprmv-json` has none of this: it names the method by its IRI only.

---

## Methods endpoint format

The `/methods` endpoint accepts the RDF format strings `json-ld` (default), `xml`, `turtle`, `ttl`, `n3` and `turtle2`, and serialises the entire Methods Knowledge Graph, loaded from `data/cprmvmethods.ttl` and `data/cprmv.ttl`. Any other value answers `400`. `/{version}/methods/{method_name}` takes the same values and returns only that method's own specification (see [API Endpoints](../reference/api-endpoints.md#get-versionmethodsmethod_name)).
