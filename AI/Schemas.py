from typing import Literal
from pydantic import BaseModel, Field


class ReviewClassification(BaseModel):

    sentiment: Literal[
        "Positive",
        "Negative",
        "Neutral",
        "Mixed"
    ] = Field(
        description="Overall sentiment of the review"
    )

    topic: Literal[
        "Product Quality",
        "Delivery",
        "Pricing",
        "Customer Service",
        "Packaging",
        "Product Features",
        "Return and Refund",
        "Other"
    ] = Field(
        description="Primary topic of the review"
    )

    urgency: Literal[
        "Low",
        "Medium",
        "High",
        "Critical"
    ] = Field(
        description="Business intervention priority"
    )