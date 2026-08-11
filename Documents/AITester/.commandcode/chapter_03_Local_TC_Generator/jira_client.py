import requests
from requests.auth import HTTPBasicAuth

TIMEOUT = 15


def fetch_ticket(ticket_key: str, jira_url: str, jira_email: str, jira_api_token: str) -> dict:
    url = f"{jira_url.rstrip('/')}/rest/api/2/issue/{ticket_key}"
    try:
        resp = requests.get(
            url,
            auth=HTTPBasicAuth(jira_email, jira_api_token),
            headers={"Accept": "application/json"},
            timeout=TIMEOUT,
        )
    except requests.exceptions.ConnectionError:
        return {"error": f"Cannot connect to Jira at {jira_url}. Verify the URL is correct and reachable."}
    except requests.exceptions.Timeout:
        return {"error": f"Timed out connecting to Jira at {jira_url}."}
    except requests.exceptions.RequestException as e:
        return {"error": f"Jira request failed: {str(e)}"}

    if resp.status_code == 401:
        return {"error": "Authentication failed. Check your Jira email and API token in Settings."}
    if resp.status_code == 404:
        return {"error": f"Ticket '{ticket_key}' not found. Verify the ticket key is correct."}
    if resp.status_code != 200:
        return {"error": f"Jira returned status {resp.status_code}: {resp.text[:300]}"}

    data = resp.json()
    fields = data.get("fields", {})

    summary = fields.get("summary", "No summary")
    description = fields.get("description", {})

    if isinstance(description, dict):
        description_text = _extract_text_from_adf(description)
    else:
        description_text = str(description) if description else "No description"

    custom_fields = _extract_custom_fields(fields)

    return {
        "key": data.get("key", ticket_key),
        "summary": summary,
        "description": description_text,
        "custom_fields": custom_fields,
        "issue_type": fields.get("issuetype", {}).get("name", "Unknown"),
        "status": fields.get("status", {}).get("name", "Unknown"),
    }


def _extract_text_from_adf(adf: dict) -> str:
    """Extract plain text from Atlassian Document Format."""
    lines = []

    def walk(node):
        if node.get("type") == "text":
            lines.append(node.get("text", ""))
        for child in node.get("content", []):
            walk(child)

    walk(adf)
    return "\n".join(lines)


def _extract_custom_fields(fields: dict) -> dict:
    """Extract non-empty custom fields from the ticket."""
    result = {}
    for key, value in fields.items():
        if key.startswith("customfield_") and value:
            text = str(value)
            if len(text) < 5000:
                result[key] = text
            else:
                result[key] = text[:5000] + "..."
    return result
