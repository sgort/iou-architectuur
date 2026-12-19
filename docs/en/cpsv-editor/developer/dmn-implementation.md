---
component: CPSV Editor
---

# DMN Implementation

---

## Component structure

```
src/
├── components/tabs/
│   └── DMNTab.jsx                    # Main UI (1,836 lines)
│       • File upload + card display
│       • Syntactic validation panel
│       • API configuration
│       • Deployment controls
│       • Single evaluate (Postman-style)
│       • Intermediate decision tests
│       • Test cases upload + runner
│       • Import preservation notice
│
├── utils/
│   ├── dmnHelpers.js                 # DMN parsing and extraction helpers (685 lines)
│   └── constants.js                  # EMPTY_DMN_DATA, CPRMV_RULE_BASE
│
├── config/
│   └── vocabularies.config.js        # DMN entity type detection
│
└── parseTTL.enhanced.js              # DMN block capture on import (811 lines)
```

---

## DMN state shape

```javascript
dmnData: {
  // File
  fileName: string,
  content: string,              // Raw DMN XML

  // Deployment
  decisionKey: string,          // Primary key extracted from DMN
  deployed: boolean,
  deploymentId: string | null,
  deployedAt: string | null,
  deploymentTenant: string | null, // Set for a test deployment, which is deleted after a while

  // API
  apiEndpoint: string,

  // Testing
  lastTestResult: object | null,
  lastTestTimestamp: string | null,
  testBody: string | null,

  // Import preservation (v1.5.1+)
  importedDmnBlocks: string | null,  // Raw Turtle lines preserved verbatim
  isImported: boolean,

  // Validation status
  validationStatus: string,     // 'not-validated' when empty
  validatedBy: string,
  validatedAt: string,
  validationNote: string,
}
```

The empty shape is a single constant, `EMPTY_DMN_DATA` in `src/utils/constants.js`,
holding all seventeen fields. All three places that clear DMN data spread it: the
**Clear** button on an uploaded file, the **Clear Imported DMN
Data** button on a TTL that arrived carrying a DMN block (both call `handleClearFile` in
`DMNTab.jsx`), and
**Clear All** (`clearAllData` in `src/hooks/useEditorState.js`), which overrides
`apiEndpoint` with `` `${getConfig().operatonUrl}/engine-rest` `` — the `operatonUrl`
setting from `config.js` — to return the tab to its first-run default rather than to
blank. All three also empty the Concepts tab,
since its concepts were generated from the DMN being cleared.

**Clear All** also remounts the DMN tab. The tab stays mounted while hidden and keeps an
uploaded file in its own state, so clearing `dmnData` alone left the file showing.
`App.jsx` gives the tab a `key` that Clear All increments (v2026.11.1, ttl-editor#87).

Uploading a DMN, or loading the example, spreads `NOT_DEPLOYED` into `dmnData`: the
deployment and the test result belong to the file before it (v2026.12.5).

### The versions of the rules

The version list is state of its own, `ruleVersions` in `useEditorState`:
`{ current, versions, draft }`. `versions` is the list as imported or last published;
`draft` holds what the user filled in, with the number it was filled in for, so another
DMN starts with empty fields. `RuleVersionSection.jsx`, embedded in `DMNTab.jsx`, shows
and edits it. The number itself is never stored by the user: `src/utils/ruleVersions.js`
reads `versionTag` from the entry decision, by local name, so Operaton's own namespace
counts too.

The two clear buttons on the DMN tab leave `ruleVersions` alone, so a new DMN continues the
list; **Clear All** empties it. On import, `splitRuleVersions` takes the version
statements out of the file before the parser sees it, which keeps them out of the preserved
DMN blocks.

---

## Syntactic validation

### Overview

When a DMN file is uploaded or an example is loaded, `DMNTab.jsx` calls the shared backend validation endpoint and stores the result in local component state.

```javascript
// State added in v1.9.3
const [validationResult, setValidationResult] = useState(null);
const [isValidating, setIsValidating]         = useState(false);
const [validationExpanded, setValidationExpanded] = useState(false);
```

### Backend call

```javascript
const runBackendValidation = async (content) => {
  setIsValidating(true);
  try {
    const response = await fetch(
      `${getConfig().backendUrl}/v1/dmns/validate`,
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ content }),
      }
    );
    const data = await response.json();
    if (data.success) {
      setValidationResult(data.data);
      // Auto-expand the panel when errors are present
      setValidationExpanded(data.data.summary.errors > 0);
    }
} catch (err) {
    // Backend unreachable — surface a neutral "unavailable" state rather than
    // failing silently. DMN workflow remains fully functional; only the
    // syntactic pre-check is skipped.
    setValidationResult({
      valid: false,
      unavailable: true,
      parseError:
        'Syntax validation result not available — the validation backend ' +
        `could not be reached (${err.message}). DMN deployment and testing ` +
        'still work; only syntax pre-checks are skipped.',
      layers: { base: { issues: [] }, business: { issues: [] }, execution: { issues: [] }, interaction: { issues: [] }, content: { issues: [] } },
      summary: { errors: 0, warnings: 0, infos: 0 },
    });
  } finally {
    setIsValidating(false);
  }
};
```

The call is made:

- After `handleFileUpload` — `reader.onload` completes
- After `loadExampleDMN` — on successful fetch
- Cleared in `handleClearFile` — `setValidationResult(null); setIsValidating(false);`

### Backend unreachability handling

A network failure or unavailable backend does not block the DMN workflow — deployment, single evaluate, intermediate tests, and the test-cases runner all continue to function. From v1.9.5 onward the validation panel renders a distinct amber *"Syntax validation result not available"* state to make the situation visible, kept visually separate from the red *"Syntax issues found"* state that indicates an actual DMN problem. The amber state is signalled by `validationResult.unavailable === true`; the per-layer issue arrays and the error/warning/info counts are empty in that case.

### Response shape

```typescript
interface ValidationResult {
  valid: boolean;
  unavailable?: boolean;  // v1.9.5+ — true when the backend was unreachable; layers and summary are empty
  parseError: string | null;
  layers: {
    base:        { label: string; issues: Issue[] };
    business:    { label: string; issues: Issue[] };
    execution:   { label: string; issues: Issue[] };
    interaction: { label: string; issues: Issue[] };
    content:     { label: string; issues: Issue[] };
  };
  summary: { errors: number; warnings: number; infos: number };
}

interface Issue {
  severity: 'error' | 'warning' | 'info';
  code: string;      // e.g. 'EXEC-001', 'INT-005'
  message: string;
  location?: string; // element description e.g. '<decision id="d1">'
  line?: number;
  column?: number;
}
```

### UI rendering

The validation panel is rendered inside the file card, between the file info row and the Deploy button. It is hidden when `validationResult` is null or `isValidating` is true (a spinner is shown instead).

The collapsible layer rows follow the same pattern as the Linked Data Explorer's `DmnValidator` component — each layer shows an icon and badge counts at a glance and expands on click to show individual issue rows.

---

## Import preservation

### Detection

`vocabularies.config.js` detects DMN entities before regular entities to avoid misclassification:

```javascript
export const detectEntityType = (line) => {
  // DMN detection FIRST
  if (line.includes('a cprmv:DecisionModel')) return 'dmnModel';
  if (line.includes('a cpsv:Input'))          return 'dmnInput';
  if (line.includes('a cpsv:Output'))         return 'dmnOutput';  // not cv:Output
  if (line.includes('a cprmv:DecisionRule'))  return 'dmnRule';

  // ...RuleSet / RuleMethod...

  // A ConceptScheme is its own type, so it closes a DMN section
  if (line.includes('a skos:ConceptScheme'))  return 'conceptScheme';

  // Regular entity detection below...
};
```

`skos:ConceptScheme` needs its own type because a line that detects as nothing is
treated as a continuation of the current section: inside a DMN section the scheme
would be swallowed into the preserved block, while the generator emits its own copy
too.

### Capture

`parseTTL.enhanced.js` captures DMN lines verbatim when detected. Before it does, it
re-types a `cprmvRule` whose subject is not under `CPRMV_RULE_BASE`
(`https://cprmv.open-regels.nl/rules/`): the [cell-level grounding](cell-level-grounding.md)
layer types its cell resources, minted concepts and citation stubs `a cprmv:Rule`
as well, and those belong to the preserved DMN block, not to the policy rules.

```javascript
let inDmnSection = false;
let dmnLines = [];

if (detectedType === 'cprmvRule' && !isCprmvPolicyRule(currentSubject)) {
  detectedType = 'dmnRule';
}

if (['dmnModel', 'dmnInput', 'dmnOutput', 'dmnRule'].includes(detectedType)) {
  if (!inDmnSection) {
    inDmnSection = true;
    parsed.hasDmnData = true;
  }
  dmnLines.push(rawLine);  // exact line, no transformation
  continue;
}

if (parsed.hasDmnData && dmnLines.length > 0) {
  parsed.importedDmnBlocks = dmnLines.join('\n');
}
```

### Export

`ttlGenerator.js` appends preserved blocks at the end of the generated output — after all form-based sections. Before appending, `generateDmnSection` runs `normalizeImportedDmnBlocks` (v1.10.2): a CPSV-AP conformance pass over the preserved `cpsv:Rule` (Decision Rule) blocks that injects missing `dct:title`/`dct:description` and repoints a `cpsv:implements` that targets the `cpsv:PublicService` to the `eli:LegalResource` (or drops it when no legal resource exists). The edits are additive/repointing only — no preserved triples are removed — and idempotent, so re-importing an already-conformant export is a no-op.

---

## Primary decision key extraction

The `extractPrimaryDecisionKey()` helper skips constant parameters automatically:

```javascript
// Filters decisions with p_* prefix (constants)
// Prefers a *root* decision — one no other decision requires via
//   informationRequirement/requiredDecision (v1.10.3)
// Document order breaks ties between multiple independent roots
// Falls back to the first decision if all are constants
```

As of v1.9.6 this helper lives in `src/utils/dmnHelpers.js` and is exported, so both
`DMNTab.jsx` and the DSO import hook share one implementation instead of duplicating the
parser.

**Root-decision preference (v1.10.3).** The helper previously returned the *last*
non-constant decision, which broke models whose intended output decision is authored
earlier or in a non-obvious position. It now prefers a decision that no other decision
requires (a DRD root). When several independent roots exist (e.g. a combined
Recht-én-Hoogte model) document order still decides, and a console warning points to the
**Decision Key** dropdown. That dropdown renders on the DMN File card whenever a file
has more than one testable decision, listing each as `Name (id)`; selecting one updates
the decision key and the evaluation URL everywhere.

Console log on extraction:
```
[DMN] Extracted primary decision key: "zorgtoeslag_resultaat" (skipped 8 p_* constant(s))
```

---

---

## Request body generation

When a DMN file is loaded, `generateRequestBodyFromDMN` walks the top-level `<inputData>` elements and builds a starter request body. For each input it picks a starter value using three sources, in priority order:

1. **`<inputValues>` constraint (v1.9.5+).** If the inputData name matches the `<inputExpression>` text of a decisionTable input column that carries an `<inputValues>` FEEL allowed-values list, the first allowed value is used. Quoted strings are unwrapped; booleans and numbers are coerced from their FEEL literal forms.
2. **`typeRef` from the inputData `<variable>` child.** When no `<inputValues>` constraint applies, the type drives a switch: `boolean` → `false`, `integer`/`long` → `0`, `number`/`double`/`decimal` → `0`, `date` → today's date as a full ISO timestamp with offset, `string` → empty.
3. **Name-based heuristics.** `string`-typed inputs whose name contains `datum`/`date`/`dag` default to today's date; `geboorte` defaults to a random adult birth date; `aantal`/`bedrag`/`inkomen` default to `0`. Heuristics run only when steps 1 and 2 leave the value empty.

The resulting body is editable in the DMN tab's request-body panel before each evaluate call. Authors who want a richer starter body without writing custom code can simply add `<inputValues>` constraints to the relevant decisionTable input columns — this also documents intent in the DMN itself, which downstream tooling (validators, decision-table editors) can consume.

**Date inputs are typed `Date`, not `String` (v2026.08.0).** The `typeRef="date"`
branch previously emitted `{ value: "YYYY-MM-DD", type: "String" }` on the
assumption that Operaton would convert internally. It does not, for any DMN
that calls `.year`/`.years` on the input directly — confirmed from Operaton's
own logs (`DMN-01005 Invalid value … for clause with type 'date'`). The branch
now emits a full ISO timestamp with offset and `type: 'Date'`:

```json
{ "geboortedatum": { "value": "1990-03-17T00:00:00+01:00", "type": "Date" } }
```

---

## Output discovery

`extractOutputsFromTestResult(dmnData)` derives the Concepts tab's output
variables from the last evaluate result — so it can only discover an output
that the engine actually returned. A DRD root with `hitPolicy="RULE ORDER"`
and no catch-all rule legitimately returns an empty result set against the
auto-generated baseline request body, which left the tab with **zero** output
concepts even though the DMN declares one. Inputs never had this problem:
`generateRequestBodyFromDMN` reads `<dmn:inputData>` straight from the XML,
independent of any result.

`extractOutputsFromDMN(content, decisionKey)` (v2026.08.0) closes the same gap
for outputs, reading a decision's declared `<dmn:output>` name and type from
the XML — namespace-agnostically, handling multiple output columns and the
name-vs-label fallback. `handleEvaluateDMN` prefers the live result and falls
back to the static read whenever it yields nothing:

```js
const liveOutputs = extractOutputsFromTestResult({ lastTestResult: result });
const outputs = liveOutputs.length
  ? liveOutputs
  : extractOutputsFromDMN(dmnData.content, apiConfig.decisionKey);
```

---

## Cell-level legislative grounding

`extractRulesFromDMN` also reads each decision-table cell's id, FEEL text,
`dct:source`/`cprmv:sourceQuote`/`cprmv:isBasedOn` groundings and
`cprmv:conceptName`/`cprmv:conceptType` into
`rule.inputEntries`/`outputEntries`, which `ttlGenerator.js` publishes as
per-cell `cprmv:Rule` resources. Building it surfaced — and fixed — a
namespace defect that had silently broken *every* selector-based DMN lookup
against real, `dmn:`-prefixed files.

See [Cell-Level Legislative Grounding](cell-level-grounding.md) for the full
design.

---

## Test-case verification

`evaluateTestCaseExpectation` (v1.10.3) compares each uploaded test case's expected
outputs against the engine's actual outputs and returns a verdict, so a case only passes
when it is functionally correct — not merely because the HTTP call returned 200. It reads
the expectation from the readable `key=value, reden="…"` string, a structured `expected`
object, or the special empty-result case, and yields one of:

| Verdict | Condition |
|---|---|
| `PASS` | expected outputs match actual |
| `FAIL` | mismatch — an Expected-vs-Actual table is rendered per output |
| `ERROR` | the evaluate call itself failed |
| `OK-unchecked` | no expectation could be parsed (amber; never a silent pass) |

Summary and header counts are verdict-based. Run All Test Cases routes each case to its
own decision — a case's optional `decision` field is the evaluation key, falling back to
the selected Decision Key (v1.10.4).

**Empty-result expectations (v1.10.6).** The empty-result branch originally matched only
the descriptive strings `empty result` / `no matching rule`, so a literal `[]` (or `{}`)
expectation fell through to the `key=value` parser, found no pairs, and was judged
`OK-unchecked` even though an empty engine response was exactly correct. The check now
also matches a literal empty array or object, so `[]` is treated as *expect an empty
result set* (e.g. Thuisbatterij `jaarGebondenBudget` years 2025/2028 outside the modelled
range now pass). A non-empty response against an `[]` expectation still fails.

---

## DSO → DMN deep-link import

The `useDsoImport` hook (`src/hooks/useDsoImport.js`, v1.9.6) lets the Linked Data Explorer
hand a toepasbare-regel DMN straight into the editor via a deep-link:

```
/?dsoImport=dmn&dmnId=<id>&env=<pre|prod>&activityName=<…>
  &authority=<…>&activityUrn=<…>&fsRef=<…>
```

On mount (guarded by a `consumedRef` against StrictMode double-invoke) the hook:

1. fetches the standalone DMN XML — `GET {backendUrl}/v1/dso/toepasbare-regels/{dmnId}/dmn` (`?env=prod` only when `env=prod`);
2. prefills `dmnData` with `fileName: decision-{dmnId}.dmn`, the fetched XML, and the primary decision key — keeping the tab **interactive** (`isImported: false`, *not* the preserved mode);
3. prefills the Service tab (title/identifier/description from the DSO activity) and Organization tab (from the resolved authority);
4. strips the import params via `history.replaceState` so a refresh can't re-import;
5. makes the DMN tab active through **`openTab`**, the same handler the tab buttons use.

That last step is the one v2026.09.6 fixed. `DMNTab` is **lazy**: `App.jsx` keeps a
`visitedTabs` set and renders the tab's panel only once it is in it, and a tab is added
only by `openTab`. The hook used to receive the raw `setActiveTab`, so an import made DMN
the active tab without marking it visited — the tab was highlighted over an **empty
panel** until the user clicked away and back. The hook now receives `openTab`, and the
lazy-tab tests cover the deep link.

Deploy + test + publish then run through the existing `DMNTab` / `PublishDialog` flow.
`DMNTab` hydrates its internal uploaded-file/decision-key/test-body/validation state from
`dmnData.content` whenever content arrives from outside the tab and no local file was
uploaded — without this, deploy/test stayed gated on the internal `uploadedFile` state.

---

## Operaton calls go through the backend (v2026.08.0)

Deploy and evaluate both used to run browser → Operaton directly, which hits
CORS in local development. Both now route through the Linked Data Explorer
backend, mirroring the pattern `runBackendValidation()` already used for
`/v1/dmns/validate`: **browser → LDE backend (CORS-allowed) → Operaton
server-to-server.**

**Deploy** — `handleDeployDMN` posts to:

```
POST {backendUrl}/v1/dmns/deploy
```

**Evaluate** — Evaluate Decision, *Run intermediate tests* and *Run test
cases* all go through one shared helper, `evaluateViaBackend(decisionKey,
bodyStr)`, forwarding the request body unchanged:

```
POST {backendUrl}/v1/dmns/evaluate/{decisionKey}
Content-Type: application/json
Body: { "variables": { ... } }
```

The backend calls Operaton's own `/engine-rest/deployment/create` and
`/engine-rest/decision-definition/key/{decisionKey}/evaluate` on the editor's
behalf. Both routes are documented from the backend side in the Linked Data
Explorer's [API Specification](../../linked-data-explorer/reference/api-specification.md)
— note the evaluate route is a **raw passthrough** that returns Operaton's own
JSON rather than the backend's usual `{ success, data }` envelope, which is
why the tab can read the response directly. Consequences in the tab:

- The **Evaluation URL** preview in the API Configuration panel shows the
  backend URL actually called, not an Operaton URL.
- `apiConfig.deploymentEndpoint` is removed — it no longer has a caller.
- `apiConfig.baseUrl` is `getConfig().operatonUrl`, the `operatonUrl` setting
  from `config.js`, with no hostname fallback: since v2026.12.2 a missing setting
  stops the editor from starting rather than falling back to a host. The same
  setting gives the default `apiEndpoint` in `useEditorState.js` and
  `importHandler.js`. `{backendUrl}` above is `getConfig().backendUrl`, read when
  the call is made. `apiConfig.baseUrl` no longer chooses where anything is
  deployed or evaluated — the backend does, from its own configuration. What it
  still decides is the evaluate URL stored as `dmnData.apiEndpoint`, which the TTL
  generator publishes as `cprmv:implementedBy`. Evaluate, like deploy, goes
  through the backend, via `evaluateViaBackend()`.

### Reading the backend's error messages (v2026.09.6)

Since v2026.09.5 the Linked Data Explorer backend answers every error it produces as an
RFC 9457 problem-details response, with the reason in `detail`. The editor was still
reading the older `error.message` envelope, so DMN validation, DMN deployment, SHACL
validation and the TriplyDB service update fell back to generic text instead of the
server's reason.

`src/utils/problem.js` now exports `getProblemDetail(body, fallback)`, used by every one of
those call sites — `DMNTab.jsx` for validation and deployment, `shaclHelper.js` and
`triplydbHelper.js`. It reads `detail` first and still understands the two older shapes,
`error.message` and a bare-string `error`, so the editor keeps working against a backend
that has not been promoted yet. Each call site keeps its previous fallback text for a
response that carries no reason at all.

---

## URI generation

DMN URIs are derived from the service identifier. Given `service.identifier = "aow-leeftijd"`:

```turtle
<https://regels.overheid.nl/services/aow-leeftijd/dmn>
    a cprmv:DecisionModel .

<https://regels.overheid.nl/services/aow-leeftijd/dmn/input/1>
    a cpsv:Input .

<https://regels.overheid.nl/services/aow-leeftijd/rules/DecisionRule_2020>
    a cpsv:Rule, cprmv:DecisionRule .
```

Spaces in the service identifier are replaced with hyphens. Full URIs in the organisation field are used as-is; short IDs are expanded.

---

## Shell script parity

The intermediate tests and test cases features in the UI mirror the shell scripts in `examples/organizations/*/`:

| Shell script | UI equivalent |
|---|---|
| `test-dmn-zorgtoeslag.sh` | DMN Tab → Intermediate Decision Tests |
| `test-cases-zorgtoeslag.sh` | DMN Tab → Test Cases |

The shell scripts can still be used for CI/CD automation independently of the UI.
