from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, Dict, Any
import json
from app.agents.workflow import security_agent_workflow
from app.agents.chat_agent import QuestionnaireAgent

router = APIRouter()

class AnalysisRequest(BaseModel):
    human_feedback: Optional[str] = None
    custom_data: Optional[Dict[str, Any]] = None

class ChatRequest(BaseModel):
    message: str
    session_state: Dict[str, Any] = {}

@router.post("/chat")
async def chat_interaction(request: ChatRequest):
    """
    Handles conversational flow or raw JSON input to build the system footprint.
    """
    try:
        parsed_json = json.loads(request.message)
        if "assets" in parsed_json and "users" in parsed_json:
            return {
                "reply": "I have successfully processed your JSON footprint. Calculating risk score...",
                "step": "COMPLETE",
                "data": parsed_json
            }
    except json.JSONDecodeError:
        pass
        
    agent = QuestionnaireAgent()
    response = agent.process_message(request.message, request.session_state)
    return response

@router.post("/analyze")
async def run_analysis(request: AnalysisRequest):
    """
    Triggers the ADK Multi-Agent Workflow to assess the current security data.
    """
    initial_state = {}
    if request.human_feedback:
        initial_state['human_feedback'] = request.human_feedback
    if request.custom_data:
        initial_state['custom_data'] = request.custom_data
        
    final_state = security_agent_workflow.run(initial_state)
    
    return {
        "status": "success",
        "risk_results": final_state.get("risk_results"),
        "recommendations": final_state.get("recommendations")
    }
