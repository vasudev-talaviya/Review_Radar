from langchain_core.output_parsers import StrOutputParser

from src.config import MAX_RETRIES
from src.llm.client import get_llm
from src.prompts import (
    action_summary_prompt,
    classification_prompt,
    grouping_prompt,
    negative_reply_prompt,
)
from src.schemas import DatasetClassification, GroupedInsights, NegativeReplyBatch


def add_retry(chain):
    return chain.with_retry(
        stop_after_attempt=MAX_RETRIES,
        wait_exponential_jitter=True,
        exponential_jitter_params={"initial": 10, "max": 30},
    )


def get_classify_chain():
    return add_retry(
        classification_prompt | get_llm().with_structured_output(DatasetClassification)
    )


def get_group_chain():
    return add_retry(
        grouping_prompt | get_llm().with_structured_output(GroupedInsights)
    )


def get_summary_chain():
    return add_retry(action_summary_prompt | get_llm() | StrOutputParser())


def get_reply_chain():
    return add_retry(
        negative_reply_prompt | get_llm().with_structured_output(NegativeReplyBatch)
    )
