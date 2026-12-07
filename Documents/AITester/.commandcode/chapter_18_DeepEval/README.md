# Chapter 18 - DeepEval

Hello-world tests for [DeepEval](https://deepeval.com): one deterministic metric
(no API key) and one LLM-as-judge metric using a Groq model.

## Setup

```bash
cd .commandcode/chapter_18_DeepEval
cp .env.example .env      # GROQ_API_KEY, GROQ_MODEL, GROQ_BASE_URL (needed for the LLM-judge test)
uv sync
```

## Run

```bash
uv run deepeval test run test_001_HW_deepeval.py
# or
uv run pytest test_001_HW_deepeval.py
```

Note: the sample test currently uses a wrong answer (`5`) on purpose, so both
tests are expected to **fail**. Change `actual_output` back to `4` to see them pass.

Optional: set `DEEPEVAL_TELEMETRY_OPT_OUT=YES` to disable anonymous usage data.

## Files

| File | Purpose |
|------|---------|
| `test_001_HW_deepeval.py` | Hello-world tests |
| `judge_model.py` | Groq-backed judge model for LLM metrics |
| `.env.example` | Required environment variables |
