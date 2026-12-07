# Chapter 17 - LangChain

A minimal LangChain "hello world": `prompt | llm | parser`, using any
OpenAI-compatible endpoint (Groq by default).

## Setup

Requires [uv](https://docs.astral.sh/uv/) (it installs Python 3.12+ for you).

```bash
cd .commandcode/chapter_17_AI_LangChain
cp .env.example .env      # then fill in GROQ_API_KEY, GROQ_MODEL, GROQ_BASE_URL
uv sync
```

## Run

```bash
uv run python test_01_HW_langchain.py
uv run pytest test_01_HW_langchain.py   # same call as a test
```

## Files

| File | Purpose |
|------|---------|
| `test_01_HW_langchain.py` | Hello-world chain |
| `.env.example` | Required environment variables |
| `pyproject.toml` / `uv.lock` | Pinned dependencies |
