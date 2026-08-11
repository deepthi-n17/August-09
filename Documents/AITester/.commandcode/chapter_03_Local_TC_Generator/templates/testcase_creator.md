# Test Case Template

Generate test cases using the following structure. Each test case must be traceable to the Jira ticket's summary, description, or acceptance criteria. Do not invent features, behaviors, or UI elements not mentioned in the ticket.

## Format

| Test ID | Description | Pre-conditions | Steps | Expected Result | Priority |

## Guidelines

- **Test ID:** Use format TC-001, TC-002, etc.
- **Description:** One-line summary of what the test verifies.
- **Pre-conditions:** Any setup or state required before the test runs.
- **Steps:** Numbered, actionable steps.
- **Expected Result:** What the system should do when the test passes.
- **Priority:** P0 (critical), P1 (high), P2 (medium), P3 (low).

Generate exactly 10 test cases covering:
- Happy path (valid inputs, expected behavior)
- Edge cases (boundaries, empty inputs, max lengths)
- Error cases (invalid inputs, permission failures, missing data)
- Integration points (APIs, third-party systems mentioned in the ticket)

If ticket lacks information for any field, state "Not specified" — do not guess.
