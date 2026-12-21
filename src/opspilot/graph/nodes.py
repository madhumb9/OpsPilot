from opspilot.api.schemas import IncidentRequest
from opspilot.agents.classifier import classify_incident
from opspilot.graph.state import IncidentState
from opspilot.tools.incident_search import search_similar_incidents
from opspilot.tools.service_status import check_service_status
from opspilot.agents.diagnosis_agent import diagnosis_agent
from opspilot.agents.response_agent import response_agent
from opspilot.tools.ticket_tools import create_simulated_ticket
from langgraph.types import interrupt
from opspilot.database.repository import save_incident,save_classification,save_diagnosis,save_approval,save_ticket

def classify_incident_node(state:IncidentState):
    #read original information from incident state
    incident_data=state['incident']
    
    #convert the dictionary into  validated pydantic values
    incident=IncidentRequest(**incident_data)
    
    #call the Gemini Classifier
    classification=classify_incident(incident)
    
    classification_data=classification.model_dump(mode="json")
    save_classification(
        state["incident_id"],classification_data,
    )
    
    #return the classification result to updated state
    return {
        "classification":classification_data
    }
    
    
def run_diagnostics_node(state:IncidentState):
    
    
    try:
        #read the original  incident information
        incident=state['incident']
        
        #extract the effected service
        service_name=incident["service"]
        
        #1.check the simulated service status
        service_result=check_service_status(service_name)
        
        #2.search for historical incidents
        historical_incidents=search_similar_incidents(
            service_name,
            limit=3
        )
        
        #collect both result
        diagnostic_result=[
            {
                "check":"service_status",
                "result":service_result,
            },
            {
                "check":"historical_incidents",
                "result":historical_incidents,
                "note":"Historical context only, not current diagnostic evidence."
            },
        ]
        return {
            "diagnostic_results":diagnostic_result,
            "error":None
        }
    except Exception as exc:
        return {
            "diagnostic_results":[],
            "error":f"Diagnostics failed: {exc}",
        }
    
def diagnosis_node(state:IncidentState):
    
    #call the gemini daignosis agent
    diagnosis_result=diagnosis_agent(state)
    
    save_diagnosis(
        state["incident_id"],
        diagnosis_result["diagnosis"],
    )
    
    # return diagnosis result to langgaraph state
    return diagnosis_result
     
def response_node(state:IncidentState):
    response_result=response_agent(state)
    return response_result


def create_ticket_node(state:IncidentState):
    
    ticket=create_simulated_ticket(
        incident=state["incident"],
        classification=state["classification"],
        approval_status=state["approval_status"]
    )
    save_ticket(state["incident_id"],ticket)
    return {
        "ticket":ticket
    }
    
def human_approval_node(state:IncidentState):
    
    decision=interrupt({
        "message":"please review the incident before ticket creation.",
        "incident":state["incident"],
        "classification":state["classification"],
        "diagnosis":state["diagnosis"],
        "final_response":state["final_response"]
    })
    #validate human approval
    if decision not in ["Approved","Rejected"]:
        raise ValueError("invalid Human Aprroval.")
    save_approval(state["incident_id"],decision,)
    return {
        "approval_status":decision
    }
    
    
def save_incident_node(state:IncidentState):
    incident_id=save_incident(state["incident"])
    
    return {
        "incident_id":incident_id
    }
    





    