from app.agents.chat_agent import QuestionnaireAgent
agent = QuestionnaireAgent()
res = agent.process_message('{"company": "Google", "industry": "Tech", "role": "Engineer"}', {"step": "INIT"})
print(res)
