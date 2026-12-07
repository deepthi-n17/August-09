"""Compare two Groq-hosted models (Qwen vs GPT-OSS) with DeepEval.

Each model answers the same questions; a fixed judge (GPT-OSS) scores relevancy
and correctness. Override model IDs via GROQ_MODEL_QWEN / GROQ_MODEL_GPTOSS in .env.

Run:  uv run pytest test_002_GroqQuenvsGroqOpenAI.py -v
"""

import os

import pytest
from deepeval import assert_test
from deepeval.metrics import AnswerRelevancyMetric, GEval
from deepeval.test_case import LLMTestCase, LLMTestCaseParams

from judge_model import GroqJudge

MODELS = {
    "gpt-oss": os.getenv("GROQ_MODEL_GPTOSS", "openai/gpt-oss-120b"),
    "qwen": os.getenv("GROQ_MODEL_QWEN", "qwen/qwen3.8-27b"),
}
QUESTIONS = [
    ("What is 2+2? Answer briefly.", "4"),
    ("What is the capital of France? Answer briefly.", "Paris"),
]
JUDGE = GroqJudge()  # fixed judge so both models are scored the same way


def _ask(model_id, question):
    out = GroqJudge(model_id).generate(question)
    # Qwen3 may emit <think>...</think>; strip it before scoring
    return out.split("</think>")[-1].strip()


@pytest.mark.parametrize("name", MODELS)
@pytest.mark.parametrize("question,expected", QUESTIONS)
def test_model_answers(name, question, expected):
    test = LLMTestCase(
        input=question,
        actual_output=_ask(MODELS[name], question),
        expected_output=expected,
    )
    correctness = GEval(
        name="Correctness",
        criteria="The actual output must give the same answer as the expected output. Ignore punctuation, capitalization, and extra explanatory wording.",
        evaluation_params=[LLMTestCaseParams.ACTUAL_OUTPUT, LLMTestCaseParams.EXPECTED_OUTPUT],
        threshold=0.7,
        model=JUDGE,
    )
    assert_test(test, [AnswerRelevancyMetric(threshold=0.7, model=JUDGE), correctness])
