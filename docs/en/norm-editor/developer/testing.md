---
component: Norm Editor
---

# Testing

The Norm Editor is two languages in one repository — a Quasar/Vue frontend and a Node backend
on **Vitest**, two Flask services and the shared contracts on **pytest** — and its CI runs on
**GitHub Actions** in `open-regels/norm-editor`. The tests are a gate: the required checks
`test` and `build` stand between every pull request and `acc` or `main`.

!!! info "Where the figures on this page come from"
    The counts below are read from the logs of two GitHub Actions runs of the `CI` workflow
    for release **2026.12.5**, commit `62c50c1`: run **#75**
    ([51666623134](https://github.com/open-regels/norm-editor/actions/runs/51666623134)), the
    push to `acc` that built the images production runs, and run **#76**, the promotion pull
    request #44. The two agree wherever they overlap. The `nlp_api` tests that run inside the
    image run on pull requests only, so their count comes from #76. The suites were not run
    locally for this page.

**At a glance:** 30 test files · **345 tests, all passing**, plus the tests of the repository's
own scripts.

| Suite | Language | Runner | Files | Tests | Result |
|---|---|---|--:|--:|---|
| `gui` | JavaScript (Quasar/Vue) | Vitest | 12 | **64** | all pass |
| `backend` | JavaScript (Express) | Vitest | 4 | **56** | all pass |
| `rdf_api` | Python (Flask) | pytest | 9 | **174** | all pass |
| `nlp_api` | Python (Flask) | pytest | 3 (1 on the runner + 2 in the image) | **18** (9 + 9) | all pass |
| `contracts` | Python | pytest | 2 | **33** | all pass |
| **Application total** | | | **30** | **345** | all pass |
| `scripts`, Node | JavaScript | `node --test` | 18 | **193** | all pass |
| `scripts`, Python | Python | pytest | 6 | **505** | all pass, 1 skipped |

---

## Running the tests

From the repository root. The commands are what `ci.yml` runs.

| Suite | Command |
|---|---|
| `gui` | `cd gui && npm ci && npm run lint && npm test` |
| `backend` | `cd backend && npm ci && npm run lint && npm test` |
| `rdf_api` | `cd rdf_api && pip install --require-hashes -r requirements.txt -r requirements-dev.txt && python -m pytest` |
| `nlp_api` (runner) | `cd nlp_api/API_NLP && python -m pytest test_labeling.py` |
| `nlp_api` (image) | `test_app.py` and `test_model_path.py`, run inside the built `nlp-api` image |
| `contracts` | `pip install --require-hashes -r contracts/requirements.txt && python -m pytest contracts` |
| `scripts` | `node --test scripts/*.test.mjs` and `python -m pytest scripts/test` |

Both `npm test` scripts are `vitest run` — the non-watching form, so they exit.

!!! warning "Use a virtual environment per Python suite"
    `rdf_api`, `nlp_api/API_NLP` and `contracts` each have their own hashed
    `requirements*.txt`, compiled for Linux. Create a venv per suite. On Windows the hashes
    stop pip (see [Local Development](local-development.md#running-a-single-python-service)).

**`nlp_api` is split in two.** Its full requirements pull several GB of CUDA packages, so the
runner installs only pytest and runs `test_labeling.py`, which needs neither the model nor a
GPU. `test_app.py` and `test_model_path.py` import `torch`; the `image` job runs them inside
the built image, against its exact libraries.

---

## Line endings on Windows

**Two tests in `rdf_api/tests/to_rdf/test_wrap_up.py` fail when git has checked the files out
with Windows line endings**, because some of the expected texts contain line breaks. Clone with
`git clone -c core.autocrlf=false <url>` to avoid that. `.gitattributes` forces LF for shell
scripts, the git hooks and the requirements files, but not for the test fixtures.

---

## What CI gates

`ci.yml` runs on every pull request to `acc` or `main` and on every push to `acc`:

| Job | What it runs |
|---|---|
| `node (gui)`, `node (backend)` | `npm ci`, `npm run lint` (ESLint), `npm test` |
| `python (rdf_api)`, `python (nlp_api/API_NLP)` | The hashed install and pytest; for `nlp_api` only `test_labeling.py` |
| `contracts` | `pytest contracts`: the schema against every example interpretation and fixture, and the OpenAPI description |
| `lint` | `ruff check` and `ruff format --check` over the repository, shellcheck over the shell scripts and git hooks, and the tests of the scripts |
| `secrets` | gitleaks over the full git history |
| `test` | The required check: green only when every job above succeeded (`scripts/all-green.mjs`) |
| `image (…)` | Pull requests only: builds each of the five images and starts it (`scripts/smoke-image.sh`); for `nlp-api` also the tests inside the image |
| `build` | The required check for the images: green only when every `image` job succeeded |

`test` and `build` are required checks on both `acc` and `main`, so a failing test blocks the
merge. On a push to `acc` the `deploy` job runs after `test`: it builds the five images again,
starts each before pushing it, and rolls acceptance to them (see
[Deployment](deployment.md#deploying-from-github)).

Two checks run against the deployed site, after a roll-out: a smoke test of `/` and `/api/test`
through the Application Gateway, and, on acceptance, `scripts/check-prediction.mjs`, which
sends one text to the real model and compares the answer with
`nlp_api/API_NLP/prediction-baseline.json`. That comparison is the only test of the real
model; a changed answer turns the acceptance run red until the new answer is recorded.

---

## Test inventory

### `gui` — 12 files, 64 tests

Domain logic, helpers, the HTTP client and the store. No test renders a Vue component.

| File | Covers |
|---|---|
| `test/unit/model/sentence.test.js` | Sentence structure |
| `test/unit/model/snippet.test.js` | Source snippets |
| `test/unit/model/booleanConstruct.test.js` | Boolean fact construction, including `isEmpty` until a frame is added at some level |
| `test/unit/model/vizNetwork.test.js` | The View interpretation network: a node per act and claim-duty but none for facts, and a link from an act to the acts that need what it creates |
| `test/unit/helpers/dateTimeFunctions.test.js` | Date and time handling |
| `test/unit/helpers/sourceFormatting.test.js` | Source text formatting |
| `test/unit/helpers/utilities.test.js` | Shared utilities |
| `test/unit/helpers/frameRelations.test.js` | Relations between frames: the frames inside a subdivision, every role of an act or claim-duty whether set or not, what a frame uses through its roles and conditions, and which acts use a fact |
| `test/unit/helpers/repository.test.js` | The repository links and the header's build line |
| `test/unit/services/http.test.js` | The HTTP client and its `ApiError` |
| `test/unit/services/ApiServices.test.js` | The calls to the routed endpoints, such as `getTaskFromTriply` |
| `test/unit/stores/regel.test.js` | The `regel` store: saving an interpretation as TriG |

### `backend` — 4 files, 56 tests

`test/unit/routes.test.js`, `test/unit/helpers.test.js`, `test/unit/rdf.test.js` and
`test/unit/triply.test.js`. The route tests use **`light-my-request`**, which injects requests
into the Express app in-process rather than over a socket — faster, and with no port to
collide on. `triply.test.js` runs the real TriplyDB client against a small TriplyDB API on
localhost (`test/helpers/fakeTriplyDb.js`): paged graph lists, graphs that arrive in many
pieces, a full disk, dropped connections, and the 20-second time limit for a TriplyDB that goes
silent.

### `rdf_api` — 9 files, 174 tests

One folder per direction. `tests/to_rdf/` (`test_wrap_up.py`, `test_routes.py`,
`test_helpers.py`, `test_process_source.py`) compares JSON → RDF with golden `.ttl` fixtures by
RDFLib graph isomorphism; `tests/from_rdf/` (`test_routes.py`, `test_helpers.py`) covers RDF →
JSON. `tests/test_round_trip.py` sends every example interpretation JSON → RDF → JSON, with the
known lossy fields normalised away (see
[Backend & API services](backend-and-apis.md#the-conversion-round-trip)), and checks the result
against the schema. `tests/test_vocab.py` checks the namespaces against
`contracts/namespaces.json`, and `tests/test_app.py` the app factory and its errors. The large
examples in `tests/manual/` are skipped.

### `nlp_api` — 3 files, 18 tests

`test_labeling.py` targets the **token-merging logic** rather than the model. It covers dropping
`[CLS]`/`[SEP]` specials, renaming raw labels to entity names, merging `##` continuation tokens
into the preceding word, a continuation inheriting the previous token's label even when its
own differs, a leading continuation with nothing before it, chained continuations, a realistic
mixed sentence, and empty input. The model's predictions are not deterministic across versions
and are not this repository's code; the reassembly of WordPiece tokens into labelled words is
both, and it is where an off-by-one silently mislabels a word.

`test_app.py` and `test_model_path.py` run inside the image. `test_app.py` replaces the model
with a stub and covers the app around it: that a model is loaded once per path, and the error
answers. `test_model_path.py` runs `/api/predict` from request to answer with a small made-up
model on disk — a one-layer BERT whose weights give each token a known label — so an update of
transformers, tokenizers or torch that breaks loading, tokenising or inference fails there.

### `contracts` — 2 files, 33 tests

`test_schema.py` validates `editor-task.schema.json` against every file in `interpretations/`
and every `rdf_api` fixture (four 2023 files in a pre-`typeId` format are excluded, listed in
`legacy-corpus.json`) and checks `namespaces.json`. `test_openapi.py` checks that
`openapi.yaml` is valid and has the eight routes the GUI uses.

### `scripts` — 24 files

The repository's own tooling is tested too: 18 `scripts/*.test.mjs` files for the Node scripts
(the changelog generator, the promotion check, the roll-out, the dependency gates and others)
and 6 `scripts/test/test_*.py` files for the Python dependency and SBOM scripts.

---

## What is not covered

- **No component tests.** The `gui` suite covers domain logic, helpers, the HTTP client and
  the store; nothing renders a Vue component.
- **No end-to-end tests.** There is no Playwright or Cypress suite, so no test exercises the
  editor through a browser. The smoke test after a roll-out only checks that the site and
  `/api/test` answer.
- **No coverage measurement.** Neither Vitest run passes `--coverage`, no pytest run passes
  `--cov`, and no threshold is configured anywhere. Coverage percentages for this component do
  not exist — which is why this page reports counts only.
- **The NLP model is tested once, after deployment.** The unit tests never load it; the
  prediction comparison on acceptance is the one check of its answers.
