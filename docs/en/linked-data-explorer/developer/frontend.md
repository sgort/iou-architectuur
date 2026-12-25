---
component: Linked Data Explorer
---

# Frontend Architecture

The frontend is a React 19 TypeScript SPA built with Vite. It has no routing library — navigation is a local state enum. It has no global state management library — state lives in component hooks, with `localStorage` as the only persistence layer.

---

## Project structure

```
packages/frontend/src/
├── components/
│   ├── ChainBuilder/
│   │   ├── ChainBuilder.tsx       main orchestration component
│   │   ├── ChainComposer.tsx      drag-drop chain builder (dnd-kit)
│   │   ├── ChainConfig.tsx        configuration + execution panel
│   │   ├── ChainResults.tsx       execution results display
│   │   ├── DmnCard.tsx            individual DMN card
│   │   ├── DmnList.tsx            available DMNs panel
│   │   ├── ExecutionProgress.tsx  step-by-step progress indicator
│   │   ├── InputForm.tsx          dynamic input form generation
│   │   ├── ExportChain.tsx        export modal (JSON / BPMN 2.0)
│   │   ├── SemanticView.tsx       semantic analysis tab
│   │   ├── ValidationBadge.tsx    governance status badge
│   │   └── ValidationPanel.tsx    chain validation status display
│   ├── BpmnModeler/
│   │   ├── BpmnModeler.tsx        main orchestrator
│   │   ├── BpmnCanvas.tsx         bpmn-js canvas wrapper
│   │   ├── BpmnProperties.tsx     properties panel
│   │   ├── ProcessList.tsx        process management sidebar
│   │   └── DmnTemplateSelector.tsx DMN/DRD dropdown for BusinessRuleTask
│   ├── DsoExplorer/
│   │   ├── DsoExplorer.tsx        DSO Explorer shell (default export only)
│   │   ├── QualityProfileTab.tsx  quality profile tab (Scorecard/Matrix)
│   │   ├── shared.tsx             shared components — only Section
│   │   └── tokens.ts              shared constants, the Tone type, toneForRatio()
│   ├── ServiceLinks/
│   │   ├── ServiceLinks.tsx       Requires / Required by lines on a DMN card
│   │   └── serviceLinkName.ts     display name of a linked service
│   ├── common/
│   │   ├── SignInMenu.tsx         header sign-in: two routes, View only, Sign out
│   │   ├── LockedAction.tsx       a button locked with "Sign in to …"
│   │   └── LocalOnly.tsx          the "only in this browser" badge and list notice
│   ├── GraphView.tsx              D3.js RDF graph visualisation
│   ├── ResultsTable.tsx           SPARQL results table + CSV export
│   └── Changelog.tsx              version history display
├── hooks/
│   └── useAuth.ts                 sign-in state, useLockedAction, useDeleteLock
├── services/
│   ├── auth.ts                    keycloak-js: popup sign-in, silent check-sso, authHeaders()
│   ├── sparqlService.ts           SPARQL query execution + result parsing
│   └── templateService.ts         localStorage CRUD for templates + processes
├── utils/
│   ├── authProblem.ts             a 401 or 403 as the sign-in message
│   ├── dsoDeepLink.ts             reads a link that opens the DSO Explorer on an activity
│   ├── exportService.ts           JSON + BPMN 2.0 export logic
│   ├── exportFormats.ts           export format definitions
│   ├── bpmnTemplates.ts           default BPMN XML templates
│   ├── ronlAttributes.ts          ronl:* process attributes — escaped on write, decoded on read
│   └── constants.ts               sample queries; the preset endpoints, built from the read target
├── types/
│   ├── index.ts                   core TypeScript interfaces
│   ├── chainBuilder.types.ts      chain builder specific types
│   └── export.types.ts            export types
├── config.ts                      the one reader of window.__LDE_CONFIG__ (config.js)
├── readTarget.ts                  the backend's TriplyDB read target, loaded once at start-up
├── startApp.tsx                   the start-up gate: configuration, read target, sign-in, render
└── changelog.json                 version history data (JSON)
```

`DsoExplorer/` splits what its two tabs share by kind: `shared.tsx` exports only
components, and `tokens.ts` holds the constants, type and helper that
`DsoExplorer.tsx` and `QualityProfileTab.tsx` both import. A `.tsx` module that
exports anything besides components cannot be hot-swapped by React Fast Refresh,
which the `react-refresh/only-export-components` lint rule enforces.

`tutorial.json` sat beside `changelog.json` until v2026.09.2, which removed the
in-app tutorial and its 596 lines of content along with the `Tutorial` component
and `ViewMode.TUTORIAL`.

---

## Key TypeScript interfaces

**DMN model:**

```typescript
interface DmnModel {
  id: string;
  identifier: string;
  title: string;
  description?: string;
  inputs: DmnVariable[];
  outputs: DmnVariable[];
  organisation?: string;
  // Governance metadata
  validationStatus?: 'validated' | 'in-review' | 'not-validated';
  validatedByName?: string;
  validatedAt?: string;
  validationNote?: string;
  // Vendor metadata
  vendorCount?: number;
  vendors?: VendorService[];
  // Service dependencies (dct:requires), display only; absent when empty
  requires?: ServiceLink[];
  requiredBy?: ServiceLink[];
}

interface ServiceLink {
  service: string;        // service URI
  title?: string;         // the service's dct:title
  dmnIdentifier?: string; // that service's DMN, when it is in the same list
}

interface DmnVariable {
  id: string;
  identifier: string;
  title: string;
  type: 'Integer' | 'String' | 'Boolean' | 'Date' | 'Double';
}
```

**Chain template (localStorage schema):**

```typescript
interface ChainTemplate {
  id: string;
  name: string;
  description?: string;
  endpoint: string;
  chain: string[];         // ordered DMN identifiers
  testData?: Record<string, unknown>;
  type: 'sequential' | 'drd';
  // DRD-specific
  isDrd?: boolean;
  drdDeploymentId?: string;
  drdEntryPointId?: string;
  drdOriginalChain?: string[];
}
```

---

## Drag-and-drop (dnd-kit)

The Chain Composer uses `@dnd-kit/core` for drag detection and `@dnd-kit/sortable` for reordering within the composer. DMN cards in the Available DMNs list are `Draggable`; the Chain Composer area is a `Droppable`. Cards already in the composer use `SortableContext` for reordering.

---

## SPARQL service

`sparqlService.ts` sends **every** query through the backend, `POST /v1/triplydb/query`, whatever endpoint the user chose. Until v2026.09.5 it fetched the typed endpoint straight from the browser and fell back to the third-party `api.allorigins.win` proxy when CORS refused; both paths are gone, so no query passes through a third party, the backend's [outbound guard](backend.md#outbound-guard) applies to every one, and the Content-Security-Policy's `connect-src` can name a single origin. When the backend refuses an endpoint, its problem-details `detail` is shown to the user; a non-JSON error page, such as a proxy's HTML 502, shows as `Query failed (502).` rather than a JSON parse error. Result parsing handles both standard `application/sparql-results+json` and variations in binding formats.

The connection badge always reads *Proxied via Backend*.

**The preset endpoints come from the backend** (since v2026.12.5, [#335](https://github.com/open-regels/linked-data-explorer/issues/335)). `src/readTarget.ts` fetches [`GET /v1/triplydb/read-target`](backend.md#read-target-v2026125) once at start-up, after the configuration check and before sign-in and the first render, with a five-second limit. From it, `presetEndpoints()` in `utils/constants.ts` offers **DMN Discovery** and **RONL**, and the explorer takes the endpoint selected on load (DMN Discovery, chosen by URL rather than list position), the endpoint the example test cases are seeded under, and the endpoint the ROPA editor's services list queries. **Reset Defaults** restores the same presets, and nothing a user chose is rewritten. The **Local Jena** preset is added only in development builds, the only place the backend admits local endpoints. No TriplyDB host or account is written into the frontend any more.

When the backend has no read target — not configured, an error, an invalid answer, or no answer within five seconds — the explorer still starts: it offers no TriplyDB presets, the endpoint picker and the ROPA services list say that the backend has no TriplyDB configured, and the example test cases are not seeded. After a cold start slower than five seconds the presets appear on the next reload. The logo resolver recognises TriplyDB asset URLs by their path rather than the `triply.cc` domain.

---

## Styling

Tailwind CSS 3.4 is **built with the application**, through PostCSS and autoprefixer, from an entry stylesheet imported in `main.tsx` and a content scan over `index.html` and the source. Until v2026.09.5, `index.html` loaded the Tailwind Play CDN on every page load in acceptance and production — third-party JavaScript executing in the application's origin, on an unversioned URL that cannot be pinned with an integrity hash. v3 was kept deliberately, so every class means exactly what the CDN served. An unused import map naming six packages on `esm.sh` was removed at the same time.

The inline `<style>` block that used to sit in `index.html` lives in `src/index.css`, so the Content-Security-Policy needs no `'unsafe-inline'` for `<style>` elements. The error banner's fade-down and the Settings panel's slide-in are two keyframes in `tailwind.config.js`, which `motion-reduce` turns off.

---

## Content-Security-Policy

`vite/cspPlugin.ts` writes `staticwebapp.config.json` into the build output during `build:acc` and `build:prod`, where Azure Static Web Apps reads it. The policy is served as `Content-Security-Policy-Report-Only`, built from the build mode's `VITE_BACKEND_URL`, the same backend `config.js` names, so each environment's `connect-src` names that environment's backend. Every allowed source is there because something in the built app needs it: Google Fonts for the Inter typeface, TriplyDB's assets API for organisation logos in `img-src`, and `data:` for the BPMN icon font and diagram images. Since v2026.11.2 the Keycloak origin from `VITE_KEYCLOAK_URL` joins `connect-src`, and the policy adds `frame-src 'self'` with that Keycloak and relaxes `frame-ancestors` from `'none'` to `'self'`, because the silent session check frames Keycloak, which redirects the frame back to the app. Without a Keycloak URL nothing is framed. Violations are reported to the backend's `POST /v1/csp-reports`. See [Deployment](deployment.md#staticwebappconfigjson-is-generated-not-committed) for how it is shipped.

**One source for both ways of serving it** (since v2026.12.6). The policy itself is built in `vite/cspPolicy.mjs`, which `cspPlugin.ts` uses for Azure and `serve-headers.mjs` uses for the container image. The image's static server, `scripts/serve.mjs`, calls it once at start-up with the `BACKEND_URL` and `KEYCLOAK_URL` the container was given and sends the same headers with every response. What Azure serves does not change.

---

## Template service (localStorage)

`templateService.ts` provides the localStorage interface for both chain templates and BPMN processes. All storage keys are prefixed with `linkeddata-explorer-`. Templates are namespaced by endpoint URL so switching endpoints does not surface templates from another dataset.

Key functions:

```typescript
getUserTemplates(endpoint: string): ChainTemplate[]
saveTemplate(endpoint: string, template: ChainTemplate): void
deleteTemplate(endpoint: string, templateId: string): void
getBpmnProcesses(): BpmnProcess[]
saveBpmnProcess(process: BpmnProcess): void
```

---

## Sign-in

Since v2026.11.2 ([#163](https://github.com/open-regels/linked-data-explorer/issues/163)), `services/auth.ts` signs in with keycloak-js against realm `ronl`, client `linked-data-explorer` — the same login as the RONL Business API. `SignInMenu` in the header offers two routes: **Flevoland-account** goes to Entra with the `idpHint` `entra-flevoland`, and **Medewerker** opens the realm's employee password page through the login hint `__medewerker__`. A visitor who never signed in is not redirected on load.

Sign-in and sign-out open Keycloak in a popup centred on the browser window. The popup returns to `public/auth-callback.html`, which reports on the `BroadcastChannel` `lde-auth` and closes. The app then picks up the session with a silent check-sso in a hidden frame (`public/silent-check-sso.html`), with PKCE `S256`. The page never reloads, so an open process and unsaved edits stay. A blocked popup falls back to the full-page redirect. When the poll sees this tab's popup closed, a report from it that arrives within the next second is taken as already handled, so it does not start a second session check; a report from another tab's popup still makes this tab check. After a sign-in, a flag in `localStorage` makes the next load run the silent check, so the session survives a reload.

`authHeaders()` refreshes the token before a write and returns no header when that fails, so the write takes the signed-out path. `hooks/useAuth.ts` exposes the state, and `useLockedAction(verb)` locks a button with *Sign in to …* or, signed in without `lde-author`, *You need permission to …*. That locks Deploy on the BPMN canvas, **Save as DRD** in the Chain Builder (which deploys), **Refresh Cache** and RoPA Save and Delete. `utils/authProblem.ts` turns a `401` or `403` from the backend into the same message. A user without the role sees a **View only** label and, once per tab, a dismissible note saying what is locked. Signed-out saves of processes, forms and document templates stay in the browser; see [Asset Storage](asset-storage.md#signed-out-saves).

---

## Runtime configuration (`config.js`)

Since v2026.12.5 the explorer reads its addresses when it starts, not when it is built ([#439](https://github.com/open-regels/linked-data-explorer/pull/439)). The built bundle carries no tier hostname, so the same build can serve any environment, as the [container image](deployment.md#container-images-ghcr) needs.

**`config.js` sets one global.** The page loads `/config.js` before the bundle (the Vite plugin injects the script tag at the top of `<head>`), and it sets `window.__LDE_CONFIG__`. Its settings are listed in `packages/frontend/runtime-config.json`, which names the global and, per setting, its key, its environment variable, its type and any default:

| Key | Variable | Default | What it is |
|---|---|---|---|
| `backendUrl` | `BACKEND_URL` | none | The backend every reader calls |
| `keycloakUrl` | `KEYCLOAK_URL` | none | The Keycloak the sign-in uses |
| `keycloakRealm` | `KEYCLOAK_REALM` | `ronl` | The realm |
| `keycloakClientId` | `KEYCLOAK_CLIENT_ID` | `linked-data-explorer` | The client |
| `cpsvEditorUrl` | `CPSV_EDITOR_URL` | none | The CPSV Editor the DSO → DMN publish handoff opens |
| `operatonUrl` | `OPERATON_URL` | none | The Operaton engine whose Cockpit the Chain Composer links to: its base URL, without `/engine-rest` |

**Where `config.js` comes from.** The generator, `packages/frontend/scripts/runtime-config.mjs`, writes it from the environment. In development and in a build it reads the same settings with the `VITE_` prefix, from Vite's resolved environment, so `.env.<mode>.local` and the shell win as they do for the app: `npm run dev` serves `/config.js` from `.env.development` (`VITE_BACKEND_URL=http://localhost:3001`, `VITE_KEYCLOAK_URL=http://localhost:8080`, `VITE_CPSV_EDITOR_URL=http://localhost:3002`, `VITE_OPERATON_URL=http://localhost:8081`), and `build:acc` and `build:prod` write `dist/config.js` from `.env.acceptance` and `.env.production`. A missing setting is logged in the dev server's terminal, with no silent default, and a build without the settings fails. The container image runs the same generator at start-up, without the prefix. The generator is a byte copy of the CPSV Editor's; `runtime-config.fingerprint.json` holds its SHA-256 over LF-normalised bytes, and `npm test` fails when the copy and the fingerprint differ, so a change goes into both repositories.

**One reader.** `src/config.ts` is the only module that touches the global. `getConfig()` reads it on every call and returns the six settings; a setting that is missing, empty or not a string throws a `ConfigMissingError` naming it. There are no `localhost` fallbacks, and no module reads a setting when it is imported: the backend readers, the sign-in, which creates its Keycloak instance on first use, the *Publish via CPSV Editor* link in the DSO Explorer and the *View in Operaton Cockpit* link on a DRD card in the Chain Composer each ask `getConfig()` at the moment they need an address. `config.readers.test.ts` imports every reader with no configuration present and checks that every caller of `getConfig()` is on its list.

**The start-up gate.** `main.tsx` starts the explorer through `src/startApp.tsx`, which calls `getConfig()` before anything else. When `config.js` did not load, the page shows *The explorer is not configured: config.js was not loaded. Check that it is served next to index.html.*; when a setting is missing, *The explorer is not configured: … missing. Set them where the explorer is deployed.* Either way it does not start sign-in. Otherwise it loads the [read target](#sparql-service), starts the sign-in check and renders the app. This follows the CPSV Editor's own configuration gate.

**`VITE_API_BASE_URL` is gone.** The backend setting was renamed `VITE_BACKEND_URL`, the name the CPSV Editor uses for the same backend, with no alias. `vite/renamedSettings.ts` makes every Vite command, Vitest included, refuse to start when `VITE_API_BASE_URL` is set in the `.env` files that command's mode loads or in the shell, with a message to rename it, and never echoes the value. Rename it in any `.env.*.local`, or `npm run dev` does not start.

Build targets: `npm run build:prod` (production), `npm run build:acc` (acceptance), `npm run dev` (development). The deploy workflows use `build:acc` and `build:prod`, then check the result before they deploy it; see [Deployment](deployment.md#frontend-deployment).

!!! note "`VITE_OPERATON_BASE_URL` was removed in v2026.09.6"
    It named, display-only, the Operaton the BPMN deploy modal deploys to and the Cockpit
    link in exported instructions — while the backend's `OPERATON_BASE_URL` decided where a
    process actually landed. A build-time copy of a value the backend owns can drift from it,
    so the modal and the exported README now ask
    [`GET /v1/dmns/process/deploy-target`](backend.md#deploy-target-v2026096) instead, through
    `services/deployTargetService.ts`. The variable is gone from all three `.env` files.
    `VITE_OPERATON_URL` (since v2026.12.8) is a different setting: it only builds the Cockpit
    link of a DRD card, and never decides where anything is deployed; the deploy modal and the
    exported README still ask the backend.
