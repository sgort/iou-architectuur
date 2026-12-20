---
component: Linked Data Explorer
---

# Backend Architecture

The backend is a Node.js/Express TypeScript API. It sits between the React frontend and two external services: TriplyDB (SPARQL knowledge graph) and Operaton (DMN execution engine). Its responsibilities are SPARQL querying, DMN chain orchestration, variable mapping between chain steps, and proxying dynamic TriplyDB endpoint calls.

---

## API versioning

| Environment | Base URL |
|---|---|
| Production | `https://backend.linkeddata.open-regels.nl/v1` |
| Acceptance | `https://acc.backend.linkeddata.open-regels.nl/v1` |

All endpoints follow `/v1/*`, except `/v2/norms` and its description, `/v2/openapi.json`, which take the same hosts with `/v2`. The release version is included in every response via the `API-Version` header — `API-Version: 2026.10.1` on both environments at the time of writing (6 October 2026), though the two can be a release apart — following Dutch Government API Design Rules API-20 and API-57.

**The contract is published.** `GET /v1/openapi.json` serves an OpenAPI 3.1 description of every `/v1` route, built from `packages/backend/openapi/openapi.yaml`. `GET /v2/openapi.json` does the same for the `/v2` routes, built from `openapi/openapi.v2.yaml` (`OPENAPI_V2_JSON_PATH` in `openapi/document.ts`, mounted through the route registry). They are the reference for request and response shapes; the [API Specification (v1)](../reference/api-specification.md) and [API Specification (v2)](../reference/api-specification-v2.md) pages render them. Both are among the five public mounts served to any origin (see [Security](#security)), so any client can read them.

**Each document lists its own server** (since v2026.12.6). The stored documents carry a placeholder server, so the build holds no tier hostname; `openapi/servers.ts` fills in the real one when a document is served: `PUBLIC_URL` when it is set, or else the request's `X-Forwarded-Proto` (`http` or `https` only) and `Host`. A `Host` that is not a plain `host[:port]` is never echoed, and the placeholder stays. A `PUBLIC_URL` that is not an absolute `http` or `https` origin without path, query, fragment or credentials stops the backend at start-up. On ACC and production `PUBLIC_URL` is not needed: each tier's document now lists only its own server, where it used to list both. Behind a proxy that does not pass the original `Host` and `X-Forwarded-Proto`, set it.

**Legacy `/api/*` aliases** still answer for backward compatibility, and carry a `Deprecation` header and a `Link` header naming the `/v1` successor. They are to be removed in v2.0.0.

**`GET /`**, outside `/v1`, returns API metadata and a directory of the current and legacy endpoint paths, including the `documentation` pointer to `/v1/openapi.json`.

---

## Endpoints

### Health

```
GET /v1/health
```

Returns service health: TriplyDB and Operaton latency checks, the SHACL shape layers the validator loaded, and **which build is running**. Used by the deploy workflows' post-deployment verification and by the frontend status indicator. Production's response on 19 September 2026:

```json
{
  "name": "Linked Data Explorer Backend",
  "version": "2026.09.5",
  "environment": "production",
  "build": {
    "sha": "ec4792f09c289f8fee6c68da5184fd775a27ccc9",
    "shortSha": "ec4792f",
    "run": "19",
    "isTracked": true,
    "label": "build ec4792f · #19"
  },
  "status": "healthy",
  "services": {
    "triplydb": { "status": "up", "latency": 98 },
    "operaton": { "status": "up", "latency": 105 }
  },
  "shacl": {
    "complete": true,
    "layers": {
      "cpsv-ap": { "label": "CPSV-AP 3.2.0", "loaded": true },
      "ronl-custom": { "label": "RONL Custom", "loaded": true },
      "cprmv": { "label": "CPRMV 0.4.1", "loaded": true }
    }
  },
  "documentation": "/v1/openapi.json"
}
```

`version` names the release; `build` names the commit and workflow run, read from the `deploy/build-info.json` the deploy workflow writes into the artifact. `build` is tracked only when both `sha` and `run` are present — a missing or malformed file reports a local build and never affects `status`.

`utils/buildInfo.ts` reads `build-info.json` **once, at module load**, the same moment `version` is bound from `package.json`, so the two cannot disagree: a stale process can only report the build it started with. The read is deliberately not lazy. A zip deploy overwrites `build-info.json` while the previous process is still serving and restarts it afterwards, so a read on first use let the old process report the new `build.sha` — a false pass in the deploy gate, seen on the v2026.09.6 production promotion, where `build.sha` showed the new commit while `version` still read 2026.09.5. Eager reading closes that since v2026.09.7. `/v1/openapi.json` and `/v2/openapi.json` stay lazy on purpose (both come from `createOpenApiRouter`, the v2 one with `readOpenApiV2Document`): each reads its document on the first request and caches it, but does not cache a failed read, so a document that is not built yet is retried and surfaces as a `500` rather than being remembered as broken.

The deploy workflows wait until `build.sha` equals the commit they deployed and `shacl.complete` is `true` before they pass; see [Post-deployment verification](deployment.md#post-deployment-verification).

Since v2026.12.3 the response also carries `e2eFixtures` (schema `E2eFixturesStatus`): whether ACC's engine holds every bundle in `e2e-fixtures/` ([#414](https://github.com/open-regels/linked-data-explorer/pull/414)). It has four fields: `state`, one of `off`, `checking`, `in-sync` or `failed`; `checkedAt`, when the last check finished, `null` before the first; `deployed`, the process keys and decision files the last check deployed; and `problems`, one line per unit that failed. It is `off` everywhere except ACC, and it is reported only: it never changes `status` or the HTTP code. See [The e2e-fixtures sync](#the-e2e-fixtures-sync-acc).

**Every TriplyDB endpoint is probed** (since v2026.12.6). The check probes the default endpoint (`TRIPLYDB_ENDPOINT`) and, when a [read target](#read-target-v2026125) is configured, its DMN-discovery, RONL and facts endpoints, in parallel with the Operaton check and at most five seconds each, so a hung TriplyDB no longer holds the health check for up to 30 seconds. When the default endpoint is the read target's DMN-discovery endpoint, it is probed once. `services.triplydb` keeps its `status` and `latency`, and `services.triplydb.endpoints` adds each probed endpoint's `status`, `latency`, `url` (without credentials) and dataset. `services.triplydb.status` is `down` when any of them is.

**The HTTP code.** Either service down gives `status: degraded`, but only Operaton down also answers `503`. TriplyDB down answers `200`: it disables the views that read from it, not the API, the same reasoning the check already applied to an incomplete SHACL shape set. So a TriplyDB outage no longer fails the ACC or production deploy, and the deploy workflows warn about each endpoint that is down instead (see [Deployment](deployment.md#post-deployment-verification)); an Operaton outage still fails it. A check that fails outright reports `unhealthy` with `503`.

```
GET /v1/health/ready
```

Readiness, since v2026.12.4 ([#422](https://github.com/open-regels/linked-data-explorer/issues/422)): `200` with `status: ready`, the version and the build, as soon as the backend serves requests. That is after its migrations, because `startServer()` runs them before `listen()`. It makes no outbound call to TriplyDB, Operaton, the database or the SHACL shapes, so it does not change when one of them is down, and a CI job or a container probe can wait on it with only an Operaton engine running. It is in the OpenAPI contract as `getReadiness`, with the schema `Ready`, and the backend container image's health check calls it. `GET /v1/health` and `/api/health` are unchanged.

### DMN deploy and evaluate (v2026.08.2)

```
POST /v1/dmns/deploy
POST /v1/dmns/evaluate/:decisionKey
```

Two routes added for the CPSV Editor's DMN tab, which used to call Operaton
directly from the browser — blocked by CORS for a local dev origin. The browser
posts here; the backend talks to Operaton server-to-server.

`deploy` takes raw DMN XML and requires no pre-registered norm identifier, so an
uploaded or generated file with no registry entry can still be deployed. It wraps
`operatonService.deployDrd()`.

`evaluate/:decisionKey` is a **raw passthrough**: it forwards Operaton's response
byte-for-byte and status-for-status — the success array or the exception object —
rather than the usual `{ success, data }` envelope, because the calling tab
reads Operaton's own JSON. `evaluateRaw()` also passes the request body through
untouched, skipping the type inference `evaluateDecision()` applies for its
different caller contract; the DMN tab already builds Operaton-shaped bodies, so
re-wrapping would double-wrap them.

Both are described in the [API Specification](../reference/api-specification.md).

Since v2026.11.2, `deploy` behaves according to who calls it. With a token carrying `lde-author` (see [Sign-in](#sign-in)) it deploys without a tenant, as before. Without a token it makes a **test deploy** where `TEST_DEPLOY_ENABLED=true`, and answers `401 UNAUTHENTICATED` everywhere else. A token that is present but invalid, or lacks the role, is refused rather than treated as anonymous.

A test deploy goes to the Operaton tenant `TestOnly`:

- at most 10 per hour from one client address, taken from the last `X-Forwarded-For` entry, the one Azure's front end appends (`429 TEST_DEPLOY_RATE_LIMITED`). A slot is spent only by a test deploy that goes ahead: a DMN with no decision (`400`) or with a key already in use (`409`) spends none. The key lookup that decides the `409` runs before the slot, one engine read per decision key, each key looked up once;
- a model with more than 25 decisions (`MAX_TEST_DEPLOY_DECISIONS`) is refused with `400 INVALID_INPUT` before any engine call, which bounds that lookup; the largest example model has 7 (since v2026.12.3, [#358](https://github.com/open-regels/linked-data-explorer/issues/358));
- a decision key that already exists outside `TestOnly` is refused with `409 TEST_DEPLOY_KEY_EXISTS`; one that exists only under `TestOnly` gets a new version;
- the resource name is reduced to its stem plus `.dmn`, so an anonymous caller can only ever deploy a decision model, never a process;
- the answer adds `tenantId` and `expiresAt`, and an hourly sweep (`startTestDeployCleanup()` in `services/testDeploy.service.ts`) removes every `TestOnly` deployment 48 hours after its deploy time.

`evaluate/:decisionKey` stays open. It accepts `?tenantId=TestOnly` to evaluate a test deploy, and answers `400 INVALID_PARAM` for any other tenant.

```
GET /v1/dmns/deploy/options
```

Open, and takes no input. Answers `{ testDeploy: { enabled, tenantId, ttlHours } }`, so the CPSV Editor and this frontend can offer a test deploy without a build-time setting.

### Deploy target (v2026.09.6)

```
GET /v1/dmns/process/deploy-target
```

Answers which Operaton the backend deploys BPMN processes to, as
`{ operatonUrl }`. The deploy modal and the exported README ask this route
instead of reading the frontend's build-time `VITE_OPERATON_BASE_URL`, which is
**removed** — a build-time copy of the target can drift from the backend's
configured `OPERATON_BASE_URL`, and only the backend's value decides where a
process actually lands. The frontend caches a successful answer for the session;
a failure is **not** cached, so the modal names the target as soon as the backend
is reachable again.

### DMN discovery

```
GET /v1/dmns?endpoint={sparql_endpoint_url}
```

Queries TriplyDB for all `cprmv:DecisionModel` resources at the given endpoint. Returns models with full variable lists and governance/vendor metadata. Cached per endpoint for 5 minutes.

Since v2026.11.0 each model can also carry `requires` and `requiredBy`: the services its public service declares with `dct:requires`, and the services on the same endpoint that declare it. Each entry is a `ServiceLink` — the service URI, its `dct:title` (a Dutch title first, then an untagged one, then any other language, so the name does not change between refreshes), and its DMN identifier when that service has a DMN in the list — sorted by URI. A key is present only when its list is non-empty, and a failed `dct:requires` query leaves both out rather than failing the list. The links are context only; the backend does not act on them.

```
GET /v1/dmns/:identifier?endpoint={url}
```

Returns full metadata for a single DMN by its `dct:identifier` value.

```
GET /v1/dmns/enhanced-chain-links?endpoint={url}
```

Returns all chain links including both exact identifier matches and semantic `skos:exactMatch` matches. Each link includes a `matchType` field: `"exact"`, `"semantic"`, or `"both"`.

```
GET /v1/dmns/semantic-equivalences?endpoint={url}
```

Returns all variable pairs from different DMNs that share a `skos:exactMatch` concept URI.

```
GET /v1/dmns/cycles?endpoint={url}
```

Returns circular dependencies detected via semantic links (3-hop traversal).

### Chain discovery

```
GET /v1/chains?endpoint={url}
```

Returns all DMN pairs where an output variable of one model matches an input variable of another by exact identifier.

### Chain execution

```
POST /v1/chains/execute
```

Request body:

```json
{
  "chain": ["SVB_LeeftijdsInformatie", "SZW_BijstandsnormInformatie"],
  "inputs": { "geboortedatum": "1960-01-01" },
  "endpoint": "https://api.open-regels.triply.cc/..."
}
```

Executes the chain sequentially, flattening outputs into inputs between steps. Returns per-step results and combined final output. A chain that fails part-way answers with a problem-details error **and** keeps its partial result under `data`, so the steps that ran and their outputs are not lost.

```
POST /v1/dmns/drd/deploy
```

Assembles deployed DMNs into a single DRD and deploys it to Operaton. Requires `lde-author` since v2026.11.2. See [DRD Generation](drd-generation.md).

### eDOCS

```
GET  /v1/edocs/status
```

Reports whether the OpenText eDOCS document management system is reachable. It is the only eDOCS route left: the eDOCS writes belong to the RONL Business API, whose external task worker handles the RIP models' eDOCS steps, among them R2.1's *Aanmaken projectmap eDOCS* (`rip-edocs-projectmap`). The LDE backend had a worker of its own, subscribed to `rip-edocs-workspace` and `rip-edocs-document`; no model used those topics any more and RBA's worker subscribes to the same ones, so v2026.12.3 removed it ([#372](https://github.com/open-regels/linked-data-explorer/issues/372)). The three write routes that also existed — `POST /workspaces/ensure`, `POST /documents` and `GET /workspaces/:workspaceId/documents` — had no client, and v2026.11.2 removed them. The answer says whether stub mode is on (`EDOCS_STUB_MODE=true`, the default), in which the eDOCS service answers with fake data instead of calling eDOCS.

See [eDOCS Integration](edocs-integration.md), and the [API Specification](../reference/api-specification.md) for request and response details.

### TriplyDB proxy

```
POST /v1/triplydb/query
```

Request body:

```json
{
  "endpoint": "https://api.open-regels.triply.cc/...",
  "query": "SELECT ?s ?p ?o WHERE { ?s ?p ?o } LIMIT 5"
}
```

Runs a SPARQL query against a caller-supplied endpoint. **Every query the frontend's Query Editor sends comes through here** — the editor no longer fetches endpoints from the browser, and its former `api.allorigins.win` fallback proxy is gone. The endpoint passes the [outbound guard](#outbound-guard) first: it must be `https:`, carry no credentials and resolve to a public address, or the route answers `400 INVALID_INPUT` before any request is made.

#### Publishing (v2026.11.2)

```
GET  /v1/triplydb/publish-target
POST /v1/triplydb/publish
POST /v1/triplydb/update-service
POST /v1/triplydb/list-graphs
POST /v1/triplydb/test-connection
```

The CPSV Editor publishes through these routes (ttl-editor#234), so a TriplyDB token never reaches a browser. The backend publishes to the account named by `TRIPLYDB_BASE_URL` and `TRIPLYDB_ACCOUNT`, with `TRIPLYDB_API_TOKEN`; a caller's instance, account or token is ignored. Without an account and a token, or with a base URL that is not `https:` on a host in `TRIPLYDB_ALLOWED_HOSTS`, the backend still starts and these routes answer `503`. When the account and token are set but the base URL is refused, the backend names the reason at startup in a warning, *Publishing is off: TRIPLYDB_BASE_URL is refused*. A trailing slash on `TRIPLYDB_BASE_URL` is dropped.

- `publish-target` is open and returns `{ baseUrl, account }`, never the token. The CPSV Editor builds its required-services picker from it.
- `publish` requires `lde-author`. It takes `dataset`, `graph` (an IRI under `https://regels.overheid.nl/graphs/`), `filename`, `ttl` and optional `logos` (plain file names with `data:image/` URLs). It uploads the Turtle in place of the service's earlier graph (see [below](#replacing-the-earlier-publication)), then the logos as assets, then syncs the dataset's service. A failed upload, or an earlier publication that could not be replaced, answers `502` with TriplyDB's reason: the `message` of a JSON answer, only the status text of an HTML page such as a gateway error, and any other text cut at 200 characters. A failed logo or service sync does not fail the publish; it is reported in `logos[].ok` and in `serviceUpdated` and `serviceError`, and a failed logo is logged with its file name and reason. If the publish configuration cannot be built, the route answers `503` rather than leaving the request hanging. Every attempt writes one log line naming the user, organisation, service, graph, dataset and outcome. The token appears in no response and no log line.
- `update-service`, `list-graphs` and `test-connection` require `lde-author` and work on the server's account. Dataset and service names must follow TriplyDB's own rule, 1 to 40 letters, digits or hyphens, which also keeps a write inside the account. `test-connection` answers `404` only when TriplyDB says the dataset does not exist, and `502`, naming TriplyDB's status, for any other failure.

##### Replacing the earlier publication

TriplyDB cannot replace one graph. An upload under a name that is taken is stored as a new graph with `-1`, `-2` and so on behind the name, and the overwrite option of its API empties the whole dataset. `uploadTtl` in `services/triplydb.service.ts` therefore works in this order ([#480](https://github.com/open-regels/linked-data-explorer/issues/480)):

1. Upload the Turtle and follow the import job, asking once a second for at most 60 seconds.
2. When the job reports the name that was asked for, this was a first publication and nothing else happens.
3. When it reports a numbered name, delete the old graph, then rename the new one. The rename is tried twice.

Up to the delete, every failure leaves the earlier publication in place, and the backend takes the new graph away again when the old one could not be deleted. The `detail` of the `502` says what TriplyDB now holds, for example *The dataset now also holds the graph …; delete it in TriplyDB*, or under which name the new publication stands when the rename failed. Publications of one graph run one after another within one backend process. The id of a graph is checked before every delete, because a delete without an id would remove all graphs.

The answer to a publish that worked has the shape it had. The backend only replaces the graph of the service it publishes. It leaves every other graph alone, also one whose name ends in a number, because that can be on purpose.

#### Read target (v2026.12.5)

```
GET /v1/triplydb/read-target
```

Which TriplyDB the explorers and editors read from ([#335](https://github.com/open-regels/linked-data-explorer/issues/335)). It needs no token and returns the base URL, the account and three SPARQL endpoints built from them: `dmnDiscovery`, `ronl` and `facts`. `TRIPLYDB_BASE_URL` and `TRIPLYDB_ACCOUNT` therefore drive reads as well as publishing; `TRIPLYDB_API_TOKEN` stays publish-only, and the token is never part of the answer. Without an account, or with a base URL that is plain `http:` or on a host outside `TRIPLYDB_ALLOWED_HOSTS`, the route answers `503` *TriplyDB not configured*. When the account is set but the base URL is refused, the start-up log names the reason in a warning, *TriplyDB reads are off: TRIPLYDB_BASE_URL is refused*. The Linked Data Explorer's frontend takes its preset endpoints from it; see [Frontend](frontend.md#sparql-service).

The route has its own router, `routes/triplydb.readTarget.routes.ts`, and its own registry entry in the *Discovery* group, registered before `/v1/triplydb`, so the root page lists it ([#444](https://github.com/open-regels/linked-data-explorer/issues/444)). The deprecated `/api/triplydb` alias does not serve it; only the `/v1` path exists.

**The backend's own TriplyDB reads use the configured instance too.** `GET /v1/triplydb/assets`, the organisation logo lookup in the SPARQL service and the vendor logo lookup build the assets URL on `TRIPLYDB_BASE_URL` (`utils/triplydbAssets.ts`). The base must pass the same check as the read target and publishing; if it does not, the assets route answers `503` *TriplyDB not configured* without fetching, so a caller's Bearer token is never forwarded to an unchecked host, and the logo lookups make no request. Asset URLs are recognised by their path rather than their host, but a lookup only ever goes to the configured instance.

### Norms

#### `GET /v2/norms`

```
GET /v2/norms?valid_on={YYYY-MM-DD}&rulesetid={ruleset}&cprmv_version={0.3.0|0.3.2|0.4.1}&endpoint={url}
```

The norms in force on `valid_on` (default: today, Europe/Amsterdam), in CPRMV `0.4.1` unless another version is requested. Per ruleset, the rules of the latest period starting on or before `valid_on`. Same envelope as v1 plus `valid_on`; `dataset_versions` is narrowed to the selected periods. Implemented as `getNormsInForce` in `norms.service.ts` (the date selection runs in code, not SPARQL) and `norms.v2.routes.ts`; described in `openapi/openapi.v2.yaml`, served at `/v2/openapi.json`. See the [stability contract](../reference/api-stability.md#v2norms).

`/v1/norms` below is deprecated (sunset 2028-11-01) and carries `Deprecation`, `Sunset` and `Link` headers.

```
GET /v1/norms?endpoint={url}&rulesetid={ruleset}&applicable_date={YYYY-MM-DD}&cprmv_version={0.3.0|0.3.2|0.4.1}
```

Returns all `cprmv:Rule` paths and norms from the configured TriplyDB endpoint in the publish format consumed by the SPARQL editor's norm publisher. Each rule object mirrors the `cprmv-example.json` shape exactly: fully-qualified RDF/CPRMV keys for `type`, `id`, `definition`, and `contains`; short keys for `situatie`, `norm`, `per`, `rulesetid`, `applicable_date`, and `rule_id_path`. The fully-qualified keys carry the namespace of the **selected `cprmv_version`** (see below).

Parent rules and their `cprmv:contains` children are aggregated into a single nested object per parent. Key insertion order is preserved across runs:

```
type, id, definition, contains?, situatie?, norm?, per?, rulesetid, applicable_date, rulesetid_index, rule_id_path, rule_id_path_key
```

Three fields are derived from `rule_id_path` and emit JSON `null` when the path does not match the canonical `<rulesetid>_<YYYY-MM-DD>_<index>[, <rest>]` shape:

| Field              | Source from `rule_id_path`                                 | Example                              |
| ------------------ | ---------------------------------------------------------- | ------------------------------------ |
| `applicable_date`  | The `_YYYY-MM-DD_` segment                                 | `"2025-07-01"`                       |
| `rulesetid_index`  | The integer after the date                                 | `0`                                  |
| `rule_id_path_key` | Path with date and index removed; stable across versions   | `"BWBR0002471, Artikel 2, lid 6"`   |

The response envelope also carries an `aggregations` block alongside `rules`:

```
data: {
  total: <number>,
  aggregations: { norms_per_rulesetid: { "<rulesetid>": <count>, ... } },
  rules: [...]
}
```

Counts are over the filtered result set, so `total` equals the sum of all `norms_per_rulesetid` values. Use this to render ruleset-level summaries without re-counting on the client.

**Dataset versioning and HTTP cache headers**

Each BWB ruleset (BWBR0002471, BWBR0015703, …) carries per-ruleset version metadata, published by the CPSV editor (see [CPRMV RuleSet / Dataset Generation](../../cpsv-editor/developer/cprmv-dataset-generation.md)). **Where that metadata lives depends on `cprmv_version`:** for `0.3.0`/`0.3.2` it is a `cprmv:Dataset` resource (with `dct:issued` + `dcat:version`); for `0.4.1` there is no `cprmv:Dataset` and it is read from the `cprmv:RuleSet` instead (`cprmv:validFrom`, which also serves as `published_at` — see the table below). A single ruleset can have multiple records — different applicable periods of the same law (e.g. BWBR0015703 at `2025-01-01` and `2026-01-01`) are **concurrent and equally authoritative**, not competing versions. A single `/v1/norms` response can span multiple rulesets, each carrying multiple records; the envelope therefore carries a `dataset_versions` map keyed by `cprmv:rulesetId`, where each value is a **list** of records:

```json
"dataset_versions": {
  "BWBR0015703": [
    {
      "version": "2026-01-01",
      "published_at": "2026-05-15T06:57:21Z",
      "title": "Participatiewet"
    },
    {
      "version": "2025-01-01",
      "published_at": "2026-05-15T07:45:36Z",
      "title": "Participatiewet"
    }
  ],
  "BWBR0044894": [
    { "version": null, "published_at": "2026-05-15T07:45:36Z", "title": null }
  ]
}
```

The list is pre-sorted: **`version` descending with nulls at the end, ties broken by `published_at` descending**. Element `[0]` is the most-recent applicable version of that ruleset.

Three per-entry fields:

| Field          | Source (0.3.x / 0.4.1)        | Notes |
| -------------- | ----------------------------- | ----- |
| `version`      | `dcat:version` / `cprmv:validFrom` | **Now present for every ruleset.** Since v1.10.5 the editor derives each ruleset's version from the BWB date its own rules carry (their `ruleIdPath`), so non-primary rulesets are versioned too. (`null` only survives for legacy data published before that change.) |
| `published_at` | `dct:issued` / `cprmv:validFrom` | **0.3.x:** the `cprmv:Dataset` publication timestamp — changes on every (re-)publication, the primary cache-validity signal. **0.4.1:** there is no `dct:issued`, so `cprmv:validFrom` doubles as `published_at` (see caveat below). |
| `title`        | `dct:title`                   | Primary ruleset only — the editor only knows the human title of the service's `legalResource`. `null` for non-primary rulesets. |

!!! warning "0.4.1 cache caveat"
    On `/v1/norms` with `cprmv_version=0.4.1`, `published_at` equals `cprmv:validFrom` (the applicable date), not a publication timestamp. Re-publishing a RuleSet **with the same `validFrom`** but changed rule values does **not** change the ETag/`Last-Modified`, so a client that revalidates a cached `0.4.1` response keeps getting `304 Not Modified`: the v1 ETag does not change until a later period is published. `/v2/norms` does not have this caveat, because its ETag also signs a digest of the selected rules (`digestRules` in `utils/etag.ts`), so a correction within a period changes it. `0.3.x` does not have it either (`dct:issued` advances on every publish).

**CPRMV version selection (`?cprmv_version=`)**

The optional `cprmv_version` query parameter selects which CPRMV vocabulary version the endpoint **queries and emits** — one of `0.3.0`, `0.3.2`, or `0.4.1` (anything else → `400 INVALID_PARAM`). It defaults to `0.3.0`, preserving the historical behaviour. The chosen value is echoed back in the `cprmv_version` envelope field, and the fully-qualified rule keys (`type`, `id`, `definition`, `contains`) carry that version's namespace:

| `cprmv_version` | Namespace bound to `cprmv:` | Per-ruleset metadata source |
| --------------- | --------------------------- | --------------------------- |
| `0.3.0` (default) | `https://cprmv.open-regels.nl/0.3.0/` | `cprmv:Dataset` |
| `0.3.2` | `https://cprmv.open-regels.nl/0.3.2/` | `cprmv:Dataset` |
| `0.4.1` | `https://standaarden.open-regels.nl/standards/cprmv/0.4.1#` | `cprmv:RuleSet` |

All three versions carry **flat `cprmv:Rule` resources with identical predicates** (`id`, `definition`, `rulesetId`, `ruleIdPath`, `situatie`, `norm`), so the rules query is one shape with the namespace swapped. The selected version is threaded through the rules query, the dataset-metadata query (cache keyed by endpoint **+ version**), the output keys, the `cprmv_version` field, and the ETag signature — so different versions never share a cache entry.

!!! warning "Changed semantics"
    `cprmv_version` previously described "the vocabulary the backend speaks, independent of the data". It now reflects the **requested** version and therefore the namespace of the data returned. Callers that pinned to `0.3.0` see no change (it is the default).

When **every** rulesetid in the response has at least one `dataset_versions` entry, the response carries strong HTTP cache headers:

```
ETag: "3c899856"
Last-Modified: Fri, 15 May 2026 07:45:36 GMT
Cache-Control: public, max-age=3600
```

The `ETag` is an opaque 8-hex hash over every `(version, published_at)` pair in `dataset_versions` plus all request parameters that affect the response shape. On `/v2/norms` the ETag also signs the resolved `valid_on`, an `api: 'v2'` marker and a 16-hex digest of the selected rules. `title` is deliberately excluded — informational only, and a title-only update would arrive as a new `dct:issued` anyway. `Last-Modified` is the maximum `published_at` across *all* records in the response (not just the first per ruleset), so a consumer's `If-Modified-Since` returns `304 Not Modified` only when nothing in their query has been republished.

Conditional requests are honoured via Express's `req.fresh`:

```http
GET /v1/norms HTTP/1.1
If-None-Match: "3c899856"
```

For single-rulesetid queries (`?rulesetid=<id>`), the 304 check happens **before** the expensive rules SPARQL query — only the cheap (cached) metadata query runs for a 304 response. For multi-rulesetid queries the rules query must run first to know which rulesetids appear in the response.

When **any** rulesetid in the response lacks `cprmv:Dataset` records, `Cache-Control: no-cache` is set and `ETag` / `Last-Modified` are omitted. Safe-by-default: consumers must always refetch until every BWB they query has been published with at least one `cprmv:Dataset` record. During the rollout-from-scratch period this means caching kicks in progressively as Datasets are published.

Dataset metadata is cached in-memory for 60 seconds, keyed by endpoint URL **and `cprmv_version`** (so the `cprmv:Dataset` and `cprmv:RuleSet` metadata queries never share a cache entry).

**Query parameters** (all optional, may be combined):

| Parameter         | Description                                                                                                                                                          |
| ----------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `endpoint`        | SPARQL endpoint URL. Defaults to `config.triplydb.endpoint` (`TRIPLYDB_ENDPOINT`) when omitted, matching the pattern used by `/v1/dmns`.                             |
| `rulesetid`       | Exact-match filter on `cprmv:rulesetId` (e.g. `BWBR0015703`). Must match `/^[A-Za-z0-9_-]+$/` or the request is rejected with `400 INVALID_PARAM`.                   |
| `applicable_date` | Filter on the dated segment of `cprmv:ruleIdPath` (e.g. `2026-01-01` matches paths containing `_2026-01-01_`). Must match `/^\d{4}-\d{2}-\d{2}$/` or `400`.          |
| `cprmv_version`   | CPRMV vocabulary version to query and emit: one of `0.3.0`, `0.3.2`, `0.4.1` (else `400 INVALID_PARAM`). Defaults to `0.3.0`. Selects the `cprmv:` namespace and the metadata model (`cprmv:Dataset` vs `cprmv:RuleSet`) — see the **CPRMV version selection** subsection above. |

A `rulesetid` or `cprmv_version` that arrives as an array (`?rulesetid[]=X`) is rejected with `400 INVALID_PARAM`, on `/v1/norms` and `/v2/norms` alike.

Validated filter values are applied as SPARQL `FILTER` clauses server-side: exact-match on `?rulesetId` and `CONTAINS(STR(?ruleIdPath), "_<date>_")`. Filters are interpolated only after passing the regex gate, making SPARQL injection impossible. `cprmv_version` selects a namespace rather than a filter, so it is validated against the supported set rather than a character-class regex.

**Example response — flat rule** (most common; no `contains` key):

```json
{
  "success": true,
  "data": {
    "total": 1,
    "dataset_versions": {
      "BWBR0015703": [
        {
          "version": "2026-01-01",
          "published_at": "2026-05-15T06:57:21Z",
          "title": "Participatiewet"
        },
        {
          "version": "2025-01-01",
          "published_at": "2026-05-15T07:45:36Z",
          "title": "Participatiewet"
        }
      ]
    },
    "cprmv_version": "0.3.0",
    "aggregations": {
      "norms_per_rulesetid": {
        "BWBR0015703": 1
      }
    },
    "rules": [
      {
        "http://www.w3.org/1999/02/22-rdf-syntax-ns#type": "https://cprmv.open-regels.nl/0.3.0/Rule",
        "https://cprmv.open-regels.nl/0.3.0/id": "onderdeel a.",
        "https://cprmv.open-regels.nl/0.3.0/definition": "een alleenstaande van 18, 19 of 20 jaar: € 337,98;",
        "situatie": "een alleenstaande van 18, 19 of 20 jaar",
        "norm": "337,98",
        "rulesetid": "BWBR0015703",
        "applicable_date": "2025-07-01",
        "rulesetid_index": 0,
        "rule_id_path": "BWBR0015703_2025-07-01_0, Artikel 20, lid 1, onderdeel a.",
        "rule_id_path_key": "BWBR0015703, Artikel 20, lid 1, onderdeel a."
      }
    ]
  },
  "timestamp": "2026-05-14T14:00:00.000Z"
}
```

**Example response — rule with nested children** (conditional `contains` map; emitted only when the parent has `cprmv:contains` links to sub-rules):

```json
{
  "success": true,
  "data": {
    "total": 1,
    "dataset_versions": {
      "BWBR0015703": [
        {
          "version": "2026-01-01",
          "published_at": "2026-05-15T06:57:21Z",
          "title": "Participatiewet"
        },
        {
          "version": "2025-01-01",
          "published_at": "2026-05-15T07:45:36Z",
          "title": "Participatiewet"
        }
      ]
    },
    "cprmv_version": "0.3.0",
    "aggregations": {
      "norms_per_rulesetid": {
        "BWBR0015703": 1
      }
    },
    "rules": [
      {
        "http://www.w3.org/1999/02/22-rdf-syntax-ns#type": "https://cprmv.open-regels.nl/0.3.0/Rule",
        "https://cprmv.open-regels.nl/0.3.0/id": "onderdeel r.",
        "https://cprmv.open-regels.nl/0.3.0/definition": "inkomsten uit arbeid van een alleenstaande ouder ...",
        "https://cprmv.open-regels.nl/0.3.0/contains": {
          "onderdeel 1°.": {
            "http://www.w3.org/1999/02/22-rdf-syntax-ns#type": "https://cprmv.open-regels.nl/0.3.0/Rule",
            "https://cprmv.open-regels.nl/0.3.0/id": "onderdeel 1°.",
            "https://cprmv.open-regels.nl/0.3.0/definition": "hij de volledige zorg heeft voor een tot zijn last komend kind tot 12 jaar,"
          },
          "onderdeel 2°.": {
            "http://www.w3.org/1999/02/22-rdf-syntax-ns#type": "https://cprmv.open-regels.nl/0.3.0/Rule",
            "https://cprmv.open-regels.nl/0.3.0/id": "onderdeel 2°.",
            "https://cprmv.open-regels.nl/0.3.0/definition": "de periode van zes maanden, bedoeld in onderdeel n, is verstreken, en"
          }
        },
        "situatie": "inkomsten uit arbeid van een alleenstaande ouder ...",
        "norm": "173,87",
        "per": "maand, gedurende een aaneengesloten periode van maximaal 30 maanden, ...",
        "rulesetid": "BWBR0015703",
        "applicable_date": "2025-07-01",
        "rulesetid_index": 0,
        "rule_id_path": "BWBR0015703_2025-07-01_0, Artikel 31, lid 2, onderdeel r.",
        "rule_id_path_key": "BWBR0015703, Artikel 31, lid 2, onderdeel r."
      }
    ]
  },
  "timestamp": "2026-05-14T14:00:00.000Z"
}
```

!!! note "`contains` is not produced by the current editor"
    The nested-children shape above is materialised *only when* `cprmv:contains` triples are
    present in TriplyDB. Since CPSV editor v1.10.5 those are **not** emitted: nested
    sub-clauses (enumeration items such as *"onderdeel 1°./2°./3°."*) are **folded into the
    parent rule's `cprmv:definition`** on import rather than published as `cprmv:contains`
    children. The endpoint keeps the `OPTIONAL { ?rule cprmv:contains … }` branch for
    backward compatibility with any legacy data, but current acceptance/production responses
    are flat (the parent definition carries the full legal text). The `per` field is likewise
    only populated when a `cprmv:per` triple exists.

**Example requests:**

```
GET /v1/norms
GET /v1/norms?rulesetid=BWBR0015703
GET /v1/norms?applicable_date=2026-01-01
GET /v1/norms?rulesetid=BWBR0015703&applicable_date=2026-01-01
GET /v1/norms?cprmv_version=0.4.1
GET /v1/norms?cprmv_version=0.3.2&rulesetid=BWBR0015703
GET /v1/norms?endpoint=https://api.open-regels.triply.cc/datasets/stevengort/RONL/services/RONL/sparql
```

---

### Asset storage
```
GET    /v1/assets/bpmn
POST   /v1/assets/bpmn
DELETE /v1/assets/bpmn/:id
GET    /v1/assets/bpmn/by-bpmn-id/:bpmnProcessId

GET    /v1/assets/forms
POST   /v1/assets/forms
DELETE /v1/assets/forms/:id

GET    /v1/assets/documents
POST   /v1/assets/documents
DELETE /v1/assets/documents/:id
```

Persists BPMN processes, form schemas, and document templates to PostgreSQL. Reads are open. Every write — the `POST` and `DELETE` routes and the deploy mark, `PATCH /v1/assets/bpmn/:id/deploy` — requires `lde-author` since v2026.11.2 (see [Sign-in](#sign-in)). All routes return `503 DB_NOT_CONFIGURED` when `DATABASE_URL` is absent. The upserts, the deploy mark and the ROPA delete validate their input before it reaches Postgres and answer `400 INVALID_INPUT` with a detail naming every field that failed; the checks follow the database's own constraints, and a blank title, id or name is refused on the fields that identify a record.

A stored process is unique per organisation and process id. `POST /v1/assets/bpmn` answers `409 PROCESS_ID_TAKEN` when another stored process in the same organisation already has the `bpmnProcessId`, and writes nothing; the problem carries `bpmnProcessId`, `organization` and `existing` (`id`, `name` and `status` of the process that holds the id), so the Modeler can offer to replace that process or rename the new one. `GET /v1/assets/bpmn/by-bpmn-id/:bpmnProcessId` takes an optional `?organization=` that limits the lookup to one organisation, an empty value meaning rows without one; without it every organisation's rows count. See [Asset Storage](asset-storage.md) for the service architecture and the [API Specification](../reference/api-specification.md) for request and response shapes.

---

## Database

The backend connects to a PostgreSQL database via a `pg.Pool`. The pool is initialised in `src/db/pool.ts` when `DATABASE_URL` is present in the environment. If the variable is absent, `pool` is `null` and all asset endpoints respond with `503`.

Schema migrations run automatically on startup via `migrate()` in `src/db/migrate.ts`, called from `startServer()` through `migrateOrExit()` (`src/db/migrateOrExit.ts`) before `app.listen()`. When they fail, `migrateOrExit()` logs *[DB] Database migrations failed; stopping* with the reason, the connection string replaced by `[DATABASE_URL]`, and exits with code 1; before v2026.12.4 an unreachable database ended the process on an unhandled rejection that did not say why. The migration is idempotent: it creates tables and indexes only where they do not exist, and its data steps are safe to repeat. Before it creates the unique index on organisation and process id, it archives and removes duplicate stored processes (see [Asset Storage](asset-storage.md#migrations)).
```
src/db/
├── pool.ts       — pg.Pool initialisation, error listener, null-if-unconfigured guard
└── migrate.ts    — idempotent DDL for the nine tables and one view, duplicate resolution, unique index
```

As of v1.9.9, `process_definitions` carries a `board_owner` column that records the owning board chosen (or auto-derived from candidate groups) at deploy time. It is set from the deployed BPMN's process-level `camunda:property boardOwner` and surfaced through `/bundles/public`, so downstream consumers (the ronl-business-api Procesbibliotheek and archive split) can group processes by board.

See [PostgreSQL Deployment](deployment-postgresql.md) for Azure provisioning.

---

## SPARQL service

`sparql.service.ts` builds and executes all SPARQL queries against TriplyDB. Key functions:

```typescript
findAllDmns(endpoint: string): Promise<DmnModel[]>
findEnhancedChainLinks(endpoint: string): Promise<EnhancedChainLink[]>
findSemanticEquivalences(endpoint: string): Promise<SemanticEquivalence[]>
```

The `findEnhancedChainLinks` query uses a `BIND(IF(...))` pattern to categorise each link as `exact`, `semantic`, or `both`, then expands `both` entries into two separate records post-query. This is the mechanism described in [Enhanced Validation](enhanced-validation.md).

`getServiceRequirements` fetches every `dct:requires` pair on the endpoint in one query, run side by side with the aggregated vendor-count query. It deduplicates the pairs, keeping for each service the best title: `@nl`, then untagged, then any other language. A service with titles in several languages yields one pair, and its name does not depend on the order the rows arrive in. It also drops self-links. `attachServiceLinks` then sets `requires` and `requiredBy` on each DMN, matched on its service URI. Like the vendor counts, the query degrades to an empty list on failure.

A separate `norms.service.ts` handles the `cprmv:Rule` publish-format query backing `/v1/norms`. It builds the query dynamically — filter clauses (rulesetid exact-match, applicable date `CONTAINS`) are injected only after upstream regex validation — then aggregates parent/child rows into nested objects with deterministic key ordering matching `cprmv-example.json`. The same file holds the `/v2/norms` selection: `selectInForce` picks, per ruleset, the latest period starting on or before `valid_on`; `narrowDatasetVersions` narrows `dataset_versions` to that period's records; and `getNormsInForce` runs the v1 rules query without a date filter and applies both, so the date never reaches SPARQL. What the two route versions share — input validation, cache headers and the JSON envelope — lives in `routes/norms.shared.ts`, so they cannot drift apart on those parts.

---

## Orchestration service

`orchestration.service.ts` executes sequential chains:

1. Fetch DMN metadata for each step from the SPARQL service (cached)
2. For the first step, use the user-supplied inputs
3. For each subsequent step, build inputs by:
   - Flattening all previous step outputs into a single map
   - For semantic matches: rename output variable keys to match the expected input identifiers
   - Merge with any additional user-supplied inputs
4. Call `operaton.service.ts` for each step
5. Accumulate results

Variable flattening means a semantic chain like `heeftJuisteLeeftijd → leeftijd_requirement` is transparently bridged — the output value is passed under the input's expected key.

---

## Operaton service

`operaton.service.ts` calls the Operaton REST API:

```
POST {OPERATON_BASE_URL}/decision-definition/key/{decisionRef}/evaluate
```

Request payload maps to Operaton's variable format:

```json
{
  "variables": {
    "geboortedatum": { "value": "1960-01-01", "type": "String" }
  }
}
```

For DRD execution, the same endpoint is used with the DRD entry-point identifier. Operaton handles internal decision dependency evaluation.

**Authentication.** Operaton's REST API requires a login (since v2026.11.1). `utils/operaton-auth.ts` builds basic-auth credentials from `OPERATON_USERNAME` and `OPERATON_PASSWORD`, and the shared axios client sends them on every call; the health probe uses the same helper. When either value is missing nothing is sent, which local development and the tests rely on. On ACC and production `validateConfig` refuses to start without both.

**Path values are encoded.** Every value placed in an engine URL path — the decision key of both evaluate calls, and the key and definition id behind `fetchDmnXml` — goes through `utils/engine-segment.ts`. `engineSegment()` percent-encodes the value, leaves `:` readable for definition ids (`key:version:uuid`), and throws on an empty value, `.` or `..`. Express decodes route parameters before a handler sees them, so without this a request could reach a different engine endpoint under the backend's credentials.

---

## eDOCS service

`edocs.service.ts` wraps the OpenText eDOCS REST API. It authenticates once via `POST /connect`, caches the `X-DM-DST` session token, and re-authenticates automatically on `401`/`403`. Key methods:

```typescript
ensureWorkspace(projectNumber: string, projectName: string): Promise<EdocsWorkspaceResult>
uploadDocument(workspaceId: string, filename: string, contentBase64: string, metadata: EdocsDocumentMetadata): Promise<EdocsDocumentResult>
getWorkspaceDocuments(workspaceId: string): Promise<...>
healthCheck(): Promise<{ status: 'up' | 'down' | 'stub' }>
```

When `EDOCS_STUB_MODE=true`, all methods return realistic fake data and log what they would have done. The stub is transparent to all callers.

---

## The e2e-fixtures sync (ACC)

Since v2026.12.3 the ACC backend keeps ACC's Operaton engine in step with the repository's `e2e-fixtures/`, the bundles the RONL Business API's E2E suite runs against ([#414](https://github.com/open-regels/linked-data-explorer/pull/414)). Three modules do it:

- `services/e2eFixtures.units.ts` — `loadFixtureUnits()` reads `e2e-fixtures/manifest.json` into **decision units** (the files under `sharedDecisions.files`), **process units** (one per process entry of each tenant, carrying the payload the Modeler sends: BPMN, sub-processes, and the forms and documents the BPMNs reference) and the **external decision keys** (`sharedDecisions.external`). Each unit's deployment name is `e2e-fixtures:<unit>:<sha12>`, the first 12 characters of a SHA-256 over its files with line endings normalised, the sync version and, for a process, the board owner derived from its candidate groups. An entry that cannot be built comes back with a problem instead of stopping the others.
- `services/processBundleDeploy.ts` — `deployProcessBundle()` deploys a process bundle to Operaton and records it in the asset store. `POST /v1/dmns/process/deploy` and the sync both call it, so both deploy alike; validation, the target check and the response stay in the route.
- `services/e2eFixtures.sync.ts` — `startFixtureSync()` runs the check, using three engine reads in `operaton.service.ts`: `latestProcessDeploymentName`, `hasDeploymentNamed` and `missingUntenantedDecisions`.

The check deploys the decision units first, because the processes call them, then the process units, one unit at a time:

- a **decision unit** is in step when a deployment with its name exists and every key it holds has an untenanted definition; otherwise it is deployed untenanted, as a signed-in author's DRD deploy is. A newer version deployed by someone else is left alone;
- an **external decision** (the zorgtoeslag decision, which the CPSV Editor publishes) is never deployed, only checked: a missing key is a problem;
- a **process unit** is in step when the latest version of its key under its tenant comes from a deployment with exactly its name; otherwise it is deployed through `deployProcessBundle()`.

A unit that fails is reported and tried again at the next check. Its problem line names the unit and the engine's error, cut to 300 characters.

**When it runs.** Only where `E2E_FIXTURES_SYNC` is set, which is ACC alone. Its value must be the engine in `OPERATON_BASE_URL` (a trailing slash aside), so a setting copied to another tier cannot deploy into another engine: on a mismatch nothing is deployed and the state is `failed`. When it matches, the backend checks once at start-up, inside the `app.listen()` callback without blocking it, and then every 15 minutes. A check that is still running when the next is due is not started twice. The fixtures are read from `E2E_FIXTURES_ROOT` when set, otherwise from `<package root>/e2e-fixtures`, where the ACC deploy package carries them, or else the repository's `e2e-fixtures/` in a checkout.

**What it reports.** The state is on [`/v1/health`](#health) as `e2eFixtures`: `checking` while a check runs (the previous results stay visible until it finishes), then `in-sync` or `failed`. The ACC deploy workflow waits for `in-sync`; see [Deployment](deployment.md#post-deployment-verification).

---

## Logging

Winston structured logging with JSON output; every JSON line carries its own `timestamp` (since v2026.11.3). All service calls log at `[INFO]` level with context (endpoint, query length, result count, latency). Errors log at `[ERROR]` with stack traces. Log level is configurable via `LOG_LEVEL` environment variable.

---

## Error handling

Every error the API produces itself is an **RFC 9457 problem details** response, `application/problem+json`:

```json
{
  "type": "about:blank",
  "title": "Bad Request",
  "status": 400,
  "detail": "…",
  "instance": "/v1/dmns",
  "code": "INVALID_INPUT"
}
```

`code` is an extension member and the field callers branch on — `INVALID_INPUT`, `MALFORMED_BODY`, `PAYLOAD_TOO_LARGE`, `DB_NOT_CONFIGURED` and so on. `type` is `about:blank`, because there is no documentation page per kind of problem and a URL that does not resolve would be worse than none. `instance` is the request path without its query string. Success responses are unchanged and keep `{ success: true, data }`.

This replaced five different envelopes in v2026.09.5. `POST /v1/dmns/evaluate/:decisionKey` is the one exception: it passes Operaton's own errors through unchanged, because its caller reads Operaton's JSON.

`middleware/error.middleware.ts` is the central handler. It answers a body that does not parse with **400 `MALFORMED_BODY`**, a body over the 10 MB limit with **413 `PAYLOAD_TOO_LARGE`** naming that limit, and other body-parser failures with the parser's own status as `INVALID_BODY` — recognising parser errors by type, so an arbitrary thrown error carrying a `status` property still answers 500 rather than choosing its own response. Stack traces and internal context never reach the client.

---

## Performance

**Targets:**

| Operation               | Target   |
| ----------------------- | -------- |
| Chain execution         | < 1000ms |
| Health check response   | < 100ms  |
| DMN list query          | < 500ms  |
| API response time (p95) | < 200ms  |

**Production baselines (Heusdenpas chain, 3 DMNs):**

| Measurement                              | Observed  |
| ---------------------------------------- | --------- |
| Full chain execution                     | ~827ms    |
| Health check (incl. TriplyDB + Operaton) | ~180ms    |
| DMN discovery (SPARQL + parsing)         | ~350ms    |
| TriplyDB round-trip latency              | 150–200ms |
| Operaton per-DMN execution               | 80–120ms  |

### Caching — one utility, a named registry

Since v2026.09.6 the hand-rolled caches are replaced by one TTL utility
(`utils/ttl-cache.ts`) whose instances **register themselves by name**. The cache
routes therefore report and clear across every cache rather than a hardcoded
list:

| Route | Does |
|---|---|
| `GET /v1/cache/stats` | Cache age and entry count, per named cache. Expired entries are not counted |
| `DELETE /v1/cache/clear` | Clears every registered cache |

| Cache | TTL | Why |
|---|---|---|
| `dso-activiteit` | 5 minutes | Activity detail is the hottest DSO read — the DSO Explorer's child-activity fan-out calls it once per child and discards the names on every re-render |
| DMN caches | 5 minutes | The existing per-endpoint SPARQL discovery caches |

Entries that are never read again are now evicted rather than retained for the
process lifetime; before v2026.09.6 an 8.7 MB annotation graph per municipality
could sit in memory indefinitely. DSO activity data does change, so the staleness
a five-minute TTL admits is deliberate and `DELETE /v1/cache/clear` is the escape
hatch.

The frontend keeps a separate, smaller cache for the activity dossier, keyed
`env|datum|urn`. It stores the **promise** rather than the resolved value, so
concurrent calls for one key dedupe, and it evicts on failure so one bad response
cannot permanently block a retry.

---

## Security

**HTTP headers** — [Helmet](https://helmetjs.github.io/) is configured to set comprehensive security headers on all responses, including `Content-Security-Policy`, `X-Content-Type-Options`, `X-Frame-Options`, and `Strict-Transport-Security`.

**CORS** — only origins listed in `CORS_ORIGIN` are permitted. In production this is restricted to `https://linkeddata.open-regels.nl` and `https://cpsv.open-regels.nl`; acceptance also admits both tiers of the IOU architecture documentation site. Any other origin gets an ordinary response with no `Access-Control-Allow-Origin` header, which the browser then refuses — **except on the five public read-only mounts**, `/v1/ropa/public`, `/v1/bundles/public`, `/v1/dso/map/public` (since v2026.12.0), `/v1/openapi.json` and `/v2/openapi.json`, which answer any origin for `GET` and `OPTIONS` by design. `isPublicPath` matches those mounts or a path below them, never a sibling route that shares the prefix; see [RoPA Records — the public routes](ropa-records.md#public-route-v1ropapublic).

<a id="sign-in"></a>**Sign-in** — since v2026.11.2 ([#163](https://github.com/open-regels/linked-data-explorer/issues/163)), the routes that change shared state require an access token from the Keycloak realm `ronl`, sent as `Authorization: Bearer`. `middleware/auth.middleware.ts` checks it with `jsonwebtoken` and `jwks-rsa` against the realm's published keys. The token must be an access token (`typ` `Bearer`; an ID token carries the realm roles too, and is refused), signed RS256 by the realm, issued to a client listed in `AUTH_CLIENTS`, and carry the realm role `lde-author`. The default for `AUTH_CLIENTS` is `linked-data-explorer,ttl-editor,lde-e2e`, and `linked-data-explorer,ttl-editor` on production, which has no `lde-e2e` client.

- `requireAuthor` answers `401 UNAUTHENTICATED` when the token is missing, invalid or expired, and `403 FORBIDDEN` when the role is missing. When the realm's signing keys cannot be fetched (Keycloak down or unreachable), it answers `503 AUTH_UNAVAILABLE` and logs an error, because signing in again cannot help. A token naming a key the realm does not have (`SigningKeyNotFoundError`) is a `401`. jwks-rsa allows ten key fetches a minute, and only unknown key IDs spend them; once they are spent (`JwksRateLimitError`), the token is refused with `401` too, not reported as an outage, so tokens with made-up key IDs cannot fake one (since v2026.12.3, [#358](https://github.com/open-regels/linked-data-explorer/issues/358)). Both refusals are logged at warn level with the token's `kid`; only a failed fetch logs an error.
- `requireBatch`, used only by the two [DSO map](dso-quality-map.md#the-api) routes under `/v1/dso/map/runs`, makes the same check with another role and client, both `lde-batch` by default (since v2026.12.0). An `lde-author` token does not open these routes, and the batch's token opens no other.
- `optionalAuthor`, used only by `POST /v1/dmns/deploy`, lets a request without an `Authorization` header through anonymously, but checks a header that is present exactly as `requireAuthor` does.

The closed routes are the deploys (`/dmns/drd/deploy` and `/dmns/process/deploy`), the asset and RoPA writes, `DELETE /cache/clear` and the four TriplyDB writes. They are closed on `/v1` and on the deprecated `/api/*` aliases alike, and `routes/write-auth.test.ts` checks every mount. Reads, validation, SPARQL queries and chain execution stay open. The OpenAPI document declares a `bearerAuth` scheme on 19 operations, the two DSO map ones included. `KEYCLOAK_URL` is required on ACC and production; locally it defaults to `http://localhost:8080`.

**Input validation** — request inputs are checked before any service call, and a failure answers `400 INVALID_INPUT` naming the fields at fault rather than surfacing as a 500 from a downstream system. Request body size is limited to 10 MB.

<a id="outbound-guard"></a>**Outbound guard** — the backend never requests a host a caller named without checking it (v2026.09.5, [#142](https://github.com/open-regels/linked-data-explorer/issues/142)). There are two layers:

- **At the route**, `utils/outboundUrl.ts` checks every caller-supplied SPARQL endpoint — on `GET /norms`, the DMN reads, chain execution, the vendor reads, merged SHACL validation and `POST /triplydb/query` — and refuses it with `400 INVALID_INPUT` when it is not `https:`, carries credentials, or points to an internal address. Internal addresses are recognised in every textual IPv4 and IPv6 form, including IPv6 forms that embed an IPv4 address.
- **At connect time**, `utils/outboundHttp.ts` provides the axios client every caller-chosen request uses. Its agents refuse a name that *resolves* to an internal address, redirects are re-checked, and it pins `proxy: false`, because axios otherwise honours `HTTP(S)_PROXY` with a tunnelling agent that skips the lookup.

The connect-time layer was finished in v2026.09.6: the client now pins the http adapter and HTTP/1 on **every** request rather than relying on the default, and a refused redirect surfaces as `EOUTBOUNDREFUSED` instead of a generic connection error. The unreachable `::/128` and `::1/128` entries were dropped from the internal-address list, `test-connection` gained its own request schema with `apiToken` optional, and the credential-leak test now searches the whole call rather than part of it.

`TRIPLYDB_ALLOWED_HOSTS` names the hosts the backend's own TriplyDB, `TRIPLYDB_BASE_URL`, may point to; that URL must also be `https:`, or publishing, the read target and the asset lookups stay off. Processes deploy only to the configured Operaton, through the shared client, which logs in with `OPERATON_USERNAME` and `OPERATON_PASSWORD` — a request can no longer name the Operaton URL or supply credentials. `ALLOW_LOCAL_ENDPOINTS=true` admits `http:` and local addresses for local development, and is never set on ACC or production.

**CSP reports** — `POST /v1/csp-reports` receives the frontend's Content-Security-Policy violation reports in both formats (`application/csp-report` and `application/reports+json`, up to 64 KB) and logs one warning line per violation. It stores nothing.

**Environment variables** — all sensitive configuration (TriplyDB endpoint URLs, Operaton API URLs, CORS origins, eDOCS credentials) is stored in environment variables and never hardcoded. The Operaton login: `OPERATON_USERNAME` and `OPERATON_PASSWORD`, required on ACC and production. The sign-in: `KEYCLOAK_URL`, required on ACC and production, with `KEYCLOAK_REALM` and `AUTH_CLIENTS`; `TEST_DEPLOY_ENABLED` turns on anonymous test deploys. `E2E_FIXTURES_SYNC`, set on ACC only, turns on [the e2e-fixtures sync](#the-e2e-fixtures-sync-acc), and `E2E_FIXTURES_ROOT` overrides where it reads the fixtures. The TriplyDB account the backend reads from and publishes to: `TRIPLYDB_BASE_URL` and `TRIPLYDB_ACCOUNT`, with `TRIPLYDB_API_TOKEN` for publishing only, whose token never leaves the backend. `TRIPLYDB_ENDPOINT` is optional since v2026.12.5: unset, it defaults to the DMN-discovery endpoint of that account, and the backend refuses to start only when neither it nor `TRIPLYDB_ACCOUNT` is set. `PUBLIC_URL`, optional, is the origin the OpenAPI documents name as their server. eDOCS-specific variables: `EDOCS_BASE_URL`, `EDOCS_LIBRARY`, `EDOCS_USER_ID`, `EDOCS_PASSWORD`, `EDOCS_STUB_MODE`.

**Error responses** — the central error handler scrubs stack traces and internal context before returning responses to clients, ensuring no implementation details are exposed.

---

## Dutch Government API Design Rules compliance

The API follows the [Dutch Government API Design Rules](https://publicatie.centrumvoorstandaarden.nl/api/adr/) for interoperability and standardisation.

**Implemented rules:**

| Rule   | Description                 | Implementation                         |
| ------ | --------------------------- | -------------------------------------- |
| API-20 | Major version in URI        | `/v1/*` and `/v2/*` endpoints          |
| API-57 | Version header in responses | `API-Version: <release>` on every response |
| API-16 | Use OpenAPI for documentation | OpenAPI 3.1 description (v2026.09.5) |
| API-51 | Publish the OpenAPI document at a standard location | `/v1/openapi.json` (v2026.09.5), `/v2/openapi.json` (v2026.10.1) |
| API-05 | Use nouns for resources     | `dmns`, `chains`, `health`             |
| API-54 | Plural/singular naming      | Correct usage throughout               |
| API-48 | No trailing slashes         | Enforced in routing                    |
| API-53 | Hide implementation details | Clean service abstractions             |

**Language note (API-04)** — technical endpoint names (`health`, `version`) follow international convention in English. Business resource names (`dmns`, `chains`) follow the source data. Dutch variable names (e.g., `geboortedatum`) are preserved as-is from the DMN definitions.

**Checked in CI.** `npm run lint:openapi` builds both published descriptions, `openapi.json` and `openapi.v2.json`, and lints them with Spectral against the NL API Design Rules 2.2.1 in both backend deploy workflows. Errors follow the rules' problem-details requirements (`nlgov:problem-*`). Where the API departs from a rule, the exception is recorded per path in `openapi/.spectral.yaml` rather than switched off globally. One such exception is `nlgov:query-keys-camel-case` on `GET /v2/norms` (`openapi.v2.json#/paths/~1norms/get`): it keeps v1's snake_case query keys and adds `valid_on` in the same style, matching the snake_case members of the response. The coverage gate (`src/openapi/coverage.test.ts`) runs once per major version, so every route served under `/v1` or `/v2` must be described in that version's document, and every described operation must be served.