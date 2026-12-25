# OpsPilot Testing Report

## Test Run Summary

| Item | Result |
|---|---|
| Test command | `pytest -q tests` |
| Result | **32 passed** |
| Failed tests | 0 |
| Skipped tests | 0 |
| Runtime | 104.01 seconds |
| Warnings | 1 deprecation warning |

The tests were run from the project root using the workspace Python environment.

## Areas Covered

The test suite includes checks for:

- **Incident request schemas:** valid and invalid incident fields, including
  title length and minimum affected-user count.
- **Priority rules:** the impact-and-urgency priority matrix and the security
  escalation override.
- **Supervisor routing:** early human-review routing, missing classification,
  and investigation routing.
- **Runbook retrieval:** construction of the search query and the returned
  workflow state shape.
- **Knowledge-base ingestion and chunking:** loading local runbooks, creating a
  missing knowledge-base directory, and preserving document content when
  splitting.
- **Diagnostics:** successful diagnostic results and the error path when a
  simulated diagnostic tool fails.
- **Ticket creation:** ticket creation after approval and prevention of ticket
  creation when approval is absent.
- **Ticket dates and database migration:** ticket date responses and backfilling
  creation timestamps in a legacy database.
- **Dashboard behavior:** form reset, affected-user submission, incident and
  ticket history expansion, incident detail display, and navigation.

## Warning

The test run completed successfully but emitted one `DeprecationWarning` from
`src/opspilot/rag/ingestion.py` for importing document loaders from
`langchain_community`. The warning says that `langchain-community` is being
sunset and recommends migration to standalone integration packages. It did not
cause any test failures.

## Scope and Limitations

The reported result describes the repository's current automated test suite; it
is not a coverage percentage. The suite exercises individual components and
dashboard behavior, but this run does not establish the behavior of a complete
live deployment using a real Gemini API key, real external services, or
production infrastructure. Diagnostic checks and ticket creation in OpsPilot
are simulated.

AI-generated classification, diagnosis, and response text can vary at runtime.
The deterministic priority rules, request validation, simulated diagnostic
behavior, and approval requirement have focused automated tests.

## Conclusion

All 32 discovered tests passed. No test failures were reported. The only
reported issue was the `langchain-community` deprecation warning noted above.