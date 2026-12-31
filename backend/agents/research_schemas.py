
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional


class ResearchFinding(BaseModel):

    metric: str = Field(min_length=2)

    value: Optional[float] = None

    unit: str = Field(min_length=1)

    year: Optional[int] = Field(
        default=None,
        ge=1900,
        le=2100
    )

    source_url: HttpUrl


class ResearchOutput(BaseModel):

    research_report: str = Field(min_length=10)

    findings: list[ResearchFinding] = Field(
        default_factory=list
    )
