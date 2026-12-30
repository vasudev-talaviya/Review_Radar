from typing import Literal, List

from pydantic import BaseModel, Field, ConfigDict


class ReviewClassification(BaseModel):

    model_config = ConfigDict(extra="forbid")

    row_number: int = Field(
        ge=1,
        description="Original AI_Row_ID supplied in input"
    )

    sentiment: Literal[
        "Positive",
        "Negative",
        "Neutral",
        "Mixed"
    ]

    topic: Literal[
        "Product Quality",
        "Delivery",
        "Pricing",
        "Customer Service",
        "Packaging",
        "Product Features",
        "Return and Refund",
        "Other"
    ]

    urgency: Literal[
        "Low",
        "Medium",
        "High",
        "Critical"
    ]


class DatasetClassification(BaseModel):

    model_config = ConfigDict(extra="forbid")

    reviews: List[ReviewClassification] = Field(
        description="Classification results for every supplied row"
    )