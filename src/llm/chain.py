from langchain_core.output_parsers import StrOutputParser

from src.llm.client import get_llms
from src.prompts import (
    action_summary_prompt,
    ask_prompt,
    classification_prompt,
    column_prompt,
    grouping_prompt,
    negative_reply_prompt,
)
from src.schemas import (
    DatasetClassification,
    GroupedInsights,
    NegativeReplyBatch,
    SelectedColumns,
)


def build_chain(task, prompt, schema=None):
    chains = []
    for llm in get_llms(task):
        if schema:
            chains.append(prompt | llm.with_structured_output(schema))
        else:
            chains.append(prompt | llm | StrOutputParser())
    return chains[0].with_fallbacks(chains[1:])


def get_column_chain():
    return build_chain("columns", column_prompt, SelectedColumns)


def get_classify_chain():
    return build_chain("classify", classification_prompt, DatasetClassification)


def get_group_chain():
    return build_chain("group", grouping_prompt, GroupedInsights)


def get_summary_chain():
    return build_chain("summary", action_summary_prompt)


def get_reply_chain():
    return build_chain("reply", negative_reply_prompt, NegativeReplyBatch)


def get_ask_chain():
    return build_chain("ask", ask_prompt)
