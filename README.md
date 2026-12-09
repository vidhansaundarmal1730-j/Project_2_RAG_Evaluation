# RAG Evaluation & Observability Framework

A full-stack framework for evaluating, monitoring, and improving Retrieval-Augmented Generation (RAG) applications.

The project combines document ingestion, vector retrieval, LLM-powered answer generation, evaluation metrics, experiment tracking, and an interactive dashboard.

## Features

- **Document ingestion:** Upload PDF, TXT, and Markdown files.
- **Text processing:** Document extraction and chunking.
- **Embedding generation:** Gemini-powered embeddings.
- **Vector database:** PostgreSQL with pgvector.
- **RAG pipeline:** Semantic retrieval and Gemini-powered answer generation.
- **Evaluation engine:** Faithfulness, answer relevancy, context precision, and context recall.
- **Performance monitoring:** Response latency tracking.
- **Experiment tracking:** Persistent evaluation runs and question-level results.
- **Observability dashboard:** Visualize evaluation metrics and experiment history.
- **REST API:** FastAPI endpoints for documents, queries, and evaluations.
- **Automated tests:** Backend and frontend test suites.
- **Containerization:** Docker Compose deployment.

## Technology Stack

| Layer | Technologies |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React, TypeScript, Vite |
| Database | PostgreSQL, pgvector |
| AI Model | Google Gemini |
| Embeddings | Gemini Embedding |
| ORM | SQLAlchemy |
| Validation | Pydantic |
| Data Visualization | Recharts |
| Backend Testing | Pytest |
| Frontend Testing | Vitest, React Testing Library |
| Code Quality | Ruff, Oxlint |
| Deployment | Docker, Docker Compose, Nginx |

## Architecture

```text
              Documents
           (PDF / TXT / MD)
                  |
                  v
          Document Processing
                  |
                  v
            Text Chunking
                  |
                  v
          Embedding Generation
                  |
                  v
          PostgreSQL + pgvector
                  |
                  v
           Semantic Retrieval
                  |
                  v
             Gemini LLM
                  |
                  v
           Generated Answer
                  |
                  v
           Evaluation Engine
                  |
                  v
       Evaluation Metrics & Results
                  |
                  v
          FastAPI REST API
                  |
                  v
        React Observability Dashboard
```

## Evaluation Metrics

| Metric | Description |
|---|---|
| Faithfulness | Measures whether the answer is supported by retrieved context. |
| Answer Relevancy | Measures how relevant the answer is to the question. |
| Context Precision | Measures the relevance of retrieved context. |
| Context Recall | Measures how much relevant information is retrieved. |
| Latency | Tracks response and evaluation execution time. |

The framework also tracks experiment history and question-level evaluation results.

## Project Structure

```text
Project_2_RAG_Evaluation/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── evaluation/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   │
│   ├── tests/
│   └── Dockerfile
│
├── datasets/
│   ├── sample_documents/
│   └── rag_evaluation_dataset.json
│
├── frontend/
│   ├── src/
│   ├── Dockerfile
│   └── package.json
│
├── docs/
├── scripts/
├── .env.example
├── .gitignore
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.12+
- Node.js 24+
- Docker Desktop
- Google Gemini API key

### 1. Clone the repository

```bash
git clone https://github.com/vidhansaundarmal1730-j/Project_2_RAG_Evaluation.git
cd Project_2_RAG_Evaluation
```

### 2. Configure environment variables

Create your local environment file:

```powershell
Copy-Item .env.example .env
```

Update `.env` with your own Gemini API key and secure PostgreSQL password.

Never commit `.env` or expose API keys publicly.

### 3. Start the application using Docker

```bash
docker compose up --build -d
```

This starts:

- PostgreSQL with pgvector
- FastAPI backend
- React frontend served through Nginx

### 4. Access the application

| Service | URL |
|---|---|
| Dashboard | http://localhost:8080 |
| Backend API | http://localhost:8000 |
| Swagger API Documentation | http://localhost:8000/docs |
| Backend Health | http://localhost:8000/health |

### 5. Stop the application

```bash
docker compose down
```

This preserves the PostgreSQL data volume.

To remove the database volume as well, use `docker compose down -v` only when you intentionally want to delete the stored database data.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend status |
| GET | `/health` | Health check |
| POST | `/documents/upload` | Upload and process documents |
| POST | `/query/` | Submit a RAG question |
| POST | `/evaluations/run` | Execute an evaluation |
| GET | `/evaluations/` | List evaluation runs |
| GET | `/evaluations/{run_id}` | Get evaluation details |

Interactive API documentation is available at `/docs`.

## Testing

### Backend tests

From the project root, activate the virtual environment and run:

```bash
pytest backend/tests -v
```

### Backend linting

```bash
ruff check backend
```

### Frontend tests

```bash
cd frontend
npm install
npm test
npm run lint
npm run build
```

## Current Implementation Status

- FastAPI backend and REST APIs implemented.
- PostgreSQL and pgvector integration configured.
- Document processing and RAG services implemented.
- Evaluation metrics and persistence implemented.
- React and TypeScript dashboard implemented.
- Evaluation history and question-level analysis implemented.
- Backend and frontend automated tests passing.
- Docker images built and full Docker Compose deployment verified.

## Future Improvements

- Advanced experiment comparison and analysis.
- More comprehensive observability and failure diagnostics.
- Token usage and estimated cost reporting.
- Production deployment and CI/CD automation.
- Expanded evaluation datasets and metric coverage.

## Author

**Vidhan Saundarmal**

GitHub: [@vidhansaundarmal1730-j](https://github.com/vidhansaundarmal1730-j)

---

*Built to make RAG systems measurable, observable, and easier to improve.*
## Dashboard Screenshots

### Dashboard Overview
![RAGScope Dashboard](docs/screenshots/dashboard-overview.png)

### Evaluation History
![Evaluation History](docs/screenshots/evaluation-history.png)