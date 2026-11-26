# wiig-extract/api/models.py (from nlp_service/api/models.py: the summarize,
# NER and resolve contracts; coref keeps its models in its router)
from pydantic import BaseModel, Field

from nlp.ner.schema_types import ExtractionSchema
from nlp.resolver.types import EntityIn, RelationIn

# --- Summarize ---

class SummarizeRequest(BaseModel):
    request_id: str | None = None
    profile:    str                 # see nlp/summarizer/profiles.py
    fields:     dict                # profile-specific; validated by the profile/prompt


class SummarizeResponse(BaseModel):
    request_id: str | None = None
    result:     dict                # e.g. {"headline","summary"} or {"description"}


# --- NER ---

class NerRequest(BaseModel):
    # `extraction_schema` is exposed over HTTP as "schema" (avoids shadowing BaseModel.schema).
    model_config = {"populate_by_name": True}

    request_id:        str | None = None
    text:              str
    extraction_schema: ExtractionSchema = Field(alias="schema")


# --- Resolve ---

class ResolveRequest(BaseModel):
    entities:  list[EntityIn]
    relations: list[RelationIn]
