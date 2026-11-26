# wiig-extract/api/main.py
"""LLM-backed text extraction: schema-driven NER, coreference, entity
resolution and summarization. Every model call goes to Ollama (ollama_high on
wiig-net); this service holds no model and needs no GPU."""
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Response

from api.warmth import get_missing, mark_warm

logging.basicConfig(
    level=os.environ.get("NLP_LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
log = logging.getLogger("wiig_extract")

CAPABILITIES = {"ner", "coref", "resolve", "summarize"}


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Nothing to preload: the models are in Ollama.
    for capability in CAPABILITIES:
        mark_warm(capability)
    log.info("wiig-extract ready")
    yield
    log.info("wiig-extract shutting down")


app = FastAPI(title="wiig-extract", lifespan=lifespan)


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}


@app.get("/readyz")
def readyz(response: Response) -> dict:
    missing = get_missing(CAPABILITIES)
    if missing:
        response.status_code = 503
        return {"status": "warming", "missing": missing}
    return {"status": "ready"}


def _register_routers() -> None:
    from api.routers import coref, ner, resolve, summarize
    for router in (summarize.router, ner.router, resolve.router, coref.router):
        app.include_router(router)


_register_routers()
