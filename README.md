# Enterprise RAG System

A production-grade Retrieval-Augmented Generation (RAG) system built with Firebase, Groq, and modern full-stack technologies.

## 🚀 Features

- **Hybrid Retrieval**: Combines dense (semantic) and sparse (keyword) search for optimal results
- **Ultra-Fast LLM**: Powered by Groq's Llama3 and Mixtral models
- **Firebase Integration**: Authentication, Firestore, Storage, and Analytics
- **Advanced Evaluation**: RAGAS, TruLens, and DeepEval integration
- **Production Monitoring**: Prometheus, Grafana, Arize, and WhyLabs
- **Security First**: PII detection, prompt injection protection, rate limiting
- **Full Observability**: LangSmith and LangFuse tracing

## 📁 Project Structure

```
enterprise-rag-system/
├── frontend/          # React + Vite UI (Firebase Hosting)
├── backend/           # FastAPI backend with RAG pipeline
├── firebase/          # Firebase configuration and Cloud Functions
├── groq/              # Groq prompts and model configs
├── evaluation/        # Evaluation datasets and scripts
├── monitoring/        # Prometheus, Grafana configs
├── tracking/          # MLflow, LangSmith, LangFuse configs
├── infrastructure/    # Docker, Nginx, Redis configs
├── scripts/           # Utility and setup scripts
├── docs/              # Documentation
└── config/            # Application configurations
```

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Frontend | React 18, Vite, Zustand |
| Backend | FastAPI, Python 3.11+ |
| LLM | Groq (Llama3-70B, Mixtral) |
| Embeddings | BAAI/bge-large |
| Vector DB | Pinecone |
| Cache | Redis |
| Auth/Storage | Firebase |
| Monitoring | Prometheus + Grafana |

## 🚦 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- Firebase CLI (optional)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-org/enterprise-rag-system.git
   cd enterprise-rag-system
   ```

2. **Run setup script**
   ```bash
   ./scripts/setup.sh
   ```

3. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

4. **Start with Docker**
   ```bash
   docker-compose up -d
   ```

5. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - Grafana: http://localhost:3001
   - Prometheus: http://localhost:9090

## 📖 Documentation

- [Architecture Overview](docs/architecture.md)
- [Setup Guide](docs/setup_guide.md)
- [API Documentation](docs/api_docs.md)
- [Firebase Setup](docs/firebase_guide.md)
- [Groq Configuration](docs/groq_guide.md)
- [Evaluation Guide](docs/evaluation_guide.md)
- [Monitoring Setup](docs/monitoring_guide.md)

## 🔧 Key Components

### RAG Pipeline

1. **Ingestion**: Load documents → Clean text → Chunk → Tag metadata
2. **Embedding**: Generate vectors → Store in Pinecone → Build BM25 index
3. **Retrieval**: Rewrite query → Dense + Sparse search → Hybrid fusion → Rerank
4. **Generation**: Build prompt → Call Groq → Apply guardrails → Format response

### API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/query` | POST | Submit a query |
| `/api/v1/documents` | POST | Upload documents |
| `/api/v1/feedback` | POST | Submit feedback |
| `/api/v1/analytics` | GET | Get analytics |
| `/api/v1/health` | GET | Health check |

## 📊 Evaluation

Run comprehensive evaluations:

```bash
# Run RAGAS evaluation
python evaluation/scripts/run_ragas.py

# Run TruLens evaluation
python evaluation/scripts/run_trulens.py

# Run DeepEval tests
python evaluation/scripts/run_deepeval.py

# Generate summary report
python evaluation/scripts/generate_report.py
```

## 🔐 Security

- Firebase ID token verification
- Input validation and sanitization
- PII detection and redaction
- Prompt injection protection
- Rate limiting per user
- CORS configuration

## 📈 Monitoring

The system includes comprehensive monitoring:

- **Metrics**: Request rates, latency, error rates, cache hits
- **Tracing**: Full request tracing with LangSmith/LangFuse
- **Alerts**: Configured for high error rates, latency, low scores
- **Dashboards**: Pre-built Grafana dashboards for key metrics

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- [Groq](https://groq.com/) for ultra-fast LLM inference
- [Firebase](https://firebase.google.com/) for backend services
- [LangChain](https://langchain.com/) for RAG utilities
- [RAGAS](https://github.com/explodinggradients/ragas) for evaluation

## 📞 Support

For issues and questions:
- GitHub Issues: [Create an issue](https://github.com/your-org/enterprise-rag-system/issues)
- Documentation: [View docs](docs/)
- Email: support@your-org.com
