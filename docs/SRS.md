# OpsPilot - Software Requirements Specification

**Version:** 1.0  
**Project:** OpsPilot

## 1. Purpose

OpsPilot is an AI-assisted tool for IT support teams. It helps staff record an
IT problem, find useful troubleshooting guides, review possible causes, and
decide what to do next.

OpsPilot supports people; it does not replace their judgement or make changes
to real company systems.

## 2. The Problem It Solves

When an IT problem is reported, support staff may need to search documents,
check the affected service, decide how urgent the problem is, and write down
their findings. Doing these steps manually can take time.

OpsPilot brings these steps together in one dashboard and provides suggestions
that a support person can review.

## 3. Who Uses OpsPilot

- **Support staff** submit incidents and review investigation results.
- **Team leads** review incidents and approve or reject proposed tickets.
- **Developers or administrators** set up the application and maintain its
  runbooks and configuration.

## 4. Project Scope

### Included

- Submit and validate incident details.
- Suggest an incident category, impact, urgency, and priority.
- Search local troubleshooting guides for relevant information.
- Run simulated service checks and look up similar incidents.
- Show a possible diagnosis and recommended next steps.
- Review incident details, incident history, ticket history, and basic reports.
- Require approval before creating a simulated support ticket.
- Save incident and ticket information locally.

### Not included

- Connecting to or changing production systems.
- Repairing real networks, servers, or user accounts.
- Creating tickets in an external ticketing system.
- Automatically fixing incidents without human review.

All diagnostic checks and ticket creation in this version are simulated.

## 5. Functional Requirements

### FR-1: Submit an incident

The user must be able to enter:

- A short title and description of the problem.
- The affected service.
- The number of affected users. This must be at least 1.
- The name or team that reported the problem.

### FR-2: Check incident information

The system must check that required information is present and valid before
starting the investigation. It must not accept zero affected users.

### FR-3: Classify the incident

The system must use AI to suggest an incident category, impact, urgency, and
priority. Python rules calculate the official priority from impact and urgency.
The dashboard must show the results.

### FR-4: Find troubleshooting information

The system must search text runbooks in the local knowledge base and use
relevant information during the investigation.

### FR-5: Run safe checks

The system must be able to show simulated service status and useful context
from similar incidents. These checks must not connect to or change production
systems.

### FR-6: Show findings and recommendations

The system must show the incident description, available classification
details, possible causes, and recommended next steps. It must not describe a
possible cause as confirmed unless there is enough evidence.

### FR-7: Review proposed tickets

When a ticket needs approval, a person must be able to approve or reject it.
The system must create a simulated ticket only after approval.

### FR-8: View history and reports

Users must be able to view incident and ticket history. Selecting an incident
must show its details in the Incident Analysis panel. The dashboard must show
basic incident counts by priority and service.

### FR-9: Save records

The system must save incident, diagnosis, approval, and ticket records so they
remain available after the application restarts.

## 6. Main Workflow

1. A support person enters an incident in the dashboard.
2. The API checks the incident details and saves the incident.
3. AI suggests a classification, and Python calculates the official priority.
4. OpsPilot searches local runbooks and runs simulated checks when needed.
5. AI prepares possible causes and recommended next steps.
6. A person reviews and approves or rejects a proposed ticket when approval
   is required.
7. The dashboard shows the results and keeps the incident in its history.

## 7. Non-Functional Requirements

- **Easy to use:** The dashboard should be understandable to support staff.
- **Safe:** The application must not make changes to production systems.
- **Secure:** API keys must be kept in environment variables and must not be
  committed to the project repository.
- **Reliable:** Invalid information and errors should be reported clearly.
- **Maintainable:** The API, dashboard, workflow, and search features should
  remain separated into understandable parts.
- **Persistent:** Incident and ticket records should be stored locally.

## 8. Technology Used

| Technology | What it does in OpsPilot |
|---|---|
| Python | Runs the application and its workflow |
| Streamlit | Displays the dashboard |
| FastAPI | Receives requests from the dashboard |
| LangGraph | Runs the incident investigation steps |
| Google Gemini | Suggests classifications, diagnoses, and responses |
| Sentence Transformers and ChromaDB | Help search troubleshooting guides |
| SQLite | Stores incidents, approvals, tickets, and workflow progress |
| Pydantic | Checks that incident information is valid |
| uv | Installs and manages project packages |

## 9. Setup Requirements

- Python 3.12 or newer.
- `uv` to install the project packages.
- A Google AI API key to use Gemini.
- Internet access when sending requests to Gemini.
- Troubleshooting guides saved as `.txt` files in
  `data/knowledge_base/`.

## 10. Simple Glossary

- **Incident:** A reported IT problem.
- **Runbook:** A guide with troubleshooting steps.
- **AI suggestion:** A recommendation that a person should review.
- **Simulated:** An example action or result that does not affect a real
  production system.
- **Workflow:** The ordered steps OpsPilot follows to review an incident.

## 11. When the Project Is Working

The main goal is met when a support person can submit an incident, see useful
classification and investigation results, review incident history, and approve
or reject a simulated ticket without changing a real IT system.
