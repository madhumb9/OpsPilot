from opspilot.api.schemas import Impact, Urgency, Priority,IncidentRequest,ClassificationResult,ClassificationSuggestion
from langchain_google_genai import ChatGoogleGenerativeAI
from opspilot.config import GEMINI_MODEL,GOOGLE_API_KEY

#1.initilaize Gemini

llm=ChatGoogleGenerativeAI(
    model=GEMINI_MODEL,
    google_api_key=GOOGLE_API_KEY,
    temperature=0
)

structured_llm=llm.with_structured_output(ClassificationSuggestion)



def calculate_priority(
    impact:Impact,
    urgency:Urgency,
    active_security_suspicion:bool=False
) -> Priority:
    if active_security_suspicion:
        return Priority.P1
    
    #normal priority matrix
    priority_matrix={
        Impact.HIGH:{
            Urgency.HIGH:Priority.P1,
            Urgency.MEDIUM:Priority.P2,
            Urgency.LOW:Priority.P2,
        },
        Impact.MEDIUM:{
            Urgency.HIGH:Priority.P2,
            Urgency.MEDIUM:Priority.P3,
            Urgency.LOW:Priority.P3,
        },
        Impact.LOW:{
            Urgency.HIGH:Priority.P3,
            Urgency.MEDIUM:Priority.P3,
            Urgency.LOW:Priority.P4,
        },
    }
    return priority_matrix[impact][urgency]

# classify an incident using Gemini

def classify_incident(incident:IncidentRequest,
                     active_security_suspecion:bool=False):
    prompt=f"""
    You are an IT incident classification assistant.

    Analyze the incident information below.
    Incident Title:{incident.title}
    Description: {incident.description}
    Affected service: {incident.service}
    Affected users: {incident.affected_users}
    Reported by: {incident.reported_by}
    Clasify the incident using these rules:

    1. Select one appropriate incident category.
    2. Suggest a meaningful subcategory.
    3. Estimate business impact as High, Medium, or Low.
    4. Estimate urgency as High, Medium, or Low.
    5. Suggest a priority from P1 to P4.
    6. Explain your reasoning using the supplied incident facts.

    Do not invent additional affected users or diagnostic results.
    Do not claim that a root cause has been confirmed.
    Treat your priority as a suggestion, not the official priority.
    """
# structured suggestion from gemini
    suggestion=structured_llm.invoke(prompt)
# Python calculates the official priority
    official_priority=calculate_priority(
        impact=suggestion.impact,
        urgency=suggestion.urgency,
        active_security_suspicion=active_security_suspecion
    )
    # Check whether Gemini and Python disagree
    disagreement = (
        suggestion.suggested_priority is not None
        and suggestion.suggested_priority != official_priority)
# Combine AI suggestion and Python decision
    result = ClassificationResult(
        **suggestion.model_dump(),
        calculated_priority=official_priority,
        priority_disagreement=disagreement,
    )

    return result
    

    