import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

MODEL_NAME = "groq-llm-13b-v1.0.0"

def get_llm():

    return ChatGroq(
        model=os.getenv(
            "GROQ_API_KEY",
            MODEL_NAME
        ),
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0,
    )