# OpsPilot Sample Inputs and Outputs

## 1. VPN Incident

This example shows a valid incident submitted for investigation.

### Incident Input

Send the following request to `POST /incidents`:

```json
{
  "title": "VPN connection failure",
  "description": "Employees cannot connect to the company VPN and cannot access internal applications.",
  "service": "Corporate VPN",
  "affected_users": 25,
  "reported_by": "Support Team"
}
```

### Expected Workflow Result

The API creates a new incident ID and workflow thread ID. The result is paused
for human approval when the workflow reaches the approval step.

```json
{
  "message": "Incident workflow started",
  "incident_id": "INC-A1B2C3D4",
  "thread_id": "c3d82b1d-9a64-4f0d-b43e-50de6e6a91b8",
  "status": "awaiting_approval",
  "classification": {
    "category": "Network",
    "subcategory": "VPN connectivity",
    "impact": "High",
    "urgency": "High",
    "suggested_priority": "P1",
    "reason": "Multiple employees cannot access the VPN and internal applications.",
    "calculated_priority": "P1",
    "priority_disagreement": false
  },
  "diagnosis": {
    "summary": "The reported VPN failures coincide with simulated service degradation, but the exact root cause is unknown.",
    "possible_causes": [
      "VPN service degradation",
      "Network connectivity problem"
    ],
    "supported_hypotheses": [
      "VPN service degradation"
    ],
    "ruled_out_hypotheses": [],
    "observations": [
      "The simulated VPN service status is Degraded.",
      "The simulated status response indicates slow response."
    ],
    "unknowns": [
      "The affected VPN gateway",
      "Authentication or network logs",
      "Whether all locations are affected"
    ],
    "evidence": [
      "The simulated service-status tool reports Degraded.",
      "Twenty-five users reported VPN connection failures."
    ],
    "recommended_next_steps": [
      "Review current VPN gateway logs.",
      "Check network latency and connectivity.",
      "Identify whether the issue affects a specific location or user group."
    ],
    "root_cause_confirmed": false
  },
  "final_response": {
    "incident_summary": "Employees cannot connect to the corporate VPN and access internal applications.",
    "priority": "P1",
    "current_status": "The simulated VPN service status is Degraded.",
    "likely_cause": "Possible VPN service degradation or network connectivity problems.",
    "recommended_actions": [
      "Review VPN gateway health and logs.",
      "Check the affected network paths.",
      "Confirm whether the problem is isolated to specific locations."
    ],
    "user_message": "We are investigating VPN connection failures affecting 25 users. The service is currently degraded, and the support team is reviewing gateway and network evidence.",
    "requires_escalation": true
  }
}
```

Note: The incident ID and ticket ID are generated at runtime. Classification,
diagnosis, and response text may vary because Gemini produces those fields.

## 2. Approve the VPN Incident

Send the approval result using the incident ID and thread ID returned by the
create-incident request.

```json
{
  "thread_id": "c3d82b1d-9a64-4f0d-b43e-50de6e6a91b8",
  "decision": "Approved"
}
```

Call:

```text
POST /approvals/INC-A1B2C3D4
```

### Approval Output

```json
{
  "message": "Approval processed successfully",
  "incident_id": "INC-A1B2C3D4",
  "approval_status": "Approved",
  "ticket": {
    "ticket_id": "TKT-74A91BC2",
    "title": "VPN connection failure",
    "description": "Employees cannot connect to the company VPN and cannot access internal applications.",
    "service": "Corporate VPN",
    "category": "Network",
    "priority": "P1",
    "status": "Open",
    "created_by": "OpsPilot",
    "simulated": true
  }
}
```

## 3. Reject an Incident

The same approval endpoint can reject ticket creation:

```json
{
  "thread_id": "c3d82b1d-9a64-4f0d-b43e-50de6e6a91b8",
  "decision": "Rejected"
}
```

Example output:

```json
{
  "message": "Approval processed successfully",
  "incident_id": "INC-A1B2C3D4",
  "approval_status": "Rejected",
  "ticket": {}
}
```

## 4. Corporate Email Incident

This example demonstrates a service with an operational simulated status.

### Incident Input

```json
{
  "title": "Users cannot log in",
  "description": "Several employees cannot access their corporate email accounts.",
  "service": "Corporate Email",
  "affected_users": 8,
  "reported_by": "IT Help Desk"
}
```

### Simulated Diagnostic Result

```json
[
  {
    "check": "service_status",
    "result": {
      "service": "Corporate Email",
      "status": "Operational",
      "observation": "The simulated email service is operating normally.",
      "source": "Simulated service-status tool",
      "simulated": true
    }
  },
  {
    "check": "historical_incidents",
    "result": [
      {
        "incident_id": "INC002",
        "title": "Email login failure",
        "category": "Authentication",
        "service": "Corporate Email",
        "symptom": "Users could not log in to corporate email.",
        "resolution": "Authentication settings were corrected."
      }
    ],
    "note": "Historical context only, not current diagnostic evidence."
  }
]
```

The classification and diagnosis may classify this as an authentication incident,
but the exact result depends on Gemini and the evidence available to it.

## 5. Incident Report Output

Retrieve an incident and its saved information using:

```text
GET /incidents/INC-A1B2C3D4/report
```

Example output:

```json
{
  "incident_id": "INC-A1B2C3D4",
  "title": "VPN connection failure",
  "description": "Employees cannot connect to the company VPN and cannot access internal applications.",
  "service": "Corporate VPN",
  "affected_users": 25,
  "category": "Network",
  "priority": "P1",
  "diagnosis": {
    "summary": "The reported VPN failures coincide with simulated service degradation.",
    "possible_causes": [
      "VPN service degradation",
      "Network connectivity problem"
    ],
    "supported_hypotheses": [
      "VPN service degradation"
    ],
    "ruled_out_hypotheses": [],
    "observations": [
      "The simulated VPN service status is Degraded."
    ],
    "unknowns": [
      "The exact root cause"
    ],
    "evidence": [
      "The simulated VPN service is responding slowly."
    ],
    "recommended_next_steps": [
      "Review VPN gateway logs."
    ],
    "root_cause_confirmed": false
  },
  "approval_status": "Approved",
  "ticket": {
    "ticket_id": "TKT-74A91BC2",
    "priority": "P1",
    "status": "Open",
    "simulated": true,
    "created_at": "2026-12-25T14:32:00Z"
  }
}
```

## 6. Invalid Input Example

The title must contain at least five characters and the affected-user count
must be at least one.

```json
{
  "title": "VPN",
  "description": "Users cannot connect.",
  "service": "VPN",
  "affected_users": 0,
  "reported_by": "IT"
}
```

Pydantic rejects this request before the LangGraph workflow starts.

Example validation output:

```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": [
        "body",
        "title"
      ],
      "msg": "String should have at least 5 characters",
      "input": "VPN"
    },
    {
      "type": "greater_than_equal",
      "loc": [
        "body",
        "affected_users"
      ],
      "msg": "Input should be greater than or equal to 1",
      "input": 0
    }
  ]
}
```