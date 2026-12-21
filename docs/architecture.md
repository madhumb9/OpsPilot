# OpsPilot Architecture

## What this document explains

This document describes how the main parts of OpsPilot work together. It is
written for developers who are new to the project.

OpsPilot helps a support person review an IT incident. It can suggest a
classification, search troubleshooting guides, run simulated checks, and
prepare recommendations. It does not change real IT systems.

## Main parts

| Part | What it does |
|---|---|
| Streamlit dashboard | Lets users submit incidents and view results, history, and reports. |
| FastAPI service | Receives dashboard requests, validates incident details, and starts or resumes workflows. |
| LangGraph workflow | Runs the incident-processing steps and keeps track of workflow progress. |
| Gemini | Suggests incident classifications, diagnoses, and responses. |
| Runbook search | Finds useful text from the local troubleshooting knowledge base. |
| Simulated tools | Return sample service status and similar-incident information. |
| SQLite | Stores incidents, diagnoses, approvals, and tickets. |
| ChromaDB | Stores searchable runbook information. |

## How an incident moves through OpsPilot

The diagram below follows the workflow currently defined in the code.

```mermaid
flowchart TD
    User["Support person"] --> Dashboard["Streamlit dashboard"]
    Dashboard --> API["FastAPI API"]
    API --> Validate["Validate incident with Pydantic"]
    Validate --> Workflow["Start LangGraph workflow"]

    Workflow --> Save["Save incident"]
    Save --> Database[("opspilot.db")]
    Workflow --> Classify["Gemini suggests classification"]
    Classify --> Priority["Python calculates official priority"]
    Priority --> Supervisor{"requires_human_review set?"}

    Supervisor -->|Yes| EarlyEnd["This route ends the current workflow"]
    Supervisor -->|No| Retrieve["Search ChromaDB for runbooks"]
    Runbooks["Local .txt runbooks"] --> Chroma[("ChromaDB vector store")]
    Chroma --> Retrieve

    Retrieve --> Diagnostics["Run simulated checks and find similar incidents"]
    Diagnostics --> HasError{"Did diagnostics fail?"}
    HasError -->|Yes| ErrorEnd["Workflow ends with an error"]
    HasError -->|No| Diagnosis["Gemini prepares diagnosis"]
    Diagnosis --> Response["Gemini prepares response and actions"]
    Response --> Pause["Workflow pauses for human approval"]
    Pause --> Dashboard

    Dashboard -->|Approve or reject| ApprovalAPI["FastAPI approval endpoint"]
    ApprovalAPI --> Resume["Resume LangGraph workflow"]
    Resume -->|Approved| Ticket["Create simulated ticket"]
    Resume -->|Rejected| RejectEnd["Workflow ends without a ticket"]
    Ticket --> Database
    Resume --> Checkpoint[("checkpoints.sqlite")]
    Pause --> Checkpoint
    Response --> Result["API returns analysis to dashboard"]
    Result --> Dashboard
```

## Workflow steps

1. A support person fills in the incident form in the dashboard.
2. FastAPI checks the information. For example, the number of affected users
   must be at least one.
3. LangGraph starts the workflow and saves the incident in `opspilot.db`.
4. Gemini suggests a category, impact, and urgency. Python rules calculate
   the official priority from impact and urgency.
5. The supervisor checks whether `requires_human_review` is set. If it is
   set, the current graph ends on that route. Otherwise, the investigation
   continues.
6. The retrieval agent searches ChromaDB for runbooks related to the incident.
7. Simulated tools check sample service status and look up similar incidents.
   If a diagnostic error occurs, the workflow ends with an error.
8. If the checks complete, Gemini prepares a diagnosis and response with
   recommended actions.
9. The workflow pauses for a human decision. The dashboard sends an approval
   or rejection to FastAPI, which resumes the saved workflow.
10. If approved, OpsPilot creates a simulated ticket and saves it. If
    rejected, no ticket is created.
11. The dashboard shows the incident analysis and keeps the incident and
    ticket history available.

## Where information is stored

- **`opspilot.db`** stores incident, diagnosis, approval, and ticket records.
- **`checkpoints.sqlite`** stores LangGraph progress so an approval request
  can resume the same workflow.
- **`vector_db/`** stores the ChromaDB runbook search index.
- **`data/knowledge_base/`** contains local `.txt` troubleshooting guides.

The workflow searches the existing ChromaDB index. The project has a helper
for building the index from runbooks, but the LangGraph workflow does not
build or refresh that index when an incident is submitted.

## Code map

| Location | Responsibility |
|---|---|
| `frontend/dashboard.py` | Dashboard forms, navigation, history, and reports. |
| `src/opspilot/api/` | FastAPI application and request routes. |
| `src/opspilot/graph/` | LangGraph workflow, steps, and routing rules. |
| `src/opspilot/agents/` | Gemini classification, retrieval, diagnosis, and response agents. |
| `src/opspilot/rag/` | Runbook loading, splitting, embeddings, and search. |
| `src/opspilot/tools/` | Simulated service checks and ticket-related tools. |
| `src/opspilot/database/` | SQLite models and database operations. |

## Important safety notes

- Service checks and ticket creation are simulated.
- OpsPilot does not connect to or change production systems.
- AI diagnoses are suggestions; they are not guaranteed root causes.
- A simulated ticket is created only after the workflow receives approval.
