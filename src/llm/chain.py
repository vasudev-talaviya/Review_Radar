from langchain_core.output_parsers import PydanticOutputParser

from src.llm.client import get_llm
from src.prompts import classification_prompt
from src.schemas import DatasetClassification


def create_classification_chain():
    llm = get_llm()
    parser = PydanticOutputParser(pydantic_object=DatasetClassification)

    prompt = classification_prompt.partial(
        format_instructions=parser.get_format_instructions()
    )

    return prompt | llm | parser
