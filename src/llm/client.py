import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

from src.config import ENV_PATH, LLM_MODEL


def get_llm():
    load_dotenv(ENV_PATH)

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY is missing. Set it in your .env file.")

    return ChatGroq(
        model=os.getenv("GROQ_MODEL", LLM_MODEL),
        api_key=api_key,
        temperature=0,
        reasoning_effort="low",
        max_retries=0,
        timeout=120,
    )
