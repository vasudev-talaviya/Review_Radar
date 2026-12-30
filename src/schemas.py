from typing import List, Literal

from pydantic import BaseModel, ConfigDict, Field


class SelectedColumns(BaseModel):
    model_config = ConfigDict(extra="forbid")

    columns: List[str] = Field(
        description="Exact column names from the dataset useful for sentiment analysis"
    )


class ReviewClassification(BaseModel):
    model_config = ConfigDict(extra="forbid")

    row_number: int = Field(ge=1, description="Original AI_Row_ID supplied in input")
    sentiment: Literal["Positive", "Negative", "Neutral", "Mixed"]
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
    urgency: Literal["Low", "Medium", "High", "Critical"]
    is_suspicious: bool = Field(
        default=False,
        description="True if review looks fake, spammy, promotional, or contradictory",
    )
    suspicious_reason: str = Field(
        default="",
        description="Short reason when is_suspicious is True, else empty string",
    )


class DatasetClassification(BaseModel):
    model_config = ConfigDict(extra="forbid")

    reviews: List[ReviewClassification]


class ThemeItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    theme: str = Field(description="Short title of the complaint or praise")
    description: str = Field(description="One-sentence summary of what customers said")
    count: int = Field(ge=1, description="Number of supporting reviews")
    supporting_review_ids: List[int] = Field(description="Matching row_number values")


class GroupedInsights(BaseModel):
    model_config = ConfigDict(extra="forbid")

    top_5_complaints: List[ThemeItem] = Field(max_length=5)
    top_5_praises: List[ThemeItem] = Field(max_length=5)


class NegativeReply(BaseModel):
    model_config = ConfigDict(extra="forbid")

    row_number: int = Field(ge=1)
    tone: str
    reply: str = Field(description="Polite customer-facing reply")
    escalate: bool = Field(
        default=False,
        description="True if review needs human escalation or safe refusal",
    )


class NegativeReplyBatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    replies: List[NegativeReply]
