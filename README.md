# AGENTNET – Trusted Multi-Agent Collaboration Network

**A capability-aware multi-agent system that enables AI agents to register, discover suitable collaborators, execute tasks, exchange structured information, and perform collaborative analysis.**

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688.svg)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-336791.svg)](https://www.postgresql.org/)
[![Tests](https://img.shields.io/badge/Tests-27%20passing-success.svg)]()

---

## Overview

AGENTNET is a Python-based multi-agent collaboration platform designed to coordinate specialized AI agents through capability-based discovery, permission-aware execution, and structured inter-agent communication.

Instead of relying on a single AI agent to perform every task, AGENTNET separates responsibilities across specialized agents.

The current implementation demonstrates a collaborative workflow in which:

1. A ResearchAgent searches the web for relevant information.
2. Gemini generates structured research findings from retrieved information.
3. Findings and source references are packaged into a structured agent message.
4. A DataAnalysisAgent receives the findings.
5. The DataAnalysisAgent performs statistical analysis and evaluates data-quality signals.
6. The system returns the combined results.

## Problem Statement

Traditional AI workflows often depend on a single model for research, reasoning, and analysis. This can make workflows difficult to extend, coordinate, and evaluate.

AGENTNET explores a modular alternative in which specialized agents can be registered, discovered based on their capabilities and permissions, and coordinated to complete multi-step tasks.

## Architecture

```mermaid
flowchart TD
    U[User / Client] --> API[FastAPI Backend]
    API --> DB[(PostgreSQL)]
    API --> D[Agent Discovery]
    D --> F[Agent Factory]

    F --> R[ResearchAgent]
    R --> T[Tavily Web Search]
    T --> G[Gemini LLM]
    G --> RF[Structured Research Findings]

    RF --> M[AgentMessage]
    M --> A[DataAnalysisAgent]

    A --> S[Statistical Analysis]
    A --> Q[Data Quality Assessment]

    S --> O[Combined Results]
    Q --> O
    O --> U
```

## Key Features

### 1. Agent Registration
- Register agents with names, descriptions, capabilities, owners, and permissions.
- Store agent profiles in PostgreSQL.
- Retrieve registered agents through the API.

### 2. Capability-Based Agent Discovery
- Search registered agents using required capabilities.
- Verify required permissions before execution.
- Avoid selecting agents that do not meet the requested requirements.

### 3. Permission-Aware Execution
- Validate agent capabilities and permissions.
- Maintain execution states such as idle, running, completed, and failed.
- Reject unauthorized execution requests.

### 4. Web Research
The ResearchAgent integrates:
- **Tavily:** web search and information retrieval.
- **Google Gemini:** structured research report and numerical finding generation.
- **Pydantic:** validation of research output.

### 5. Structured Agent Communication
- Exchange information through an AgentMessage schema.
- Include sender, receiver, content type, payload, message ID, and processing status.

### 6. Metric-Aware Data Analysis
The DataAnalysisAgent currently supports:

- Multiple-observation statistical analysis.
- Mean, median, minimum, maximum, and range.
- Sample standard deviation.
- Exact duplicate detection.
- Conflicting observation detection.
- Interquartile Range (IQR) outlier detection.
- Data-quality scoring and classification.
- Publisher hostname extraction.

### 7. Data Quality Assessment

The current heuristic quality score uses four components:

| Component | Weight |
|---|---:|
| Observation coverage | 30 |
| Source URL diversity | 30 |
| Observation consistency | 25 |
| Outlier stability | 15 |
| **Total** | **100** |

Quality classifications:

| Score | Classification |
|---|---|
| 90–100 | Excellent |
| 75–89 | Good |
| 50–74 | Moderate |
| 0–49 | Poor |

**Note:** This score represents heuristic data-quality signals. It does not establish factual accuracy, source credibility, or independence between publishers. Outliers are flagged rather than automatically removed.

## Technology Stack

| Category | Technologies |
|---|---|
| Language | Python 3.11 |
| Backend | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Data Analysis | Pandas, NumPy |
| LLM | Google Gemini |
| Web Search | Tavily |
| Validation | Pydantic |
| Testing | Pytest |
| Server | Uvicorn |
| Environment | python-dotenv |

## API Endpoints

The FastAPI backend currently exposes the following endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome endpoint |
| GET | `/health` | Backend health check |
| POST | `/agents/register` | Register a new agent |
| GET | `/agents/` | Retrieve registered agents |
| POST | `/agents/execute` | Execute a registered agent |
| POST | `/agents/discover-and-execute` | Discover and execute a suitable agent |

Interactive API documentation is available through FastAPI Swagger UI:

```text
http://127.0.0.1:8000/docs
```

## Project Structure

```text
AGENTNET/
│
├── backend/
│   ├── agents/
│   │   ├── tools/
│   │   │   ├── tavily_search.py
│   │   │   └── web_search.py
│   │   ├── base_agent.py
│   │   ├── communication.py
│   │   ├── data_analysis_agent.py
│   │   ├── discovery.py
│   │   ├── execution_schemas.py
│   │   ├── factory.py
│   │   ├── llm_client.py
│   │   ├── orchestrator.py
│   │   ├── research_agent.py
│   │   ├── research_schemas.py
│   │   ├── routes.py
│   │   └── schemas.py
│   │
│   ├── database/
│   │   ├── connection.py
│   │   └── models.py
│   │
│   └── main.py
│
├── tests/
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Itsabhinav1907/AGENTNET.git
cd AGENTNET
```

### 2. Create a virtual environment

**Windows PowerShell:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a template.

```env
DB_USER=postgres
DB_PASSWORD=your_database_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=agentnet_db

GEMINI_API_KEY=your_gemini_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Never commit your actual `.env` file or expose API keys.

### 5. Configure PostgreSQL

Create a PostgreSQL database named:

```sql
CREATE DATABASE agentnet_db;
```

Ensure PostgreSQL is running and the database credentials match your `.env` configuration.

The application creates SQLAlchemy-managed tables when the FastAPI application starts.

### 6. Start the backend

From the project root:

```bash
uvicorn backend.main:app --reload
```

Open:

- API: http://127.0.0.1:8000/
- Health: http://127.0.0.1:8000/health
- Swagger: http://127.0.0.1:8000/docs

## Agent Registration

The project currently supports two agent types:

| Agent | Main responsibility |
|---|---|
| ResearchAgent | Web research and structured findings |
| DataAnalysisAgent | Statistical and data-quality analysis |

Agent capabilities and permissions must match the requirements of the task being executed.

The factory currently supports these exact agent names:

```python
ResearchAgent
DataAnalysisAgent
```

## Testing

Run the automated test suite from the project root:

```bash
python -m pytest -v
```

**Latest recorded test result:** 27 tests passed.

The tests cover agent execution, communication, discovery, factory behavior, collaborative workflows, research analysis, duplicate detection, outlier detection, and data-quality scoring.

## Current Development Status

Implemented:
- Agent registration and database persistence.
- Agent discovery based on capabilities and permissions.
- Agent factory and execution lifecycle.
- ResearchAgent with Gemini and Tavily integrations.
- Structured inter-agent communication.
- Research-to-analysis collaborative workflow.
- Metric-aware statistical analysis.
- Duplicate and conflict detection.
- IQR-based outlier detection.
- Heuristic data-quality scoring.
- Automated tests.

## Roadmap

Planned areas for future development:

- Publisher-level source reliability assessment.
- Stronger evidence validation and provenance tracking.
- Agent trust and reputation mechanisms.
- Authentication and authorization.
- Secure agent-to-agent communication.
- Human-in-the-loop approval workflows.
- Advanced multi-agent orchestration.
- Monitoring and evaluation dashboard.
- Expanded API and integration testing.

## Project Vision

AGENTNET aims to evolve into a trusted collaboration network where specialized AI agents can discover one another, exchange structured knowledge, execute authorized tasks, and collaboratively solve complex problems.

---

**Developed as an AI/ML engineering project.**

GitHub: [Itsabhinav1907/AGENTNET](https://github.com/Itsabhinav1907/AGENTNET)