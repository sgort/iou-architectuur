---
component: Norm Editor
---

# TriplyDB Integration & Formats

An interpretation only becomes useful to the rest of the ecosystem once it is stored as
shared, queryable Linked Data. The Norm Editor reads its inputs from and writes its outputs to
a **TriplyDB** knowledge graph, and also supports plain file import and export.

---

## Sources, tasks, and interpretations

The editor works with three kinds of artefact, all stored as named graphs in TriplyDB:

| Artefact | Description |
|---|---|
| **Source** | A normative document, chopped into a sentence tree (`src:Source`) |
| **Task** | An interpretation assignment: an editor, a label, a description, and the graphs it involves (`calc:Task`) |
| **Interpretation** | The set of frames produced for a task |

A task links to exactly one interpretation and to the source graphs it draws on, so loading a
task pulls in everything needed to reopen the work.

---

## Loading

```mermaid
graph LR
    T[(TriplyDB)] -->|SPARQL list| LIST[Available sources / tasks]
    LIST --> PICK[User picks one]
    PICK -->|backend exports graph| TTL[Turtle / TriG]
    TTL -->|rdf-api| JSON[Editor JSON]
    JSON --> ED[Editor state]

    style T fill:#c0b3ff
    style TTL fill:#ffd700
    style JSON fill:#b3d9ff
```

- **Sources** can be added from a server file list, from **TriplyDB**, or by **uploading a
  local JSON-LD file**. Sources retrieved from TriplyDB are exported by the backend as Turtle
  and converted to editor JSON by the rdf-api.
- **Tasks** are listed from TriplyDB via SPARQL. Selecting one exports the task graph plus the
  graphs it involves as TriG, which the rdf-api converts into a full interpretation that
  reopens in the editor. Tasks whose sources have text marked for a frame open like any other.
- **When TriplyDB does not answer**, the backend gives up after 20 seconds without data and the
  editor says *"TriplyDB did not respond for 20 seconds. Please try again."* A large task or
  source still takes as long as it needs: every statement that arrives restarts the clock.

---

## Saving

```mermaid
graph LR
    ED[Editor state] -->|convertInterpretationToJson| JSON[Editor JSON]
    JSON -->|rdf-api| RDF[TriG]
    RDF -->|backend| T[(TriplyDB)]

    style ED fill:#4a90e2,color:#fff
    style JSON fill:#b3d9ff
    style RDF fill:#ffd700
    style T fill:#c0b3ff
```

When saving to TriplyDB, the backend only uploads graphs that do not already exist online,
avoiding duplicate writes when re-saving an interpretation. The editor confirms a successful
save with *"The task has been saved successfully!"*, and a failed one with the reason.

---

## Export and import formats

The editor supports three formats; JSON and TriG are available from the load and save
buttons in the header:

| Format | Extension | Use |
|---|---|---|
| **Editor JSON** | `.json` | Native format; fastest round trip, no conversion service needed. Saved with a timestamped filename. |
| **TriG** | `.trig` | RDF serialisation of the interpretation (via rdf-api), suitable for sharing or storing as Linked Data |
| **Turtle** | `.ttl` | RDF form used when exchanging single graphs (e.g. sources) |

Because the JSON and RDF representations are interconvertible through the rdf-api, an
interpretation can move between a quick local file and the shared triple store. The RDF route
is not entirely lossless: a few editor details do not survive it — an annotation's on-screen
position, the `isNegated` flag of a boolean construct (the operator `not` does survive), the
order of comments and annotations, and the grouping of marked fragments into one annotation.
[Backend & API services](../developer/backend-and-apis.md#the-conversion-round-trip) lists
them all. The JSON file keeps everything. The JSON format is also **backwards compatible** — older interpretations
that used a single fact subtype, or stored comments as plain strings, are read correctly by
the current editor.

For the precise JSON structure see the
[Interpretation JSON Format reference](../reference/interpretation-json-format.md); for the
backend endpoints involved, see [API Endpoints](../reference/api-endpoints.md).
