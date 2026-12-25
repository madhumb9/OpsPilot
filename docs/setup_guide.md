# OpsPilot – Setup Guide

## 1. Project Overview

OpsPilot is an AI-assisted IT incident management system designed to help IT support teams analyze and manage incidents.

It uses AI, Retrieval-Augmented Generation (RAG), and LangGraph workflows to:

- Classify IT incidents.
- Assign incident priorities.
- Retrieve relevant troubleshooting guides.
- Perform simulated diagnostic checks.
- Generate possible causes based on diagnostic evidence.
- Prepare recommended responses.
- Request human approval before creating a simulated support ticket.

**Note:** OpsPilot performs simulated diagnostics and ticket creation. It does not modify real IT infrastructure.

## 2. Prerequisites

Install the following tools before running the project:

| Tool | Purpose |
|---|---|
| Python 3.11 or above | Application development |
| UV | Python package and environment management |
| Git | Version control |
| VS Code | Code editor |
| Google Gemini API Key | AI-powered incident analysis |

Verify the installations:

```powershell
python --version
uv --version
git --version
```

## 3. Clone the Repository

Open PowerShell or the VS Code terminal.

Clone the repository:

```powershell
git clone https://github.com/madhumb9/OpsPilot.git
```

Navigate into the project directory:

```powershell
cd OpsPilot
```

## 4. Install Dependencies

OpsPilot uses UV for Python dependency management.

Install the project dependencies:

```powershell
uv sync
```

UV automatically creates a virtual environment and installs the dependencies defined in the project configuration.

Run Python commands using:

```powershell
uv run
```

This ensures commands execute inside the project's managed environment.

## 5. Configure Environment Variables

The project requires environment variables for AI model configuration.

Create a `.env` file in the project root directory.

You can copy the example configuration:

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure the following:

```env
GOOGLE_API_KEY=your_google_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Replace `your_google_api_key` with your actual Google Gemini API key.

**Important:**
- Never upload your `.env` file to GitHub.
- Keep API keys private.
- Use `.env.example` to document the required configuration without exposing credentials.

## 6. Project Structure

```text
OpsPilot/
│
├── src/
│   └── opspilot/
│       ├── agents/
│       ├── api/
│       ├── database/
│       ├── graph/
│       ├── rag/
│       └── tools/
│
├── frontend/
│   └── dashboard.py
│
├── data/
│   └── knowledge_base/
│
├── tests/
│
├── docs/
│   ├── architecture.md
│   ├── SRS.md
│   ├── setup_guide.md
│   ├── sample_inputs_outputs.md
│   ├── opspilot_workflow.svg
│   ├── testing_report.md
│   └── images/
│       ├── dashboard.png
│
│
├── vector_db/
│
├── .env.example
├── .gitignore
├── pyproject.toml
├── uv.lock
└── README.md
```

## 7. Run the Application

Open the VS Code terminal from the project root.

### Start the application backend

```powershell
uv run python main.py
```

### Start the Streamlit dashboard

Open another terminal:

```powershell
uv run streamlit run frontend/dashboard.py
```

The dashboard will provide an interface for submitting incidents and reviewing their analysis.

Keep the backend and dashboard terminals running while using the application.

## 8. Database and Vector Storage

OpsPilot uses:

- SQLite for incident records, diagnoses, tickets, and workflow persistence.
- ChromaDB for storing and retrieving knowledge-base embeddings.
- Sentence Transformers for generating text embeddings.

The application uses its configured database and vector-storage initialization logic when running the relevant components.

The `vector_db/` directory stores the local vector database.

## 9. Run Tests

To execute the automated test suite:

```powershell
uv run pytest
```

To see detailed test results:

```powershell
uv run pytest -v
```

The tests help validate incident classification, priority assignment, workflow behavior, and other application functionality.

## 10. Troubleshooting

### Missing API key

Check whether the `.env` file exists in the project root and contains a valid Google API key.

### Dependency errors

Run:

```powershell
uv sync
```

### Backend connection errors

Make sure the backend is running and the dashboard is configured with the correct API URL.

### Vector database errors

Check the vector database configuration and ensure the application has permission to access its storage directory.

### Test failures

Run:

```powershell
uv run pytest -v
```

Review the error messages to identify the failing component.

## 11. Important Notes

- Use Python 3.11 or above.
- Use UV to manage dependencies.
- Configure your Google Gemini API key before using AI-powered features.
- Do not commit API keys or sensitive environment variables.
- Diagnostic operations and ticket creation are simulated.
- Human approval is required before the workflow creates a simulated ticket.

---

**OpsPilot – AI-Assisted IT Incident Management System**

Developed using Python, LangGraph, Gemini, FastAPI, Streamlit, RAG, SQLite, and ChromaDB.