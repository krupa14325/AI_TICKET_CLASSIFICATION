# Intelligent IT Ticket Analysis & Resolution Assistant

An AI-powered IT ticket management system that automatically analyzes IT support tickets, predicts their category and priority, retrieves similar historical tickets, and recommends evidence-based resolutions using Google Gemini.

The system helps IT support teams reduce manual effort, improve ticket resolution, and track performance through an interactive analyst dashboard.

## 1. Project Overview

When an employee submits an IT issue, the system:

1. Accepts the IT ticket description.
2. Classifies the ticket into category, subcategory, priority, and intent.
3. Retrieves similar historical tickets using semantic similarity.
4. Extracts relevant resolution information from previous tickets.
5. Generates an AI-based resolution recommendation using Gemini.
6. Displays the recommendation and supporting evidence to the analyst.
7. Allows the analyst to accept or reject the recommendation.
8. Tracks ticket resolution and Mean Time to Resolution (MTTR).

## 2. Technology Stack

| Component | Technologies |
|---|---|
| Programming Language | Python, TypeScript |
| Backend | FastAPI, SQLAlchemy |
| Frontend | React, Vite, Tailwind CSS |
| Machine Learning | Scikit-learn, TF-IDF, Logistic Regression |
| Semantic Retrieval | Sentence Transformers, FAISS |
| Generative AI | Google Gemini, google-genai |
| Database | SQLite, PostgreSQL-ready |
| Authentication | JWT |
| Testing | Pytest, Unittest |

## 3. Features

| Feature | Description |
|---|---|
| FR-01: Ticket Classification | Predicts category, subcategory, priority, and intent |
| FR-02: Similar Ticket Retrieval | Finds similar historical tickets |
| FR-03: AI Resolution | Generates resolution recommendations using Gemini |
| FR-04: Evidence-Based Answers | Grounds recommendations in retrieved ticket evidence |
| FR-05: Confidence Detection | Identifies low-confidence results and escalates tickets |
| FR-06: Analyst Dashboard | Displays ticket queue, analysis, and ticket details |
| FR-07: Feedback System | Allows analysts to accept or reject recommendations |
| FR-08: Export | Exports analysis in JSON and CSV formats |
| FR-09: MTTR Analytics | Tracks resolution time and ticket statistics |

## 4. Project Architecture

```text
                  EMPLOYEE
                      |
                      v
               FRONTEND (React)
                      |
                      v
               BACKEND (FastAPI)
                      |
                      v
             TICKET ANALYSIS PIPELINE
                      |
          +-----------+-----------+
          |           |           |
          v           v           v
      CLASSIFIER   RETRIEVAL   AI ENGINE
       (ML Model)   (FAISS)    (Gemini)
          |           |           |
          |           v           |
          |     Historical        |
          |     Ticket Evidence   |
          |           |           |
          +-----------+-----------+
                      |
                      v
             RECOMMENDATION
                      |
                      v
             CONFIDENCE CHECK
                      |
                      v
              ANALYST REVIEW
                      |
             +--------+--------+
             |                 |
             v                 v
           ACCEPT            REJECT
             |                 |
             +--------+--------+
                      |
                      v
                DATABASE
                      |
                      v
               MTTR ANALYTICS
```

## 5. How the System Works

### Step 1: Ticket Submission

An employee enters an issue, for example:

"I am unable to connect to the office WiFi."

The frontend sends the ticket details to the FastAPI backend.

### Step 2: Ticket Classification

The classification module uses TF-IDF and Logistic Regression to predict:

- Category: Network
- Subcategory: Connectivity
- Priority: High
- Intent: Connection Issue

### Step 3: Similar Ticket Retrieval

The retrieval module converts ticket descriptions into embeddings using Sentence Transformers.

FAISS searches for similar historical tickets using vector similarity.

The system retrieves the most relevant tickets and their available resolution evidence.

### Step 4: AI Resolution Recommendation

The AI engine receives:

- Original ticket description.
- Retrieved historical ticket information.
- Relevant resolution evidence.

Google Gemini generates a recommendation based on the supplied context.

If Gemini is unavailable or the API key is missing, the system uses a deterministic fallback based on the nearest available resolution.

### Step 5: Analyst Review

The analyst can:

- Review the generated recommendation.
- Examine similar historical tickets.
- Accept or reject the recommendation.
- Add feedback.
- Track ticket status.

### Step 6: Analytics

The system stores ticket information and analysis results in the database.

The dashboard displays ticket statistics, feedback, and MTTR metrics.

## 6. Repository Structure

```text
HCL_AI_HACKATHON/
│
├── ai_engine/
│   ├── generator.py
│   ├── prompts.py
│   ├── output_parser.py
│   └── ...
│
├── member1/
│   ├── analyzer.py
│   ├── similarity.py
│   └── service.py
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── security.py
│   │   ├── routers/
│   │   └── services/
│   │
│   ├── data/
│   ├── scripts/
│   ├── tests/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── auth/
│   │   ├── components/
│   │   └── pages/
│   ├── package.json
│   └── ...
│
├── data/
├── docs/
│   ├── ARCHITECTURE.md
│   ├── EVALUATION.md
│   └── EXAMPLES.md
│
├── tests/
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 7. Installation and Setup

### Prerequisites

Install the following:

- Python 3.12 or a compatible version.
- Node.js 20 or later.
- npm.
- Google Gemini API key (optional; required for live Gemini recommendations).

### Step 1: Download the Project

Download the project repository and extract it.

Open the extracted `HCL_AI_HACKATHON` folder in VS Code.

### Step 2: Create a Python Virtual Environment

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install Backend Dependencies

```powershell
python -m pip install -r requirements.txt

python -m pip install -r backend\requirements.txt
```

### Step 4: Configure Environment Variables

Create a local `.env` file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure your own API key:

```text
GEMINI_API_KEY=your_new_api_key
```

Never upload `.env` or share API keys publicly.

### Step 5: Start the Backend

Open a terminal:

```powershell
cd backend

..\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Backend URL:

http://localhost:8000

API documentation:

http://localhost:8000/docs

### Step 6: Start the Frontend

Open a second VS Code terminal:

```powershell
cd frontend

npm install

npm run dev
```

Frontend URL:

http://localhost:5173

The frontend communicates with the backend through the configured API proxy.

## 8. How to Use the Application

1. Start the backend and frontend.
2. Open http://localhost:5173.
3. Log in using the seeded demo analyst account.
4. Navigate to the ticket analysis page.
5. Enter an IT issue description.
6. Submit the ticket.
7. View classification results and similar tickets.
8. Review the AI-generated resolution.
9. Accept or reject the recommendation.
10. Check ticket history and analytics on the dashboard.

Demo credentials for the local synthetic dataset:

```text
Username: analyst
Password: analyst123
```

Change the default credentials before any public deployment.

## 9. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/login` | User login |
| GET | `/api/auth/me` | Get current user |
| POST | `/api/tickets/analyze` | Submit and analyze a ticket |
| POST | `/api/tickets/{id}/analyze` | Re-analyze a ticket |
| GET | `/api/tickets` | Retrieve tickets |
| GET | `/api/tickets/{id}` | Get ticket details |
| PATCH | `/api/tickets/{id}/status` | Update ticket status |
| GET | `/api/analyses/{id}` | Get analysis details |
| POST | `/api/analyses/{id}/feedback` | Submit analyst feedback |
| GET | `/api/analyses/{id}/export` | Export analysis |
| GET | `/api/metrics/mttr` | Get MTTR metrics |
| GET | `/api/metrics/summary` | Get summary analytics |
| POST | `/api/index/rebuild` | Rebuild FAISS index |
| GET | `/api/index/status` | Check index status |
| GET | `/api/health` | Check application health |
| GET | `/api/audit` | Retrieve audit logs |

## 10. Testing and Verification

### Run Root Unit Tests

From the project root:

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -t .
```

### Run Backend Tests

```powershell
cd backend

..\venv\Scripts\python.exe -m pytest -q
```

### Build the Frontend

```powershell
cd frontend

npm run build
```

### Generate Evaluation Reports

From the project root:

```powershell
.\venv\Scripts\python.exe backend\scripts\generate_reports.py
```

## 11. Evaluation

The current project evaluation reports include:

- Classification performance.
- Similar-ticket retrieval Hit@3.
- MTTR comparison against a synthetic baseline.
- Example ticket analyses.
- Error cases and limitations.

Reported prototype results:

| Metric | Result |
|---|---:|
| Similar-ticket retrieval Hit@3 | 83.33% |
| MTTR improvement over synthetic baseline | 28.19% |
| Root tests | 27 |
| Backend tests | 27 |

These results are based on a small synthetic dataset and should not be interpreted as production performance.

## 12. Design Decisions

- **Hybrid AI:** Combines traditional machine learning, semantic retrieval, and generative AI.
- **Evidence-based recommendations:** Uses historical ticket information to ground generated answers.
- **Fallback mechanism:** Provides a deterministic alternative when Gemini is unavailable.
- **Analyst control:** Keeps a human analyst involved in accepting or rejecting recommendations.
- **Scalable database design:** Uses SQLite for the prototype and supports PostgreSQL configuration.
- **Auditability:** Stores analysis, status changes, and feedback.

## 13. Limitations and Future Improvements

- Expand the synthetic dataset with more representative tickets.
- Improve classification performance using additional training data.
- Improve semantic retrieval and ranking.
- Add PII redaction before processing confidential ticket information.
- Strengthen authentication and role-based access control.
- Improve recommendation evaluation with human-reviewed test cases.
- Add monitoring and production deployment support.

## 14. Project Objective

The main objective is to build an intelligent IT support assistant that combines machine learning, semantic search, and generative AI to help analysts classify, investigate, and resolve IT tickets more efficiently while maintaining evidence and human oversight.
