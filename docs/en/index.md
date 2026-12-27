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
graph LR
    subgraph "IOU Architecture Ecosystem"
        N[Norm Editor<br/>Vue/Quasar]
        A[Municipality Portal<br/>React]
        E[CPSV Editor<br/>React]
        H[Linked Data Explorer<br/>React]

        B[Keycloak IAM]

        C[Business API<br/>Node.js]

        I[CPRMV API<br/>Python/FastAPI]
        G[Orchestration Service<br/>Node.js<br/>LDE backend]
        M[nlp-api, rdf-api<br/>Python/Flask]

        J[BWB / CVDR / CELLAR]
        D[Operaton BPMN<br/>Business Rules]
        F[TriplyDB<br/>Knowledge Graph]
        K[PostgreSQL<br/>lde_assets]

        N -->|"language analysis, RDF conversion"| M
        N -->|"tasks, via its backend"| F

        A -->|OIDC sign-in| B
        E -->|OIDC sign-in| B
        H -->|OIDC sign-in| B
        E -->|publish, deploy, evaluate, query| G
        H -->|API Calls| G

        B -->|Validated Token| C
        B <-.->|verifies tokens| G

        C -->|MCP| I
        C -->|"REST: process bundles, DMNs"| G
        C -->|"MCP: process library"| K
        C -->|REST| D
        C -->|"SPARQL (catalogue) and MCP"| F
        C ~~~ M

        I -->|XML download| J
        I -->|reads DMNs| D

        G -->|SPARQL / publish| F
        G -->|Deploy BPMN+DMN, evaluate| D
        G -->|asset storage| K
    end
```

---

### Ecosystem Components

#### ⚙️ RONL Business API

The core business API layer that provides secure authentication and process orchestration for Dutch government services.

**Live App**: [mijn.open-regels.nl](https://mijn.open-regels.nl)

[View Documentation →](ronl-business-api/index.md){ .md-button }

#### 🖍️ Norm Editor

Vue/Quasar application for creating FLINT interpretations of legal sources: load a normative text, annotate fragments, and build Fact, Act, and Claim-duty frames that export to RDF in TriplyDB. Backed by an NLP service and an RDF conversion service (`rdf-api`).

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
| **Rule API**        | Python / FastAPI  | MIT                |

The IOU components themselves are EUPL-1.2, except the Norm Editor, which is Apache-2.0.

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

-   **⚙️ RONL Business API — v2026.12.5** · *December 2026*

    ---

    **ACC gets its own process engine, and R2.1 records a project's case folder in eDOCS**

    What is deployed or started on ACC no longer lands in production's engine: ACC runs [its own Operaton](ronl-business-api/developer/deployment/operaton.md), deployed from what is merged, as ACC Keycloak now is too. Process models are deployed to production separately. On the Infra-board a project chooses its eDOCS case folder at the start of R2.1, from a [template Infra maintains](ronl-business-api/user-guide/infra-board.md#the-case-folder-template), uploads land in the subfolder of their template, and the project page follows the automatic steps. The backend accepts only access tokens, and the sign-in code no longer logs the token. The [suites](ronl-business-api/developer/testing/overview.md) stand at 6,066 tests in 372 files, all passing.

    [:octicons-arrow-right-24: Full changelog](ronl-business-api/developer/changelog-roadmap.md)

-   **🖍️ Norm Editor — v2026.12.5** · *December 2026*

    ---

    **Released from GitHub, one RDF service, and saved tasks that open again**

    The header now shows the release and the build that is running, and links to GitHub, where the editor is now developed: `acc` and `main` change by pull request behind six required checks, acceptance is built from `acc`, and production runs the same images after a promotion ([deployment](norm-editor/developer/deployment.md#deploying-from-github)). One `rdf-api` replaces the two conversion services ([backend](norm-editor/developer/backend-and-apis.md#rdf-api)). Tasks with marked text open again, and opening a task gives up after 20 seconds of TriplyDB silence instead of waiting for ever ([saving and loading](norm-editor/user-guide/saving-and-loading.md)). The [suites](norm-editor/developer/testing.md) stand at 345 tests in 30 files, all passing, by the CI logs of the release.

    [:octicons-arrow-right-24: Full changelog](norm-editor/developer/changelog-roadmap.md)

-   **✏️ CPSV Editor — v2026.12.6** · *December 2026*

    ---

    **Rules published on acceptance name acceptance's own engine**

    Acceptance has its own Operaton engine, and the acceptance editor now shows it as the DMN tab's Base URL and publishes it with each decision; production does not change, and rules published earlier keep their address ([the DMN tab](cpsv-editor/user-guide/dmn-tab.md#step-3-configure-the-api-endpoint)). Each deploy refuses a build that names the other tier's engine. The lockfile review now checks every locked package against the npm registry and `package.json`, and refuses a second lockfile or a reviewed file that is not a regular file ([deployment](cpsv-editor/developer/deployment.md#supply-chain-guards-around-the-install)). New examples: an indicative Zorgtoeslag 2027 and Flevoland's Tree Felling decisions in one folder. The [suites](cpsv-editor/developer/testing.md) stand at 1,006 tests in 82 files, all passing.

    [:octicons-arrow-right-24: Full changelog](cpsv-editor/developer/changelog-roadmap.md)

-   **🔍 Linked Data Explorer — v2026.12.8** · *December 2026*

    ---

    **The Cockpit link follows the explorer's own engine, and acceptance gets every RIP phase**

    *View in Operaton Cockpit* on a DRD card now opens the engine the explorer is configured for, through a new required setting, `OPERATON_URL`, which anyone running the frontend image sets before updating ([frontend](linked-data-explorer/developer/frontend.md#runtime-configuration-configjs)). Acceptance's own engine gets all twelve RIP phases from the E2E fixtures ([the phase ladder](linked-data-explorer/features/rip-phase-ladder.md)). The required lockfile check now verifies every package's origin and hash against the npm registry and every `package.json` against the lockfile ([deployment](linked-data-explorer/developer/deployment.md#supporting-workflows)), and the compose stack can run the RONL Business API as the opt-in profile `rba`. The [suites](linked-data-explorer/developer/testing.md) stand at 4,262 unit tests in 201 files and 20 end-to-end journeys, all passing.

    [:octicons-arrow-right-24: Full changelog](linked-data-explorer/developer/changelog-roadmap.md)

-   **📜 CPRMV API — v2026.12.0** · *vocabulary 0.4.4* · *December 2026*

    ---

    **In production: catalogues of organisations and services, paging, and errors with a status**

    Production moved on 25 December from v2026.11.2 straight to v2026.12.0, promoted without a new release to clear the daily dependency audit, and with it everything merged since ([releases](cprmv-api/developer/changelog-roadmap.md#releases)). `/organisations` and `/services` list what the registers hold, a page at a time, and `/rules` pages a rule set's parts; a DMN in Operaton can be named by its decision key, errors answer with their own status, and browsers may call the API from any origin ([endpoints](cprmv-api/reference/api-endpoints.md)). Vocabulary 0.4.4 types RuleMethods and echelons as SKOS concepts, and the examples, method definitions and API output are validated against the shapes in CI ([vocabulary](cprmv-api/reference/cprmv-vocabulary.md)). The [suites](cprmv-api/developer/testing.md) stand at 395 unit tests with no expected failure left, plus 61 specification, 104 shell and 18 end-to-end tests, all passing.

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
the compose stack that runs the Linked Data Explorer and the CPSV Editor, and if you want it
the RONL Business API, with your own or our Keycloak, Operaton and PostgreSQL.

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
| **Norm Editor**          | [norm-editor.open-regels.nl](https://norm-editor.open-regels.nl)               |
| **Linked Data Explorer** | [linkeddata.open-regels.nl](https://linkeddata.open-regels.nl)                 |
| **DSO quality map**      | [dso.open-regels.nl](https://dso.open-regels.nl)                               |
| **RoPA register**        | [ropa.open-regels.nl](https://ropa.open-regels.nl)                             |
| **LDE backend API**      | [backend.linkeddata.open-regels.nl](https://backend.linkeddata.open-regels.nl) |
| **Keycloak IAM**         | [keycloak.open-regels.nl](https://keycloak.open-regels.nl)                     |
| **RONL Business API**    | [api.open-regels.nl](https://api.open-regels.nl)                               |
| **Business API portal**  | [mijn.open-regels.nl](https://mijn.open-regels.nl)                             |
| **RONL public site**     | [publiek.open-regels.nl](https://publiek.open-regels.nl)                       |
| **Operaton**             | [operaton.open-regels.nl](https://operaton.open-regels.nl)                     |
| **CPRMV API**            | [cprmv.open-regels.nl/docs](https://cprmv.open-regels.nl/docs)                 |

---

**License**: [EUPL v1.2](https://github.com/sgort/iou-architectuur/blob/acc/LICENSE)
