---
component: Norm Editor
---

# Backend & API Services

Behind the frontend sit three services: a Node.js **backend** that brokers TriplyDB, and two
Python services, one for **NLP** (`nlp-api`) and one for **RDF conversion** (`rdf-api`). This
page describes each one.

---

## backend (Node.js / Express)

The backend is the editor's gateway to **TriplyDB**. It is a small Express app using the
`@triply/triplydb` client (version 13), `N3` for RDF serialisation, and `SuperAgent` for SPARQL
queries. It reads its Triply credentials and endpoints from environment variables, and the
Triply account and dataset from `TRIPLY_ACCOUNT` (default `TNO`) and `TRIPLY_DATASET_NAME`
(default `editor`).

The code is split by concern:

| Module | Holds |
|---|---|
| `src/server.js` | Starts the app on port 3000 |
| `src/app.js` | The Express app: CORS, body limits, `/health`, `/`, the routers and the error handler |
| `src/routes/tasks.js` | `getTask`, `getTasksFromTriply`, `saveTaskAtTriply` |
| `src/routes/sources.js` | `getSources`, `getSource` |
| `src/triply.js` | The TriplyDB client and dataset lookup, graph loading and SPARQL queries, each under a time limit |
| `src/rdf.js` | Prefixes and serialisation of N3 stores |
| `src/asyncHandler.js` | Forwards a rejected async handler to the error handler |

### Endpoints

| Method & path | Purpose |
|---|---|
| `GET /health` | Liveness probe: `{"status": "ok"}`, without touching TriplyDB |
| `GET /` | Welcome message |
| `GET /api/getSources` | SPARQL query listing `src:Source` graphs (iri, title, date, editor), newest first |
| `POST /api/getSource` | Export one source graph as Turtle |
| `POST /api/getTasksFromTriply` | SPARQL query listing `calc:Task` graphs (iri, title, date, editor) |
| `POST /api/getTask` | Export a task graph **plus every graph it `calc:involves`** (its interpretation and sources) as TriG |
| `POST /api/saveTaskAtTriply` | Parse incoming TriG and upload to TriplyDB, **skipping graphs that already exist** |

The save path is deliberately conservative: it loads the existing graph names, removes any
already-present graphs from the local store, and only imports what is new — so re-saving never
duplicates graphs. Malformed TriG is answered with `400`. Request bodies may be up to 200 MB.

**TriplyDB has 20 seconds to answer.** Every call to TriplyDB fails when it makes no progress
for 20 seconds; each statement that arrives restarts the clock, so a large graph takes as long
as it needs. `/api/getTask` then answers `504` with *"TriplyDB did not respond for 20 seconds.
Please try again."*; `/api/getSource` and the two lists answer `500`. The limit sits below the
60 seconds after which nginx and the Application Gateway stop waiting, so the user sees the
backend's message. A failed account and dataset lookup is not cached, so one dropped
connection does not block later loads and saves.

CORS is limited to the origins in `ALLOWED_ORIGINS` (default `http://localhost:8080`). The error
handler never logs the error object itself, because the TriplyDB client attaches the API token
to some errors.

See [API Endpoints](../reference/api-endpoints.md#backend) for full request/response shapes.

---

## nlp-api (Python / Flask) { #nlp-api }

The NLP service wraps a fine-tuned **BERTje** model for **token classification**, exposing it
over HTTP. It uses Flask and serves a Swagger UI at `/swagger`. In its image it runs under
gunicorn with one worker (each worker would load its own copy of the model) and four threads,
as a non-root user.

- **Endpoint**: `POST /api/predict` with `{ "text": "..." }`.
- **Response**: `{ text, model, predicted_entities: [[word, label], ...] }` where each label is
  `Action`, `Actor`, `Object`, `Recipient`, or `None`.
- The model's raw labels (`O`, `V`, `ACTOR`, `OBJ`, `REC`) are mapped to those friendly names,
  and word-piece tokens (`##`) are merged back into whole words.
- A body without a string `text` is answered with `400`; a prediction that fails with
  `500 {"error": "Prediction failed"}`, without the exception.
- `GET /health` answers `{"status": "ok"}` without loading a model.
- A loaded model is cached, so later requests for it do not load it again.
- CORS is limited to the origins in `ALLOWED_ORIGINS`; `FLASK_DEBUG=1` turns on debug mode when
  it is started with `python app.py`.

The models are not in the repository or the image: the service loads them from
`MODEL_PATH` (`/mnt/models`, a mounted directory — see
[Deployment](deployment.md#the-nlp-model-share)), where the default model is the
`bertje_2022_e4/` directory. It is trained on Dutch text and is intended for
sentence- or fragment-sized inputs because of the transformer token limit. See
[NLP Assistance](../features/nlp-assistance.md).

---

## rdf-api (Python / Flask, RDFLib) { #rdf-api }

Converts between the editor's task JSON and FLINT RDF, in both directions. It replaces the
former `unwrap-api` (RDF → JSON) and `wrap-up-api` (JSON → RDF). It listens on port 5001 and
runs under gunicorn with two workers, as a non-root user.

| Method & path | Body | Returns |
|---|---|---|
| `POST /process_and_save` | Editor task JSON | The interpretation as TriG (`application/trig`) |
| `POST /process_graph` | Turtle or TriG (`Content-Type: text/turtle` or `text/trig`) | Editor task JSON, or a bare source document when the RDF holds exactly one source and nothing else |
| `GET /health` | | `{"status": "ok"}` |

nginx exposes the first two under `/api/`. JSON → RDF serialises facts, acts, claim-duties and
boolean constructs (`ComplexFact` with `hasFunction`/`hasOperands`), together with their source
text fragments and character ranges, into the FLINT/`src:`/`editor:` vocabularies. RDF → JSON
walks the graph, identifies frames by their FLINT classes, rebuilds act roles, claim-duty
relations and nested boolean operands, and reconstructs the source document structure.

Errors: RDF it cannot parse is answered with `400 "Could not parse the RDF"`, another
`Content-Type` with `400`, a body that is not a JSON object with `400`, and a conversion that
fails with `500 "Conversion failed"`. Requests may be up to 200 MB.

The package is laid out as:

| Module | Holds |
|---|---|
| `rdf_api/vocab.py` | Namespaces (equal to `contracts/namespaces.json`), fact subtypes, the editor-id-to-IRI rules and the Triply blank-node convention |
| `rdf_api/to_rdf.py` | `task_to_dataset(task)` and `task_to_trig(task)` |
| `rdf_api/from_rdf.py` | `parse_rdf(text)` and `graph_to_task(graph)` |
| `rdf_api/app.py` | `create_app(config)`, the Flask app factory |

The tests live in `tests/to_rdf/` and `tests/from_rdf/`, one folder per direction, with golden
`.ttl` files compared by **RDFLib graph isomorphism**, plus `tests/test_round_trip.py`,
`tests/test_vocab.py` and `tests/test_app.py`. The notebooks next to the fixtures are where the
conversions were first developed. See [Testing](testing.md).

---

## The conversion round trip

```mermaid
graph LR
    JSON[Editor JSON] -->|rdf-api · to_rdf| RDF[FLINT RDF]
    RDF -->|rdf-api · from_rdf| JSON2[Editor JSON]
    JSON -. round-trip test .- JSON2

    style JSON fill:#b3d9ff
    style RDF fill:#ffd700
    style JSON2 fill:#b3d9ff
```

`tests/test_round_trip.py` sends every example interpretation in `interpretations/` and the
`to_rdf` fixtures from JSON to RDF and back, and checks the result against
`contracts/editor-task.schema.json`. **The round trip is not lossless.** `contracts/README.md`
lists the known lossy fields, which the test normalises away before it compares the `frames`:

- an annotation's `positionOnScreen` is written but never read back;
- `isNegated` on a boolean construct is not written (only the operator `"not"` carries
  negation into the RDF), nor is `isComplex`, which is derived again on load;
- a fact `subdivision` that is a single frame reference, and snippets without a `sentenceIri`,
  are not written;
- RDF has no order, so comments, annotations, `creates` and `terminates` may come back in
  another order, and each marked text fragment comes back as its own annotation;
- `sourceDocs` entries that are references without an embedded `jsonLd` are skipped on save.

Other top-level fields of the task are not compared. Within those limits the editor can treat
local JSON and TriplyDB RDF as interchangeable. The shared vocabulary is documented in the
[FLINT Ontology reference](../reference/flint-ontology.md).
