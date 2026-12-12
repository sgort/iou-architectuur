---
component: Linked Data Explorer
---

# eDOCS Integration

**OpenText eDOCS** is the document management system the Province of Flevoland uses. The RIP models file their project documents there, and **the eDOCS writes belong to the RONL Business API**: its external task worker handles the RIP models' eDOCS steps, among them R2.1's *Aanmaken projectmap eDOCS* (topic `rip-edocs-projectmap`), and its `rip-relatics-workspace` step ([RIP R2.1 Bundle](../features/rip-phase1-bundle.md#bpmn)).

The LDE backend keeps one eDOCS route, `GET /v1/edocs/status`, which reports whether eDOCS is reachable and whether stub mode is on.

!!! info "The LDE backend no longer runs an external task worker"
    Until v2026.12.3 the LDE backend had a worker of its own, which polled Operaton for the topics
    `rip-edocs-workspace` and `rip-edocs-document` of the RIP Phase 1 model this integration was built
    for. No model used those topics any more, and the RONL Business API's worker subscribes to the same
    two, so with both polling one engine, whichever locked a task first would have handled it. v2026.12.3
    removed the LDE worker ([#372](https://github.com/open-regels/linked-data-explorer/issues/372)).

---

## Architecture

```mermaid
sequenceDiagram
    participant C as Caller
    participant R as edocs.routes.ts
    participant E as EdocsService
    participant D as eDOCS REST API

    C->>R: GET /v1/edocs/status
    R->>E: healthCheck()
    alt EDOCS_STUB_MODE=true
        E-->>R: { status: stub }
    else live
        E->>D: GET /libraries (X-DM-DST session token)
        D-->>E: answer or error
        E-->>R: { status: up | down, latency?, error? }
    end
    R-->>C: { status, stubMode, latencyMs?, error? }
```

---

## EdocsService

`packages/backend/src/services/edocs.service.ts`

Wraps the eDOCS REST API with session token caching and automatic re-authentication.

### Authentication

The service authenticates once via `POST /connect`, which returns an `X-DM-DST` session token. The token is cached in memory and attached to every subsequent request via an Axios request interceptor. On a `401` or `403` response the service re-authenticates once and retries the original request automatically.

### Methods

| Method | Description |
|--------|-------------|
| `ensureWorkspace(projectNumber, projectName)` | Searches for an existing workspace by `projectNumber`. Creates one if not found. Returns `{ workspaceId, workspaceName, created }`. |
| `uploadDocument(workspaceId, filename, contentBase64, metadata)` | Uploads a base64-encoded document to the workspace. Returns `{ documentId, documentNumber }`. |
| `getWorkspaceDocuments(workspaceId)` | Lists all documents in a workspace. |
| `healthCheck()` | Calls `GET /libraries` and returns `{ status: 'up' | 'down' | 'stub', latency?, error? }`. |

Only `healthCheck()` has a caller in the LDE backend, the status route. The write methods stay in the service, but nothing in the backend calls them since the worker was removed.

### Workspace naming convention

Workspaces are named `<projectNumber> — <projectName>`, e.g. `123456789 — N308 Reconstructie`. The project number is used as the search key, so that calling `ensureWorkspace()` again does not create a duplicate workspace.

### Document IDs

eDOCS workspace and document IDs are plain integers (e.g. `2993896`). The `_restapi.ref.id` field in upload requests is passed as an integer — `parseInt(workspaceId, 10)`.

---

## Stub mode

When `EDOCS_STUB_MODE=true` (the default), all `EdocsService` methods return realistic fake responses and log what they would have done, and `healthCheck()` answers `stub`.

To switch to a live server, set `EDOCS_STUB_MODE=false` and provide real credentials. No code changes are required.

---

## Configuration
 
Add the following to `packages/backend/.env` (see `.env.example`):
 
```env
EDOCS_BASE_URL=https://your-edocs-server.nl:port/edocsapi/v1.0
EDOCS_LIBRARY=DOCUVITP
EDOCS_USER_ID=your-user-id
EDOCS_PASSWORD=your-password
EDOCS_STUB_MODE=true
```
 
| Variable | Required | Description |
|---|---|---|
| `EDOCS_BASE_URL` | Yes (live mode) | eDOCS REST API base URL |
| `EDOCS_LIBRARY` | Yes (live mode) | eDOCS library name — `DOCUVITP` for Flevoland |
| `EDOCS_USER_ID` | Yes (live mode) | eDOCS user ID |
| `EDOCS_PASSWORD` | Yes (live mode) | eDOCS password |
| `EDOCS_STUB_MODE` | No | Defaults to `true`. Set to `false` to enable live calls. |
 
!!! warning
    Never commit real eDOCS credentials to the repository. Use Azure Key Vault references or environment-specific App Service configuration in production.
 
---
 
## Document file format (.DRF)
 
When eDOCS saves a document it produces a `.DRF` (Document Reference File) with the format:
 
```
Document;<library>;<document_number>;<version>
```
 
For example: `Document;DOCUVITP;2993896;R`
 
The document number matches the `documentNumber` field that `uploadDocument()` returns.
 
---
 
## REST endpoints
 
See the [API Specification](../reference/api-specification.md) for the request and response of `GET /v1/edocs/status`, the one eDOCS endpoint left. v2026.11.2 removed the three write routes, which had no client, and v2026.12.3 removed the worker that called `EdocsService` directly.