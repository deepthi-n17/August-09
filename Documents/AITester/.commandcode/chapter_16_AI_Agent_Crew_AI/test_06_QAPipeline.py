"""QA Pipeline: Jira ticket ID -> test_plan.md, test_cases.md, playwright_tests.md

Pipeline:
  1. Jira Analyst     -> fetches ticket (Jira REST API), extracts requirements
  2. Test Plan Writer -> complete test plan (12 sections)
  3. Test Case Writer -> detailed test case table
  4. Playwright Coder -> automation scripts

CLI:  uv run python test_06_QAPipeline.py --ticket VWO-48
UI :  uv run python qa_pipeline_ui.py
"""

import argparse
import os
from pathlib import Path

import requests
from crewai import LLM, Agent, Crew, Process, Task
from dotenv import load_dotenv

load_dotenv()

OUTPUT_DIR = Path(__file__).parent / "output"


def get_llm():
    return LLM(
        model=f"openai/{os.getenv('GROQ_MODEL')}",
        api_key=os.getenv("GROQ_API_KEY"),
        base_url=os.getenv("GROQ_BASE_URL"),
    )


def fetch_jira_ticket(ticket_id):
    """Fetch a Jira issue via REST API v2 and return plain text."""
    base_url = os.getenv("JIRA_BASE_URL", "").rstrip("/")
    email = os.getenv("JIRA_EMAIL")
    token = os.getenv("JIRA_API_TOKEN") or os.getenv("JIRA_TOKEN")
    if not (base_url and email and token):
        raise ValueError("Set JIRA_BASE_URL, JIRA_EMAIL and JIRA_API_TOKEN in .env")

    r = requests.get(
        f"{base_url}/rest/api/2/issue/{ticket_id}",
        auth=(email, token),
        headers={"Accept": "application/json"},
        timeout=30,
    )
    if r.status_code == 404:
        raise ValueError(f"Jira ticket {ticket_id} not found (or no permission)")
    if r.status_code == 401:
        raise ValueError("Jira rejected the credentials. Check JIRA_EMAIL / JIRA_API_TOKEN")
    r.raise_for_status()
    f = r.json()["fields"]

    def name(field):
        v = f.get(field)
        return (v.get("displayName") or v.get("name") or "Not set") if v else "Not set"

    return f"""
Ticket ID: {ticket_id}
Title: {f.get("summary", "")}
Type: {name("issuetype")}
Status: {name("status")}
Priority: {name("priority")}
Reporter: {name("reporter")}
Labels: {", ".join(f.get("labels") or []) or "None"}
Components: {", ".join(c.get("name", "") for c in f.get("components") or []) or "None"}

Description:
{f.get("description") or "No description provided"}
""".strip()


def run_pipeline(ticket_id, save=True):
    """Run the 4-agent pipeline. Returns dict with the three markdown outputs."""
    ticket_id = ticket_id.strip().upper()
    ticket_text = fetch_jira_ticket(ticket_id)
    llm = get_llm()

    analyst = Agent(
        role="Jira Requirements Analyst",
        goal="Extract clear, testable requirements, acceptance criteria, risks and gaps from a Jira ticket.",
        backstory="Senior business/QA analyst who turns vague tickets into precise requirements. Never invents facts not in the ticket; flags assumptions explicitly.",
        llm=llm, allow_delegation=False, verbose=False,
    )
    plan_writer = Agent(
        role="Test Plan Writer",
        goal="Write a complete, professional 12-section test plan.",
        backstory="QA lead with 15+ years writing IEEE-829 style test plans.",
        llm=llm, allow_delegation=False, verbose=False,
    )
    case_writer = Agent(
        role="Test Case Writer",
        goal="Write detailed, traceable test cases covering positive, negative, boundary and edge scenarios.",
        backstory="Meticulous manual tester who writes unambiguous steps and expected results.",
        llm=llm, allow_delegation=False, verbose=False,
    )
    coder = Agent(
        role="Playwright Automation Engineer",
        goal="Generate runnable Playwright (TypeScript) automation scripts from the test cases.",
        backstory="SDET expert in Playwright, page objects, resilient locators and clean assertions.",
        llm=llm, allow_delegation=False, verbose=False,
    )

    t1 = Task(
        description=f"Analyse this Jira ticket and extract requirements.\n\n{ticket_text}\n\n"
                    "Output: summary, functional requirements, acceptance criteria, non-functional "
                    "requirements, assumptions, open questions, risks.",
        expected_output="Structured requirements analysis in markdown.",
        agent=analyst,
    )
    t2 = Task(
        description="Using the requirements analysis, write a complete test plan with exactly these 12 sections: "
                    "1 Introduction, 2 Objectives, 3 Scope (in/out), 4 Test Strategy, 5 Test Environment, "
                    "6 Test Data, 7 Entry/Exit Criteria, 8 Roles & Responsibilities, 9 Schedule, "
                    "10 Risks & Mitigation, 11 Deliverables, 12 Approvals.",
        expected_output="Markdown test plan with 12 numbered sections.",
        agent=plan_writer, context=[t1],
    )
    t3 = Task(
        description="Write detailed test cases as a markdown table with columns: "
                    "ID, Title, Priority, Type, Preconditions, Steps, Test Data, Expected Result. "
                    "Cover positive, negative, boundary and edge cases for every acceptance criterion.",
        expected_output="Markdown table of test cases.",
        agent=case_writer, context=[t1, t2],
    )
    t4 = Task(
        description="Convert the highest-priority test cases into Playwright TypeScript scripts. "
                    "Use test.describe, page object style helpers, role/text locators and expect assertions. "
                    "Put code in fenced ```typescript blocks with a short note per file.",
        expected_output="Markdown containing Playwright test code.",
        agent=coder, context=[t1, t3],
    )

    Crew(
        agents=[analyst, plan_writer, case_writer, coder],
        tasks=[t1, t2, t3, t4],
        process=Process.sequential,
        verbose=False,
    ).kickoff()

    result = {
        "ticket": ticket_text,
        "test_plan.md": str(t2.output.raw),
        "test_cases.md": str(t3.output.raw),
        "playwright_tests.md": str(t4.output.raw),
    }
    if save:
        out = OUTPUT_DIR / ticket_id
        out.mkdir(parents=True, exist_ok=True)
        for fname in ("test_plan.md", "test_cases.md", "playwright_tests.md"):
            (out / fname).write_text(result[fname], encoding="utf-8")
        result["output_dir"] = str(out)
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ticket", required=True, help="Jira ticket ID, e.g. VWO-48")
    res = run_pipeline(ap.parse_args().ticket)
    print(f"Saved to {res['output_dir']}")
