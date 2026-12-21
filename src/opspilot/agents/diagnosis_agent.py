from langchain_google_genai import ChatGoogleGenerativeAI
from opspilot.config import GEMINI_MODEL,GOOGLE_API_KEY
from opspilot.api.schemas import DiagnosisResult

llm=ChatGoogleGenerativeAI(
    model=GEMINI_MODEL,
    google_api_key=GOOGLE_API_KEY,
    temperature=0
)

structured_llm=llm.with_structured_output(DiagnosisResult)

def diagnosis_agent(state):
    incident=state["incident"]
    
    retrieved_documents=state["retrieved_documents"]
    
    diagnostic_results=state["diagnostic_results"]
    prompt = f"""
    You are an IT incident diagnosis assistant.

    Analyze the incident using the supplied information.

    INCIDENT:
    {incident}

    RETRIEVED TECHNICAL DOCUMENTS:
    {retrieved_documents}

    ACTUAL DIAGNOSTIC RESULTS:
    {diagnostic_results}

   RULES:

    1. Treat possible causes in runbooks as hypotheses,
    not confirmed facts.

    2. Use actual diagnostic results as observations.

    3. Only mark a hypothesis as supported when the
    diagnostic evidence directly supports it.

    4. Describe evidence precisely.
    For example, "Degraded" does not mean "Unavailable".

    5. If the service status is Degraded, you may say
    that service degradation is a supported hypothesis.
    Do not claim the service is unavailable.

    6. Historical incidents provide reference context only.
    They are not proof of the current incident's cause.

    7. Do not invent diagnostic results or observations.

    8. Do not claim a root cause is confirmed without
    sufficient diagnostic evidence.

    9. Clearly identify unknown information.

    10. Recommend safe next investigation steps.

    11. Do not recommend destructive production actions.

    12. In the summary, distinguish observed conditions
    from suspected causes.
    13. Only mark a hypothesis as ruled out when diagnostic
    evidence directly disproves it.

    14. Do not infer that a condition is ruled out merely
        because another condition is observed.

    15. Clearly distinguish reported incident facts from
        observations returned by diagnostic tools.

    16. Do not describe reported information as a tool
        observation.
    """
    diagnosis=structured_llm.invoke(prompt)
    
    return {
        "diagnosis":diagnosis.model_dump(mode="json")
    }