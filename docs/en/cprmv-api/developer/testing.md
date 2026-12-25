---
component: CPRMV
---

# Testing

The CPRMV API's unit tests run with pytest from `serve_api/`, offline: every request to an outside source is answered from a recording, and a request without one fails the test. CI measures their coverage, with branches, per file and requires 90% of every file. The same recordings serve the built image in its tier's stack behind Caddy, in the `e2e` job; after each deploy of `acc`, the `e2e-live` job runs a small suite against the acceptance site with the real sources behind it. A defect that is known and not yet fixed is a test marked as an expected failure, naming its issue; no test is marked so. The specification generator, the pipeline's Python scripts and the shell scripts of the pipeline and the VMs have their own tests. CI validates the examples, the method definitions and the API's output against the SHACL shapes.

---

## At a glance

The figures are from CI, read on 25 December 2026 for release **v2026.12.0** at `d27f726`, the head of `main` and in production: vocabulary and API version 0.4.4. *CI* is the CI workflow's [run 160](https://github.com/open-regels/cprmv/actions/runs/51749720336) of that commit, a push to `main`; the live tests run only on `acc`, so their figure is from [run 158](https://github.com/open-regels/cprmv/actions/runs/51748228331) at `aa70663`, whose tree is the same. No local run was made in this sync.

| Check | Command | Local | CI (run 160) |
|---|---|---|---|
| Method data | `python scripts/check-method-data.py` (from the repository root) | Not run in this sync | Passed (job `test`) |
| Unit tests | `pytest --cov=src --cov=methods --cov-branch` (from `serve_api/`) | Not run in this sync | 395 passed in 45.28 s, none an expected failure (job `test`) |
| Coverage, with branches | the same run | Not run in this sync | 1771 statements, 21 missed; 490 branches, 24 partial: 98% |
| Coverage floor | `python scripts/check-coverage.py serve_api/coverage.json serve_api/coverage-ratchet.json` (from the repository root) | Not run in this sync | Passed: "Branch coverage: every file reaches 90% or its ratchet (0 listed)." |
| Specification generator and shapes | `python -m pytest html/test` (from the repository root) | Not run in this sync | 61 passed (job `test`) |
| End-to-end | `pytest serve_api/test/e2e`, against the stack | Not run in this sync | 18 passed (job `e2e`) |
| Live | `pytest serve_api/test/live`, against acceptance | Not run in this sync | 14 passed (job `e2e-live`, run 158) |
| Shell tests | `bats scripts/test deployment/vm/reconciler/test` (from the repository root) | Not run in this sync | `1..104`, all passed (job `test`) |
| Script tests | `python -m pytest scripts/test` (from the repository root) | Not run in this sync | Run by `requirements-review`; not counted for these figures |
| SHACL validation | `sh test.sh` (from `rdf/0.4.4/`) | Not run in this sync | The same validation runs in `html/test/test_shacl.py`, above |

---

## Layout

| Path | What |
|---|---|
| `serve_api/test/unit/` | The unit tests, 30 files. `testpaths = ["test/unit"]` in `serve_api/pyproject.toml`, so a bare `pytest` from `serve_api/` runs these only |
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
MSYS_NO_PATHCONV=1 docker run --rm -e PIP_ROOT_USER_ACTION=ignore -e PIP_DISABLE_PIP_VERSION_CHECK=1 -v "$PWD:/r" -w /r/serve_api python:3.14-bookworm sh -c "pip install -q --require-hashes -r requirements-dev.txt && pytest"
```

With coverage, checked against the floor as CI checks it:

```bash
MSYS_NO_PATHCONV=1 docker run --rm -e PIP_ROOT_USER_ACTION=ignore -e PIP_DISABLE_PIP_VERSION_CHECK=1 -v "$PWD:/r" -w /r/serve_api python:3.14-bookworm sh -c "pip install -q --require-hashes -r requirements-dev.txt && pytest --cov=src --cov=methods --cov-branch --cov-report=term --cov-report=json:coverage.json && python ../scripts/check-coverage.py coverage.json coverage-ratchet.json"
```

The specification generator's tests run from the repository root with `python -m pytest html/test`; they need rdflib, which the API's requirements bring. The end-to-end and live suites are run by path with `--confcutdir`, so the unit tests' `conftest.py`, which imports the API, is not loaded (see [End-to-end tests](#end-to-end-tests-e2e) and [Live tests](#live-tests-e2e-live)).

---

## Recorded sources

Every unit test runs behind `RecordedSources` (`serve_api/test/sources.py`). The autouse fixture `sources` puts its `urlopen` in place of the real one in the four method modules that call it, `core_web`, `eli`, `frbr_sru` and `operaton`. A request is looked up in `fixtures/index.json` by method, URL and `Accept` header; the entry names a fixture file that gives the status, the content type and the body file beside it, or an error to raise (`HTTPError`, `URLError` or a time-out). A request with no recording raises `UnrecordedRequest`, so no test can reach the network or pass on an empty answer. Requests to loopback go to the real `urlopen`. Each request is kept, so a test can check what the API sent.

Two more fixtures in `conftest.py`:

- **`today`** fixes `datetime.now()` in `frbr_sru`, `juriconnect` and `PublicationMethod`, at 2026-12-01 unless the test sets another date, so the version in force does not change with the calendar.
- **`answers`** replaces the recordings for one test with hand-written answers, for input no source can be made to send: malformed or incomplete answers that reach a parser's error branches, or a failing source.

The recordings are made by `scripts/record-fixtures.py <source>`. It reads the source's requests from `fixtures/requests.json`, fetches each from the real source, and writes its fixture and its entry in `index.json`; an HTTP error is recorded as an error fixture. `requests.json` lists 33 requests in ten groups: 13 for Operaton, four for BWB, two each for CELLAR and CVDR, three for DSO rule sets and one for the DSO service list (`dso-services`), seven for the organisation register (ROO): two for its rule sets, two for its catalogue (`roo-catalogue`) and three for its lookups (`roo-lookups`), and one for the IOU norms backend. DSO needs a key, given as `DSO_API_KEY`; it is sent only as the `x-api-key` header, and no request header is written to disk. Re-recording is a deliberate change: the diff of `serve_api/test/fixtures/` shows what the source now answers.

---

## Unit tests

395 tests pass, in 30 files of `serve_api/test/unit/` (counts from run 160):

| File | Tests | What it covers |
|---|---|---|
| `test_constants.py` | 6 | `src/utils/constants.py`: the version and the version-free form of an IRI |
| `test_cors.py` | 6 | CORS: browsers may read the API from any origin, and only read it |
| `test_errors.py` | 11 | `src/utils/errors.py`: the status each error is answered with |
| `test_instance.py` | 17 | The instance overlay: what one API instance supports and sets differently, re-running the start-up with an overlay |
| `test_live_suite.py` | 3 | The live suite's own safety: its DSO test, run against a local server that fails or echoes the key back, must not print `DSO_API_KEY` |
| `test_method_areas.py` | 4 | `dct:spatial` on every method of the catalog (a country, the European Union or the Earth), not inherited along the chain of method nodes |
| `test_method_chain.py` | 4 | The chain of method nodes: a method is `a` another method node and inherits from it |
| `test_method_kinds.py` | 27 | The kinds of rule method, `cprmv:methodKind`, as SKOS concepts |
| `test_methods_base.py` | 10 | The method base classes and the defaults subclasses may override |
| `test_methods_core_web.py` | 5 | `core_web` and `core_api`: downloading a publication, its HTTP method and headers |
| `test_methods_dso.py` | 7 | `dso` and `sttr`: a DSO rule set from its STTR file, with its service and competent authority |
| `test_methods_eli.py` | 2 | `elifmx4`: an ELI reference resolved through the EU CELLAR SPARQL endpoint |
| `test_methods_frbr_sru.py` | 7 | `frbr_sru`: the version in force on a date, found through an SRU service |
| `test_methods_iou.py` | 3 | `iou_norms`: the norms of the IOU backend as a rule set |
| `test_methods_juriconnect.py` | 8 | `juriconnect`: a Juriconnect reference to a `/rules` path |
| `test_methods_operaton.py` | 19 | `operaton`: DMNs by decision key, date and version, or by deployment and resource id, recorded from `operaton.open-regels.nl` |
| `test_methods_registers.py` | 4 | The service and organisation registers, and what they acknowledge by default |
| `test_ref.py` | 21 | `/ref`: no request headers copied into the redirect, and no open redirect |
| `test_serve.py` | 16 | `GET /`, the `/health` fields, and detecting the reference and publication method of an identifier |
| `test_serve_loading.py` | 7 | Loading the methods at start-up, the mounted MCP app, and the start-up helpers |
| `test_serve_methods.py` | 26 | `/methods` and `/{version}/methods/{name}`: the method knowledge, in each format |
| `test_serve_organisations.py` | 51 | `/organisations`: the organisation registers, read through their method modules |
| `test_serve_paging.py` | 24 | Paging the parts of a rule on `/rules` |
| `test_serve_raw.py` | 10 | `/raw/{rule_id_path}`: the publication as the source published it |
| `test_serve_rules.py` | 24 | `/rules/{rule_id_path}`: one recorded rule set per source, in each format, the rule path, `unformat`, the version in force today, and that `x-api-key` is passed on to DSO and returned in no answer |
| `test_serve_services.py` | 20 | `/services`: the service registers, read through their method modules |
| `test_serve_source_errors.py` | 12 | What `/rules` and `/raw` answer when the source fails |
| `test_shacl_output.py` | 8 | What `/rules` answers from the recorded sources, validated against the SHACL shapes on its own |
| `test_sources.py` | 10 | The recorded sources themselves |
| `test_versions.py` | 23 | The version comes from `pyproject.toml`, and the method IRIs of every released version keep resolving, each with its own version's definitions |

### Known defects

A known defect that is not yet fixed is written as a test marked `xfail` with `strict=True` and a reason that names its issue: the test states the behaviour the API should have. When the defect is fixed, its test passes, and strict makes that a failure until the marker is removed. No test in `serve_api/test` carries the marker.

---

## Coverage floor

CI's `test` job runs the unit tests with `--cov=src --cov=methods --cov-branch` and writes `coverage.json`. `scripts/check-coverage.py` then checks every measured file in `serve_api/src/` and `serve_api/methods/`: its percentage, which counts branches as well as statements, compared at one decimal rounded down, must reach 90%.

`serve_api/coverage-ratchet.json` is the one way below the floor. It maps a file to the coverage it had when it was listed; a listed file may stay below 90% but not below that figure, and once it reaches 90% it must leave the list, so the list only shrinks. A file listed but not measured fails the check too. The ratchet is empty: every file reaches 90%. The script's own tests are `scripts/test/test_check_coverage.py`.

---

## End-to-end tests (`e2e`)

The `e2e` job runs on every pull request into `acc` or `main` and every push to them, after `build`. It loads the image `build` saved, starts the tier's `compose.yml` with `deployment/e2e/compose.override.yml`, and runs `pytest serve_api/test/e2e` against it. The tier is the base branch on a pull request, the pushed branch on a push, and `acc` on a manual run.

The override mounts `serve_api/test/` read-only into the API container and puts `test/shim` on `PYTHONPATH`, so Python loads `sitecustomize.py` before the API and every `urlopen` in the method modules answers from the recordings; loopback requests, such as the container's health check, pass through. The environment reads `e2e`. Caddy gets the tier's Caddyfile without its host-name block (`scripts/e2e-caddyfile.sh`), because there is no DNS or certificate in CI, a stub `deploy-status.json`, and an empty `sites.d`, so the stack reads no site files from the host.

The 18 tests are coarse on purpose: the unit tests check what the routes answer, these that the built image, its data and Caddy's configuration work together. They check that the API answers byte for byte from a recording (so the shim is loaded), `/health` reports `e2e`, `/rules` answers for a BWB, CELLAR and IOU rule set and for a DMN by deployment and by decision key, `/organisations` searches and pages the ROO catalogue, `/services` lists an organisation's DSO services with the caller's key, a rule set is paged, `/raw` returns the publication, `/methods` and the frozen `/0.4.3/methods/bwb` answer from the image, `/respec/` is served, Caddy adds its security headers, `/mcp/` is mounted, `/deploy-status.json` comes from Caddy and not from the API, and an `x-api-key` sent with a DSO rule set is in no response.

`e2e` is a required check on `acc`, and runs on pull requests into `main` too, without being required there.

---

## Live tests (`e2e-live`)

After each deploy of `acc`, once `deploy` has passed, the `e2e-live` job runs `pytest serve_api/test/live` against `https://acc.cprmv.open-regels.nl`, with the real sources behind it. It finds what the recordings cannot: a source that changed its answers, its address or its certificate. Its 14 tests check `/health`, `/rules` from each source (BWB dated and in force today, CVDR, CELLAR, Operaton by deployment and by decision key, the IOU norms backend and the organisation register), `/raw`, a Juriconnect and an ELI reference through `/ref`, that a Juriconnect reference with a zichtdatum is refused with 400, and a DSO rule set. Assertions stay coarse — status, content type, an identifier that does not change — because live content does.

The job runs in the `acceptance` environment for its `DSO_API_KEY` secret. The key is sent as `x-api-key` with the DSO request only; without it the DSO test is skipped. The test checks that the key appears in no response, without naming the key in an assertion, and `scripts/live-issue-body.sh` blanks it out of the report.

A failure does not fail the run, because the sources are outside the project's control. Instead the job opens or updates one tracking issue, "Live end-to-end tests against acceptance failing", labelled `ci`, with the last 40 lines of the report, and the next passing run closes it. `e2e-live` runs only on `acc` and is not a required check.

---

## Specification generator tests

`html/test/` tests `html/shaclgen.py`, which makes the specification's diagrams and Markdown from `rdf/`. `test_shaclgen.py` (46 tests) tests its parts on small inputs; `test_shaclgen_output.py` (7) runs the generator on a temporary copy of its inputs and checks that the result is what is committed. `test_shacl.py` (8) validates the examples, the method definitions and the stored API output against the shapes (see [SHACL validation](#shacl-validation)). CI's `test` job runs them with `python -m pytest html/test`. The [Specification workflow](ci-cd.md#specification-specyml) checks the built specification itself.

---

## Script tests

The pipeline's Python scripts are tested with pytest in `scripts/test/`, without network: PyPI and GitHub are replaced by fixtures. The [`requirements-review`](ci-cd.md#dependency-register-gate-requirements-review) job runs all of them with `python -m pytest scripts/test` on every run. The [Release SBOM](ci-cd.md#release-sbom-sbomyml) workflow runs `test_write_sbom.py` again with the real CycloneDX tool installed, which one of its tests needs and is skipped without, and the [quarterly review](ci-cd.md#dependency-review-dependency-reviewyml) runs `test_dependency_review.py`. The suites cover the gate and review scripts, the SBOM script, the coverage check, the method-data check (`test_check_method_data.py`), the fixture recorder, the vocabulary bump and the agreement of every place the vocabulary version is written (`test_vocabulary_version.py`).

---

## Shell tests

The shell scripts of the pipeline and the VMs have 104 bats tests in eleven files, all passing in CI's `test` job of run 160. They run on a runner with git, jq, curl, `flock`, npm and pip-audit; `audit-requirements.bats` and `audit-npm-lock.bats` query the advisory services, so they need the network. The reconciler's tests run against stubbed `docker` and `curl`. On Linux or WSL with those tools, run `bats scripts/test deployment/vm/reconciler/test` from the repository root. The `bats/bats:1.14.0` image lacks git, jq and curl, so in Docker only the tests that need none of them run, such as `scripts/test/ci-tier.bats`. What each file covers is on [VM Deployment](vm-deployment.md#what-the-tests-verify). Every tracked `*.sh` outside `rdf/` and the reconciler's test stubs are also shellchecked.

---

## SHACL validation

`rdf/0.4.4/test.sh` validates with pyshacl against `cprmv.shacl.ttl`, with `cprmv.ttl` as ontology and inference set to `both`, and checks that each run gives the number of results it expects:

| Data | Expected results |
|---|---|
| `test.ttl`, the basic example data, with `cprmv.ttl` as data | 0 |
| `testinvalid.ttl`, invalid rule methods, with `cprmv.ttl` as data | 6 |
| every `methods/*/method.ttl`, with `cprmv.ttl` as data | 0 |
| `testbwb.ttl`, `testcvdr.ttl`, `testdmn.ttl`, `testfmx4.ttl`: stored API output, on its own | 0 each |

Everything conforms except `testinvalid.ttl`, which is meant to fail. The script exits non-zero when a count differs. Run it from `rdf/0.4.4/`; it needs pyshacl, which is in `requirements-dev.txt`. CI runs the same validation as assertions in `html/test/test_shacl.py`, and `serve_api/test/unit/test_shacl_output.py` validates what `/rules` answers now, from the recorded sources, against the same shapes.

---

## What CI runs

| Job | Workflow | Tests | Required |
|---|---|---|---|
| `test` | CI | the method data against `rdf/`, compile and import the API, the unit tests with coverage (the API output's shapes among them), the coverage floor, the specification generator and shape tests, shellcheck, the bats suites | on `acc` and `main` |
| `build` | CI | the built image's `/health` reports the commit | on `acc` and `main` |
| `e2e` | CI | the built image in its tier's stack, against the recordings | on `acc`; runs on `main` too |
| `e2e-live` | CI | the acceptance site, with the real sources, after each deploy of `acc` | no |
| `requirements-review` | Supply-chain audit | the Python script suites in `scripts/test` | on `acc` and `main` |
| `release-sbom` | Release SBOM | `test_write_sbom.py`, with the CycloneDX tool | no |
| `dependency-review` | Dependency review | `test_dependency_review.py` | no |

`publish` repeats `build`'s `/health` check on the pushed image, and `deploy` checks that the host reports the commit. See [CI/CD](ci-cd.md).

---

## What is not tested

- **The sources behind production.** `e2e-live` runs only after a deploy of `acc`, against acceptance. After a deploy of `main`, `deploy` checks only that the host reports the commit.
- **Live failures as a gate.** A failing live test opens an issue; it does not fail the run or block a merge.
- **MCP's tools.** The unit and end-to-end tests check that `/mcp/` is mounted, answering anything but 404; no test lists or calls its tools.
