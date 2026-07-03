from typing import Dict, Any
import json
import re
import urllib.request
from app.agents.workflow import get_api_key

class PiiGuardrail:
    @staticmethod
    def sanitize(text: str, company_name: str = "") -> str:
        if not text: return text
        text = re.sub(r'[\w\.-]+@[\w\.-]+', '[EMAIL_REDACTED]', text)
        text = re.sub(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '[PHONE_REDACTED]', text)
        text = re.sub(r'\b\d{3}-\d{2}-\d{4}\b', '[SSN_REDACTED]', text)
        if company_name and company_name.lower() in text.lower():
            pattern = re.compile(re.escape(company_name), re.IGNORECASE)
            text = pattern.sub('[COMPANY_REDACTED]', text)
        return text

class QuestionnaireAgent:
    def generate_tailored_questions(self, company: str, industry: str, role: str) -> list:
        try:
            api_key = get_api_key()
            system_prompt = """
            You are a Cybersecurity Expert Assessment AI. Your ONLY job is to generate multiple-choice assessment questions.
            You MUST return STRICTLY valid JSON containing a list of objects. Do not include any conversational text, markdown blocks, or wrap the list in any other object.
            Each object must have exactly two keys:
            - "text": The question string (keep it conversational and clear).
            - "options": A list of exactly 4 multiple-choice string options that the user can click. KEEP THESE OPTIONS EXTREMELY SHORT (1-3 words maximum).
            
            Example format:
            [
                {
                    "text": "How do you track your IT asset inventory?",
                    "options": ["Fully Automated", "Manual Tracking", "Partial", "None"]
                }
            ]
            """
            
            user_prompt = f"""
            Generate 4 - 7 cybersecurity assessment questions tailored to a user whose role is '{role}' at '{company}' in the '{industry}' industry.
            The questions MUST cover these exact 4 areas to evaluate their risk score maturity:
            1. Asset Management: Ask how they track servers and workstations criticality. (Do NOT ask them to upload files, give them maturity options like "Automated tracking", "Manual spreadsheets", "No tracking").
            2. Personnel Security: Ask how they manage MFA, passwords, and phishing training.
            3. Vulnerability Management: Ask how they detect and patch CVEs.
            4. Security Controls: Ask about the presence of essential defenses like backups and antivirus.
            """
            
            models = ["gemini-2.5-flash", "gemini-2.5-pro", "gemini-2.5-flash-lite"]
            for model in models:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                data = {
                    "systemInstruction": {"parts": [{"text": system_prompt}]},
                    "contents": [{"parts": [{"text": user_prompt}] }],
                    "generationConfig": {
                        "temperature": 0.3,
                        "responseMimeType": "application/json"
                    }
                }
                try:
                    req = urllib.request.Request(url, data=json.dumps(data).encode("utf-8"), headers={"Content-Type": "application/json"})
                    with urllib.request.urlopen(req, timeout=10) as response:
                        result = json.loads(response.read().decode("utf-8"))
                        text = result["candidates"][0]["content"]["parts"][0]["text"]
                        match = re.search(r'\[.*\]', text, flags=re.DOTALL)
                        if match:
                            json_str = match.group(0)
                        else:
                            json_str = text
                        questions = json.loads(json_str)
                        if isinstance(questions, list) and len(questions) > 0:
                            # Ensure all questions have text and options
                            safe_questions = []
                            for q in questions:
                                safe_questions.append({
                                    "text": q.get("text", "Please provide data for this section."),
                                    "options": q.get("options", ["Yes", "No", "N/A", "Unknown"])
                                })
                            return safe_questions
                except Exception as e:
                    print(f"Failed to generate questions with {model}: {e}")
                    continue
        except Exception as e:
            print(f"Critical error in generate_tailored_questions: {e}")
            
        # Fallback if all models fail or critical error
        return [
            {
                "text": f"As a {role} at {company} in the {industry} industry, how large is your IT infrastructure (servers and employee devices)?",
                "options": ["1-10 devices", "11-50 devices", "50+ devices", "Cloud-only infrastructure"]
            },
            {
                "text": f"Considering the specific access control requirements in the {industry} sector, how do you handle Multi-Factor Authentication (MFA) for your core systems?",
                "options": ["Enforced for everyone", "Only for admins", "Not enforced", "Planning to implement"]
            }
        ]

    def process_message(self, message: str, state: Dict[str, Any]) -> Dict[str, Any]:
        current_step = state.get("step", "INIT")
        data = state.get("data", {})
        
        if current_step == "INIT":
            try:
                info = json.loads(message)
                company = info.get("company", "Your Company")
                industry = info.get("industry", "Business")
                role = info.get("role", "Professional")
                
                data["company"] = company
                data["industry"] = industry
                data["role"] = role
                data["questions"] = self.generate_tailored_questions(company, industry, role)
                data["qa_history"] = []
                
                q = data["questions"][0]
                return {"step": "Q0", "reply": q.get("text", "Question"), "options": q.get("options", []), "data": data}
            except Exception as e:
                import traceback
                print(f"Exception during INIT setup: {e}\n{traceback.format_exc()}")
                return {"step": "INIT", "reply": "System encountered an error generating questions. Please try again.", "data": {}}
                
        if current_step.startswith("Q"):
            q_idx = int(current_step[1:])
            
            safe_answer = PiiGuardrail.sanitize(message, data.get("company", ""))
            
            # Store the Q&A pair
            question_text = data["questions"][q_idx]["text"]
            data["qa_history"].append({"question": question_text, "answer": safe_answer})
            
            next_idx = q_idx + 1
            if next_idx < len(data["questions"]):
                q = data["questions"][next_idx]
                return {"step": f"Q{next_idx}", "reply": q.get("text", "Question"), "options": q.get("options", []), "data": data}
            else:
                review_html = "Before we proceed, please review your sanitized answers:<br><br>"
                for i, qa in enumerate(data["qa_history"]):
                    review_html += f"<strong>Q: {qa['question']}</strong><br>A: {qa['answer']}<br><br>"
                review_html += "Are you ready to submit these for final AI Evaluation?"
                
                return {
                    "step": "REVIEW", 
                    "reply": review_html, 
                    "options": ["Submit for Evaluation", "Restart Assessment"],
                    "data": data
                }
                
        if current_step == "REVIEW":
            if message == "Submit for Evaluation":
                return {
                    "step": "COMPLETE", 
                    "reply": "Thank you! Sending your footprint to the AI Evaluation Agent. Calculating detailed dynamic metrics and recommendations...", 
                    "data": {"qa_history": data["qa_history"], "industry": data.get("industry", "Business")}
                }
            else:
                return {"step": "INIT", "reply": "Assessment restarted. Refreshing the page...", "data": {}}
                
        return {"step": "COMPLETE", "reply": "Assessment is already complete.", "data": data}
