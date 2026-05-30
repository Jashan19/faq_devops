from pydantic import BaseModel, ConfigDict, Field
from typing import Optional


class FAQCreate(BaseModel):
    question: str = Field(..., min_length=5, max_length=300)
    answer:   str = Field(..., min_length=5, max_length=2000)
    category: str = Field("General", max_length=100)


class FAQUpdate(BaseModel):
    question: Optional[str] = Field(None, min_length=5, max_length=300)
    answer:   Optional[str] = Field(None, min_length=5, max_length=2000)
    category: Optional[str] = Field(None, max_length=100)


class FAQOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id:         int
    question:   str
    answer:     str
    category:   str
    created_at: str
    updated_at: str
