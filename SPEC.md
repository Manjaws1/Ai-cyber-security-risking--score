# SPEC.md - Cyber Security Risk Scoring System

## 1. Objective and Target Users
**Objective:** Build a multi-agent AI system for a Kaggle AI Agent Capstone that processes IT infrastructure data to compute a comprehensive security risk score. It evaluates Vulnerabilities, Personnel Risk, and Control Gaps, and leverages AI to generate prioritized, actionable recommendations.
**Target Users:** Kaggle Judges, Security Analysts, and IT Administrators.

## 2. Core Features and Acceptance Criteria
- **Data Ingestion:** Successfully load `assets.json`, `users.json`, `vulnerabilities.csv` (using real CVEs), and `controls.json`.
- **Risk Scoring Engine:** Accurately implement the multi-vector risk scoring algorithm and normalization logic defined in the research paper.
- **Multi-Agent Workflow:** Utilize ADK 2.0 Workflow API (`google-adk>=2.0.0a0`) with specific nodes (Intake, Assessment, Recommendation, and Human-in-the-Loop) to process data.
- **FastAPI Backend:** Expose RESTful endpoints for triggering assessments.
- **Premium Dashboard:** Serve a highly aesthetic, responsive UI using Vanilla CSS and JS to display scores, risk vectors, and recommendations.

## 3. Tech Stack Preferences and Constraints
- **Language:** Python 3.12+
- **Package Manager:** `uv`
- **Backend:** FastAPI, Uvicorn, Pydantic
- **AI Framework:** ADK 2.0 (`google-adk>=2.0.0a0`)
- **Frontend:** HTML, Vanilla CSS (Premium design focus), Vanilla JS

## 4. Commands
- **Initialization:** `agents init` (ADK starter template)
- **Dependency Management:** `uv add <package>`
- **Run Development Server:** `uv run uvicorn app.main:app --reload`
- **Run Tests:** `uv run pytest`

## 5. Project Structure
The project will follow the structure defined in `implementation.md`, utilizing a modular approach separating `data/`, `app/core/`, `app/agents/`, `app/api/`, and `app/ui/`.

## 6. Code Style and Testing Strategy
- **Code Style:** Strict typing using Pydantic models. Clear docstrings for all core functions and agent nodes.
- **Testing:** Unit tests using `pytest` for the `SecurityAssessmentEngine` to guarantee the mathematical accuracy of the risk scoring algorithm before AI agents interpret the results.

## 7. Boundaries
- **Always do:** Validate all JSON/CSV inputs strictly against Pydantic models before processing. Use environment variables (`.env`) for API keys.
- **Ask first about:** Running long background tasks or initiating API calls that consume significant tokens.
- **Never do:** Commit `.env` files or real organizational credentials to the repository. Do not use generic, non-premium styling for the frontend.
