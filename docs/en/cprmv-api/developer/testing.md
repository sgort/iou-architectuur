---
component: CPRMV
---

# Testing

The CPRMV API's unit tests run with pytest from `serve_api/`, offline: every request to an outside source is answered from a recording, and a request without one fails the test. CI measures their coverage, with branches, per file and requires 90% of every file. The same recordings serve the built image in its tier's stack behind Caddy, in the `e2e` job; after each deploy of `acc`, the `e2e-live` job runs a small suite against the acceptance site with the real sources behind it. Defects that are known and not yet fixed are tests marked as expected failures, each naming its issue. The specification generator, the pipeline's Python scripts and the shell scripts of the pipeline and the VMs have their own tests. The SHACL shapes are validated by a shell script that CI does not run.

---

## At a glance

The figures were measured on 8 December 2026 against release **v2026.12.0** at `ba31b3b`, the head of `acc`: vocabulary and API version 0.4.4, on acceptance and not yet in production. *Local* is a run on an export of `origin/acc`, on Windows with Python 3.14.3; *CI* is the CI workflow's [run 107](https://github.com/open-regels/cprmv/actions/runs/48119577419) of the same commit.

| Check | Command | Local | CI (run 107) |
|---|---|---|---|
| Unit tests | `pytest --cov=src --cov=methods --cov-branch` (from `serve_api/`) | 197 passed, 13 xfailed in 17.4 s | 197 passed, 13 xfailed in 7.65 s (job `test`) |
| Coverage, with branches | the same run | 1081 statements, 15 missed; 274 branches, 10 partial: 98% | 1081 statements, 11 missed; 274 branches, 10 partial: 98% |
| Coverage floor | `python scripts/check-coverage.py serve_api/coverage.json serve_api/coverage-ratchet.json` (from the repository root) | Not run | Passed: "Branch coverage: every file reaches 90% or its ratchet (0 listed)." |
| Specification generator | `python -m pytest html/test` (from the repository root) | 49 passed | 49 passed (job `test`) |
| End-to-end | `pytest serve_api/test/e2e`, against the stack | Not run | 14 passed (job `e2e`) |
| Live | `pytest serve_api/test/live`, against acceptance | Not run | 12 passed (job `e2e-live`) |
| Shell tests | `bats scripts/test deployment/vm/reconciler/test` (from the repository root) | Not run | `1..96`, all passed (job `test`) |
| Script tests | `python -m pytest scripts/test` (from the repository root) | Not run | Run by `requirements-review`; not counted for these figures |
| SHACL validation | `sh test.sh` (from `rdf/0.4.4/`) | Not run | Not in CI |

---

## Layout

| Path | What |
|---|---|
| `serve_api/test/unit/` | The unit tests, 21 files. `testpaths = ["test/unit"]` in `serve_api/pyproject.toml`, so a bare `pytest` from `serve_api/` runs these only |
| `serve_api/test/conftest.py` | The unit tests' fixtures: `sources`, `today` and `answers` (see [Recorded sources](#recorded-sources)). It imports the API |
| `serve_api/test/sources.py` | `RecordedSources`, the stand-in for `urlopen` |
| `serve_api/test/fixtures/` | The recordings: `requests.json`, `index.json` and one folder per source (`bwb`, `cellar`, `cvdr`, `dso`, `iou`, `operaton`, `roo`) |
| `serve_api/test/shim/sitecustomize.py` | Puts the recordings in place of `urlopen` inside the container, for `e2e` |
| `serve_api/test/e2e/` | The end-to-end tests: HTTP against the running stack |
| `serve_api/test/live/` | The live tests: HTTP against the acceptance site |
| `html/test/` | The specification generator's tests |
| `scripts/test/` | The pipeline scripts' tests: pytest suites for the Python scripts, bats files for the shell scripts |
| `deployment/vm/reconciler/test/` | The reconciler's bats tests, with stubbed `docker` and `curl` |

`serve_api/test/` also holds `cprmvmethods.test.ttl`, `TEST001BWB_Publication.xml` and `TEST001BWB_Publication_Versioning.xml`. No test reads them; `scripts/bump-vocabulary.py` renumbers `cprmvmethods.test.ttl` with the vocabulary version.

---

## Running the tests

Install the dependencies as described in [Local Development](local-development.md#setup) (on Linux or WSL; on Windows, see the container commands below), then run from `serve_api/`:

```bash
python -m py_compile src/serve.py
python -c "from src.serve import app"
pytest
```

`make tests` runs `pytest`. In a container, from the repository root in Git Bash, as the repository's README gives it:

```bash
MSYS_NO_PATHCONV=1 docker run --rm -e PIP_ROOT_USER_ACTION=ignore -e PIP_DISABLE_PIP_VERSION_CHECK=1 -v "$PWD/serve_api:/s" -w /s python:3.14-bookworm sh -c "pip install -q --require-hashes -r requirements-dev.txt && pytest"
```

With coverage, checked against the floor as CI checks it:

```bash
MSYS_NO_PATHCONV=1 docker run --rm -e PIP_ROOT_USER_ACTION=ignore -e PIP_DISABLE_PIP_VERSION_CHECK=1 -v "$PWD:/r" -w /r/serve_api python:3.14-bookworm sh -c "pip install -q --require-hashes -r requirements-dev.txt && pytest --cov=src --cov=methods --cov-branch --cov-report=term --cov-report=json:coverage.json && python ../scripts/check-coverage.py coverage.json coverage-ratchet.json"
```

The specification generator's tests run from the repository root with `python -m pytest html/test`; they need rdflib, which the API's requirements bring. The end-to-end and live suites are run by path with `--confcutdir`, so the unit tests' `conftest.py`, which imports the API, is not loaded (see [End-to-end tests](#end-to-end-tests-e2e) and [Live tests](#live-tests-e2e-live)).

---

## Recorded sources

Every unit test runs behind `RecordedSources` (`serve_api/test/sources.py`). The autouse fixture `sources` puts its `urlopen` in place of the real one in the three method modules that call it, `core_web`, `eli` and `frbr_sru`. A request is looked up in `fixtures/index.json` by method, URL and `Accept` header; the entry names a fixture file that gives the status, the content type and the body file beside it, or an error to raise (`HTTPError`, `URLError` or a time-out). A request with no recording raises `UnrecordedRequest`, so no test can reach the network or pass on an empty answer. Requests to loopback go to the real `urlopen`. Each request is kept, so a test can check what the API sent.

Two more fixtures in `conftest.py`:

- **`today`** fixes `datetime.now()` in `frbr_sru`, `juriconnect` and `PublicationMethod`, at 2026-12-01 unless the test sets another date, so the version in force does not change with the calendar.
- **`answers`** replaces the recordings for one test with hand-written answers, for input no source can be made to send: malformed or incomplete answers that reach a parser's error branches, or a failing source.

The recordings are made by `scripts/record-fixtures.py <source>`. It reads the source's requests from `fixtures/requests.json`, fetches each from the real source, and writes its fixture and its entry in `index.json`; an HTTP error is recorded as an error fixture. `requests.json` lists 15 requests: four for BWB, two each for CELLAR, CVDR and the organisation register (ROO), three for DSO, and one each for the IOU norms backend and Operaton. DSO needs a key, given as `DSO_API_KEY`; it is sent only as the `x-api-key` header, and no request header is written to disk. Re-recording is a deliberate change: the diff of `serve_api/test/fixtures/` shows what the source now answers.

---

## Unit tests

197 tests pass and 13 are expected failures, in 21 files of `serve_api/test/unit/`:

| File | Tests | What it covers |
|---|---|---|
| `test_constants.py` | 6 | `src/utils/constants.py`: the version and the version-free form of an IRI |
| `test_live_suite.py` | 3 | The live suite's own safety: its DSO test, run against a local server that fails or echoes the key back, must not print `DSO_API_KEY` |
| `test_method_chain.py` | 3 | The chain of method nodes: a method is `a` another method node and inherits from it |
| `test_method_kinds.py` | 27 | The kinds of rule method, `cprmv:methodKind`, as SKOS concepts |
| `test_methods_base.py` | 7 | The method base classes and the defaults subclasses may override |
| `test_methods_core_web.py` | 5 | `core_web` and `core_api`: downloading a publication, its HTTP method and headers |
| `test_methods_dso.py` | 7 | `dso` and `sttr`: a DSO rule set from its STTR file, with its service and competent authority |
| `test_methods_eli.py` | 2 | `elifmx4`: an ELI reference resolved through the EU CELLAR SPARQL endpoint |
| `test_methods_frbr_sru.py` | 7 | `frbr_sru`: the version in force on a date, found through an SRU service |
| `test_methods_iou.py` | 3 | `iou_norms`: the norms of the IOU backend as a rule set |
| `test_methods_juriconnect.py` | 7 | `juriconnect`: a Juriconnect reference to a `/rules` path |
| `test_methods_registers.py` | 4 | The service and organisation registers, and what they acknowledge by default |
| `test_ref.py` | 19 | `/ref`: no request headers copied into the redirect, and no open redirect |
| `test_serve.py` | 13 | `GET /`, the `/health` fields, and detecting the reference and publication method of an identifier |
| `test_serve_loading.py` | 7 | Loading the methods at start-up, the mounted MCP app, and the start-up helpers |
| `test_serve_methods.py` | 12 | `/methods` and `/{version}/methods/{name}`: the method knowledge, in each format |
| `test_serve_raw.py` | 9 | `/raw/{rule_id_path}`: the publication as the source published it |
| `test_serve_rules.py` | 23 | `/rules/{rule_id_path}`: one recorded rule set per source, in each format, the rule path, `unformat`, the version in force today, and that `x-api-key` is passed on to DSO and returned in no answer |
| `test_serve_source_errors.py` | 12 | What `/rules` and `/raw` answer when the source fails |
| `test_sources.py` | 10 | The recorded sources themselves |
| `test_versions.py` | 24 | The version comes from `pyproject.toml`, and the method IRIs of every released version keep resolving, each with its own version's definitions |

### Known defects

The 13 expected failures are documented defects. Each is marked `xfail` with `strict=True` and a reason that names its issue: the test states the behaviour the API should have. When a defect is fixed, its test passes, and strict makes that a failure until the marker is removed.

| File | Cases | Issue | What the API does |
|---|---|---|---|
| `test_methods_dso.py` | 1 | [#67](https://github.com/open-regels/cprmv/issues/67) | A DSO rule set requested without a key answers 200, with the error in the body, instead of 401 |
| `test_serve_methods.py` | 1 | [#64](https://github.com/open-regels/cprmv/issues/64) | `/methods` with an unknown format answers 200 and `null` |
| `test_serve_raw.py` | 2 | [#67](https://github.com/open-regels/cprmv/issues/67) | An unknown identifier answers 200 |
| `test_serve_rules.py` | 3 | [#67](https://github.com/open-regels/cprmv/issues/67) | An unknown identifier or rule path answers 200 |
| `test_serve_source_errors.py` | 6 | [#67](https://github.com/open-regels/cprmv/issues/67) | A failing source answers 200, with the error in the body |

Both issues were open on 8 December 2026.

---

## Coverage floor

CI's `test` job runs the unit tests with `--cov=src --cov=methods --cov-branch` and writes `coverage.json`. `scripts/check-coverage.py` then checks every measured file in `serve_api/src/` and `serve_api/methods/`: its percentage, which counts branches as well as statements, compared at one decimal rounded down, must reach 90%.

`serve_api/coverage-ratchet.json` is the one way below the floor. It maps a file to the coverage it had when it was listed; a listed file may stay below 90% but not below that figure, and once it reaches 90% it must leave the list, so the list only shrinks. A file listed but not measured fails the check too. The ratchet is empty: every file reaches 90%. The script's own tests are `scripts/test/test_check_coverage.py`.

---

## End-to-end tests (`e2e`)

The `e2e` job runs on every pull request into `acc` or `main` and every push to them, after `build`. It loads the image `build` saved, starts the tier's `compose.yml` with `deployment/e2e/compose.override.yml`, and runs `pytest serve_api/test/e2e` against it. The tier is the base branch on a pull request, the pushed branch on a push, and `acc` on a manual run.

The override mounts `serve_api/test/` read-only into the API container and puts `test/shim` on `PYTHONPATH`, so Python loads `sitecustomize.py` before the API and every `urlopen` in the method modules answers from the recordings; loopback requests, such as the container's health check, pass through. The environment reads `e2e`. Caddy gets the tier's Caddyfile without its host-name block (`scripts/e2e-caddyfile.sh`), because there is no DNS or certificate in CI, and a stub `deploy-status.json`.

The 14 tests are coarse on purpose: the unit tests check what the routes answer, these that the built image, its data and Caddy's configuration work together. They check that the API answers byte for byte from a recording (so the shim is loaded), `/health` reports `e2e`, `/rules` answers for a BWB, CELLAR, DMN and IOU rule set, `/raw` returns the publication, `/methods` and the frozen `/0.4.3/methods/bwb` answer from the image, `/respec/` is served, Caddy adds its security headers, `/mcp/` is mounted, `/deploy-status.json` comes from Caddy and not from the API, and an `x-api-key` sent with a DSO rule set is in no response.

`e2e` is a required check on `acc`. It is not yet required on `main`.

---

## Live tests (`e2e-live`)

After each deploy of `acc`, once `deploy` has passed, the `e2e-live` job runs `pytest serve_api/test/live` against `https://acc.cprmv.open-regels.nl`, with the real sources behind it. It finds what the recordings cannot: a source that changed its answers, its address or its certificate. Its 12 tests check `/health`, `/rules` from each source (BWB dated and in force today, CVDR, CELLAR, Operaton, the IOU norms backend and the organisation register), `/raw`, a Juriconnect and an ELI reference through `/ref`, and a DSO rule set. Assertions stay coarse — status, content type, an identifier that does not change — because live content does.

The job runs in the `acceptance` environment for its `DSO_API_KEY` secret. The key is sent as `x-api-key` with the DSO request only; without it the DSO test is skipped. The test checks that the key appears in no response, without naming the key in an assertion, and `scripts/live-issue-body.sh` blanks it out of the report.

A failure does not fail the run, because the sources are outside the project's control. Instead the job opens or updates one tracking issue, "Live end-to-end tests against acceptance failing", labelled `ci`, with the last 40 lines of the report, and the next passing run closes it. `e2e-live` runs only on `acc` and is not a required check.

---

## Specification generator tests

`html/test/` tests `html/shaclgen.py`, which makes the specification's diagrams and Markdown from `rdf/`. `test_shaclgen.py` tests its parts on small inputs; `test_shaclgen_output.py` runs the generator on a temporary copy of its inputs and checks that the result is what is committed. CI's `test` job runs them with `python -m pytest html/test`. The [Specification workflow](ci-cd.md#specification-specyml) checks the built specification itself.

---

## Script tests

The pipeline's Python scripts are tested with pytest in `scripts/test/`, without network: PyPI and GitHub are replaced by fixtures. The [`requirements-review`](ci-cd.md#dependency-register-gate-requirements-review) job runs all of them with `python -m pytest scripts/test` on every run. The [Release SBOM](ci-cd.md#release-sbom-sbomyml) workflow runs `test_write_sbom.py` again with the real CycloneDX tool installed, which one of its tests needs and is skipped without, and the [quarterly review](ci-cd.md#dependency-review-dependency-reviewyml) runs `test_dependency_review.py`. The suites cover the gate and review scripts, the SBOM script, the coverage check, the fixture recorder, the vocabulary bump and the agreement of every place the vocabulary version is written (`test_vocabulary_version.py`).

---

## Shell tests

The shell scripts of the pipeline and the VMs have 96 bats tests in ten files, all passing in CI's `test` job of run 107. They run on a runner with git, jq, curl, `flock`, npm and pip-audit; `audit-requirements.bats` and `audit-npm-lock.bats` query the advisory services, so they need the network. The reconciler's tests run against stubbed `docker` and `curl`. On Linux or WSL with those tools, run `bats scripts/test deployment/vm/reconciler/test` from the repository root. The `bats/bats:1.14.0` image lacks git, jq and curl, so in Docker only the tests that need none of them run, such as `scripts/test/ci-tier.bats`. What each file covers is on [VM Deployment](vm-deployment.md#what-the-tests-verify). Every tracked `*.sh` outside `rdf/` and the reconciler's test stubs are also shellchecked.

---

## SHACL validation

`rdf/0.4.4/test.sh` validates with pyshacl against `cprmv.shacl.ttl`, with `cprmv.ttl` as ontology and inference set to `both`, and checks that each run gives the number of results it expects:

| Data | Expected results |
|---|---|
| `test.ttl`, the basic example data, with `cprmv.ttl` as data | 6 |
| `testinvalid.ttl`, invalid rule methods, with `cprmv.ttl` as data | 5 |
| every `methods/*/method.ttl`, with `cprmv.ttl` as data | 0 |
| `testbwb.ttl`, `testcvdr.ttl`, `testdmn.ttl`: stored API output | 1 each |
| `testfmx4.ttl`: stored API output | 59 |

`testinvalid.ttl` is meant to fail; the results expected from `test.ttl` and the API output include `cprmv:id` missing on the list node of `cprmv:hasPart` ([open-regels/cprmv#72](https://github.com/open-regels/cprmv/issues/72)). The script exits non-zero when a count differs. Run it from `rdf/0.4.4/`. It needs pyshacl (`pip install pyshacl`), which is not in `requirements-dev.txt`. It is manual: CI does not run it, and it was not run for the figures above.

---

## What CI runs

| Job | Workflow | Tests | Required |
|---|---|---|---|
| `test` | CI | compile and import the API, the unit tests with coverage, the coverage floor, the specification generator tests, shellcheck, the bats suites | on `acc` and `main` |
| `build` | CI | the built image's `/health` reports the commit | on `acc` and `main` |
| `e2e` | CI | the built image in its tier's stack, against the recordings | on `acc` |
| `e2e-live` | CI | the acceptance site, with the real sources, after each deploy of `acc` | no |
| `requirements-review` | Supply-chain audit | the Python script suites in `scripts/test` | on `acc` and `main` |
| `release-sbom` | Release SBOM | `test_write_sbom.py`, with the CycloneDX tool | no |
| `dependency-review` | Dependency review | `test_dependency_review.py` | no |

`publish` repeats `build`'s `/health` check on the pushed image, and `deploy` checks that the host reports the commit. See [CI/CD](ci-cd.md).

---

## What is not tested

- **Correct error statuses.** The API answers its errors with 200 ([#67](https://github.com/open-regels/cprmv/issues/67)) and an unknown `/methods` format with 200 `null` ([#64](https://github.com/open-regels/cprmv/issues/64)); the tests that state the right behaviour are expected failures.
- **The sources behind production.** `e2e-live` runs only after a deploy of `acc`, against acceptance. After a deploy of `main`, `deploy` checks only that the host reports the commit.
- **Live failures as a gate.** A failing live test opens an issue; it does not fail the run or block a merge.
- **MCP's tools.** The unit and end-to-end tests check that `/mcp/` is mounted, answering anything but 404; no test lists or calls its tools.
- **The data files.** No test compares the committed `serve_api/data/` with what `make methods` generates from `rdf/0.4.4/`. `scripts/bump-vocabulary.py` checks that they agree before it raises the version.
- **SHACL.** The shapes, the method definitions and the stored API output are validated only when someone runs `test.sh` by hand.
