import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

from src.config import (
    CHAIN_MODELS,
    ENV_PATH,
    LLM_MODEL,
    LLM_REASONING_EFFORT,
    LLM_TEMPERATURE,
    LLM_TIMEOUT,
)


def make_llm(model_name):
    load_dotenv(ENV_PATH)

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY is missing. Set it in your .env file.")

    extra = {"reasoning_effort": LLM_REASONING_EFFORT} if "gpt-oss" in model_name else {}
    return ChatGroq(
        model=model_name,
        api_key=api_key,
        temperature=LLM_TEMPERATURE,
        max_retries=0,
        timeout=LLM_TIMEOUT,
        **extra,
    )


def get_llm(task=None):
    models = CHAIN_MODELS.get(task)
    if models:
        return make_llm(models[0])
    return make_llm(os.getenv("GROQ_MODEL", LLM_MODEL))


def get_llms(task):
    models = CHAIN_MODELS.get(task, [os.getenv("GROQ_MODEL", LLM_MODEL)])
    return [make_llm(name) for name in models]
