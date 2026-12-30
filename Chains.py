from langchain_core.output_parsers import PydanticOutputParser

from Agent import get_llm
from Prompts import classification_prompt
from Schemas import DatasetClassification


def create_classification_chain():

    llm = get_llm()

    parser = PydanticOutputParser(
        pydantic_object=DatasetClassification
    )

    prompt = classification_prompt.partial(
        format_instructions=parser.get_format_instructions()
    )

    chain = prompt | llm | parser

    return chain