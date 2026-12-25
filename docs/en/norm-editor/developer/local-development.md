---
component: Norm Editor
---

# Local Development

This page covers running the Norm Editor on your machine, both as a full stack and as a
frontend-only setup.

---

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and Docker Compose (for the full stack), and
- [Node.js](https://nodejs.org/) 22.12 or newer, for the frontend on its own and for the
  `.mjs` scripts. The images and the workflows use Node 24.24.0.
- A **Triply API key** if you intend to read from or write to TriplyDB.

Clone with `git clone -c core.autocrlf=false <url>` on Windows: with Windows line endings two
of the `rdf_api` tests fail (see [Testing](testing.md#line-endings-on-windows)). Shell scripts
and the git hooks are checked out with LF in any case (`.gitattributes`).

---

## Full stack with Docker Compose

1. Create a `.env` file in the project root:

   ```env
   TRIPLY_KEY_R=your-triply-api-key
   ```

2. Put the NLP model directories in `nlp_api/API_NLP/models/` — see
   [NLP models](#nlp-models).

3. Build and start every service:

   ```bash
   docker compose up --build
   ```

4. Open **http://localhost**.

All requests are proxied through nginx on port 80. For debugging, each service is also exposed
directly:

| Service | URL |
|---|---|
| backend | http://localhost:3000 |
| nlp-api | http://localhost:8081 |
| rdf-api | http://localhost:5001 |

The Compose file sets the shared environment variables (Triply endpoints, the internal
service URLs and `MODEL_PATH`) on every service but `rdf-api`, which only gets
`ALLOWED_ORIGINS` — see [Environment Variables](../reference/environment-variables.md).

---

## NLP models

The model files are not in the repository and not in the `nlp-api` image. Compose sets
`MODEL_PATH=/mnt/models` and mounts `./nlp_api/API_NLP/models` at `/mnt/models` into both
`nlp-api` and `backend`. `nlp-api` loads each model from a directory of that name:

```
nlp_api/API_NLP/models/
├── bertje_2022_e4/              # the default model
└── legal-bert-dutch-english/
```

Without a model directory the stack still starts, but `/api/predict` for that model answers
`500` with `Model does not exist on filesystem.`

---

## Frontend only (hot reload)

When you are working on the UI with the Compose stack running:

```bash
cd gui
npm ci
npm run dev
```

`npm ci`, not `npm install`, which can change `package-lock.json`. `npm run dev` runs
`quasar dev`, which serves the app with hot reload on `http://localhost:9000`; pass
`npm run dev -- --port=3333` for another port. `quasar.config.js` proxies `/api` to
`http://localhost:80`, the nginx of the running Compose stack, so the dev server talks to the
real services.

The changelog page and the build line in the header read `/changelog.json`, which is generated,
not committed. To see them in development, generate it first, from the repository root:

```bash
node scripts/generate-changelog.mjs --out gui/public/changelog.json
```

Build a production bundle (written to `gui/dist/spa`) with:

```bash
cd gui
npm run build
```

Other scripts: `npm run lint` (ESLint) and `npm run format` (Prettier).

---

## Running a single Python service

Each Python service runs on its own for focused work. Its `requirements*.txt` files are
lockfiles with a hash for every package, compiled for Linux. For `rdf-api`, from `rdf_api/`:

```bash
python3.14 -m venv .venv
.venv/bin/pip install -r requirements.txt -r requirements-dev.txt
.venv/bin/flask --app "rdf_api.app:create_app()" run --port 5001
```

The hashes make pip refuse any package the files do not list. On Windows, `click` and `pytest`
also need `colorama`, which a file compiled on Linux does not name, so there pip stops. Use WSL
or a container, or install natively with [uv](https://docs.astral.sh/uv/), which takes the same
versions, adds `colorama` and does not check the hashes:

```powershell
uv venv --python 3.14
uv pip install --no-verify-hashes -r requirements.txt -r requirements-dev.txt
```

For `nlp-api`, from `nlp_api/API_NLP/`: the lockfiles need Python 3.14 and install on Linux
only, where `torch` brings the CUDA packages with it
(`pip install --require-hashes -r requirements.txt`). On Windows and macOS use Docker, or
install from `pyproject.toml` with `pip install ".[dev]"`, which takes the newest versions it
allows. Then `python app.py` starts it on port 8081; set `MODEL_PATH` to the models directory.
The NLP service ships an OpenAPI/Swagger UI at `/swagger`.

Regenerate a lockfile after editing a `pyproject.toml` with `sh scripts/pip-compile.sh <dir>`
from the repository root; it needs Docker only.

---

## Tests

Every suite and the command that runs it are on [Testing](testing.md). For the conversion
service:

```bash
cd rdf_api
.venv/bin/python -m pytest -q
```

The `to_rdf` fixtures double as worked examples of the
[Interpretation JSON Format](../reference/interpretation-json-format.md) and the
[FLINT Ontology](../reference/flint-ontology.md); the notebooks next to them are where the
conversion functions were developed.

---

## Git hooks

Commit subjects follow [Conventional Commits](https://www.conventionalcommits.org/), and two
dependency-free hooks in `.githooks/` enforce it: `commit-msg` on every commit and `pre-push`
on every push. `core.hooksPath` is local configuration, so enable them once per clone:

```bash
git config core.hooksPath .githooks
```
