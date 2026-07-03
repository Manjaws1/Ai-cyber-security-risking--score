# AI Cyber Security Risk Scoring System

An AI-driven, multi-vector security assessment platform designed for the **Kaggle AI Agent Capstone**. This system bridges the gap between raw technical vulnerabilities and organizational risk by combining a deterministic security assessment engine with advanced AI-driven contextual evaluation and recommendation workflows using Google Gemini.

---

## 🛡️ Executive Summary & Core Concept

Small and Medium-sized Enterprises (SMEs) face increasing cybersecurity threats but often lack the budgets and expertise of large corporations. Standard enterprise frameworks (e.g., NIST CSF, ISO 27001) are too complex, and standard vulnerability scanners produce technical reports (e.g., millions of CVSS scores) that cause alert fatigue.

This platform implements the lightweight, interpretable security risk assessment framework detailed in the [Research Paper](file:///home/l2euser/Manjaws/kaggle-capstone/Cyber_Security_Risk_Scoring_Research_Paper.md). It ingests structural IT footprint data, user profiles, and active CVE records, processes them through a multi-vector math engine, and leverages Gemini models via a multi-agent workflow to output normalized metrics and a prioritized security remediation roadmap.

---

## 🏗️ System Architecture

The application is structured into discrete layers to separate mathematical evaluations, LLM operations, API endpoints, and user interfaces.

```mermaid
graph TD
    User([User / IT Admin]) -->|Interactive Web UI| UI[HTML/CSS/JS Client]
    UI -->|API Requests| FastAPI[FastAPI Backend - app/main.py]
    FastAPI -->|REST Routes| API[Routes - app/api/routes.py]
    
    subgraph Multi-Agent Workspace
        API -->|1. Chat/Upload| ChatAgent[QuestionnaireAgent - app/agents/chat_agent.py]
        ChatAgent -->|Sanitize PII| PiiGuard[PiiGuardrail]
        ChatAgent -->|Dynamic Qs| GeminiChat[Gemini API - gemini-2.5-flash]
        
        API -->|2. Analyze Footprint| Workflow[Workflow Graph - app/agents/workflow.py]
        Workflow -->|Node: Intake| IntakeNode[intake_node]
        Workflow -->|Node: Assessment| AssessNode[assessment_node]
        AssessNode -->|Call Gemini| LLMEval[llm_evaluate_risk]
    end
    
    subgraph Core Mathematical Engine
        IntakeNode -->|Read Local Mock Data| Loader[DataLoader - app/core/loader.py]
        Loader -->|Pydantic Schemas| Schemas[Schemas - app/core/schemas.py]
        AssessNode -.->|Deterministic Baseline| Scoring[SecurityAssessmentEngine - app/core/scoring.py]
        
        Loader -->|Read JSON/CSV| Datasets[(data/ directory)]
    end
```

---

## 🔢 Core Mathematical Scoring Model

The deterministic baseline calculates risk scores from three critical vectors. The final score is bounded between **0** (minimum risk) and **100** (maximum risk).

### 1. Vulnerability Risk (Technical Debt) — Max 70 Points
Evaluates the density of active software vulnerabilities across the IT infrastructure.
*   **Vulnerability Sum**: Sum of CVSS scores of all active CVEs.
*   **Vulnerability Density**: Sum divided by the asset count (prevents larger organizations from being penalized for scale).
    $$\text{Vuln Density} = \frac{\sum_{i} \text{CVSS}_i}{\text{Total Assets}}$$
*   **Normalized Contribution**: Bounded to a maximum of 70 points. A density of 10.0 represents the maximum severity threshold.
    $$\text{Vulnerability Risk Component} = \min\left(\frac{\text{Vuln Density}}{10.0} \times 70.0, 70.0\right)$$

### 2. Personnel Risk (Human Factors) — Max 30 Points
Quantifies behavioral risks across the user roster.
*   **Behavior Penalties**:
    *   No Multi-Factor Authentication (MFA) enabled: **+15 points** per user.
    *   Password age exceeds 90 days: **+10 points** per user.
    *   Failed the latest phishing simulation: **+10 points** per user.
*   **Personnel Density**: Sum of all penalties divided by the total number of users.
    $$\text{Personnel Density} = \frac{\sum \text{Penalties}}{\text{Total Users}}$$
*   **Normalized Contribution**: Bounded to a maximum of 30 points. A density of 30.0 represents the maximum risk threshold.
    $$\text{Personnel Risk Component} = \min\left(\frac{\text{Personnel Density}}{30.0} \times 30.0, 30.0\right)$$

### 3. Control Gaps (Organizational Safeguards)
Direct penalties added to the overall score based on the absence of basic IT security practices:
*   Antivirus coverage gap: $(100 - \text{Antivirus \% Coverage}) \times 0.2$ points.
*   No secure data backups enabled: **+10 points**.
*   No incident response plan exists: **+5 points**.
*   No remote work policy exists: **+5 points**.

### 4. Final Aggregation and Classification
$$\text{Final Risk Score} = \min(\text{Vulnerability Risk Component} + \text{Personnel Risk Component} + \text{Control Gaps}, 100)$$

The overall risk is classified as follows:
*   🟢 **Low Risk**: Score $< 40$
*   🟡 **Medium Risk**: $40 \le \text{Score} < 75$
*   🔴 **High Risk**: Score $\ge 75$

---

## ✨ Features and Capabilities

*   💬 **Interactive AI Questionnaire**: A chatbot dynamically requests information, adapting questions based on the organization's name, sector, and the user's role.
*   🔒 **PII Guardrail Redaction**: A sanitization layer scans answers and redacts Emails, Phone Numbers, Social Security Numbers (SSNs), and Company Names before sending inputs to the Gemini API.
*   📊 **Executive Dashboard**: A modern, responsive dark-mode glassmorphism interface featuring a conic-gradient risk dial, vector bar charts, detailed AI-generated feedback, and actionable roadmaps.
*   📑 **Report Generation**: Users can download a sanitized, comprehensive executive markdown report containing the assessment context, final score metrics, detailed gap analysis, and prioritized remediations.

---

## 📂 Project Structure & Module Reference

Here are the critical components of the system:

*   [app/main.py](file:///home/l2euser/Manjaws/kaggle-capstone/app/main.py): FastAPI application entry point. Serves static files and renders the dashboard template.
*   [app/api/routes.py](file:///home/l2euser/Manjaws/kaggle-capstone/app/api/routes.py): Endpoint declarations for `/api/chat` (Questionnaire) and `/api/analyze` (Workflow run).
*   [app/agents/chat_agent.py](file:///home/l2euser/Manjaws/kaggle-capstone/app/agents/chat_agent.py): Holds `QuestionnaireAgent` (Gemini-powered dynamic question generator) and `PiiGuardrail` (Regex regex-redacting sanitization engine).
*   [app/agents/workflow.py](file:///home/l2euser/Manjaws/kaggle-capstone/app/agents/workflow.py): Sets up the graph workflow using sequential Intake and Assessment nodes. Contains the LLM caller (`llm_evaluate_risk`) targeting Gemini 2.5 models.
*   [app/core/scoring.py](file:///home/l2euser/Manjaws/kaggle-capstone/app/core/scoring.py): Integrates the mathematical engine, computing vulnerability densities and user risk scores.
*   [app/core/loader.py](file:///home/l2euser/Manjaws/kaggle-capstone/app/core/loader.py): Utility class to load raw datasets from target directory resources.
*   [app/core/schemas.py](file:///home/l2euser/Manjaws/kaggle-capstone/app/core/schemas.py): Pydantic specifications enforcing strict typing for JSON payloads.
*   [app/ui/templates/index.html](file:///home/l2euser/Manjaws/kaggle-capstone/app/ui/templates/index.html): Jinja2-rendered landing screen and application dashboard structure.
*   [app/ui/static/style.css](file:///home/l2euser/Manjaws/kaggle-capstone/app/ui/static/style.css): Premium, responsive, glassmorphic styling sheet.
*   [app/ui/static/script.js](file:///home/l2euser/Manjaws/kaggle-capstone/app/ui/static/script.js): Frontend orchestrator driving the chat interface, updating UI graphs, and compiling the downloadable markdown reports.
*   [data/](file:///home/l2euser/Manjaws/kaggle-capstone/data): Folder housing mock assets, controls, users, and CSV CVE files used by the deterministic loader.

---

## 🚀 Getting Started

### Prerequisites

*   Python 3.12+
*   [uv](https://github.com/astral-sh/uv) (for lightning-fast Python dependency management)
*   Google AI Studio API Key (Gemini access)

### Installation & Environment Setup

1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/Manjaws1/Ai-cyber-security-risking--score.git
    cd Ai-cyber-security-risking--score
    ```

2.  **Define Environment Variables**:
    Create a `.env` file in the root directory and append your API key:
    ```env
    GOOGLE_API_KEY=your_gemini_api_key_here
    ```

3.  **Synchronize Dependencies**:
    Initialize the virtual environment and fetch libraries automatically:
    ```bash
    uv sync
    ```

### Running the Application

To launch the FastAPI development server locally:
```bash
uv run uvicorn app.main:app --reload
```
Once initialized, visit **`http://localhost:8000`** in your browser to launch the Security Assessment Dashboard.

---

## 🧪 Testing and Validation

*   **Verify Chat Agent**:
    Run the simple test script to confirm that the `QuestionnaireAgent` is communicating correctly with the Gemini API:
    ```bash
    uv run python test_agent.py
    ```

---

## 📚 References & Standards

1.  **NIST SP 800-30**: Guide for Conducting Risk Assessments.
2.  **CIS Critical Security Controls**: Version 8 (Center for Internet Security).
3.  **CVSS v3.1 Specifications**: Common Vulnerability Scoring System v3.1 (First.org).
4.  **SME Security Frameworks**: Based on the research paper [Cyber Security Risk Scoring System for Small Businesses](file:///home/l2euser/Manjaws/kaggle-capstone/Cyber_Security_Risk_Scoring_Research_Paper.md).
