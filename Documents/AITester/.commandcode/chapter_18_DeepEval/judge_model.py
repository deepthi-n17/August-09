"""Custom DeepEval judge model backed by any OpenAI-compatible endpoint (Groq here).

DeepEval's LLM-based metrics default to OpenAI. This lets them use the GROQ_*
settings from .env instead. Looks for .env here first, then in the CrewAI chapter.
"""

import os
from pathlib import Path

from deepeval.models import DeepEvalBaseLLM
from dotenv import load_dotenv
from openai import AsyncOpenAI, OpenAI

HERE = Path(__file__).parent
load_dotenv(HERE / ".env")
load_dotenv(HERE.parent / "chapter_16_AI_Agent_Crew_AI" / ".env")


class GroqJudge(DeepEvalBaseLLM):
    def __init__(self, model=None):
        self.model_name = model or os.getenv("GROQ_MODEL", "")
        self._kwargs = dict(api_key=os.getenv("GROQ_API_KEY"), base_url=os.getenv("GROQ_BASE_URL"), max_retries=8)

    def load_model(self):
        return OpenAI(**self._kwargs)

    def generate(self, prompt: str, schema=None):
        resp = self.load_model().chat.completions.create(
            model=self.model_name,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"} if schema else None,
        )
        text = resp.choices[0].message.content
        return schema.model_validate_json(text) if schema else text

    async def a_generate(self, prompt: str, schema=None):
        resp = await AsyncOpenAI(**self._kwargs).chat.completions.create(
            model=self.model_name,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"} if schema else None,
        )
        text = resp.choices[0].message.content
        return schema.model_validate_json(text) if schema else text

    def get_model_name(self):
        return f"groq/{self.model_name}"
