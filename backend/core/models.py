from typing import Literal
from pydantic import BaseModel, Field

Mode=Literal['baseline','rag','full']

class ExplainRequest(BaseModel):
    term: str = Field(min_length=2,max_length=180)
    question: str | None = Field(default=None,max_length=500)
    mode: Mode = 'full'

class BatchRequest(BaseModel):
    terms: list[str] = Field(min_length=1,max_length=5)
    mode: Mode = 'baseline'

class NewTerm(BaseModel):
    slug: str = Field(pattern=r'^[a-z0-9][a-z0-9-]{1,159}$')
    name: str = Field(min_length=2,max_length=180)
    definition: str = Field(min_length=15)
    example: str = ''
    tags: str = ''
    source_url: str = ''
