---
component: CPRMV
---

# Local Development

---

## Prerequisites

- Python 3.14 — the Docker image builds from `python:3.14-bookworm`, pinned by digest, and CI's `test` job uses Python 3.14
- `libxml2` and `libxslt` system libraries (required by lxml)

On Debian/Ubuntu:

```bash
sudo apt-get install libxml2-dev libxslt-dev
```

On macOS (Homebrew):

```bash
brew install libxml2 libxslt
```

!!! warning "Windows"
    Both requirements files are compiled **for Linux** and carry hashes, so they do not install on Windows as they are: `uvloop` does not build there, platform-only packages such as `colorama` are missing, and pip refuses anything without a hash. On Windows, run the API and its tests in Docker, or use WSL. From Git Bash at the repository root:

    ```bash
    docker build -t cprmv-api:local serve_api
    docker run --rm -p 8000:8000 cprmv-api:local
    ```

    The container command for the tests is under [Testing](testing.md#running-the-tests).

---

## Setup

```bash
cd serve_api

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# Install runtime, dev and tool dependencies (what CI installs)
pip install --require-hashes -r requirements-dev.txt
```

`requirements-dev.txt` is compiled from `pyproject.toml` with the `dev` and `tools` extras, so it includes the runtime dependencies. `requirements.txt` holds the runtime dependencies only; it is what the Docker image installs.

The `Makefile` in `serve_api/` offers the same steps as targets:

| Target | Runs |
|---|---|
| `make install` | `pip install pip-tools==7.6.2`, then `pip install -r requirements-dev.txt` |
| `make deps` / `make deps-linux` | Recompile both requirements files, with hashes, in a `python:3.14-bookworm` container pinned by digest, as CI checks them, with no version younger than 14 days; `ARGS=--upgrade` upgrades every pin |
| `make deps-upgrade` | `make deps-linux ARGS=--upgrade` |
| `make methods` | Regenerate `data/` from `rdf/<version>/`, where `<version>` is `version` in `pyproject.toml`, today `0.4.4` (see [Data files](#data-files)) |
| `make tests` | `pytest`, which runs the unit tests in `test/unit` (`testpaths` in `pyproject.toml`) |

`pip-compile.sh` also takes `-P <package>` (repeatable) to upgrade a single package. It runs `pip-compile --no-config`, so its settings are only those in the script: `pip-compile` reads no `[tool.pip-tools]` section or `.pip-tools.toml`. `make install` does not recompile. CI's `audit` check recompiles both files on Linux and fails on any difference, so a file compiled on Windows is rejected. Windows has no `make`; `SECURITY-PIPELINE.md` in the repository gives the equivalent `docker run`.

---

## Running the development server

From the `serve_api/` directory:

```bash
fastapi dev src/serve.py
```

The server starts on `http://127.0.0.1:8000`. The Swagger UI is at `http://127.0.0.1:8000/docs`.

To run it as a configured instance, set `CPRMV_CONFIG_DIR` to a folder of Turtle files, the instance overlay: they replace settings of the catalog, add methods of the instance's own and select the methods it supports ([Architecture](architecture.md#instance-configuration); an example is in the repository's `README.md`, *Configure an instance*). Without it the server supports every method.

!!! note "Working directory"
    `serve.py` uses relative paths to load `./data/cprmvmethods.ttl`, `./data/cprmv.ttl`, the frozen versions in `./data/<version>/` and `./respec/`, and `core_xml` reads its XSLT files from `./data/`. Start the server from `serve_api/`. The method modules are found relative to `src/`, in `serve_api/methods/`, and the version is read from `serve_api/pyproject.toml`, also relative to `src/`.

---

## Running tests

See [Testing](testing.md) for the commands, what they cover and what CI runs.

---

## Project dependencies

`pyproject.toml` declares the dependencies without versions; `pip-compile.sh` locks them, with hashes, into `requirements.txt` and `requirements-dev.txt` (`--generate-hashes --allow-unsafe --strip-extras`). `requirements-dev.txt` is compiled with `--constraint requirements.txt`, so a package the image ships has the same version in both files and the tests run against it.

`make deps-linux` installs pip 26.3 beside pip-tools and sets `PIP_UPLOADED_PRIOR_TO=P14D` for the compile, so pip picks only files that have been on PyPI for 14 days, as CI requires. Keep it the environment variable: `pip-compile` writes the equivalent flag into the header of the file, where it makes CI's comparison fail and Renovate stop maintaining it.

A **new direct dependency** also needs an entry in `serve_api/dependency-register.json` before it can merge; see [CI/CD](ci-cd.md#dependency-register-gate-requirements-review).

| Package | Locked version | Purpose |
|---|---|---|
| `fastapi[standard]` | 0.142.2 | Web framework, with Uvicorn and the `fastapi` CLI |
| `rdflib` | 7.6.0 | RDF graph storage and serialisation |
| `parse` | 1.22.2 | Pattern matching for ids, references and `unformat` |
| `lxml` | 6.1.3 | XSLT transform of publication XML |
| `ciso8601` | 2.3.3 | ISO 8601 date parsing |
| `fastmcp` | 4.1.8 | MCP server wiring (see [Architecture](architecture.md#mcp)) |

Dev extras: `pytest`, `pytest-cov`, `httpx`, `pre-commit`, and `pyshacl` (0.40.2, which brings `owlrl`, `html5rdf`, `prettytable` and `wcwidth`) for the shape checks in the tests. Tool extras: `bandit`, `black`, `mypy`, `ruff`, `vulture`. The register marks `ciso8601`, `pre-commit`, `pytest-cov` and all five tools to be replaced ([open-regels/cprmv#48](https://github.com/open-regels/cprmv/issues/48)).

---

## Data files

`serve_api/data/` holds what the API reads at runtime:

| File | Description |
|---|---|
| `cprmvmethods.ttl` | Methods registry — loaded at startup and served by `/methods` |
| `cprmv.ttl` | CPRMV vocabulary — merged into the methods knowledge graph at startup |
| `bwb2cprmv.xsl` | BWB XML → CPRMV |
| `cvdr2cprmv.xsl` | CVDR XML → CPRMV |
| `dmn13operaton2cprmv.xsl` | DMN 1.3 → CPRMV |
| `fmx42cprmv.xsl` | Formex 4 → CPRMV |
| `sttr2cprmv.xsl` | STTR (DSO) → CPRMV |
| `0.4.3/cprmvmethods.ttl`, `0.4.3/cprmv.ttl` | What vocabulary version 0.4.3 published, frozen; `/0.4.3/methods/{method_name}` answers from it |

The files are committed and copied into the Docker image at build time. They are generated, never edited by hand: an instance states what it wants different in its overlay (`CPRMV_CONFIG_DIR`, see [Running the development server](#running-the-development-server)).

`make -B methods` regenerates the files at the top of `data/` from the specification of the API's version, `version` in `serve_api/pyproject.toml` (`0.4.4`): it copies `rdf/0.4.4/cprmv.ttl` and `rdf/0.4.4/cprmvmethods.ttl`, appends every `rdf/0.4.4/methods/*/method.ttl` to `cprmvmethods.ttl`, and copies the methods' `*.xsl` files. Run it after changing a method definition. CI's `test` job runs `scripts/check-method-data.py`, which fails when the committed `data/` differs from what `rdf/<version>/` defines, naming the files. It does not touch the version folders: `scripts/bump-vocabulary.py`, which raises the vocabulary version, writes the folder of the version it replaces.

---

## The ReSpec specification

The CPRMV specification the API serves under `/respec/` is built in a pinned container, on any machine with Docker (Git Bash on Windows too). From the repository root:

```bash
sh scripts/build-spec.sh
```

It builds the image of `html/build.Dockerfile`, which holds every tool the build needs at a pinned version (Node, Chromium for ReSpec, Java and PlantUML, pandoc and LaTeX for the PDF, rdflib), and runs `html/build.sh` in it as your own user, with the checkout mounted. `--skip-image` uses an image `cprmv-spec-build:local` that is already there. The build regenerates the Markdown and diagrams from `rdf/<version>/` (`html/shaclgen.py`), renders the HTML, the diagrams and the PDF, and writes `html/public/<version>/`, `serve_api/respec/<version>/` and the top level of `serve_api/respec/`, where `<version>` is the one in `html/package.json`. It never writes the folders of earlier versions. All of it is committed, and the `spec` check in CI fails when the committed specification differs from what the sources build (the PDF aside).
