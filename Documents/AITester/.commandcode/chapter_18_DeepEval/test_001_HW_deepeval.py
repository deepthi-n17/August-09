"""DeepEval hello world.  Run:  uv run deepeval test run test_001_HW_deepeval.py
(or plain:  uv run pytest test_001_HW_deepeval.py)
"""

from deepeval import assert_test
from deepeval.metrics import AnswerRelevancyMetric, ExactMatchMetric
from deepeval.test_case import LLMTestCase

from judge_model import GroqJudge


def test_hello_world_no_llm():
    """Deterministic metric - needs no API key."""
    test = LLMTestCase(input="What is 2+2?", actual_output="5", expected_output="4")
    assert_test(test, [ExactMatchMetric(threshold=1.0)])


def test_hello_world_llm_judge():
    """LLM-as-judge metric, judged by the Groq model from .env."""
    test = LLMTestCase(
        input="What is 2+2?",
        actual_output="2+2 equals 5.",
        expected_output="4",
    )
    assert_test(test, [AnswerRelevancyMetric(threshold=0.7, model=GroqJudge())])
