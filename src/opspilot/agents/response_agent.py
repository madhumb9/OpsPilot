from opspilot.api.schemas import ResponseResult
from opspilot.config import GEMINI_MODEL,GOOGLE_API_KEY
from langchain_google_genai import ChatGoogleGenerativeAI

llm=ChatGoogleGenerativeAI(
    model=GEMINI_MODEL,
    google_api_key=GOOGLE_API_KEY,
    temperature=0
)

structed_llm=llm.with_structured_output(ResponseResult)

def response_agent(state):
    
    incident=state["incident"]
    classification=state["classification"]
    diagnosis=state["diagnosis"]
    prompt = f"""
    You are an IT support response assistant.

    Generate a clear incident response using the information below.

    INCIDENT:
    {incident}

    CLASSIFICATION:
    {classification}

    DIAGNOSIS:
    {diagnosis}

    INSTRUCTIONS:

    1. Summarize the reported incident.
    2. Include the calculated priority.
    3. Explain the current service status using diagnostic evidence.
    4. Describe supported hypotheses without claiming an unconfirmed root cause.
    5. Provide practical recommended next steps.
    6. Write a clear and professional message for the incident reporter.
    7. Recommend escalation when the evidence or impact warrants it.

    IMPORTANT:

    - Do not invent diagnostic results.
    - Do not treat possible causes as confirmed root causes.
    - Historical incidents are not proof of the current problem.
    - Do not claim that the incident is resolved.
    - Do not recommend destructive production actions.

    Return the response using the required structured schema.
    """
    response=structed_llm.invoke(prompt)
    return {
        "final_response":response.model_dump(mode="json")
    }