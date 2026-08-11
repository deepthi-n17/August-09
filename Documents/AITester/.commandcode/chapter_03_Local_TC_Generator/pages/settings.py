import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config_store import load_config, save_config


def render():
    st.title("Settings")

    config = load_config()

    with st.form("settings_form"):
        st.subheader("Jira Configuration")
        jira_url = st.text_input("Jira URL", value=config.get("jira_url", ""), placeholder="https://your-domain.atlassian.net")
        jira_email = st.text_input("Jira Email", value=config.get("jira_email", ""), placeholder="you@company.com")
        jira_api_token = st.text_input("Jira API Token", value=config.get("jira_api_token", ""), type="password")

        st.subheader("LLM Configuration")
        provider = st.selectbox("LLM Provider", ["ollama", "groq"], index=0 if config.get("provider") == "ollama" else 1)
        groq_api_key = st.text_input("Groq API Key", value=config.get("groq_api_key", ""), type="password", help="Only used when provider is Groq or Ollama is unavailable.")

        submitted = st.form_submit_button("Save Settings")

        if submitted:
            save_config({
                "jira_url": jira_url,
                "jira_email": jira_email,
                "jira_api_token": jira_api_token,
                "provider": provider,
                "groq_api_key": groq_api_key,
            })
            st.success("Settings saved!")
            st.rerun()

    st.divider()
    st.page_link("app.py", label="← Back to Chat")


render()
