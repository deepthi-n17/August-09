"""Compare two Groq-hosted models (Qwen vs GPT-OSS) with DeepEval.

Each model answers the same questions; a fixed judge (GPT-OSS) scores relevancy,
hallucination and correctness. Override model IDs via GROQ_MODEL_QWEN / GROQ_MODEL_GPTOSS in .env.

Run:  uv run pytest test_003_REALCurl.py -v
"""

import os

import pytest
from deepeval import assert_test
from deepeval.metrics import AnswerRelevancyMetric, GEval, HallucinationMetric
from deepeval.test_case import LLMTestCase, LLMTestCaseParams

from judge_model import GroqJudge

MODELS = {
    "qwen": os.getenv("GROQ_MODEL_QWEN", "qwen/qwen3.8-27b"),
}
# (question, expected answer, ground-truth context used by the hallucination check)
QUESTIONS = [
    ("What is 2+2? Answer briefly.", "4", ["2+2 equals 4."]),
    ("What is the capital of France? Answer briefly.", "Paris", ["Paris is the capital of France."]),
]
JUDGE = GroqJudge()  # fixed judge so both models are scored the same way


def _ask(model_id, question):
    out = GroqJudge(model_id).generate(question)
    # Qwen3 may emit <think>...</think>; strip it before scoring
    return out.split("</think>")[-1].strip()


@pytest.mark.parametrize("name", MODELS)
@pytest.mark.parametrize("question,expected,context", QUESTIONS)
def test_model_answers(name, question, expected, context):
    test = LLMTestCase(
        input=question,
        actual_output=_ask(MODELS[name], question),
        expected_output=expected,
        context=context,  # required by HallucinationMetric
    )
    correctness = GEval(
        name="Correctness",
        criteria="The actual output must give the same answer as the expected output. Ignore punctuation, capitalization, and extra explanatory wording.",
        evaluation_params=[LLMTestCaseParams.ACTUAL_OUTPUT, LLMTestCaseParams.EXPECTED_OUTPUT],
        threshold=0.7,
        model=JUDGE,
    )
    relevancy = AnswerRelevancyMetric(threshold=0.7, model=JUDGE)
    # Hallucination score: LOWER is better; test passes when score <= threshold
    hallucination = HallucinationMetric(threshold=0.5, model=JUDGE)
    assert_test(test, [relevancy, hallucination, correctness])
