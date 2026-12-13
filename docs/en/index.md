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

-   **⚙️ RONL Business API — v2026.12.1** · *December 2026*

    ---

    **React Router 7 clears the production advisories, and machine-to-machine completion checks a task's documents**

    All four apps move to React Router 7, and cross-spawn 7.1.1 and dompurify 3.5.0 follow, so the daily audit reports no production advisory. A task completed machine-to-machine now passes the same document check as one completed by a person, and the Infra-board's roles reach the RIP document routes ([Tasks](ronl-business-api/features/tasks.md)). The Infra-board lists its phases with one engine query instead of one per phase, the swimlane marks linked documents, and slow requests are logged with the time they spent in Operaton. `security.txt` is renewed and checked daily, and the repository now lives at [open-regels/ronl-business-api](https://github.com/open-regels/ronl-business-api). The [suites](ronl-business-api/developer/testing/overview.md) stand at 5,766 tests in 361 files, all passing.

    [:octicons-arrow-right-24: Full changelog](ronl-business-api/developer/changelog-roadmap.md)

-   **🖍️ Norm Editor — v2026.09.15-2** · *September 2026*

    ---

    **The IOU style, three panes to interpret in, and the dependencies between acts**

    The editor now looks like the rest of IOU, with its six steps as tabs. [Interpreting sources](norm-editor/user-guide/interpreting-sources.md) puts the source text, the frames and a frame editor side by side, under a status bar that says what the editor expects next, and [View interpretation](norm-editor/features/visualisation.md) links acts to the acts that need what they create, with a details panel for each. Deployments are now per environment with a shared registry and DNS zone. The [suites](norm-editor/developer/testing.md) stand at 127 tests: 125 pass, and two `wrap_up_api` comparisons fail on a fresh install for a reason not yet found.

    [:octicons-arrow-right-24: Full changelog](norm-editor/developer/changelog-roadmap.md)
    
-   **✏️ CPSV Editor — v2026.12.0** · *December 2026*

    ---

    **A publish nobody can confirm says so, and a logo without a size is refused**

    When the backend answers a publish with nothing the editor can read, the dialog now ends in *Publish not confirmed* and asks you to check the dataset in TriplyDB before publishing again, instead of reporting success; no dataset choice is kept ([publishing](cpsv-editor/user-guide/publishing-to-triplydb.md)). An SVG logo without a width and height is refused rather than stored empty, and the upload hint says what is kept: a PNG of at most 512 px ([vendor integration](cpsv-editor/user-guide/vendor-integration.md)). The strict SBOM check compares content only, and the repository now lives at [open-regels/ttl-editor](https://github.com/open-regels/ttl-editor). The [suites](cpsv-editor/developer/testing.md) stand at 906 tests in 76 files, all passing.

    [:octicons-arrow-right-24: Full changelog](cpsv-editor/developer/changelog-roadmap.md)

-   **🔍 Linked Data Explorer — v2026.12.3** · *December 2026*

    ---

    **ACC's engine keeps itself in step with the E2E fixtures**

    On acceptance the backend now checks `e2e-fixtures/` against Operaton at start-up and every 15 minutes and deploys what is out of step; `/v1/health` reports the sync, and an ACC deploy waits until it is in step ([deployment](linked-data-explorer/developer/deployment.md)). The backend's own eDOCS task worker is gone, since the RONL Business API does that work; a test deploy looks up at most 25 decisions, and running out of key lookups refuses the token instead of reporting an outage. The Modeler's properties panel is English throughout, and a refused save no longer stays in the local cache ([BPMN Modeler](linked-data-explorer/features/bpmn-modeler.md)). The repository now lives at [open-regels/linked-data-explorer](https://github.com/open-regels/linked-data-explorer). The [suites](linked-data-explorer/developer/testing.md) stand at 4,038 tests in 190 files, all passing.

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
