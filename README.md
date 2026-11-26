# wiig-extract

LLM-backed extraction over text, taken from
nlp_service (its `ner`, `coref`, `resolver`
and `summarizer` modules). FastAPI on port 8000.

**It holds no model and needs no GPU.** Every model call goes to Ollama
(`ollama_high`, over wiig-net). What the service adds is the prompts, the JSON
schemas the answers must follow, and the validation and retries around them.

| From | URL |
|---|---|
| A container on `wiig-net` | `http://wiig-extract:8000` |
| The host | None by default. `docker-compose.debug.yml` publishes `127.0.0.1:9906` while you debug |

| Endpoint | What it does |
|---|---|
| `POST /ner` | Entities and relations from `text`, typed by the `schema` you send (entity types, relation types, their attributes). The schema is the only domain knowledge, so it works for any domain |
| `POST /coref` | Rewrites `text` with third-person pronouns replaced by their antecedent |
| `POST /coref/links` | Links each mention to the entity it refers to |
| `POST /resolve` | Groups `entities` that are the same real entity into canonical clusters, and remaps `relations` onto them |
| `POST /summarize` | Fills one of the named `profile`s (`article`, `entity_desc`, `relation_desc`, `requirement_desc`, `criterion_desc`, `criterion_formula`, `aggregate`) from `fields` |
| `GET /healthz`, `GET /readyz` | Liveness, readiness |

The prompts are in Spanish and keep the text's own language. The summarizer's
profiles are tied to specific projects (news articles; procurement
requirements and award criteria). A new profile is a prompt file plus an entry
in `nlp/summarizer/profiles.py`.

Models are set in `.env` (`OLLAMA_MODEL` for summarize and coref,
`EXTRACTION_MODEL` for NER, `RESOLVE_MODEL` for resolve). They must be pulled
into `ollama_high`.

## Deploying

Part of the shared AI services on `wiig-net`. The network, the naming rules
and the server runbook are in
[wiig-common-services](https://github.com/oeg-metacognition/wiig-common-services).

```sh
cp .env.example .env    # adjust
docker compose up -d --build
```

```sh
docker run --rm -v "$PWD":/app -w /app python:3.11-slim \
  sh -c 'pip install -q -r requirements.txt pytest && python -m pytest -q'
```
