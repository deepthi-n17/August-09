"""LangChain hello world: prompt -> LLM -> output parser, using Groq (OpenAI-compatible).

Run:  uv run python test_01_HW_langchain.py
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

HERE = Path(__file__).parent
load_dotenv(HERE / ".env")
# Fallback: reuse the CrewAI chapter's .env if you already have one there
load_dotenv(HERE.parent / "chapter_16_AI_Agent_Crew_AI" / ".env")


def build_chain():
    llm = ChatOpenAI(
        model=os.getenv("GROQ_MODEL"),
        api_key=os.getenv("GROQ_API_KEY"),
        base_url=os.getenv("GROQ_BASE_URL"),
        temperature=0,
    )
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "You are a concise QA assistant."),
            ("human", "Write one test case title for: {feature}"),
        ]
    )
    return prompt | llm | StrOutputParser()


def test_hello_world():
    assert build_chain().invoke({"feature": "login page"}).strip()


if __name__ == "__main__":
    print(build_chain().invoke({"feature": "login page"}))
