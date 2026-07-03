import os
import json
import urllib.request
from typing import Dict, Any
from pathlib import Path

def get_api_key():
    try:
        env_path = Path(__file__).resolve().parent.parent.parent / ".env"
        with open(env_path, "r") as f:
            for line in f:
                if line.startswith("GOOGLE_API_KEY="):
                    return line.strip().split("=")[1].strip('"').strip("'")
    except:
        pass
    return os.getenv("GOOGLE_API_KEY")

def llm_evaluate_risk(qa_history: list, industry: str = "Business") -> dict:
    api_key = get_api_key()
    system_prompt = """
    You are an expert Cybersecurity Assessor. Your ONLY job is to output STRICTLY valid JSON.
    Do not include any conversational text or markdown blocks. Ensure all quotes within strings are properly escaped.
    Output EXACTLY this JSON structure:
    {
        "final_score": <number 0-100>,
        "classification": "<Low Risk|Medium Risk|High Risk|Critical Risk>",
        "detailed_analysis": "<Comprehensive HTML formatted text explaining the comparison to standards, specific gaps found, and why the scores were given. Ensure proper formatting using <p>, <br>, and <ul>/<li> tags for readability and spacing. ESCAPE ALL QUOTES.>",
        "components": {
            "vulnerability_risk": <number 0-70>,
            "personnel_risk": <number 0-30>,
            "control_gap": <number penalties>
        },
        "recommendations": [
            {"priority": "<Critical|High|Medium>", "text": "<Specific actionable advice>"}
        ]
    }
    """

    user_prompt = f"""
    Evaluate this company's IT footprint discovery based on their Q&A answers.
    Calculate a comprehensive, highly detailed, and accurate risk score by comparing their setup against generic assessment frameworks like NIST or CIS, as well as specific industry frameworks tailored to the {industry} industry. Explain the specific gaps identified and why certain scores were penalized.

    Q&A History:
    {json.dumps(qa_history, indent=2)}
    """
    
    models = ["gemini-2.5-flash", "gemini-2.5-pro", "gemini-2.5-flash-lite"]
    last_error_msg = ""
    
    for model in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        data = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"parts": [{"text": user_prompt}]}],
            "generationConfig": {
                "temperature": 0.2,
                "responseMimeType": "application/json"
            }
        }
        req = urllib.request.Request(url, data=json.dumps(data).encode("utf-8"), headers={"Content-Type": "application/json"})
        
        try:
            with urllib.request.urlopen(req, timeout=20) as response:
                result = json.loads(response.read().decode("utf-8"))
                text = result["candidates"][0]["content"]["parts"][0]["text"]
                import re
                match = re.search(r'\{.*\}', text, flags=re.DOTALL)
                if match:
                    text = match.group(0)
                return json.loads(text)
        except Exception as e:
            import traceback
            err_msg = ""
            if hasattr(e, 'read'):
                err_msg = f"HTTP Error Details: {e.read().decode('utf-8')}"
            else:
                err_msg = f"Internal Exception: {str(e)} | Trace: {traceback.format_exc()}"
            print(f"LLM Error Details for model {model}:", err_msg)
            last_error_msg = err_msg
            # Continue to next model in the list
            
    print("All models failed. Last Error:", last_error_msg)
    
    import random
    cyber_tips = [
        "Enable Multi-Factor Authentication (MFA) on all critical accounts to significantly reduce the risk of compromised passwords.",
        "Regularly update and patch all systems and software to close vulnerabilities before attackers can exploit them.",
        "Conduct regular phishing simulations and security awareness training for all employees.",
        "Maintain secure, offline backups of your most critical data to ensure quick recovery from ransomware attacks.",
        "Implement a principle of least privilege, ensuring users only have access to the data they need to do their jobs."
    ]
    random_tip = random.choice(cyber_tips)
    
    return {
        "final_score": 0,
        "classification": "Service Unavailable",
        "detailed_analysis": f"<p>Our AI evaluation service is currently experiencing high traffic and could not complete your personalized risk analysis at this moment.</p><br><p><strong>Security Tip of the Day:</strong><br>{random_tip}</p>",
        "components": {"vulnerability_risk": 0, "personnel_risk": 0, "control_gap": 0},
        "recommendations": [{"priority": "Medium", "text": "Please try submitting your assessment again later."}]
    }

class Workflow:
    def __init__(self):
        self.nodes = {}
        self.edges = {}
        self.entry_point = None
        
    def add_node(self, name: str, func):
        self.nodes[name] = func
        
    def add_edge(self, from_node: str, to_node: str):
        self.edges[from_node] = to_node
        
    def set_entry_point(self, node: str):
        self.entry_point = node

    def compile(self):
        return self
        
    def run(self, initial_state: Dict[str, Any]) -> Dict[str, Any]:
        state = initial_state
        current_node = self.entry_point
        while current_node:
            func = self.nodes[current_node]
            state = func(state)
            current_node = self.edges.get(current_node)
        return state

def intake_node(state: dict) -> dict:
    if 'custom_data' in state and state['custom_data']:
        state['qa_history'] = state['custom_data'].get('qa_history', [])
        state['industry'] = state['custom_data'].get('industry', 'Business')
    return state

def assessment_node(state: dict) -> dict:
    qa_history = state.get('qa_history', [])
    industry = state.get('industry', 'Business')
    risk_results = llm_evaluate_risk(qa_history, industry)
    
    state['risk_results'] = {
        "final_score": risk_results.get("final_score", 0),
        "classification": risk_results.get("classification", "Unknown"),
        "detailed_analysis": risk_results.get("detailed_analysis", "No detailed analysis provided."),
        "components": risk_results.get("components", {}),
    }
    state['recommendations'] = risk_results.get("recommendations", [])
    return state

workflow = Workflow()
workflow.add_node("intake", intake_node)
workflow.add_node("assessment", assessment_node)

workflow.add_edge("intake", "assessment")
workflow.set_entry_point("intake")

security_agent_workflow = workflow.compile()
