---
component: CPRMV
---

# Fetching Rules

All rule retrieval goes through the `/rules/{rule_id_path}` endpoint; `/raw` returns the original publication instead. This page covers the full range of retrieval patterns.

---

## Fetching a complete rule set

Omit the rule path after the rule set identifier to retrieve the full set as a single response. The rule set node itself is returned with all its rules.

```
GET /rules/BWBR0015703_2025-07-01_0
```

!!! note
    Large rule sets can produce substantial responses. For most integration work you will want to target a specific rule or article rather than the full set.

---

## Fetching a specific article

Add the article identifier after the rule set ID, separated by a comma:

```
GET /rules/BWBR0015703_2025-07-01_0%2C%20Artikel%2020
```

URL-encoding reference: `,` → `%2C`, space → `%20`.

The response is the rule set with the article as its only part, including all the article's sub-rules recursively.

---

## Navigating to a nested rule

Extend the path with additional comma-separated identifiers:

```
GET /rules/BWBR0015703_2025-07-01_0%2C%20Artikel%2020%2C%20lid%201%2C%20onderdeel%20a.
```

The path traversal is depth-first. Non-alphanumeric characters (spaces, periods, parentheses) are stripped from both the path identifier and the graph identifier before matching, so `"onderdeel a."` and `"onderdeel a"` match the same rule node.

---

## Skipping intermediate identifiers

Intermediate levels can be omitted if there is no ambiguity. Both of the following reach the same rule:

```
/rules/BWBR0015703_2025-07-01_0%2C%20Artikel%2020%2C%20onderdeel%20a.
/rules/BWBR0015703_2025-07-01_0%2C%20Artikel%2020%2C%20lid%201%2C%20onderdeel%20a.
```

---

## CVDR (municipal regulations)

Same pattern, with CVDR identifiers:

```
GET /rules/CVDR712517_1%2C%20Artikel%205
GET /rules/CVDR712517                        ← current version
GET /rules/CVDR712517_2025-07-02_latest      ← valid on date
```

---

## EU CELLAR (European legislation)

```
GET /rules/CFMX483e4752e-f2e5-11e8-9982-01aa75ed71a1.0017.02_DOC_2%2C%20Artikel%201
```

---

## Norms, organisations and DSO decision models

Norms from the IOU Norms API and an organisation from the Register van Overheidsorganisaties:

```
GET /rules/IOU-NORMS_BWBR0015703_2026-01-01_1?format=turtle
GET /rules/ROO.organisatiecode=gm1926_2026-01-01_1?format=turtle
```

The organisations themselves, a page at a time and searchable by name, and one organisation described as CPOV:

```
GET /organisations?q=Utrecht
GET /organisations?id=https://identifier.overheid.nl/tooi/id/gemeente/gm0344&format=turtle
```

A DMN decision model on Operaton, by its decision key (the latest version):

```
GET /rules/DMN1.3_RONL_BijstandsnormBedragen
```

An STTR decision model from the DSO needs your own DSO API key in the `x-api-key` header:

```
curl -H "x-api-key: <your DSO key>" "https://cprmv.open-regels.nl/rules/DSO_14_2026-01-01_1"
```

Without the key the answer is `401`, `{"error": "This method needs an x-api-key header, which it passes on to the source."}`. The same key lists an organisation's services in the DSO, one per activity, with the ids of their rule sets:

```
curl -H "x-api-key: <your DSO key>" "https://cprmv.open-regels.nl/services?organisation=https://identifier.overheid.nl/tooi/id/gemeente/gm0344"
```

See [Publication Repositories](../features/publication-repositories.md) for what each source returns, and [API Endpoints](../reference/api-endpoints.md#get-services) for `/services`.

---

## Fetching a rule set a page at a time

`page` and `page_size` (1 to 500) return the parts of the rule or rule set a path ends at a page at a time:

```
GET /rules/BWBR0015703?page=1&page_size=2
```

The answer states the `total` number of parts and links to the other pages, also in a `Link` header. On 25 December 2026 production answered:

```
Link: </rules/BWBR0015703?page=1&page_size=2>; rel="first", </rules/BWBR0015703?page=2&page_size=2>; rel="next", </rules/BWBR0015703?page=6&page_size=2>; rel="last"
```

with `"total": 11`. A page past the last answers `404`. Without `page` and `page_size` the answer holds every part.

---

## Downloading the original publication

`/raw` takes the rule set id and returns the publication as published, as a file — for BWB the `toestand` XML:

```
GET /raw/BWBR0015703_2025-07-01_0
```

A rule path after the id is ignored. See [API Endpoints](../reference/api-endpoints.md#get-rawrule_id_path).

---

## Choosing an output format

Append `?format=turtle` (or any supported format value) to change serialisation:

```
GET /rules/BWBR0015703_2025-07-01_0%2C%20Artikel%2020?format=turtle
GET /rules/BWBR0015703_2025-07-01_0%2C%20Artikel%2020?format=json-ld
```

See [Output Formats](../features/output-formats.md) for the full list.

---

## Using a custom path delimiter

If a rule identifier contains a comma, override the delimiter with `path_delimiter`:

```
GET /rules/BWBR0015703_2025-07-01_0|Artikel%2020?path_delimiter=%7C
```

---

## Extracting structured values with unformat

When a rule definition contains a parseable pattern, `unformat` extracts named fields directly:

```
GET /rules/BWBR0015703_2025-07-01_0%2C%20Artikel%2020%2C%20lid%201%2C%20onderdeel%20a.
    ?unformat=%7Bsituatie%3Aparam_value%7D%3A%20%E2%82%AC%20%7Bnorm%3Aparam_value%7D
```

Decoded `unformat` pattern: `{situatie:param_value}: € {norm:param_value}`

The response adds the extracted `situatie` and `norm` fields to the selected rule, alongside its full rule data. This works in every output format.

See [Definition Extraction](definition-extraction.md) for more examples.
