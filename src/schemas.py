"""Pydantic schemas for structured LLM classification outputs."""

from typing import List, Literal

from pydantic import BaseModel, ConfigDict, Field


class ReviewClassification(BaseModel):
    """Structured classification output for a single customer review."""

    model_config = ConfigDict(extra="forbid")

    row_number: int = Field(
        ge=1,
        description="Original AI_Row_ID supplied in input",
    )
    sentiment: Literal[
        "Positive",
        "Negative",
        "Neutral",
        "Mixed",
    ]
    topic: Literal[
        "Product Quality",
        "Delivery",
        "Pricing",
        "Customer Service",
        "Packaging",
        "Product Features",
        "Return and Refund",
        "Other",
    ]
    urgency: Literal[
        "Low",
        "Medium",
        "High",
        "Critical",
    ]


class DatasetClassification(BaseModel):
    """Batch wrapper containing classifications for all supplied reviews."""

    model_config = ConfigDict(extra="forbid")

    reviews: List[ReviewClassification] = Field(
        description="Classification results for every supplied row",
    )
