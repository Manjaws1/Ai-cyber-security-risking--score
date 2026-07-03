# AI Cyber Security Risk Scoring System

An AI-driven, multi-vector security assessment platform designed for the **Kaggle AI Agent Capstone**. This system bridges the gap between raw technical vulnerabilities and organizational risk by combining deterministic scoring algorithms with advanced AI-driven contextual analysis.

## 🛡️ Overview

The **AI Cyber Security Risk Scoring System** provides a comprehensive view of an organization's security posture. Unlike traditional scanners that only look at CVEs, this platform evaluates three critical risk vectors:
1.  **Vulnerability Impact**: Real-time assessment of active CVEs and their CVSS scores.
2.  **Personnel Risk**: Evaluation of human-centric factors like MFA adoption, password hygiene, and phishing resilience.
3.  **Control Gaps**: Audit of organizational security controls such as antivirus coverage, backup policies, and incident response readiness.

## ✨ Key Features

-   **Interactive AI Discovery**: A conversational agent that guides users through a tailored security questionnaire to gather organizational context.
-   **Hybrid Scoring Engine**: Combines a deterministic `SecurityAssessmentEngine` for baseline metrics with a **Gemini-powered** workflow for deep contextual analysis.
-   **PII Guardrails**: Integrated sanitization layer that redacts PII (emails, SSNs, phone numbers) before data is processed by external LLMs.
-   **Premium Dashboard**: A high-fidelity, dark-mode dashboard featuring real-time risk dials, component breakdowns, and AI-generated remediation roadmaps.
-   **Automated Reporting**: Generates downloadable, prioritized security reports with actionable advice for IT administrators.

## 🏗️ Architecture

The system follows a modular, multi-agent architecture:

-   **Data Layer**: Ingests structured IT data (`assets.json`, `users.json`, `controls.json`) and vulnerability datasets (`vulnerabilities.csv`).
-   **Core Engine**: A deterministic Python engine that calculates normalized risk scores based on industry-standard formulas.
-   **AI Agent Workflow**:
    -   **Intake Agent**: Validates and structures incoming data.
    -   **Questionnaire Agent**: Dynamically generates industry-specific questions using Gemini.
    -   **Assessment Agent**: Orchestrates the final risk evaluation by comparing findings against NIST and CIS frameworks.
-   **API Layer**: A FastAPI backend that serves the UI and manages the agent state machine.

## 🚀 Getting Started

### Prerequisites

-   Python 3.12+
-   [uv](https://github.com/astral-sh/uv) (recommended package manager)
-   Google AI Studio API Key (for Gemini)

### Installation

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/Manjaws1/Ai-cyber-security-risking--score.git
    cd Ai-cyber-security-risking--score
    ```

2.  **Set up environment variables**:
    Create a `.env` file in the root directory:
    ```env
    GOOGLE_API_KEY=your_gemini_api_key_here
    ```

3.  **Install dependencies**:
    ```bash
    uv sync
    ```

### Running the Application

Start the development server:
```bash
uv run uvicorn app.main:app --reload
```
Access the dashboard at `http://localhost:8000`.

## 📂 Project Structure

```text
├── app/
│   ├── agents/         # AI Agent logic and Gemini workflows
│   ├── api/            # FastAPI routes and request schemas
│   ├── core/           # Deterministic scoring and data loaders
│   └── ui/             # Frontend templates (HTML) and static assets (CSS/JS)
├── data/               # Mock datasets and vulnerability samples
├── pyproject.toml      # Project dependencies and metadata
└── SPEC.md             # Technical specifications and requirements
```

## 🔒 Security & Privacy

This project prioritizes data privacy. The `PiiGuardrail` component automatically scans and redacts sensitive information from user inputs before they are sent to the Google Gemini API, ensuring that organizational secrets and personal data remain protected.

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.
