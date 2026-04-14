from datetime import datetime

from pydantic import BaseModel, Field


class TemplateBase(BaseModel):
    name: str = Field(index=True, min_length=1, max_length=120)
    category: str = Field(default="General", index=True, max_length=80)


class Template(TemplateBase):
    id: int | None = None
    file_name: str
    file_path: str
    extracted_text: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class TemplateRead(TemplateBase):
    id: int
    file_name: str
    created_at: datetime
    text_length: int


class MatchItem(BaseModel):
    template_id: int
    template_name: str
    category: str
    similarity: float


class MatchResponse(BaseModel):
    status: str
    best_match: MatchItem | None
    top_matches: list[MatchItem]
    uploaded_text_length: int
    threshold: float
