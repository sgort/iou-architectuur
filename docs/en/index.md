# IOU Architecture Documentation

Welcome to the comprehensive documentation for the IOU Architecture Framework and the RONL ecosystem.

<div id="last-patch"></div>

---

## What is this?

### What is IOU Architecture?

The Information Architecture Framework for IOU integrates semantic web technologies, decision models, and Dutch government standards into a unified system for managing regulatory compliance and spatial planning.

<figure style="width:100%; margin:0;">
  <iframe src="architecture-diagram.html"
          width="100%"
          height="700px"
          frameborder="0"
          style="border-radius:12px; display:block;">
  </iframe>
  <figcaption>IOU Architecture — interactive overview of the ecosystem components and their relationships</figcaption>
</figure>

---

### Architecture Overview

```mermaid
graph TB
    subgraph "IOU Architecture Ecosystem"
        A[Municipality Portal<br/>React] -->|OIDC sign-in| B[Keycloak IAM]
        B -->|Validated Token| C[Business API<br/>Node.js]
        C -->|REST| D[Operaton BPMN<br/>Business Rules]
        C -->|MCP| I
        C -->|SPARQL via MCP| F

        E[CPSV Editor<br/>React] -->|OIDC sign-in| B
        E -->|publish, deploy, evaluate, query| G

        H[Linked Data Explorer<br/>React] -->|OIDC sign-in| B
        H -->|API Calls| G

        G[Orchestration Service<br/>Node.js<br/>LDE backend] -->|verifies tokens| B
        G -->|SPARQL / publish| F[TriplyDB<br/>Knowledge Graph]
        G -->|Deploy BPMN+DMN, evaluate| D
        G -->|asset storage| K[PostgreSQL<br/>lde_assets]

        I[CPRMV API<br/>Python/FastAPI] -->|XML download| J[BWB / CVDR / CELLAR]
    end
```

---

### Ecosystem Components

#### ⚙️ RONL Business API

The core business API layer that provides secure authentication and process orchestration for Dutch government services.

**Live App**: [mijn.open-regels.nl](https://mijn.open-regels.nl)

[View Documentation →](ronl-business-api/index.md){ .md-button }

#### 🖍️ Norm Editor

Vue/Quasar application for creating FLINT interpretations of legal sources: load a normative text, annotate fragments, and build Fact, Act, and Claim-duty frames that export to RDF in TriplyDB. Backed by NLP, unwrap, and wrap-up services.

[View Documentation →](norm-editor/index.md){ .md-button }

#### ✏️ CPSV Editor

React-based application for creating CPSV-AP 3.2.0 compliant RDF/Turtle files for Dutch government services.

**Live App**: [cpsv-editor.open-regels.nl](https://cpsv-editor.open-regels.nl)

[View Documentation →](cpsv-editor/index.md){ .md-button }

#### 🔍 Linked Data Explorer

Web application for SPARQL queries and BPMN & DMN orchestration with TriplyDB integration.

**Live App**: [linkeddata.open-regels.nl](https://linkeddata.open-regels.nl)  
**DSO quality map**: [dso.open-regels.nl](https://dso.open-regels.nl)

[View Documentation →](linked-data-explorer/index.md){ .md-button }

#### 📜 CPRMV API

Python/FastAPI service that fetches individual rules from Dutch and European legal publications on the fly, transforming them to CPRMV-structured RDF. Implements the Core Public Rule Management Vocabulary standard and hosts the CPRMV specification.

**Live App**: [cprmv.open-regels.nl/docs](https://cprmv.open-regels.nl/docs)  

[View Documentation →](cprmv-api/index.md){ .md-button }

---

### Technology Stack

The IOU Architecture ecosystem is - apart from TriplyDB and eDOCS - built entirely on **open source technologies**:

| Component           | Technology        | License            |
| ------------------- | ----------------- | ------------------ |
| **IAM**             | Keycloak          | Apache 2.0         |
| **BPMN Engine**     | Operaton          | Apache 2.0         |
| **Backend**         | Node.js + Express | MIT                |
| **Frontend**        | React; Vue/Quasar (Norm Editor) | MIT        |
| **Database**        | PostgreSQL        | PostgreSQL License |
| **Cache**           | Redis             | BSD 3-Clause       |
| **Reverse Proxy**   | Caddy             | Apache 2.0         |
| **Knowledge Graph** | TriplyDB          | -                  |
| **Document Mngmnt** | eDOCS             | -                  |
| **Rule API**        | Python / FastAPI  | EUPL-1.2           |

---

### Standards Compliance

- **CPSV-AP 3.2.0** - EU Public Service Vocabulary
- **CPRMV** - Core Public Rule Management Vocabulary
- **RONL** - Dutch Rules Vocabulary

---

## What is the state of it?

### Documentation Status

<div id="doc-status">
  <div class="admonition info">
    <p class="admonition-title">Loading documentation status…</p>
  </div>
</div>

---

### 🆕 What's New

<div class="grid cards whats-new-cards" markdown>

-   **⚙️ RONL Business API — v2026.12.2** · *December 2026*

    ---

    **Container images, addresses read at start-up, and pull requests gated on the E2E suite**

    The backend and frontend are now published to GHCR as `rba-backend` and `rba-frontend`, each with an SBOM and a signed build-provenance attestation; the Azure tiers keep their own builds. The frontend no longer builds its backend, Keycloak and Linked Data Explorer addresses into the JavaScript: it reads them from `config.js` at start-up, so one build serves any environment ([frontend deployment](ronl-business-api/developer/deployment/frontend.md)). The backend names no tier host by default: `LDE_API_URL`, and `CPRMV_URL` when the CPRMV assistant is on, must be set, and `/v1/openapi.json` lists only its own server. Every pull request into `acc` now runs the frontend's Playwright suite on a stack started on the runner, as a required check ([E2E](ronl-business-api/developer/testing/e2e.md)). The release also adds `OB_SRU_BASE`, refuses incomplete lockfiles and moves to Node 24.23.0. The [suites](ronl-business-api/developer/testing/overview.md) stand at 5,810 tests in 364 files, all passing.

    [:octicons-arrow-right-24: Full changelog](ronl-business-api/developer/changelog-roadmap.md)

-   **🖍️ Norm Editor — v2026.09.15-2** · *September 2026*

    ---

    **The IOU style, three panes to interpret in, and the dependencies between acts**

    The editor now looks like the rest of IOU, with its six steps as tabs. [Interpreting sources](norm-editor/user-guide/interpreting-sources.md) puts the source text, the frames and a frame editor side by side, under a status bar that says what the editor expects next, and [View interpretation](norm-editor/features/visualisation.md) links acts to the acts that need what they create, with a details panel for each. Deployments are now per environment with a shared registry and DNS zone. The [suites](norm-editor/developer/testing.md) stand at 127 tests: 125 pass, and two `wrap_up_api` comparisons fail on a fresh install for a reason not yet found.

    [:octicons-arrow-right-24: Full changelog](norm-editor/developer/changelog-roadmap.md)
    
-   **✏️ CPSV Editor — v2026.12.4** · *December 2026*

    ---

    **One build for every environment, published as a container image**

    The editor no longer has its backend, Keycloak and Operaton addresses built in: it reads them at start-up from `config.js`, and refuses to start, naming what is missing, when one is absent. It loads the RONL concepts from whichever TriplyDB the backend is configured for. A container image, `ghcr.io/open-regels/ttl-editor`, is now published with an SBOM and signed provenance, so an organisation can run the editor itself alongside the Linked Data Explorer ([deployment](cpsv-editor/developer/deployment.md), [Run IOU Yourself](run-iou-yourself/index.md)). Before every deploy the end-to-end journeys run against the build about to ship and against a throwaway LDE stack, and with the preview open the header stays usable below 1600 px. The [suites](cpsv-editor/developer/testing.md) stand at 933 tests in 78 files, all passing.

    [:octicons-arrow-right-24: Full changelog](cpsv-editor/developer/changelog-roadmap.md)

-   **🔍 Linked Data Explorer — v2026.12.6** · *December 2026*

    ---

    **Run the Linked Data Explorer yourself, from published container images**

    The backend and frontend are now container images on GHCR, each with an SBOM and build provenance, and a compose stack with an organisation guide lets an organisation run the explorer and the CPSV Editor itself, with its own or our Keycloak, Operaton and PostgreSQL ([Run IOU Yourself](run-iou-yourself/index.md)). The frontend reads its settings from a runtime `config.js` (`VITE_API_BASE_URL` is now `VITE_BACKEND_URL`) and takes its TriplyDB presets from the new public `GET /v1/triplydb/read-target`. Each backend's OpenAPI document lists only its own server; `/v1/health` checks every TriplyDB endpoint, and a TriplyDB outage no longer stops a deploy ([backend](linked-data-explorer/developer/backend.md)). A Playwright suite with its own Keycloak, Operaton and database is now a required check on `acc`. The [suites](linked-data-explorer/developer/testing.md) stand at 4,220 unit tests in 200 files and 20 end-to-end journeys, all passing.

    [:octicons-arrow-right-24: Full changelog](linked-data-explorer/developer/changelog-roadmap.md)

-   **📜 CPRMV API — v2026.12.0** · *vocabulary 0.4.4* · *December 2026*

    ---

    **RuleMethods typed by concept, and an API tested offline, in its stack and live**

    On acceptance, not yet in production. In vocabulary 0.4.4 the kinds of RuleMethod and the echelons are SKOS concepts in two concept schemes, a method states its kinds with `cprmv:methodKind`, and the SHACL shapes use core SHACL only, so a RuleSet from the API validates on its own ([vocabulary](cprmv-api/reference/cprmv-vocabulary.md)). The version is written in one place, and method IRIs of 0.4.3 keep resolving under `/{version}/methods/{name}` ([endpoints](cprmv-api/reference/api-endpoints.md)). Unit tests cover every route and method module against recorded source responses, with 90% branch coverage per file; the image is tested in its stack on every pull request, and the acceptance API against the real sources after each deploy ([testing](cprmv-api/developer/testing.md)). The specification is built in a pinned container and checked against its sources. Production still runs release v2026.11.2 with vocabulary 0.4.3 ([releases](cprmv-api/developer/changelog-roadmap.md#releases)).

    [:octicons-arrow-right-24: Full changelog](cprmv-api/developer/changelog-roadmap.md)

</div>

---

### 🧭 Project Start Architecture

Writing a Project Start Architecture for your own IOU implementation? The
[PSA guide](psa/index.md) sets out, chapter by chapter, what IOU has decided, how
binding each decision is, how far IOU itself meets it, and what you fill in.

---

### 🏗️ Run IOU Yourself

Want to run IOU in your own organisation instead of using the hosted environments?
[Run IOU Yourself](run-iou-yourself/index.md) describes the published container images and
the compose stack that runs the Linked Data Explorer and the CPSV Editor, with your own or
our Keycloak, Operaton and PostgreSQL. Adding the RONL Business API is planned in
[linked-data-explorer#473](https://github.com/open-regels/linked-data-explorer/issues/473).

---

### 🎞️ Slide decks

Five topics also exist as slide decks. Each has a page showing every slide with its
text, next to the prose it summarises, and the PDF to download.

| Deck | Where | Slides | What it covers | As of | PDF |
|---|---|--:|---|---|---|
| [IOU Architecture](iou-architecture-deck.md) | Site-wide | 25 | The whole ecosystem, from quoted legal text to the decision the citizen sees — the four boards and the public knowledge base, then how it is built and safeguarded. Slides in Dutch | 30 Aug 2026 | [1.0 MB](assets/downloads/iou-architecture-deck.pdf) |
| [DMN to Linked Data Workflow](cpsv-editor/user-guide/dmn-workflow.md) | CPSV Editor · User Guide | 9 | From a legal body's DMN export to a tested decision service published as linked data — Amsterdam, SZW and Den Haag — and three questions for a standardisation body | 18 Sep 2026 | [261 KB](assets/downloads/dmn-to-linked-data-workflow.pdf) |
| [DSO Viewer APIs](linked-data-explorer/features/dso-viewer-apis-deck.md) | Linked Data Explorer · Features | 13 | How the DSO Viewer talks to the Digitaal Stelsel Omgevingswet — the proxy, the six upstream APIs, what each tab calls, and how an activity's dossier is assembled | 24 Sep 2026 | [184 KB](assets/downloads/dso-viewer-apis-deck.pdf) |
| [CI Posture Across Repos](ci-posture-deck.md) | Contributing | 5 | The four CI controls on the CPSV Editor and the Linked Data Explorer, and the delivery decision they lead to | 11 Sep 2026 | [127 KB](assets/downloads/ci-posture-across-repos-deck.pdf) |
| [Quality by Construction](quality-by-construction-deck.md) | Contributing | 34 | Building IOU with Claude, held to the ICTU dependency guideline and the PSA: the workflow, the controls in one matrix, the tests across the stack, and three decisions | 29 Nov 2026 | [11.1 MB](assets/downloads/quality-by-construction-deck.pdf) |

A deck is a snapshot of its date, and each page states what it was checked against.

---

## How do I work on it?

### Development Workflow

- **Design** — for features where the UX is substantial, work starts in Claude Design; small changes skip straight to implementation.
- **Handoff** — a finished design leaves as a briefing package for the next stage, not as code.
- **Implementation** — happens in Claude Code, following red/green TDD: a failing test first, then the minimum code needed to pass it.
- **Release** — each of the application repositories cuts its own release with a versioning command tailored to its changelog.
- **Documentation** — once a component ships, these docs are brought back into sync with it.

[Development Workflow →](contributing/development-workflow/overview.md){ .md-button }

Not part of the core team? Start from the [Contributing Guide](contributing/index.md) instead.

---

### Contributing

We welcome contributions! See the [Contributing Guide](contributing/index.md) for details.

---

### Quick Links

| Resource                 | Link                                                                           |
| ------------------------ | ------------------------------------------------------------------------------ |
| **CPSV Editor**          | [cpsv-editor.open-regels.nl](https://cpsv-editor.open-regels.nl)               |
| **Linked Data Explorer** | [linkeddata.open-regels.nl](https://linkeddata.open-regels.nl)                 |
| **DSO quality map**      | [dso.open-regels.nl](https://dso.open-regels.nl)                               |
| **LDE backend API**      | [backend.linkeddata.open-regels.nl](https://backend.linkeddata.open-regels.nl) |
| **Keycloak IAM**         | [keycloak.open-regels.nl](https://keycloak.open-regels.nl)                     |
| **RONL Business API**    | [api.open-regels.nl](https://api.open-regels.nl)                               |
| **Business API portal**  | [mijn.open-regels.nl](https://mijn.open-regels.nl)                             |
| **Operaton**             | [operaton.open-regels.nl](https://operaton.open-regels.nl)                     |
| **CPRMV API**            | [cprmv.open-regels.nl/docs](https://cprmv.open-regels.nl/docs)                 |

---

**License**: [EUPL v1.2](https://github.com/sgort/iou-architectuur/blob/acc/LICENSE)
