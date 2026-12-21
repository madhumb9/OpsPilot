from langgraph.graph import StateGraph, START, END

from opspilot.graph.state import IncidentState

# from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver
from pathlib import Path
import sqlite3

from langgraph.types import Command


from opspilot.graph.nodes import (
    classify_incident_node,
    run_diagnostics_node,
    diagnosis_node,
    response_node,
    create_ticket_node,
    human_approval_node,
    save_incident_node,
)

from opspilot.graph.routing import route_supervisor,route_approval,route_after_diagnostics
from opspilot.agents.retrieval_agent import retrieval_agent


# Create the graph
builder = StateGraph(IncidentState)

# Add nodes
builder.add_node("save_incident",save_incident_node)
builder.add_node("classify", classify_incident_node)
builder.add_node("retrieval", retrieval_agent)
builder.add_node("diagnostics", run_diagnostics_node)
builder.add_node("diagnosis", diagnosis_node)
builder.add_node("response",response_node)
builder.add_node("create_ticket",create_ticket_node)
builder.add_node("human_approval",human_approval_node)

# Connect nodes
builder.add_edge(START, "save_incident")
builder.add_edge("save_incident","classify")
builder.add_conditional_edges("classify",
                              route_supervisor,
                              {
                                  "investigate":"retrieval",
                                  "human_review":END,
                              })
builder.add_edge("retrieval", "diagnostics")
# builder.add_edge("diagnostics", "diagnosis")
builder.add_conditional_edges("diagnostics",
                              route_after_diagnostics,
                              {
                                  "continue":"diagnosis",
                                  "failed":END
                              })
builder.add_edge("diagnosis", "response")
builder.add_edge("response","human_approval")
builder.add_conditional_edges("human_approval",
                              route_approval,
                              {
                                  "Approved":"create_ticket",
                                  "Rejected":END
                              }
                              )
builder.add_edge("create_ticket",END)

# memory=InMemorySaver()
# # Compile the graph
# app_graph = builder.compile(checkpointer=memory)

# # # # # Create persistent SQLite checkpoint storage
PROJECT_ROOT = Path(__file__).resolve().parents[3]
CHECKPOINT_DB = PROJECT_ROOT / "checkpoints.sqlite"

connection=sqlite3.connect(
    str(CHECKPOINT_DB),
    check_same_thread=False
)
checkpointer=SqliteSaver(connection)
checkpointer.setup()

#compile the graph
app_graph=builder.compile(checkpointer=checkpointer)



# Run sample workflow only when this file is executed directly
if __name__== "__main__":
    
    initial_state = {
    "incident": {
        "title": "VPN connection failure",
        "description": "Employees cannot connect to the company VPN.",
        "service": "Corporate VPN",
        "affected_users": 25,
        "reported_by": "Support Team",
    },
    "classification": {},
    "retrieved_documents": [],
    "diagnostic_results": [],
    "diagnosis": {},
    "final_response": {},
    "requires_human_review": False,
    "approval_status": "Pending",
    "ticket": {},
    "incident_id": "",
    "error": None,
}

    config={
        "configurable":{
            "thread_id":"incident-001"
        }
    }
    result = app_graph.invoke(initial_state,config=config)
    print("workflow paused for human approval")

    #simulate the human approval status
    approval_decision="Rejected"
    #resume the same workflow with human decision

    result=app_graph.invoke(
        Command(resume=approval_decision),
        config=config
        
    )
    print("final worlflow result:")

    print(result)

    
