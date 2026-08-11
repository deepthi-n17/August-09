import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "gemma:latest"
GROQ_MODEL = "llama-3.1-8b-instant"


def generate(prompt: str, provider: str, groq_api_key: str = "") -> str:
    if provider == "ollama":
        return _ollama_generate(prompt)
    elif provider == "groq":
        return _groq_generate(prompt, groq_api_key)
    else:
        return "Error: unknown provider"


_OLLAMA_FAILURE = "__OLLAMA_FAILED__"


def _ollama_generate(prompt: str) -> str:
    try:
        resp = requests.post(
            OLLAMA_URL,
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
            },
            timeout=120,
        )
        if resp.status_code != 200:
            return _OLLAMA_FAILURE
        data = resp.json()
        return data.get("response", "").strip()
    except Exception:
        return _OLLAMA_FAILURE


_GROQ_CLIENT = None


def _groq_generate(prompt: str, api_key: str) -> str:
    global _GROQ_CLIENT

    try:
        from groq import Groq
    except ImportError:
        return "Error: groq package not installed. Run: pip install groq"

    if not api_key:
        return "Error: Groq API key not configured. Add it in Settings."

    try:
        if _GROQ_CLIENT is None or _GROQ_CLIENT.api_key != api_key:
            _GROQ_CLIENT = Groq(api_key=api_key)

        completion = _GROQ_CLIENT.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=4096,
        )
        return completion.choices[0].message.content.strip()
    except Exception as e:
        return f"Error: Groq API call failed: {str(e)}"


def generate_with_fallback(prompt: str, provider: str, groq_api_key: str = "") -> str:
    if provider == "ollama":
        result = _ollama_generate(prompt)
        if result == _OLLAMA_FAILURE and groq_api_key:
            return _groq_generate(prompt, groq_api_key)
        if result == _OLLAMA_FAILURE:
            return "Ollama failed. Add Groq API key in Settings for automatic fallback."
        return result
    elif provider == "groq":
        return _groq_generate(prompt, groq_api_key)
    else:
        return f"Error: unknown provider '{provider}'"
