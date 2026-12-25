# OpsPilot Architecture

## Overview

OpsPilot is an AI-assisted IT incident management system that helps support teams
investigate incidents and choose appropriate next steps. It combines a Streamlit
dashboard, a FastAPI service, a LangGraph workflow, Google Gemini, retrieval from
local troubleshooting documents, and SQLite storage.

The system is intended as a demonstration. It uses simulated diagnostic checks
and simulated ticket creation, so it does not connect to or change real
production infrastructure.

OpsPilot can classify an incident, calculate its priority, find relevant
troubleshooting guidance, run diagnostic checks, explain possible causes,
prepare recommended actions, and pause for a person's approval before creating
a ticket. It also keeps incident history and workflow status available to the
support team.

## Incident Processing Workflow

![OpsPilot Incident Processing Workflow](./opspilot-workflow.svg)

```mermaid
flowchart LR
    Start["Submit Incident"] --> Save["Save Incident"]
    Save --> Classify["Classify Incident"]
    Classify --> ReviewCheck{"Human Review Required?"}

    ReviewCheck -->|"Yes"| HumanReview["Early Human Review"]
    ReviewCheck -->|"No"| Retrieve["Retrieve Runbooks"]

    Retrieve --> DiagnoseTools["Run Diagnostics"]
    DiagnoseTools --> DiagnosticCheck{"Diagnostics Successful?"}

    DiagnosticCheck -->|"No"| EndError["End with Error"]
    DiagnosticCheck -->|"Yes"| Diagnosis["Prepare Diagnosis"]

    Diagnosis --> Response["Prepare Response"]
    Response --> Approval["Wait for Approval"]

    Approval --> ApprovalCheck{"Approved?"}
    ApprovalCheck -->|"Yes"| Ticket["Create Simulated Ticket"]
    ApprovalCheck -->|"No"| EndRejected["End Without Ticket"]

    HumanReview --> EndReview["End for Review"]
    Ticket --> EndComplete["Workflow Complete"]
```

## Main Components

The Streamlit dashboard is the main user interface. Support users enter incident
details, review the AI-generated findings, approve or reject recommendations,
and view incident reports and ticket history.

FastAPI provides the application interface used by the dashboard. It receives
incident requests, validates submitted data with Pydantic, starts workflows,
handles approval decisions, and returns saved incident information. The API
does not perform the investigation itself; it delegates the process to
LangGraph.

LangGraph coordinates the investigation from beginning to end. It moves work
between named steps, stores information in a shared workflow state, and decides
which step should run next. LangGraph also provides checkpoint storage so an
unfinished workflow can resume after a person has made a decision.

Google Gemini provides the AI-generated parts of the workflow. It suggests an
incident category, impact, and urgency, evaluates the incident and diagnostic
information to identify possible causes, and writes a recommended response.
These suggestions are presented as evidence-based assistance rather than as
confirmed conclusions.

The retrieval component searches a ChromaDB vector index containing embeddings
of troubleshooting documents. The source documents remain in
`data/knowledge_base/`. The index is not rebuilt automatically during incident
submission; it must be prepared or updated before it can provide new
troubleshooting content.

The diagnostic tools are simulations for demonstration purposes. They return
sample service status information and search a small set of historical incidents.
The historical incident search provides context, but it is not current evidence
about the affected service.

SQLite is used in two separate ways. `opspilot.db` contains application records
for incidents, classifications, diagnoses, approvals, and tickets.
`checkpoints.sqlite` contains LangGraph workflow state so that the system can
pause and later continue the same investigation.

## How an Incident Is Processed

A support user begins by submitting an incident from the dashboard. The request
includes a title, description, affected service, number of affected users,
reported-by information, and any other details defined by the incident form.
The dashboard sends this information to FastAPI.

FastAPI validates the request before starting an investigation. Pydantic checks
the required fields and value constraints, for example that the number of
affected users is at least one. A request that does not meet the requirements
is rejected and does not enter the workflow.

When the request is valid, LangGraph creates a workflow state for the incident.
The first step assigns an incident ID and saves the original incident details in
`opspilot.db`. The incident ID is also used to identify the same workflow when
the approval API is called later.

The workflow then sends the incident to the classification agent. Gemini reviews
the submitted information and suggests a category, impact level, and urgency
level. The application then applies deterministic priority rules to the impact
and urgency values. This is important because the final priority is calculated
by Python rules rather than being invented directly by the AI model.

After classification, LangGraph asks the supervisor whether the incident should
be investigated further or sent directly to human review. If human review is
required, the current workflow ends before runbook retrieval and diagnostics.
Otherwise, the investigation continues.

For incidents that continue automatically, the retrieval component searches the
existing ChromaDB index for troubleshooting documents related to the incident.
The most relevant text is added to the workflow state and used as context in the
later stages. Document retrieval does not determine a confirmed cause; it only
provides useful guidance and supporting information.

Next, the workflow runs the simulated diagnostics. It checks the reported
sample service status and looks for similar historical incidents. It combines
these results into a list of diagnostic evidence. If a diagnostic operation
fails, the workflow records an error and stops before diagnosis. Otherwise, it
passes the incident details, runbook material, and diagnostic results to Gemini.

The diagnosis agent uses the available evidence to describe possible causes.
Because the diagnosis is based on a language model and on simulated information,
it is not a confirmed root-cause determination. The system preserves this
distinction and presents the result as a set of possibilities that require
human judgment.

The response agent then prepares a recommended response for the support user.
This response summarizes the findings and suggests troubleshooting actions.
The user can review the response together with the classification and diagnosis
from the dashboard.

## Human Approval

OpsPilot is designed so that important ticket decisions remain with a person.
After the response is prepared, the workflow reaches a human approval step.
LangGraph creates an interrupt, pauses the workflow, and saves its current state
in `checkpoints.sqlite`.

The dashboard presents the incident, its classification, the diagnosis, and the
recommended response. The support user can approve or reject the recommendation.
The approval decision is sent to FastAPI through the incident approval endpoint.

FastAPI retrieves the paused workflow, verifies that the workflow belongs to the
requested incident, and confirms that the workflow is still awaiting approval.
It then resumes LangGraph with the person's decision.

If the decision is Approved, the workflow creates a simulated support ticket,
saves it in `opspilot.db`, and returns the ticket details. If the decision is
Rejected, the workflow ends without creating a ticket. Invalid approval values
are not accepted.

This approval mechanism prevents an AI-generated diagnosis or response from
automatically creating a ticket.

## Data Storage

The application database and workflow checkpoint database have different
responsibilities.

The application database stores business information. This includes incident
title and description, service and user information, classification results,
possible diagnoses, approval decisions, and simulated tickets. It also includes
the relationships needed to connect tickets and diagnoses to their incidents.
The database is initialized by FastAPI when the application starts.

The checkpoint database stores temporary workflow execution state. It allows
LangGraph to stop at the human approval step and resume from the same point
instead of restarting the entire incident analysis. Each active workflow is
identified by a thread ID.

ChromaDB stores the vector representation of troubleshooting documents and
supports semantic similarity searches. The original text documents are kept in
`data/knowledge_base/`. The vector index is kept separately in `vector_db/`.

These three storage areas serve separate purposes: the application database keeps
long-term incident records, the checkpoint database preserves active workflow
progress, and ChromaDB makes troubleshooting documents searchable.

## Code Organization

The implementation is divided into focused modules.

The Streamlit application is in `frontend/dashboard.py`. It contains the
incident form, workflow approval controls, navigation, incident history, ticket
history, and reporting views.

The FastAPI application is in `src/opspilot/api/`. This package defines the
application startup behavior, API routes, request models, and approval models.

The workflow implementation is in `src/opspilot/graph/`. It contains the shared
incident state, the LangGraph node connections, and the routing rules for
supervision, diagnostics, and approval. The workflow graph is compiled with
SQLite checkpoint storage.

The AI agents are in `src/opspilot/agents/`. These modules handle incident
classification, retrieval, diagnosis, response generation, and supervisor
decisions.

The RAG implementation is in `src/opspilot/rag/`. It loads troubleshooting
documents, splits them into smaller sections, creates embeddings, and searches
the vector database.

The `src/opspilot/tools/` directory contains simulated service checks, incident
searches, and ticket creation. These tools are intentionally isolated from real
IT infrastructure.

Database models and operations are in `src/opspilot/database/`. This package
defines the SQLAlchemy records and provides functions for saving and retrieving
incidents, diagnoses, approvals, and tickets.

## Safety and Limitations

OpsPilot should be used as a demonstration or support tool, not as an
authoritative incident-management system.

The diagnostic tools do not inspect real services or collect live production
data. The ticket tool does not create tickets in an external IT service
management platform. AI-generated diagnoses describe possible causes rather than
confirmed root causes, and all recommendations should be reviewed by a person.

The quality of runbook retrieval depends on the documents that have already been
indexed. OpsPilot does not automatically discover or embed new text documents
when a user submits an incident. Knowledge-base ingestion is a separate
maintenance step.

The supervisor and workflow routing also have the same AI and data limitations
as the rest of the system. Its decisions help guide processing but do not
replace human operational judgment.

## Summary

OpsPilot separates the system into a dashboard, an API, an AI workflow,
retrieval components, diagnostic tools, and persistent storage. Incoming
incidents pass through validation, saving, classification, conditional routing,
runbook retrieval, simulated diagnostics, diagnosis, response generation, and
human approval.

The architecture keeps these responsibilities distinct so that AI-generated
results can be reviewed, paused workflows can be resumed, and important actions
such as ticket creation remain under human control.
