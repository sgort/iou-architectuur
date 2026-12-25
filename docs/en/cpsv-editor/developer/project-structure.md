---
component: CPSV Editor
---

# Project Structure

**Version:** CalVer, `YYYY.MM.N` (2026.12.5 at the time of writing)  
**Framework:** React 19, built with Vite and tested with Vitest

---

## Directory layout

The repository is `ttl-editor`. Test files are colocated with their source
(`foo.js` → `foo.test.js`) and are left out of the tree below; see
[Testing](testing.md#test-inventory).

```
ttl-editor/
├── index.html                      # Vite entry page (at the root, not in public/)
├── vite.config.mjs                 # Build and Vitest configuration; output to dist/
├── eslint.config.mjs               # ESLint flat config
├── playwright.config.js            # End-to-end journeys; the stack-free project for CI
├── runtime-config.json             # The settings config.js carries: global __TTL_CONFIG__, names, variables, defaults
├── Dockerfile                      # The container image: build with placeholders, run serve.mjs as node on :8080
├── .dockerignore
├── tailwind.config.js
├── postcss.config.js
├── package.json
├── package-lock.json
├── lockfile-review.json            # Licence allow-list and the 14-day minReleaseAgeDays
├── dependency-register.json        # One assessment per direct dependency, read by the dependency gate
├── renovate.json                   # Dependency update policy
├── SECURITY-PIPELINE.md            # Pins, required checks, accepted risks
├── .nvmrc                          # Exact Node version (24.24.0); CI reads it
├── .npmrc                          # min-release-age=14 — npm's 14-day cooldown
├── .env.development                # Local: backend :3001, Operaton :8081, Keycloak :8080 — served as /config.js
├── .env.production                 # Loaded by every `vite build`, written into dist/config.js
├── .env.acceptance                 # Loaded by nothing unless --mode acceptance
├── .env.example
├── .husky/
│   ├── pre-commit                  # npx lint-staged
│   └── pre-push                    # deps:check, lint, check-format
│
├── public/                         # Copied verbatim into dist/
│   ├── favicon.svg, favicon.ico, favicon-96x96.png, apple-touch-icon.png
│   ├── manifest.json, web-app-manifest-192x192.png, web-app-manifest-512x512.png
│   ├── robots.txt
│   ├── auth-callback.html, auth-callback.js       # Sign-in popup lands here, reports, closes
│   ├── silent-check-sso.html, silent-check-sso.js # Hidden-frame session check on reload
│   ├── CognitatieAnnotationExport.xml
│   └── examples/
│       └── organizations/svb/      # RONL_BerekenLeeftijden_CPRMV.dmn
│
├── src/
│   ├── App.jsx                     # Main orchestrator: layout, navigation, import
│   ├── App.css
│   ├── index.jsx                   # Entry point: calls startApp
│   ├── startApp.jsx                # Starts the editor, or shows "The editor is not configured" without config.js
│   ├── config.js                   # getConfig(): the one reader of window.__TTL_CONFIG__
│   ├── index.css                   # Global styles, Tailwind imports
│   ├── parseTTL.enhanced.js        # TTL parser with DMN preservation
│   ├── setupTests.js               # Vitest setup; sets __TTL_CONFIG__, every test runs as an author
│   ├── logo.svg
│   │
│   ├── components/
│   │   ├── LockedAction.jsx        # Deploy/Publish button, locked without lde-author
│   │   ├── PreviewPanel.jsx        # Live TTL preview side panel
│   │   ├── PublishDialog.jsx       # Publish dialog: dataset name + pre-publish SHACL panel
│   │   ├── SignInMenu.jsx          # Header sign-in: Flevoland-account, Medewerker, View only
│   │   └── tabs/
│   │       ├── index.js            # Barrel export — the four lazy tabs deliberately excluded
│   │       ├── ServiceTab.jsx
│   │       ├── CostSection.jsx     # Embedded in ServiceTab
│   │       ├── OutputSection.jsx   # Embedded in ServiceTab
│   │       ├── RequiredServicesSection.jsx # Embedded in ServiceTab — dct:requires
│   │       ├── OrganizationTab.jsx
│   │       ├── LegalTab.jsx
│   │       ├── RulesTab.jsx        # RPP: Rules
│   │       ├── ParametersTab.jsx   # RPP: Parameters
│   │       ├── CPRMVTab.jsx        # RPP: Policy (lazy-loaded)
│   │       ├── DMNTab.jsx          # DMN upload, deploy, test (lazy-loaded)
│   │       ├── RuleVersionSection.jsx # Embedded in DMNTab — the version of the rules
│   │       ├── ConceptsTab.jsx     # NL-SBB concept definitions
│   │       ├── VendorTab.jsx       # Vendor integration, hosts the iKnow UI (lazy-loaded)
│   │       ├── IKnowMappingTab.jsx # iKnow mapping config (rendered inside VendorTab)
│   │       └── ChangelogTab.jsx    # Version history and build provenance (lazy-loaded)
│   │
│   ├── hooks/
│   │   ├── useEditorState.js       # Centralised state management
│   │   ├── useArrayHandlers.js     # DRY CRUD for array-based fields
│   │   ├── useDsoImport.js         # DSO → DMN deep-link import
│   │   └── useAuth.js              # Sign-in state, and useLockedAction for the hint
│   │
│   ├── utils/
│   │   ├── index.js                # Barrel export
│   │   ├── auth.js                 # Keycloak sign-in (realm ronl), authHeaders()
│   │   ├── deployOptions.js        # Whether the backend offers test deploys (GET /v1/dmns/deploy/options)
│   │   ├── constants.js            # Shared constants, createDefaultService, TTL_NAMESPACES, EMPTY_DMN_DATA, CPRMV_RULE_BASE
│   │   ├── ttlGenerator.js         # TTL generation class
│   │   ├── ttlHelpers.js           # TTL string/IRI helpers (escapeTTLString, sanitizeIri, …)
│   │   ├── importHandler.js        # Import logic
│   │   ├── cprmvImport.js          # CPRMV 0.4.1 Rules API → flat model
│   │   ├── shaclHelper.js          # Pre-publish SHACL validation
│   │   ├── dmnHelpers.js           # DMN-specific utilities
│   │   ├── validators.js           # Form validation
│   │   ├── triplydbHelper.js       # Publishing through the LDE backend, buildGraphIRI, the read and publish targets
│   │   ├── ruleVersions.js         # The version list: read the tag, merge, write, import, fetch
│   │   ├── publishRuleVersions.js  # The check of published versions before a publish
│   │   ├── ronlHelper.js           # RONL vocabulary SPARQL queries
│   │   ├── serviceCatalogHelper.js # Published services in the dataset, for dct:requires
│   │   ├── iknowParser.js          # iKnow XML parser
│   │   ├── logoImage.js            # Scales a vendor logo to fit 512 px, as PNG
│   │   ├── problem.js              # Reads the backend's RFC 9457 error detail
│   │   └── buildInfo.js            # Build SHA and run number, injected at build time
│   │
│   ├── data/
│   │   ├── changelog.json          # Powers ChangelogTab
│   │   ├── roadmap.json            # Planned features for ChangelogTab
│   │   └── cprmv-example.json      # Conformant 0.4.1 example for CPRMV "Load Example"
│   │
│   ├── testing/
│   │   └── authState.js            # Test double for utils/auth, used by setupTests
│   │
│   └── config/
│       ├── vocabularies.config.js  # RDF vocabulary mappings for parser
│       └── iknow-mappings/         # iKnow default field mapping templates
│
├── e2e/                            # Playwright journeys, the stack preflight, the lde-e2e sign-in,
│                                   # and localGuard.mjs, which refuses a non-local service in CI
├── e2e-fixtures/                   # Journey fixtures, with a provenance manifest
├── examples/                       # Reference TTL/DMN exports; round-trip test fixtures
│   ├── organizations/              # Per-organisation examples and test cases
│   └── lab/                        # Lab concepts, starting with DMN-bulk (one DMN over many cases)
│
├── scripts/
│   ├── runtime-config.mjs          # Writes and checks config.js; runtimeConfigPlugin for Vite (shared with LDE)
│   ├── serve.mjs                   # The image's static server: writes config.js, then serves dist/ (shared with LDE)
│   ├── image-tags.mjs              # The image's tags: sha-<commit>, acc or stable, the version (shared with LDE)
│   ├── smoke-image.sh              # Smoke test of a built image
│   ├── *.fingerprint.json          # SHA-256 of each file shared with LDE as a byte copy
│   ├── check-lockfile-complete.mjs # npm run deps:lockfile — refuses a lockfile that lacks a dependency (shared with LDE)
│   ├── check-deps.sh               # npm run deps:check — install vs lockfile, complete lockfile; warns on npm < 11.10
│   ├── write-deps-marker.mjs       # postinstall — snapshots the lockfile deps:check compares with
│   ├── check-supply-chain.mjs      # npm run check-supply-chain — pin truth and register agreement
│   ├── audit-tree.mjs              # Daily dependency audit, grouped by advisory
│   ├── audit-signatures.sh         # npm run audit:signatures — registry signatures and provenance
│   ├── lockfile-diff.mjs           # Lockfile review of a pull request's package-lock.json and package.json change
│   ├── check-regular-files.sh      # lockfile-review — every reviewed file is a regular file in git (shared with LDE and RBA)
│   ├── dependency-gate.mjs         # Register and 14-day cooldown gate, in the lockfile-review job
│   ├── dependency-review.mjs       # Quarterly dependency review evidence, and the register's open items
│   ├── write-sbom.mjs              # npm run sbom — CycloneDX SBOM into docs/sbom/
│   ├── check-mirror.sh             # npm run check-mirror — GitLab mirror vs GitHub (never pushes)
│   └── check-previews.sh           # npm run check-previews — orphaned preview environments (never deletes)
│
├── docs/
│   ├── dmn-ap-nl-voorstel.md       # DMN-AP NL proposal (Dutch, primary)
│   ├── dmn-ap-nl-proposal.md       # DMN-AP NL proposal (English)
│   └── sbom/                       # <name>-<version>.cdx.json, one per release
│
└── .github/
    ├── zizmor.yml                  # zizmor configuration
    └── workflows/
        ├── azure-static-web-apps-orange-beach-0574c2a03.yml  # Deploy ACC
        ├── azure-static-web-apps-white-sky-02b674303.yml     # Deploy PROD
        ├── close-preview-environments.yml
        ├── dependency-audit.yml
        ├── dependency-review.yml
        ├── images.yml                                        # Container image → GHCR
        ├── sbom.yml
        ├── semgrep.yml
        └── zizmor.yml                                        # Supply-chain audit
```

What each workflow does is on [Deployment](deployment.md#cicd-pipeline).

---

## Key modules

### `src/hooks/useEditorState.js`

Centralises all editor state into a single custom hook, providing:

- State slices for every tab (service, organization, legalResource, ronlAnalysis, ronlMethod, temporalRules, parameters, cprmvRules, concepts, cost, output, dmnData, vendorService, iknowMappingConfig, triplyDBConfig)
- Shared RONL vocabulary concepts (analysis/method/vendor), fetched once on mount and shared across the Legal and Vendor tabs
- A `clearAllData()` action that resets the entire editor

This replaces dozens of individual `useState` calls that were previously spread across the main component.

### `src/hooks/useArrayHandlers.js`

Provides DRY CRUD handlers for any array-based state (rules, parameters, CPRMV rules):

```javascript
{
  handleAdd,        // Append new item with auto-incremented ID
  handleUpdate,     // Update item by ID with partial patch
  handleRemove,     // Remove item by ID
  handleUpdateField,// Update a single field (convenience wrapper)
  handleClear,      // Clear the entire array
  handleReplace     // Replace the entire array
}
```

IDs use `Math.max(...ids) + 1` — stable under rapid additions, unlike `Date.now()`.

### `src/utils/ttlGenerator.js`

Class-based TTL generation. Each tab section has a corresponding generate method. Called by `App.jsx` on export and by `PreviewPanel` on every state change.

### `src/parseTTL.enhanced.js`

Full TTL parser. Handles vocabulary detection, multi-line values, namespace resolution, date parsing, array extraction (keywords, and the services a service `dct:requires`, including object lists continued over several lines), and DMN block capture and preservation. A block ends where a statement's full stop stands outside string literals and IRIs (`endsStatement`), and fields with a bare name such as `sector` or `validFrom` are matched in the predicate position only, under any prefix (`predicateObject`). A bare `<uri> a cpsv:PublicService .` stub is skipped, so it can never take over the service section. Returns a data structure matching the editor state shape for direct use in `useEditorState`. A subject typed `cprmv:Rule` becomes a policy rule only when it sits under `CPRMV_RULE_BASE`; any other `cprmv:Rule` — a cell-level grounding resource — is preserved with the DMN block.

### `src/config/vocabularies.config.js`

Configuration-driven vocabulary management. Defines namespace-to-prefix mappings, RDF type-to-editor-section mappings, and property aliases, plus the `detectEntityType()` helper. See [Vocabulary Configuration](vocabulary-configuration.md) for how to extend it.

---

## RPP tab mapping

| Layer | Tab | Badge label | Colour |
|---|---|---|---|
| Rules | RulesTab | RPP Layer: Rules | Blue |
| Policy | CPRMVTab | RPP Layer: Policy | Purple |
| Parameters | ParametersTab | RPP Layer: Parameters | Green |

---

## State flow

**Import:**

```
TTL file → importHandler.js → parseTTL.enhanced.js → useEditorState.set*() → tabs re-render
```

**Export / Live preview:**

```
useEditorState → ttlGenerator.js generate() → combine sections → PreviewPanel / download
```
