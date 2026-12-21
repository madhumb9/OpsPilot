# OpsPilot

OpsPilot is a small AI-powered IT support assistant. It helps support teams
review incidents, find useful troubleshooting information, and decide what to
do next.

## What it can do

- Collect incident details, such as the affected service and number of users.
- Suggest an incident category, impact, urgency, and priority.
- Search local troubleshooting runbooks for relevant information.
- Run simulated diagnostic checks and suggest next steps.
- Keep incident and ticket history in a dashboard.
- Pause for human approval before creating a simulated support ticket.
- Show simple reports about incidents by priority and service.

This project is a demonstration. Diagnostic checks and ticket creation are
simulated and do not change production systems.

## How it works

The Streamlit dashboard sends incident details to the FastAPI service. The
service runs an AI workflow that saves the incident, classifies it, looks up
relevant runbooks, runs diagnostics, and prepares a response. If approval is
needed, a person can approve or reject the proposed ticket from the dashboard.

Incident and ticket data are stored in SQLite. LangGraph also uses SQLite to
save workflow progress.

## Set up

You will need Python 3.12 or newer, [uv](https://docs.astral.sh/uv/), and a
Google AI API key.

1. Install the project dependencies:

   ```powershell
   uv sync
   ```

2. Create a `.env` file in the project folder and add your Google AI API key:

   ```text
   GOOGLE_API_KEY=your_api_key_here
   ```

   You can optionally choose a Gemini model. If you leave this out, OpsPilot
   uses `gemini-3.5-flash-lite`:

   ```text
   GEMINI_MODEL=gemini-3.5-flash-lite
   ```

   Keep your API key private and do not commit your `.env` file.

## Run OpsPilot

Start the API in one terminal:

```powershell
uv run uvicorn opspilot.api.main:app --reload
```

In a second terminal, start the dashboard:

```powershell
uv run streamlit run frontend/dashboard.py
```

Open the dashboard at <http://localhost:8501>. The API documentation is
available at <http://127.0.0.1:8000/docs>.

## Add troubleshooting guides

Place `.txt` runbooks in `data/knowledge_base/`. OpsPilot creates the folder if
it does not exist and loads text files from it, including files in
subdirectories.

## Technology Stack

- **Python** runs the application and its AI workflow.
- **Streamlit** provides the web dashboard.
- **FastAPI** receives incident details and connects the dashboard to the workflow.
- **LangGraph** manages the steps used to review an incident.
- **Google Gemini** helps classify incidents and prepare diagnoses and responses.
- **ChromaDB** and **Sentence Transformers** help find relevant runbooks.
- **SQLite** stores incidents, diagnoses, tickets, and workflow progress.
- **Pydantic** checks that submitted incident details are valid.
- **uv** installs and manages the project dependencies.

## Architecture

The dashboard sends an incident to the API. The API checks the submitted
details and passes them to a LangGraph workflow. The workflow saves the
incident, uses Gemini to classify it, and searches the runbooks for useful
information. It then runs simulated checks and prepares a diagnosis and
recommended actions.

If approval is needed, the workflow pauses so a person can review the incident.
An approved incident can create a simulated ticket. SQLite keeps the incident
and ticket records, while ChromaDB stores searchable runbook information.



## conceptual Diagram
```mermaid
flowchart TD
    User["Support team"] --> Dashboard["Streamlit dashboard"]
    Dashboard --> API["FastAPI service"]
    API --> Workflow["LangGraph workflow"]

    Workflow --> Save["Save incident"]
    Save --> SQLite[("SQLite database")]

    Workflow --> Classify["Classify incident with Gemini"]
    Classify -->|Needs investigation| Search["Search for relevant runbooks"]
    Classify -->|Needs human review| Review["Human review"]

    Runbooks["Local text runbooks"] --> Embeddings["Sentence Transformers"]
    Embeddings --> Chroma[("ChromaDB")]
    Chroma --> Search

    Search --> Checks["Run simulated checks"]
    Checks --> Analyze["Prepare diagnosis and recommendations with Gemini"]
    Analyze --> Review

    Review -->|Approved| Ticket["Create simulated ticket"]
    Review -->|Rejected| Stop["Workflow ends"]
    Ticket --> SQLite

    Analyze --> Results["Show analysis and history"]
    Results --> Dashboard
```

