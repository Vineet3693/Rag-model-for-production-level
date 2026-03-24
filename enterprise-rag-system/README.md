# Enterprise RAG System - Firebase + Groq + Full Stack

A production-ready Retrieval-Augmented Generation (RAG) system built with Firebase, Groq, FastAPI, and React.

## 🚀 Features

- **Multi-layer RAG Pipeline**: Document ingestion, embedding, retrieval, and generation
- **Firebase Integration**: Auth, Firestore, Storage, and Analytics
- **Groq LLM**: Fast inference with Llama3 and Mixtral models
- **Hybrid Retrieval**: Dense (Pinecone) + Sparse (BM25) with reranking
- **Evaluation Framework**: RAGAS, TruLens, and DeepEval
- **Monitoring**: Prometheus, Grafana, Arize AI, WhyLabs
- **Tracking**: LangSmith, LangFuse, MLflow, W&B
- **Security**: PII detection, prompt injection protection, input validation
- **CI/CD**: GitHub Actions for testing and deployment

## 📁 Project Structure

```
enterprise-rag-system/
├── frontend/          # React + Firebase UI
├── backend/           # FastAPI + RAG Pipeline
├── firebase/          # Firebase config & Cloud Functions
├── groq/              # Groq prompts & configs
├── evaluation/        # Evaluation scripts & datasets
├── monitoring/        # Prometheus, Grafana, Arize configs
├── tracking/          # MLflow, LangSmith, Langfuse configs
├── infrastructure/    # Docker, Nginx, Redis configs
├── scripts/           # Utility scripts
├── docs/              # Documentation
└── config/            # Environment configs
```

## 🛠️ Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- Docker & Docker Compose
- Firebase account
- Groq API key
- Pinecone API key

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd enterprise-rag-system
```

2. **Setup environment variables**
```bash
cp .env.example .env.local
# Edit .env.local with your credentials
```

3. **Install dependencies**
```bash
# Backend
pip install -r requirements.txt

# Frontend
cd frontend && npm install
```

4. **Start services**
```bash
docker-compose up -d
```

5. **Run the application**
```bash
# Backend
uvicorn backend.main:app --reload

# Frontend
cd frontend && npm run dev
```

## 📖 Documentation

- [Architecture](docs/architecture.md)
- [Setup Guide](docs/setup_guide.md)
- [API Docs](docs/api_docs.md)
- [Firebase Guide](docs/firebase_guide.md)
- [Groq Guide](docs/groq_guide.md)
- [Evaluation Guide](docs/evaluation_guide.md)
- [Monitoring Guide](docs/monitoring_guide.md)

## 🧪 Testing

```bash
# Unit tests
pytest backend/tests/unit

# Integration tests
pytest backend/tests/integration

# Evaluation tests
python evaluation/scripts/run_ragas.py
```

## 🚢 Deployment

```bash
# Staging
docker-compose -f docker-compose.dev.yml up -d

# Production
docker-compose -f docker-compose.prod.yml up -d
```

## 📊 Monitoring

Access dashboards at:
- Grafana: http://localhost:3000
- Prometheus: http://localhost:9090
- MLflow: http://localhost:5000

## 🔐 Security

- Firebase Authentication for user management
- Rate limiting on all endpoints
- PII detection in queries
- Prompt injection protection
- Input/output validation

## 📝 License

MIT License

## 👥 Contributing

See [CONTRIBUTING.md](.github/CONTRIBUTING.md) for guidelines.
