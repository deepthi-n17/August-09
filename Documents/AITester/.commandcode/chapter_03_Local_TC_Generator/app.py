import re
import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config_store import load_config
from jira_client import fetch_ticket
from llm_client import generate_with_fallback

TEMPLATE_PATH = Path(__file__).resolve().parent / "templates" / "testcase_creator.md"


def main():
    st.set_page_config(page_title="Local TC Generator", layout="wide")
    st.title("Local Test Case Generator")

    config = load_config()

    with st.sidebar:
        st.header("Navigation")
        st.page_link("app.py", label="💬 Chat", use_container_width=True)
        st.page_link("pages/settings.py", label="⚙️ Settings", use_container_width=True)
        st.divider()
        st.caption(f"Provider: **{config.get('provider', 'ollama').upper()}**")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("e.g. create test cases for QA-102"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        ticket_keys = re.findall(r"[A-Z]+-\d+", prompt, re.IGNORECASE)
        if not ticket_keys:
            response = "No Jira ticket key found in your message. Include one like `QA-102` or `PROJ-42`."
            st.session_state.messages.append({"role": "assistant", "content": response})
            with st.chat_message("assistant"):
                st.markdown(response)
            return

        ticket_key = ticket_keys[0].upper()

        config = load_config()
        if not config.get("jira_url") or not config.get("jira_email") or not config.get("jira_api_token"):
            response = "Jira credentials not configured. Go to **Settings** (sidebar) to set up Jira URL, Email, and API Token."
            st.session_state.messages.append({"role": "assistant", "content": response})
            with st.chat_message("assistant"):
                st.markdown(response)
            return

        with st.chat_message("assistant"):
            with st.spinner(f"Fetching ticket {ticket_key} from Jira..."):
                ticket = fetch_ticket(
                    ticket_key,
                    config["jira_url"],
                    config["jira_email"],
                    config["jira_api_token"],
                )

            if "error" in ticket:
                response = f"**Jira Error:** {ticket['error']}"
                st.session_state.messages.append({"role": "assistant", "content": response})
                st.markdown(response)
                return

            st.caption(f"✅ Fetched: **{ticket['summary']}** ({ticket['issue_type']} | {ticket['status']})")

            template = _load_template()

            prompt_text = _build_prompt(ticket, template)

            provider = config.get("provider", "ollama")
            groq_key = config.get("groq_api_key", "")

            if provider == "ollama":
                st.caption("Using **Ollama** (gemma3:1b)...")
            else:
                st.caption("Using **Groq**...")

            with st.spinner("Generating test cases..."):
                result = generate_with_fallback(prompt_text, provider, groq_key)

            st.session_state.messages.append({"role": "assistant", "content": result})
            st.markdown(result)


def _load_template() -> str:
    if TEMPLATE_PATH.exists():
        return TEMPLATE_PATH.read_text(encoding="utf-8")
    return ""


def _build_prompt(ticket: dict, template: str) -> str:
    parts = [
        "You are a Senior QA Engineer. Generate structured test cases for the following Jira ticket.",
        "",
        f"**Ticket:** {ticket['key']}",
        f"**Summary:** {ticket['summary']}",
        f"**Type:** {ticket['issue_type']}",
        f"**Status:** {ticket['status']}",
        "",
        f"**Description:**",
        ticket["description"],
    ]

    custom = ticket.get("custom_fields", {})
    if custom:
        parts.append("")
        parts.append("**Additional Fields:**")
        for k, v in custom.items():
            parts.append(f"- {k}: {v}")

    if template:
        parts.append("")
        parts.append("---")
        parts.append("")
        parts.append("Use the following template structure:")
        parts.append(template)
    else:
        parts.append("")
        parts.append("Generate exactly 10 test cases in a markdown table: | Test ID | Description | Pre-conditions | Steps | Expected Result | Priority |")

    return "\n".join(parts)


if __name__ == "__main__":
    main()
