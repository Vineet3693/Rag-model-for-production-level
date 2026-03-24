# Enterprise RAG System - Setup Guide

## Prerequisites

- Python 3.9+
- Node.js 18+
- Docker & Docker Compose
- Redis
- Git

## Quick Start

### 1. Clone and Setup

```bash
cd enterprise-rag-system
chmod +x scripts/setup.sh
./scripts/setup.sh
```

### 2. Configure Environment Variables

Copy `.env.example` to `.env.local` and fill in your API keys:

```bash
cp .env.example .env.local
```

Required credentials:
- **Groq API Key**: Get from https://console.groq.com
- **Firebase Service Account**: Download from Firebase Console
- **Pinecone API Key**: Get from https://app.pinecone.io
- **Redis Password**: Set a secure password

### 3. Start Services with Docker

```bash
# Development mode
docker-compose -f docker-compose.dev.yml up -d

# Production mode
docker-compose -f docker-compose.prod.yml up -d
```

### 4. Verify Installation

Check service health:
```bash
curl http://localhost:8000/health
```

Access services:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Grafana Dashboard**: http://localhost:3001 (if enabled)

## Manual Installation (Without Docker)

### Backend Setup

```bash
cd backend
pip install -r requirements.txt

# Download embedding model
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('BAAI/bge-large-en-v1.5')"

# Start the server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

### Firebase Functions Setup

```bash
cd firebase/functions
npm install
firebase emulators:start
```

## Configuration

### Firebase Setup

1. Create a Firebase project at https://console.firebase.google.com
2. Enable Authentication (Email/Password, Google OAuth)
3. Create Firestore database
4. Create Storage bucket
5. Download service account key JSON
6. Update `config/firebase_config.yaml`

### Pinecone Setup

1. Create account at https://app.pinecone.io
2. Create new index with dimension 1024 (for BGE-large)
3. Update `config/pinecone_config.yaml`

### Groq Setup

1. Create account at https://console.groq.com
2. Generate API key
3. Update `config/groq_models.yaml`

## Running Tests

```bash
# Unit tests
pytest backend/tests/unit/ -v

# Integration tests
pytest backend/tests/integration/ -v

# Evaluation tests
pytest backend/tests/evaluation/ -v

# All tests
pytest backend/tests/ -v --cov=app
```

## Running Evaluations

```bash
# Run RAGAS evaluation
python evaluation/scripts/run_ragas.py

# Run TruLens evaluation
python evaluation/scripts/run_trulens.py

# Run DeepEval tests
python evaluation/scripts/run_deepeval.py

# Generate comprehensive report
python evaluation/scripts/generate_report.py
```

## Monitoring Setup

### Prometheus + Grafana

```bash
# Start monitoring stack
docker-compose -f docker-compose.monitoring.yml up -d

# Access Grafana
open http://localhost:3001
# Default credentials: admin/admin
```

### LangFuse (Self-hosted)

```bash
cd tracking/langfuse
docker-compose up -d

# Access LangFuse
open http://localhost:3002
```

## Common Issues

### Redis Connection Error
```bash
# Check if Redis is running
redis-cli ping

# Start Redis locally
redis-server infrastructure/redis/redis.conf
```

### Model Download Failure
```bash
# Clear cache and re-download
rm -rf ~/.cache/huggingface
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('BAAI/bge-large-en-v1.5')"
```

### Firebase Authentication Error
- Verify service account JSON is correct
- Check Firebase security rules
- Ensure FIREBASE_PROJECT_ID matches

## Next Steps

1. Upload sample documents via the UI or API
2. Test query functionality
3. Configure monitoring dashboards
4. Set up CI/CD pipelines
5. Deploy to production

For detailed architecture information, see `docs/architecture.md`.
For API documentation, visit http://localhost:8000/docs.
