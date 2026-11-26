# wiig-extract

LLM-backed extraction for knowledge graphs: entities and relations,
coreference, and entity resolution. Taken from nlp_service (its `ner`, `coref`
and `resolver` modules). FastAPI on port 8000.

Summarization, which used to sit next to these modules, is its own service,
`wiig-summarize`: it writes text, while this one extracts structure.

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
| `GET /healthz`, `GET /readyz` | Liveness, readiness |

The prompts are in Spanish and keep the text's own language.

Models are set in `.env` (`OLLAMA_MODEL` for coref, `EXTRACTION_MODEL` for NER,
`RESOLVE_MODEL` for resolve). They must be pulled into `ollama_high`.

## Deploying

Part of the shared AI services on `wiig-net`. Create the network once on the
server, as an internal network, if it doesn't exist:

```sh
docker network create --internal --label org.wiig.role=shared-ai wiig-net
```

```sh
cp .env.example .env    # adjust
docker compose up -d --build
```

```sh
docker run --rm -v "$PWD":/app -w /app python:3.11-slim \
  sh -c 'pip install -q -r requirements.txt pytest && python -m pytest -q'
```
