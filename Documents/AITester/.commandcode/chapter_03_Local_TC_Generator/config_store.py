import json
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config.json"

DEFAULTS = {
    "jira_url": "",
    "jira_email": "",
    "jira_api_token": "",
    "provider": "ollama",
    "groq_api_key": "",
}


def _seed_from_env():
    env_path = BASE_DIR / ".env"
    if env_path.exists():
        load_dotenv(env_path)

    return {
        "jira_url": os.getenv("JIRA_URL", ""),
        "jira_email": os.getenv("JIRA_EMAIL", ""),
        "jira_api_token": os.getenv("JIRA_API_TOKEN", ""),
        "provider": os.getenv("LLM_PROVIDER", "ollama"),
        "groq_api_key": os.getenv("GROQ_API_KEY", ""),
    }


def load_config() -> dict:
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH, "r") as f:
            saved = json.load(f)
        config = {**DEFAULTS, **saved}
    else:
        config = _seed_from_env()
        save_config(config)
    return config


def save_config(config: dict) -> None:
    config_to_save = {k: config.get(k, DEFAULTS[k]) for k in DEFAULTS}
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_PATH, "w") as f:
        json.dump(config_to_save, f, indent=2)
