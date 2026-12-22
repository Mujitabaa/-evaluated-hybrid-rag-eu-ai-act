from pydantic import BaseModel, ConfigDict
from pydantic import BaseModel, ConfigDict, model_validator

from pydantic import BaseModel, ConfigDict, model_validator


class GroundedDraft(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    refused: bool
    answer: str
    citation_ids: list[str]

    @model_validator(mode="after")
    def validate_consistency(self) -> "GroundedDraft":
        if self.refused:
            if self.answer.strip() or self.citation_ids:
                raise ValueError("Refusal must not contain an answer or citations")
        elif not self.answer.strip() or not self.citation_ids:
            raise ValueError("Answer requires text and citations")

        return self

class Citation(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    chunk_id: str
    source_url: str
    excerpt: str


class AnswerResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    refused: bool
    answer: str
    citations: list[Citation]
    disclaimer: str = "Research assistance only. Not legal advice."