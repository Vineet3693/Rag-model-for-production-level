"""
Prometheus Metrics Configuration
"""

from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE
from fastapi import Response
import time


# Define metrics
QUERY_COUNTER = Counter(
    'rag_queries_total',
    'Total number of RAG queries',
    ['status', 'model']
)

QUERY_DURATION = Histogram(
    'rag_query_duration_seconds',
    'Time spent on RAG queries',
    ['stage'],  # retrieval, generation, total
    buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0]
)

RETRIEVAL_LATENCY = Histogram(
    'rag_retrieval_latency_seconds',
    'Document retrieval latency',
    ['retriever_type'],  # dense, sparse, hybrid
    buckets=[0.01, 0.05, 0.1, 0.5, 1.0]
)

GENERATION_LATENCY = Histogram(
    'rag_generation_latency_seconds',
    'LLM generation latency',
    ['model'],
    buckets=[0.5, 1.0, 2.0, 5.0, 10.0, 20.0]
)

ACTIVE_USERS = Gauge(
    'rag_active_users',
    'Number of active users'
)

DOCUMENT_COUNT = Gauge(
    'rag_documents_total',
    'Total number of indexed documents'
)

CACHE_HIT_RATE = Gauge(
    'rag_cache_hit_rate',
    'Cache hit rate percentage'
)


def setup_prometheus():
    """Setup Prometheus metrics"""
    print("✅ Prometheus metrics configured")


def get_metrics() -> Response:
    """Get Prometheus metrics endpoint"""
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE,
    )


class MetricsCollector:
    """Context manager for collecting metrics"""
    
    def __init__(self, stage: str):
        self.stage = stage
        self.start_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = time.time() - self.start_time
        QUERY_DURATION.labels(stage=self.stage).observe(duration)
        return False
