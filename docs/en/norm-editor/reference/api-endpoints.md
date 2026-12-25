---
component: Norm Editor
---

# API Endpoints

All browser requests go through nginx, which routes by path prefix to one of the services
below. This page lists every endpoint the editor relies on.

---

## Routing summary

| Path (as seen by the browser) | Service |
|---|---|
| `/api/predict` | nlp-api |
| `/api/process_graph` | rdf-api |
| `/api/process_and_save` | rdf-api |
| `/api/test` (exactly) | nginx itself, answering `ok` |
| `/api/*` (everything else) | backend |
| `/*` | web (Vue 3 SPA) |

---

## backend

Base: the Node/Express service. Reads Triply credentials from environment variables.

### `GET /health`

Liveness probe: `{ "status": "ok" }`, without touching TriplyDB. The Container Apps probe it.

### `GET /`

Welcome message.

### `GET /api/getSources`

Lists available source documents via SPARQL.

**Response**

```json
{ "message": "Sources retrieved!", "sources": { "head": {...}, "results": {...} } }
```

The `sources` body is a SPARQL JSON result with `iri`, `title`, `date`, and `editor` per
source, ordered newest first.

### `POST /api/getSource`

Exports one source graph as Turtle.

**Request** `{ "iri": "<source graph iri>" }`
**Response** `{ "message": "Source retreived!", "source": "<turtle string>" }`

### `POST /api/getTasksFromTriply`

Lists tasks via SPARQL.

**Request** no body.
**Response** `{ "message": "Tasks retrieved!", "tasks": { ...SPARQL JSON... } }` with `iri`,
`title`, `date`, `editor` per task.

### `POST /api/getTask`

Exports a task graph **and every graph it `calc:involves`** (interpretation + sources) as a
single TriG document.

**Request** `{ "iri": "<task iri>" }`
**Response** `{ "message": "Task retrieved!", "task": "<trig string>" }`

**Errors**

| Status | Body | When |
|---|---|---|
| `504` | `{ "message": "TriplyDB did not respond for 20 seconds. Please try again." }` | TriplyDB sent nothing for 20 seconds; every statement that arrives restarts the clock |
| other | `{ "message": "..." }` | The status and message of the TriplyDB client's error, `502` when it has none |

### `POST /api/saveTaskAtTriply`

Uploads a task to TriplyDB, skipping graphs that already exist online.

**Request** `{ "task": "<trig string>" }`
**Response** `{ "message": "Task saved!" }` on success (HTTP 200). Malformed TriG is answered
with `400`; a TriplyDB that goes silent for 20 seconds with `504`, as for `getTask`.

The SPARQL lists (`getSources`, `getTasksFromTriply`) and `getSource` answer `500` with a
message when TriplyDB fails or does not answer within 20 seconds.

---

## nlp-api

### `POST /api/predict`

Predicts the constituents of an act frame for Dutch text.

**Request**

```json
{
  "text": "de verwerkingsverantwoordelijke verwerkt persoonsgegevens",
  "model": "bertje_2022_e4"
}
```

`model` is **optional**. It names an entry in the service's model registry —
`bertje_2022_e4` (the default) or `legal-bert-dutch-english`. An unknown key, or an
absent one, falls back to the default rather than erroring.

**Response**

```json
{
  "text": "...",
  "model": "bertje_2022_e4",
  "predicted_entities": [
    ["de", "None"],
    ["verwerkingsverantwoordelijke", "Actor"],
    ["verwerkt", "Action"],
    ["persoonsgegevens", "Object"]
  ]
}
```

Labels are `Action`, `Actor`, `Object`, `Recipient`, or `None`. The `model` field echoes
the model **actually used**, which is not always the one requested — an unrecognised key
returns the default's name, so a caller can tell the difference rather than assuming its
request was honoured.

**Errors**

| Status | Body | When |
|---|---|---|
| `400` | `{ "error": "Request body must be JSON with a string 'text'" }` | The body is not JSON, or has no string `text` |
| `500` | `{ "text": "...", "error": "Model does not exist on filesystem." }` | The requested model resolves to a path that is not present. Model files are mounted rather than baked into the image, so a registry entry can name a model the deployment does not have |
| `500` | `{ "error": "Prediction failed" }` | Loading the model or the prediction failed; the details go to the service log only |

### `GET /health`

Liveness probe: `{ "status": "ok" }`, without loading a model.

A Swagger UI is available at `/swagger`.

---

## rdf-api { #rdf-api }

Converts between editor JSON and FLINT RDF, in both directions. nginx routes
`/api/process_graph` and `/api/process_and_save` to it, without the `/api` prefix.

| Method & path | Body | Returns |
|---|---|---|
| `POST /process_graph` | Turtle or TriG (`Content-Type: text/turtle` or `text/trig`) | The editor JSON task, or a bare source document when the RDF holds exactly one source and nothing else |
| `POST /process_and_save` | An editor JSON task | The FLINT RDF as TriG (`application/trig`) |
| `GET /health` | | `{ "status": "ok" }` |

The editor calls `/process_graph` to open a task or source from TriplyDB and to load a `.trig`
file, and `/process_and_save` (`convertToRDF`) before downloading a `.trig` file or saving to
TriplyDB.

**Errors**

| Status | Body | When |
|---|---|---|
| `400` | `{ "error": "Content-Type must be text/turtle or text/trig" }` | `/process_graph` with another content type |
| `400` | `{ "error": "Could not parse the RDF" }` | `/process_graph` with RDF it cannot parse |
| `400` | `{ "error": "Body must be a JSON object" }` | `/process_and_save` with a body that is not a JSON object |
| `500` | `{ "error": "Conversion failed" }` | The conversion itself failed; the details go to the service log only |

---

## Notes

- CORS on the backend, nlp-api and rdf-api is limited to the origins in `ALLOWED_ORIGINS`
  (default `http://localhost:8080`). The browser reaches every route through nginx, on the
  editor's own origin.
- The frontend shows an error with the server's `message` or `error` (see
  [Frontend](../developer/frontend.md#calling-the-services)).
- The eight `/api/` routes the GUI calls are described in OpenAPI in the repository's
  `contracts/openapi.yaml`, which the contract tests check.
