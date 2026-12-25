---
component: Norm Editor
---

# Changelog & Roadmap

---

## Changelog

### v2026.12.5 — Released from GitHub, with the Build in the Header (December 2026)

> How it is released and deployed now: [Deployment](deployment.md#deploying-from-github). The suites: [Testing](testing.md).

**The header says which build is running.** Beside the title the top bar shows the address, the release, the commit and the GitHub Actions run, as in `norm-editor.open-regels.nl · v2026.12.5 · build 62c50c1 · #75`; the commit and the run link to GitHub. A build with commits after the last release says `unreleased`, a development machine `local build`, and a deployed site that cannot read its build data `build unknown`. Production runs the images built for acceptance, so it shows the run that built them. The repository button now reads **GitHub** and opens `github.com/open-regels/norm-editor`, and the commit links in *What's new* open there too.

**Saved tasks with marked text open again.** A task saved to TriplyDB whose sources had text marked for a frame failed to open with *"Cannot read properties of undefined (reading 'sentences')"*: the RDF API wrote the source's address with a trailing slash and the marked fragments without one. Both now carry it. The saved data was complete, so tasks saved earlier open without a migration.

**Opening a task no longer waits for ever when TriplyDB goes silent.** After 20 seconds without data the backend gives up and the editor says *"TriplyDB did not respond for 20 seconds. Please try again."*; a large source still takes as long as it needs, because every statement that arrives restarts the clock. One dropped connection no longer blocks every later load and save until a restart. The backend moved to version 13 of the TriplyDB client, so a save to a full TriplyDB fails at once.

**Updated dependencies.** The backend, the web interface and both Python services were updated until the packages they ship carry no known advisory. Quasar moved from 2.18 to 2.36, which changes the behaviour of menus, tooltips, selection lists and the boolean-construct tree slightly and needs Chrome or Edge 121, Firefox 123 or Safari 17.2. The NLP API runs on transformers 5.25.

**Development moved to GitHub, and every change goes through a pull request.** `acc` and `main` on `open-regels/norm-editor` change only by pull request, behind six required checks — `test`, `build`, `audit`, `scan`, `lockfile-review` and `requirements-review`. A push to `acc` builds five images tagged with the full commit sha, starts each before pushing it, rolls acceptance to them and compares one prediction of the real model with a recorded baseline. A promotion pull request to `main` rolls production to those same images; nothing is rebuilt, and a manual run with an earlier sha is the rollback. The GitLab pipeline is gone: GitLab `regels/editor` is a mirror, updated at each release.

**The changelog is generated where the GUI is built.** `gui/public/changelog.json` is no longer committed, and the pre-commit and pre-merge-commit hooks that rewrote it are removed. `scripts/generate-changelog.mjs` runs in the workflow and names the commits after the last tag from the new `RELEASE` file. A release is a pull request that sets `RELEASE`, bumps the components that changed — now gui 0.7.0, backend 0.5.0, nlp-api 0.6.0, rdf-api 1.1.0 — and writes an SBOM for each under `docs/sbom/`. Shell scripts are checked out with LF line endings (`.gitattributes`), so an existing Windows clone needs a fresh checkout.

**Pinned and audited.** Every base image and installed tool is pinned, every Python requirement carries a hash, and Renovate proposes the updates into `acc` after 14 days. Workflows, pins and lock files are audited on every pull request, Semgrep scans the code, new and changed packages are reviewed against a licence list and a cooldown, and the packages of `acc` and `main` are checked against known advisories every day.

---

### v2026.12.04 — One RDF Service and Shared Contracts (December 2026)

> The service: [Backend & API services](backend-and-apis.md#rdf-api). The routes: [API endpoints](../reference/api-endpoints.md#rdf-api).

**`rdf-api` replaces `unwrap-api` and `wrap-up-api`.** One Flask service on port 5001 converts editor JSON to FLINT RDF (`/process_and_save`, answering TriG) and back (`/process_graph`, which now accepts TriG as well as Turtle). Input it cannot parse is answered with `400`. The standalone graph-picker pages of `unwrap-api` are gone. Every service has a `/health` route, which the Container Apps use as a liveness probe.

**The data the components share is written down once.** `contracts/` holds the JSON Schema of the editor's task JSON, the RDF namespaces and an OpenAPI description of the eight routes the GUI calls, each checked by tests. A round-trip test sends every example interpretation from JSON to RDF and back; the fields that do not survive are listed rather than assumed away.

**The GUI has one HTTP client.** Every call goes through `services/http.js`, and loading or saving reports what went wrong, with the server's message. Saving to TriplyDB now confirms that the task was saved.

**The backend is split into routes and a TriplyDB module.** `GET /api/nlp/models`, which failed on every call, is removed; `/api/getTask` answers a JSON object instead of a JSON-encoded string, so the backend, GUI and rdf-api images go out together. The Triply account and dataset are configurable (`TRIPLY_ACCOUNT`, `TRIPLY_DATASET_NAME`), and only the backend still receives the Triply key. CORS on the backend and both Python services is limited to `ALLOWED_ORIGINS`.

---

### v2026.09.15-2 — Interpreting and Viewing in Three Panes (September 2026)

> How it works now: [Interpreting sources](../user-guide/interpreting-sources.md) and [Frame visualisation](../features/visualisation.md). The code: [Frontend](frontend.md).

**Interpret sources is laid out as three panes under a status bar.** The source text, the Frames list and a separate frame editor sit side by side, and a one-line status bar above them says what the editor expects next. While a role or condition is being chosen the bar turns orange and offers **Cancel**. Open frames become tabs across the editor pane instead of a list down its side, and new frames come from a **+ New** menu.

**The frame forms read as forms.** Each carries its type as a coloured badge. Roles are set with a **Select** button that reads **Change** once the role is filled, and an empty role says *Not set*. Role detection moved into the Roles header as a **Detect roles** button beside the model choice, and **Show in source** replaces *Scroll to source*, disabled when the frame has no source. Deleting asks *Delete this act?* with **Keep** and **Delete**.

**View interpretation shows the dependencies between acts.** The tab became three panes: the frames, a network of acts and claim-duties linked where one act creates what the next needs, and a details panel for the selected frame. That panel lists its roles, conditions, what enables it and what it enables, and opens the frame in the editor. The network fits itself to the pane, can be zoomed, re-laid out and filtered by hiding nodes, and a legend explains its shapes. It replaces the overlay tree drawn over the selected node.

**The DNS zone moved to the shared resource group**, so one zone serves every environment: production on the apex, any other environment on `acc.` ([Deployment](deployment.md)).

---

### v2026.09.15 — A Name and an Icon (September 2026)

**The application calls itself the Norm Editor.** The product name is *Norm Editor - RONL*, replacing *Regel Gui*, and the GUI ships a new favicon set and a web app manifest in the IOU colours.

---

### v2026.09.13 — Re-tag (September 2026)

Carries no change of its own: it marks the same work as v2026.09.12, tagged again the same day.

---

### v2026.09.12 — The IOU Style, and a Registry Shared Across Environments (September 2026)

> The changes: [Frontend](frontend.md#styling) and [Deployment](deployment.md).

**The Norm Editor adopts the IOU style.** A navy title bar carries the name, a *What's new* button, a link to the repository and the load/save menu; the six steps sit below it as tabs. The palette, buttons and panels follow the IOU tokens defined once in `quasar.variables.scss`, and Roboto Mono is self-hosted for hashes and versions, so the editor makes no request to Google Fonts.

**The changelog names the commit it was built from.** *What's new* shows the latest commit and links every hash to the repository. `build_gui` regenerates the changelog before building the image (the GitLab step was not reliable; the changelog is now generated by the GitHub build, see v2026.12.5).

**Deployments are per environment, with a shared registry.** `deploy.sh` deploys at subscription scope into `{name}-{environment}-rg`, with `ENVIRONMENT` defaulting to `acceptance`, while the container registry and the identity that pulls from it live in `{name}-general-rg`.

**Model files left the repository.** The bundled `bertje_2022_e4` files are gone; locally, Docker Compose mounts `nlp_api/API_NLP/models` at `/mnt/models` for `nlp-api` and the backend, and in Azure the same path is the model file share. The Container Apps were given more CPU and memory, `nlp-api` most of all.

---

### v2026.09.1 — Choosing the NLP Model (September 2026)

> How to use it: [Using NLP suggestions](../user-guide/using-nlp-suggestions.md). The endpoint: [API endpoints](../reference/api-endpoints.md#post-apipredict).

**The interpreter chooses which model labels the text.** Role detection had one model, fixed at deploy time by the `MODEL_PATH` environment variable. `nlp-api` now carries a registry of selectable models — `bertje_2022_e4`, the existing default, and `legal-bert-dutch-english` — and `POST /api/predict` takes an optional `model` field naming one. The Act frame form gained an **NLP model** dropdown beside the suggestion controls, so the choice is per request rather than per deployment.

**Unknown and missing keys fall back rather than fail.** A `model` value the registry does not know, or no value at all, resolves to the default, and the response echoes the model actually used — so a caller can always tell which one produced the labels rather than assuming its request was honoured. Adding a model to the registry is what exposes it in the GUI; there is no separate list to keep in step.

**A missing model file is reported, not guessed at.** The resolved path is checked before loading, and an absent directory answers `500` with *"Model does not exist on filesystem."* rather than surfacing a loader traceback. That check matters because model files are no longer part of the image.

**Model storage moved out of the container.** `nlp-api` takes its model root from configuration, and the Azure infrastructure adds a **storage account** to hold the model files. Previously a model shipped inside the image, so adding one meant rebuilding and redeploying the service; they are now mounted, and the registry decides which of them a request loads.

**The state-debug panel is removed** — it slowed the editor down enough to be worth losing.

---

### v2026.07.4 — Python Packaging and Pipeline Steps (July 2026)

**The Python services gain `pyproject.toml` files** and their packages are upgraded, `nlp-api` among them. **The backend's tests move to `light-my-request`**, which drives the Express app in-process rather than over a real socket — faster, and with no port to collide on.

**The GitLab pipeline gains its build steps**, completing the two-stage shape that the test jobs from v2026.07.3 had started.

---

### v2026.07.3 — A Test Suite and a CI Pipeline (July 2026)

> Measured inventory and commands: [Testing](testing.md).

**Automated tests arrive across the stack**, in one release: the GUI's domain logic, the backend, and the wrap-up API. This is the release that took the Norm Editor from no automated tests to a suite covering both languages it is written in.

**A GitLab CI pipeline runs them.** `.gitlab-ci.yml` defines a `test` stage with five jobs — `test_gui` and `test_backend` on `node:24`, `test_wrap_up_api`, `test_unwrap_api` and `test_nlp_api` on `python:3.14.6` — ahead of a `build` stage that builds and pushes a container image per service to Azure Container Registry. The Norm Editor's CI ran on GitLab rather than GitHub Actions until v2026.12.5; see [Code Standards](../../contributing/code-standards.md#the-norm-editor-is-shaped-differently).

---

### v2026.07.2 — Changelog Generation on Commit (July 2026)

**A pre-commit hook regenerates the changelog**, so `gui/public/changelog.json` — which the in-app changelog viewer reads — stays in step with the git history rather than being regenerated by hand at release time (removed in v2026.12.5).

---

### v2026.07.1 — Filesystem Import Fixed (July 2026)

**Importing an interpretation from the filesystem was reading the wrong format** and failing. Fixed, and the GUI version bumped.

---

### v2026.07.0 — First Tagged Release (July 2026)

**The Norm Editor starts version-tagged releases.** Previously the component shipped without
git tags or a generated changelog; `2026.07.0` is the first annotated release tag, and
`scripts/generate-changelog.mjs` now builds `gui/public/changelog.json` from
[Conventional Commits](https://www.conventionalcommits.org/) history for the in-app changelog
page. Commit messages are enforced as Conventional Commits via git hooks going forward. This
entry therefore documents everything in the tag's range, not just what changed since a prior
release — most of the application's core functionality (task definition, source collection,
annotation, FLINT frame authoring, NLP suggestions, TriplyDB round-trip) predates this tag and
is described in the [Features](../features/overview.md) and [User Guide](../user-guide/getting-started.md)
pages rather than here.

**Server-side rendering removed; the frontend is now a plain SPA.** `src-ssr/` (the Quasar SSR
server, its Triply-fetching middleware, and the render pipeline) was deleted. Client-side
routing (`router/routes.js`) now drives six routes — task, sources, interpretation,
visualization, executable, execute — each a thin `pages/*.vue` wrapper around the existing
`views/*.vue` step UIs. See [Frontend](frontend.md) and [Architecture](architecture.md), both
updated to describe the current SPA + router setup instead of the removed SSR mode.

**In-app changelog page restyled.** The changelog viewer (`gui/src/components/Changelog.vue`)
now renders status pills, emoji-grouped sections, and a document header for the JSON produced
by `generate-changelog.mjs`.

**Internals backported from the TNO mirror.** Graph-processing internals, several
`wrap-up-api` endpoints, and UI styling/layout were backported from the TNO mirror of the
project, alongside removal of duplicate view components and assorted small style/layout
fixes.

**Deployment and infrastructure hardening.** Azure Container App templates gained a
`revisionSuffix` (`utcNow`) so `./deploy.sh` always forces a new revision instead of an ACA
deploy silently reusing a cached image; a DNS zone was added; SSL termination and the release
workflow (tagging, changelog generation, redeploy) were documented in the repository `README.md`;
and a Docker Compose port conflict on the `web` host mapping was resolved.

---

## Roadmap

### Planned

The editor shows six steps as tabs. The last two are placeholders that render
"Coming soon" (`pages/ExecutablePage.vue` and `pages/ExecutePage.vue`):

| Feature | Stage |
|---|---|
| Make interpretations executable | `executable` route |
| Execute task | `execute` route |
