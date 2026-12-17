---
component: RONL Business API
---

# MCP AI Assistant

The AI Assistant is a streaming chat interface in the caseworker dashboard. From v3.0.0 it is hosted in the assistant dock — a toggleable right-side panel in the V2 shell (`components/CaseworkerDashboardV2/AssistantDock.tsx`), which re-uses the `McpChatSection` component verbatim and persists the conversation to `sessionStorage`. It is not a rail item and has no left-panel entry. It connects a configurable LLM to a registry of data sources via the [Model Context Protocol](https://modelcontextprotocol.io/) (MCP), allowing caseworkers to query process definitions, running instances, tasks, decisions, deployments, legislation, knowledge graph data, and deployed process bundles in natural language.

Sources and models are selected per session. See [LLM Provider Architecture](llm-provider-architecture.md) for how providers and models are registered and extended.

<figure markdown style="width:100%; margin:0;">
  ![Screenshot: LLM Source selector dropdown'](../../../assets/screenshots/llm-source-selector.png)
  <figcaption>LLM source selector dropdown.</figcaption>
</figure>

<figure markdown style="width:100%; margin:0;">
  ![Screenshot: AI Assistant mid-response: assistant bubble filling with streamed tokens while a status line above the typing dots reads 'Calling deployment_list…'](../../../assets/screenshots/mcp-client-ai-assistant-streaming.png)
  <figcaption>The assistant bubble updates token-by-token. Between tool rounds, the active tool name appears above the typing indicator.</figcaption>
</figure>

---

## Data sources

The AI assistant connects to one or more **MCP providers** registered in `McpRegistry`. Each provider exposes a curated set of read-only tools and contributes a section to the system prompt. The frontend fetches the list of providers from `GET /v1/mcp/sources` on mount and pre-selects all connected ones. The user can deselect sources before sending a message.

<figure markdown style="width:100%; margin:0;">
  ![Screenshot: AI Assistant source selector buttons](../../../assets/screenshots/mcp-chat-source-selector.png)
  <figcaption>MCP chat source selector.</figcaption>
</figure>

Five providers are registered. Each is independently enabled via its env var, and every enabled provider appears in `GET /v1/mcp/sources` with a `connected` flag. A source that is not connected is shown as *(offline)* in the source selector and cannot be selected; the dock preselects only the connected ones. `edocs` is registered first, so it renders leftmost in the source selector.

| Source ID  | Display name        | Transport                  | Tools | Description |
|------------|---------------------|-----------------------------|-------|-------------|
| `edocs`    | eDOCS               | stdio (→ own backend HTTP) | 4     | OpenText eDOCS document management: workspaces, documents, versions — via this backend's own `/v1/edocs/*` routes |
| `operaton` | Process Engine      | stdio                       | 16    | Live Operaton data: process instances, tasks, deployments, decisions, incidents |
| `triplydb` | Knowledge Graph     | stdio     | 11    | RONL knowledge graph via SPARQL: DMN metadata, public services, organisations, rules, concepts |
| `cprmv`    | Legislation (CPRMV) | HTTP      | 2     | Dutch and EU legislation: BWB national law, CVDR municipal regulations, EU CELLAR |
| `lde`      | Process Library     | stdio     | 6     | LDE asset store: deployed BPMN bundles, form schemas, document templates |

The `sources` array in the `POST /v1/mcp/chat` request body controls which providers are active for a given turn. An empty array activates all connected providers.

### eDOCS tools (`edocs`)

The `EdocsMcpProvider` spawns the bundled `src/mcp-servers/edocs/index.ts` (compiled to `dist/mcp-servers/edocs/index.js` in production) and exposes 4 read-only tools, scoped strictly to routes proven live by `scripts/test-edocs-live.sh`:

`workspace_list` — lists workspaces (folders) in the configured eDOCS library

`workspace_documents` — lists the documents (and sub-items) inside a workspace, given its id

`document_profile` — full metadata profile for a document, given its id

`document_versions` — the version history for a document, given its id

No tool was added on the basis of the OpenAPI spec alone — there is deliberately no `document_list` / browse-outside-a-workspace tool, since that has no live-tested backend route yet.

#### Access pattern

Unlike every other MCP source, the eDOCS subprocess does **not** talk to its upstream system (the OpenText eDOCS DM server) directly. Instead it calls this backend's own `/v1/edocs/*` HTTP surface — the same routes `EdocsService`/`edocs.routes.ts` already expose, live-tested end-to-end by `scripts/test-edocs-live.sh`. This keeps `EdocsService` the single place that knows eDOCS' auth/session/quirks (multipart upload shape, `HTTP 206` + `error_list` validation, flat-list response parsing, the `version="0"` download sentinel); the MCP layer never re-implements any of it.

A tool call reaches `/v1/edocs` **as the caseworker** who asked the question, so eDOCS enforces and records that person's own rights (see [eDOCS — Live Testing](testing/edocs-live-testing.md#people-and-the-service-account)). `mcp.routes.ts` passes the caller's Keycloak token (`req.auth.token`) to `runChatStream()` as an `McpCallContext`; `McpRegistry.callTool()` hands that context only to a provider whose `McpProviderMeta.actsAsPerson` is `true` — today only `EdocsMcpProvider` — and every other provider gets the two-argument call, so it can never forward the caller's token. `EdocsMcpProvider` puts the token in the MCP request's `_meta.userToken`, never in the tool arguments, so the language model never sees it. The subprocess uses it as the bearer for that one call.

A call as the person is never retried as anyone else. A refusal from `/v1/edocs` comes back as a tool result with `isError: true` and a short Dutch explanation the assistant can pass on:

| Refusal code | Tool result text |
|---|---|
| `EDOCS_USER_TOKEN_UNAVAILABLE` | Geen eDOCS-toegang via uw account: eDOCS is alleen beschikbaar na inloggen met uw Flevoland-account. |
| `EDOCS_REAUTH_REQUIRED`, or any other `401` | Uw Flevoland-sessie is verlopen. Log opnieuw in om eDOCS te gebruiken. |
| `EDOCS_ACCESS_DENIED` | eDOCS weigert de toegang voor uw account. |
| `EDOCS_CLIENT_NOT_ALLOWED` | eDOCS is niet beschikbaar via deze toepassing. |

The "any other `401`" case covers the caseworker's own token, which is captured when the chat turn starts and can expire before it ends.

Without a caller — a tool call that carries no `_meta.userToken` — the subprocess authenticates with its own `client_credentials` flow against Keycloak, using a **dedicated** `edocs-mcp-client` (not `copilot-studio-edocs`), and `/v1/edocs` treats the call as a machine client acting as the service account. `EdocsMcpProvider` logs such a call as running as the service account. The subprocess caches that client token, refreshes it 30 seconds before expiry, and on a `401` or `403` fetches a new one and retries once.

```typescript
// mcp-servers/edocs/index.ts, on every tool call
const userToken = request.params._meta?.userToken;
const get = (path) =>
  userToken
    ? callBackendAs(path, userToken) // as the caseworker; a refusal becomes a Dutch tool error
    : callBackend(path);             // client_credentials (edocs-mcp-client), the service account
// backend baseURL defaults to http://localhost:<PORT>/v1/edocs — same App
// Service instance, loopback, no TLS hop — override with EDOCS_MCP_BACKEND_URL
```

!!! note "Why this source is different"
    The other four sources connect straight to their upstream system because none of them has a pre-existing backend service to reuse — `operaton-mcp` is an external package that cannot import this codebase, and TriplyDB/LDE have no `TriplyDbService`/`LdeService` class to wrap. eDOCS is the only source with both a proven, tested service class (`EdocsService`) *and* a proven HTTP contract, so it goes through that contract like an external consumer (Copilot Studio, the smoke test) would.

### Process Engine tools (`operaton`)

The `OperatonMcpProvider` spawns the `operaton-mcp` npm package as a stdio child process and allows the following 16 tools:

`processDefinition_list`, `processDefinition_count`, `processDefinition_getByKey`, `processInstance_list`, `processInstance_count`, `processInstance_get`, `task_list`, `task_count`, `task_getById`, `decision_list`, `decision_getByKey`, `deployment_list`, `deployment_count`, `deployment_getById`, `incident_list`, `incident_count`

All other `operaton-mcp` tools are blocked by the `ALLOWED_TOOLS` set in `OperatonMcpProvider.ts`.

#### Access pattern

The MCP AI Assistant uses [**Pattern 2 — `operaton-mcp` via `engine-rest`**](operaton-access-patterns.md#pattern-2-operaton-mcp-via-engine-rest-oidc) from the Operaton Access Patterns reference. The `operaton-mcp` subprocess talks **directly to Operaton's `engine-rest` API**, bypassing the RONL Business API entirely. It receives the full, unfiltered Operaton surface — all process instances, all deployments, all tenants — with no organisation filter applied.

In `mcpClient.service.ts`, the `StdioClientTransport` spawns the `operaton-mcp` child process and passes it the following env vars directly from the backend configuration:
```typescript
OPERATON_BASE_URL: config.operaton.baseUrl,   // → OPERATON_BASE_URL (must end with /engine-rest)
OPERATON_USERNAME: config.operaton.username,
OPERATON_PASSWORD: config.operaton.password,
```

Authentication is **basic auth** — unlike the standalone external `operaton-mcp` configuration described in the access patterns page, which uses OIDC client credentials. Because the AI assistant runs as an embedded backend subprocess, it inherits the backend's own Operaton service account credentials rather than an independent Keycloak client.

!!! warning "OPERATON_BASE_URL must point at engine-rest"
    Setting `OPERATON_BASE_URL` to the RONL Business API base URL (e.g. `https://acc.api.open-regels.nl`) will break every MCP tool call. The AI assistant requires the native `engine-rest` path structure — routes like `/process-instance`, `/history/process-instance`, and `/deployment` must resolve directly on the Operaton host. See [Why the patterns are incompatible](operaton-access-patterns.md#why-the-patterns-are-incompatible).

### Knowledge Graph tools (`triplydb`)

The `TriplyDbMcpProvider` spawns the bundled `src/mcp-servers/triplydb/index.ts` (compiled to `dist/mcp-servers/triplydb/index.js` in production) and exposes the following 11 tools:

`dmn_list`, `dmn_get`, `dmn_chain_links`, `dmn_enhanced_chain_links`, `dmn_semantic_equivalences`, `organization_list`, `service_list`, `rule_list`, `concept_list`, `service_rules_metadata`, `sparql_query`

Requires `TRIPLYDB_ENDPOINT` and `TRIPLYDB_TOKEN`. If the connection fails at startup the provider is silently unavailable.

!!! note "Knowledge graph vs live engine"
    The TriplyDB knowledge graph contains **documented metadata** about decision models, including their intended Operaton endpoints. It is not live deployment data. To verify what is actually running in Operaton, the Process Engine source must also be selected. The model is prompted to note this distinction in its responses.

### Legislation tools (`cprmv`)

The `CprmvMcpProvider` connects to the CPRMV HTTP MCP server at `acc.cprmv.open-regels.nl/mcp/` using `StreamableHTTPClientTransport` — it is a remote HTTP endpoint, not a local subprocess. It exposes 2 tools:

`rules_rules` — retrieves a specific rule or rule set from BWB (national law), CVDR (municipal regulations), or EU CELLAR (European publications); supports path navigation to individual articles

`ref_ref_get` — resolves a reference to a rule: Juriconnect (jci 1.3 / 1.31, for `artikel`, `hoofdstuk`, `paragraaf`, `onderdeel`, `lid`), an ELI for an EU publication on CELLAR, or a wetten.overheid.nl URL

CPRMV 0.4.3 removed `celex_cellar_by_celex`, so it is no longer on the allow-list; `rules_raw`, new in 0.4.3, is left out because it passes a whole publication through. CPRMV answers a Juriconnect or ELI reference with a redirect that its MCP tools do not follow ([open-regels/cprmv#79](https://github.com/open-regels/cprmv/issues/79)), so `ref_ref_get` can fail with *307 Temporary Redirect*. The system prompt names only the two tools, tells the model to prefer `rules_rules` with a rule id path, and, when `ref_ref_get` fails that way, to rewrite the Juriconnect reference as a rule id path itself (`jci1.31:c:BWBR0015703&artikel=20&o=a` becomes `BWBR0015703, Artikel 20, onderdeel a.`) and call `rules_rules`.

These are the names fastmcp gives the CPRMV API's operations; earlier fastmcp versions generated longer ones (`rules_rules__rule_id_path__get` and the like). Because a fastmcp upgrade in CPRMV can rename them, the provider's `allowedTools()` filter — used on the normal and the session-reconnect path — logs a warning naming the missing and the listed tools whenever an allowed tool is absent, so a rename shows in the startup log instead of quietly emptying the source.

Requires `CPRMV_MCP_ENABLED=true`. `CPRMV_URL` has **no default** since v2026.12.2 (it was the ACC CPRMV): while `MCP_ENABLED` and `CPRMV_MCP_ENABLED` are both `true`, the backend refuses to start without it and names the setting. ACC sets `https://acc.cprmv.open-regels.nl/mcp/`. Since CPRMV 0.4.3 the MCP server answers on `/mcp/` only: `/mcp` redirects to plain http, which the MCP client refuses to follow. A `CPRMV_URL` without the trailing slash, as production's setting is, gets it from the config.

### Process Library tools (`lde`)

The `LdeMcpProvider` spawns the bundled `src/mcp-servers/lde/index.ts` and connects directly to the LDE PostgreSQL database (`lde_assets`). It exposes 6 tools:

`bundle_list` — all deployed BPMN bundles with forms, documents, subprocesses, and linked DMN keys

`bundle_get` — single bundle by `bpmnProcessId`

`form_list` / `form_get` — form schema listing and full Camunda Form JSON schema by id (matches `camunda:formRef` in BPMN)

`document_list` / `document_get` — document template listing and full template including zones and bindings (matches `ronl:documentRef` in BPMN)

Requires `LDE_MCP_ENABLED=true` and `LDE_DATABASE_URL` pointing at the LDE `lde_assets` database.

!!! note "LDE vs Operaton"
    The Process Library reflects the LDE asset store — what has been authored and deployed from the LDE. The Process Engine source reflects what is currently live in Operaton. Combining both gives the most complete picture.

---

## Architecture
```
McpChatSection (React)
  │  native fetch + ReadableStream
  │  { message, history, sources[], modelId }
  ▼
POST /v1/mcp/chat  (text/event-stream)
  │  SSE: { type: "status" | "delta" | "done" | "error" }
  ▼
runChatStream()  — mcpChat.service.ts
  │  resolves LlmProvider from LlmRegistry by modelId
  │  resolves tools + system prompt from McpRegistry by sources[]
  ▼
LlmProvider.streamTurn()
  │  e.g. AnthropicLlmProvider → client.messages.stream()
  ▼
LLM (Claude, GPT-4o, …)
  │  tool_use blocks → MCP tool calls → McpRegistry.callTool()
  ▼
McpRegistry  — routes each tool call to the owning provider
  ├── EdocsMcpProvider      (stdio subprocess → edocs-mcp → this backend's own /v1/edocs/*)
  ├── OperatonMcpProvider   (stdio subprocess → operaton-mcp → engine-rest)
  ├── TriplyDbMcpProvider   (stdio subprocess → triplydb-mcp → SPARQL)
  ├── CprmvMcpProvider      (HTTP → acc.cprmv.open-regels.nl/mcp/)
  └── LdeMcpProvider        (stdio subprocess → lde-mcp → PostgreSQL)
```

The backend runs an **agentic loop**: the LLM receives the conversation and available tools, decides which tools to call, executes them through the registry, feeds results back, and repeats until `stop_reason: end_turn`. The loop runs for up to 10 rounds. Responses stream to the browser over **Server-Sent Events (SSE)**.

---

## SSE event types

All events are JSON-encoded on the `data:` field of a standard SSE frame.

| `type`   | Payload fields    | When emitted                                        |
|----------|-------------------|-----------------------------------------------------|
| `status` | `message: string` | Immediately before each MCP tool call executes      |
| `delta`  | `text: string`    | Each text token from Claude                         |
| `done`   | —                 | Loop completed cleanly                              |
| `error`  | `message: string` | Timeout, tool failure, or Anthropic API error       |

Pre-flight errors (MCP disabled, MCP not connected, missing message body) are returned as standard JSON with an appropriate HTTP status code before the SSE headers are flushed.

---

### `mcpChat.service.ts`

`runChatStream(history, userMessage, emit, selectedProviderIds, modelId, signal?, context?)` is the agentic loop entry point. The optional `context` (`McpCallContext`) says who the tool calls are made for; it is passed to `McpRegistry.callTool()` with each tool call and never to the model. It resolves the correct `LlmProvider` from `LlmRegistry` by `modelId` and the scoped tool definitions and system prompt from `McpRegistry` by `selectedProviderIds`. The service has no direct dependency on any LLM SDK.

Text deltas arrive via the `onDelta` callback supplied to `LlmProvider.streamTurn()` and are emitted immediately, so the user sees tokens in real time. See [LLM Provider Architecture — Response delivery](llm-provider-architecture.md#response-delivery-streaming-vs-buffered) for the streaming vs. buffered trade-off.

**Tool result truncation.** Each tool result is capped at 12,000 characters before being added to the messages array. Multi-round queries against Operaton list endpoints can return large JSON payloads; without truncation the accumulated messages array exceeds the 200,000-token API limit.

**AbortSignal threading.** The signal is passed to `client.messages.stream()` and checked before each tool execution. This ensures a timed-out or disconnected request does not leave an orphaned Anthropic API call running.
```typescript
// The event types emitted by runChatStream
export type ChatStreamEvent =
  | { type: 'status'; message: string }
  | { type: 'delta'; text: string }
  | { type: 'done' }
  | { type: 'error'; message: string };

export type ChatEventCallback = (event: ChatStreamEvent) => void;
```

### `mcp.routes.ts`

`POST /v1/mcp/chat` flushes SSE headers immediately after the pre-flight guards pass, then drives `runChatStream` — passing the caller's token as `{ userToken: req.auth?.token }`, so a provider that acts as the person reaches its backend route as them — and writes events to the response.
```typescript
res.setHeader('Content-Type', 'text/event-stream');
res.setHeader('Cache-Control', 'no-cache');
res.setHeader('Connection', 'keep-alive');
res.setHeader('X-Accel-Buffering', 'no'); // disables Caddy / nginx proxy buffering
res.flushHeaders();
```

A single `AbortController` covers both the 480-second hard timeout and client-disconnect cleanup (`req.on('close', ...)`). A `send()` helper guards `res.writableEnded` before each write so a disconnecting client cannot cause a write-after-end error.

**Audit log exclusion.** `POST /v1/mcp/chat` is excluded from `audit.middleware.ts` alongside `GET /v1/admin/audit`. Chat turns are high-frequency and do not require an audit trail.

### Allowed tools

Each `McpProvider` maintains its own `ALLOWED_TOOLS` set as a curation gate. Only the listed tools are exposed to the LLM; all others are stripped from the tool definitions before the first API call. Tools from providers not included in the request's `sources[]` array are never loaded at all.

| Provider              | Allowed tools                                                                                                              |
|-----------------------|----------------------------------------------------------------------------------------------------------------------------|
| `EdocsMcpProvider`    | `workspace_list`, `workspace_documents`, `document_profile`, `document_versions`                                          |
| `OperatonMcpProvider` | `processDefinition_list/count/getByKey`, `processInstance_list/count/get`, `task_list/count/getById`, `decision_list/getByKey`, `deployment_list/count/getById`, `incident_list/count` |
| `TriplyDbMcpProvider` | `dmn_list`, `dmn_get`, `dmn_chain_links`, `dmn_enhanced_chain_links`, `dmn_semantic_equivalences`, `organization_list`, `service_list`, `rule_list`, `concept_list`, `service_rules_metadata`, `sparql_query` |
| `CprmvMcpProvider`    | `rules_rules`, `ref_ref_get` |
| `LdeMcpProvider`      | `bundle_list`, `bundle_get`, `form_list`, `form_get`, `document_list`, `document_get`                                     |

To enable or disable a tool, add or remove its name from the provider's `ALLOWED_TOOLS` set. No other code changes are required.

### System prompt conventions

The system prompt instructs Claude to use `maxResults=20` when listing resources for display, use dedicated count tools when counting, filter by `latestVersion=true` for process definitions and decisions unless the user asks for version history, and never narrate tool calls in the response text — only return the final answer.

---

## Frontend

### `businessApi.mcp.chatStream()` — `api.ts`

The axios POST has been replaced with a native `fetch` + `ReadableStream` async generator. The generator refreshes the Keycloak token before the request (mirroring the axios interceptor), consumes the SSE stream line by line, and yields typed `McpChatStreamEvent` objects.
```typescript
for await (const event of businessApi.mcp.chatStream(message, history, sources, modelId, abortSignal)) {
  if (event.type === 'delta')  { /* append text to bubble */ }
  if (event.type === 'status') { /* show tool name above typing dots */ }
  if (event.type === 'done')   { /* commit bubble to message history */ }
  if (event.type === 'error')  { /* show error pill */ }
}
```

### `McpChatSection.tsx`

| State variable      | Purpose                                                           |
|---------------------|-------------------------------------------------------------------|
| `streamingContent`  | Accumulated delta text for the in-progress bubble                 |
| `streamingRef`      | Mutable ref that accumulates deltas without stale-closure risk    |
| `statusMessage`     | Tool name shown above the typing dots between rounds              |
| `abortRef`          | `AbortController` for the active stream; cancelled on unmount     |
| `availableSources`  | Provider metadata fetched from `GET /v1/mcp/sources` on mount     |
| `selectedSources`   | Set of provider IDs toggled by the source selector buttons        |
| `availableModels`   | Model entries fetched from `GET /v1/mcp/models` on mount          |
| `selectedModelId`   | Currently selected model ID; sent with every chat request         |

**In-progress bubble.** While `loading && streamingContent !== ''`, a separate assistant bubble renders below the confirmed message history. It displays `streamingContent` with a blinking cursor (`animate-pulse`). When `done` arrives, the accumulated text is committed to the `messages` array via `onMessagesChange` and the streaming state is cleared.

**Status line.** When `loading && streamingContent === '' && statusMessage !== null`, the tool name (e.g. `Calling deployment_list…`) is rendered in small grey text above the three typing dots. This is the only real-time feedback visible during multi-round tool execution.

**Clear chat.** The button now calls `abortRef.current?.abort()` before clearing messages, aborting any in-flight stream immediately. It is visible whenever `messages.length > 0 || loading`.

<figure markdown style="width:100%; margin:0;">
  ![Screenshot: AI Assistant empty state showing a central chat bubble icon and the prompt text 'Ask about your Operaton instance' with example topics listed below](../../../assets/screenshots/mcp-client-ai-assistant-empty.png)
  <figcaption>Empty state shown before the first message is sent.</figcaption>
</figure>

<figure markdown style="width:100%; margin:0;">
  ![Screenshot: AI Assistant status line reading 'Calling processDefinition_list…' above the three-dot typing indicator](../../../assets/screenshots/mcp-client-ai-assistant-conversation.png)
  <figcaption>Status line visible between tool rounds, before the first delta token arrives.</figcaption>
</figure>

---

## Prerequisites

| Requirement              | Details                                                                        |
|--------------------------|--------------------------------------------------------------------------------|
| `MCP_ENABLED=true`       | Backend env var; defaults to `false`                                           |
| `ANTHROPIC_API_KEY`      | Required for Anthropic models; enables `AnthropicLlmProvider`                  |
| `EDOCS_MCP_ENABLED`      | Set to `true` to register `EdocsMcpProvider`; defaults to `false`              |
| `EDOCS_MCP_CLIENT_ID`    | Keycloak client id for the eDOCS MCP subprocess; defaults to `edocs-mcp-client`|
| `EDOCS_MCP_CLIENT_SECRET`| Client secret for `EDOCS_MCP_CLIENT_ID` — a dedicated Keycloak service-account client, kept separate from `copilot-studio-edocs` |
| `OPENAI_API_KEY`         | Optional; enables `OpenAILlmProvider` and its models in the selector           |
| `OPERATON_USERNAME`      | Operaton credentials passed to the `OperatonMcpProvider` child process         |
| `OPERATON_PASSWORD`      | —                                                                              |
| `TRIPLYDB_MCP_ENABLED`   | Set to `true` to register `TriplyDbMcpProvider`; defaults to `false`           |
| `TRIPLYDB_ENDPOINT`      | SPARQL endpoint URL for the RONL knowledge graph                               |
| `TRIPLYDB_TOKEN`         | Bearer token for the TriplyDB endpoint; may be empty for public endpoints      |
| `CPRMV_MCP_ENABLED`      | Set to `true` to register `CprmvMcpProvider`; defaults to `false`              |
| `CPRMV_URL`              | CPRMV MCP endpoint; no default, and required while `MCP_ENABLED` and `CPRMV_MCP_ENABLED` are both `true`; a trailing slash is added when missing |
| `LDE_MCP_ENABLED`        | Set to `true` to register `LdeMcpProvider`; defaults to `false`                |
| `LDE_DATABASE_URL`       | PostgreSQL connection string for the LDE `lde_assets` database                 |
| Node.js 22 or newer      | `operaton-mcp` declares `engines.node >=22.0.0`; the repository runs Node 24, and both App Services `NODE|24-lts` |
| `caseworker` role        | JWT claim required to access `POST /v1/mcp/chat`                               |

`operaton-mcp` is a regular `package.json` dependency of `packages/backend`. On Linux (Azure App Service) it is resolved from `node_modules` at startup via `require.resolve`. On Windows/macOS it falls back to `npx -y operaton-mcp`. No global install is needed.

---

## Local development

```bash
# packages/backend/.env

MCP_ENABLED=true
ANTHROPIC_API_KEY=sk-ant-...

# eDOCS (optional) — calls this backend's own /v1/edocs/* routes, not the DM
# server directly. KEYCLOAK_URL/KEYCLOAK_REALM are already set elsewhere.
EDOCS_MCP_ENABLED=true
EDOCS_MCP_CLIENT_ID=edocs-mcp-client
EDOCS_MCP_CLIENT_SECRET=<secret-from-the-local-Keycloak-admin-console>

# Process Engine (required)
OPERATON_BASE_URL=<the engine's engine-rest URL>
OPERATON_USERNAME=<the backend's service account>
OPERATON_PASSWORD=<its password>

# Knowledge Graph (optional)
TRIPLYDB_MCP_ENABLED=true
TRIPLYDB_ENDPOINT=https://api.open-regels.triply.cc/datasets/stevengort/RONL/services/RONL/sparql
TRIPLYDB_TOKEN=

# Legislation (optional; CPRMV_URL is required while this is true)
CPRMV_MCP_ENABLED=true
CPRMV_URL=https://acc.cprmv.open-regels.nl/mcp/

# Process Library (optional)
LDE_MCP_ENABLED=true
LDE_DATABASE_URL=postgresql://lde_user:lde_password@localhost:5432/lde_assets
```

Start the backend as normal. All enabled providers connect at startup. Check the logs for one line per provider:
```
INFO  edocs-mcp-provider  eDOCS MCP provider connected
INFO  operaton-provider   Operaton MCP provider connected
INFO  triplydb-provider   TriplyDB MCP provider connected
INFO  cprmv-provider      CPRMV MCP provider connected
INFO  lde-provider        LDE MCP provider connected
```

If a provider fails to connect within 30 seconds the backend continues without it. Failed providers do not appear as connected in `GET /v1/mcp/sources`. The `/v1/mcp/chat` route returns `503 MCP_NOT_CONNECTED` only when **all** selected providers are unavailable.

---

## Azure App Service — ACC deployment
```bash
az webapp config appsettings set \
  --name ronl-business-api-acc \
  --resource-group rg-ronl-acc \
  --settings \
    MCP_ENABLED=true \
    ANTHROPIC_API_KEY="sk-ant-..." \
    EDOCS_MCP_ENABLED=true \
    EDOCS_MCP_CLIENT_ID="edocs-mcp-client" \
    EDOCS_MCP_CLIENT_SECRET="<secret-set-on-the-ACC-Keycloak-client>" \
    OPERATON_USERNAME="<user>" \
    OPERATON_PASSWORD="<pass>" \
    TRIPLYDB_MCP_ENABLED=true \
    TRIPLYDB_ENDPOINT="https://api.open-regels.triply.cc/datasets/stevengort/RONL/services/RONL/sparql" \
    TRIPLYDB_TOKEN="" \
    CPRMV_MCP_ENABLED=true \
    LDE_MCP_ENABLED=true \
    LDE_DATABASE_URL="postgresql://...lde_assets?sslmode=verify-full"

# Ensure the Node 24 LTS runtime (the major .nvmrc names)
az webapp config set \
  --name ronl-business-api-acc \
  --resource-group rg-ronl-acc \
  --linux-fx-version "NODE|24-lts"
```

After deployment, verify all providers in the application logs:
```bash
az webapp log tail --name ronl-business-api-acc --resource-group rg-ronl-acc
# Look for one connected line per enabled provider:
# edocs-mcp-provider  eDOCS MCP provider connected
# operaton-provider   Operaton MCP provider connected
# triplydb-provider   TriplyDB MCP provider connected
# cprmv-provider      CPRMV MCP provider connected
# lde-provider        LDE MCP provider connected
```

---

## Troubleshooting

**`503 MCP_NOT_CONNECTED`** — All providers selected for the request are unavailable. Individual provider failures are non-fatal — the backend continues without them. Check `GET /v1/mcp/sources` to see which providers are connected. For the Process Engine specifically: verify `MCP_ENABLED=true`, `OPERATON_BASE_URL`, `OPERATON_USERNAME`, and `OPERATON_PASSWORD` are correct, and that the App Service runtime is `NODE|24-lts`, the major `.nvmrc` names (the child process fails silently on Node 20, below `operaton-mcp`'s `>=22.0.0`). For `LdeMcpProvider`: verify `LDE_DATABASE_URL` is reachable and uses `sslmode=verify-full` (not `sslmode=require`) to avoid a pg-connection-string SSL warning.

**A source shows *(offline)*** — its provider failed to connect at startup. Since v2026.10.4 every provider closes and clears a half-open client when its connect fails, then rethrows so the registry logs the error; before that, a failed connect could leave the source reported as connected and every chat failing with *"Not connected"*. A source whose tool listing throws during a chat is left out of that chat with a warning instead of failing it. Check the backend's startup log for the provider's error.

**eDOCS source shows connected, but every tool call fails** — this is expected, not a bug, if the DM server itself is unreachable from the App Service. `EdocsMcpProvider.connect()` and its `ListTools` handler never touch Keycloak or the eDOCS DM server — they're a pure stdio MCP handshake and a static tool list — so the source will show up **active and selectable** in the source selector regardless of DM-server reachability. The Keycloak token fetch and the call to `/v1/edocs/*` only happen lazily, inside a tool call. If the DM server is unreachable, the failure surfaces as a `502 EDOCS_ERROR` tool-call error mid-conversation instead of a greyed-out "(offline)" button. Confirm the underlying issue with `GET /v1/edocs/status` (`reachable`/`authenticated` fields) or `az webapp log tail` — look for `"listWorkspaces failed"` and the raw error message, since a pure network error (no HTTP response at all, e.g. `ETIMEDOUT`/`ENOTFOUND`) never reaches `logUpstreamError`'s upstream-body logging.

**`400 prompt is too long`** — A multi-round query accumulated too many tokens. This is handled automatically — each tool result is truncated to 12,000 characters. If it still occurs, the query is driving an unusual number of rounds with very large results; try a more specific question.

**Stream hangs / timeout** — The hard timeout is 480 seconds (`CHAT_TIMEOUT_MS` in `mcp.routes.ts`). Cross-source queries involving TriplyDB SPARQL can take several minutes of wall-clock time. If you consistently hit the timeout, check whether TriplyDB is slow or whether the query is driving more than `MAX_TOOL_ROUNDS = 10` rounds.

**EPIPE errors in logs** — These are suppressed. They are expected when the MCP stdio pipe closes on disconnect and do not indicate a problem.