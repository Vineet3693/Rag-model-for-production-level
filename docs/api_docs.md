# Enterprise RAG System - API Documentation

## Base URL
```
Development: http://localhost:8000
Production: https://your-domain.com/api
```

## Authentication
All endpoints (except `/health`) require Firebase Authentication token in the header:
```
Authorization: Bearer <firebase_id_token>
```

---

## Endpoints

### Health Check

#### `GET /health`
Check service health status.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z",
  "services": {
    "database": "connected",
    "vector_store": "connected",
    "redis": "connected",
    "groq": "connected"
  }
}
```

---

### Query Endpoints

#### `POST /api/v1/query`
Submit a query to the RAG system.

**Request Body:**
```json
{
  "query": "What is the company's vacation policy?",
  "top_k": 5,
  "use_hybrid_search": true,
  "include_sources": true,
  "stream": false
}
```

**Response:**
```json
{
  "query_id": "uuid-here",
  "answer": "The company offers 20 days of paid vacation...",
  "sources": [
    {
      "document_id": "doc-123",
      "content": "Employees are entitled to 20 days...",
      "score": 0.95,
      "metadata": {
        "filename": "employee_handbook.pdf",
        "page": 15
      }
    }
  ],
  "metrics": {
    "retrieval_time_ms": 120,
    "generation_time_ms": 850,
    "total_time_ms": 970,
    "tokens_used": 450
  },
  "model_used": "llama3-70b-8192",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

**Error Response:**
```json
{
  "error": "Query too long",
  "detail": "Maximum query length is 1000 characters",
  "status_code": 400
}
```

#### `POST /api/v1/query/stream`
Stream query responses in real-time using Server-Sent Events.

**Request Body:** Same as `/api/v1/query`

**Response:** SSE stream with chunks:
```
data: {"chunk": "The", "type": "token"}
data: {"chunk": " company", "type": "token"}
data: {"chunk": " offers", "type": "token"}
data: {"sources": [...], "type": "sources"}
data: {"done": true, "type": "complete"}
```

---

### Document Endpoints

#### `POST /api/v1/documents`
Upload documents for ingestion.

**Request:**
- Content-Type: `multipart/form-data`
- Files: One or more files (PDF, DOCX, CSV, TXT)
- Metadata (optional): JSON string with custom metadata

**Response:**
```json
{
  "upload_id": "uuid-here",
  "status": "processing",
  "documents": [
    {
      "document_id": "doc-123",
      "filename": "handbook.pdf",
      "size_bytes": 1024000,
      "status": "uploaded"
    }
  ],
  "message": "Documents uploaded successfully. Processing started."
}
```

#### `GET /api/v1/documents`
List all uploaded documents.

**Query Parameters:**
- `limit` (int, default: 20): Number of documents to return
- `offset` (int, default: 0): Pagination offset
- `status` (string, optional): Filter by status (uploaded, processing, completed, failed)

**Response:**
```json
{
  "total": 150,
  "documents": [
    {
      "document_id": "doc-123",
      "filename": "handbook.pdf",
      "size_bytes": 1024000,
      "status": "completed",
      "chunks_created": 45,
      "uploaded_at": "2024-01-01T00:00:00Z",
      "processed_at": "2024-01-01T00:01:00Z"
    }
  ]
}
```

#### `GET /api/v1/documents/{document_id}`
Get document details.

**Response:**
```json
{
  "document_id": "doc-123",
  "filename": "handbook.pdf",
  "size_bytes": 1024000,
  "status": "completed",
  "chunks_created": 45,
  "metadata": {
    "author": "HR Department",
    "created_date": "2024-01-01"
  },
  "uploaded_at": "2024-01-01T00:00:00Z",
  "processed_at": "2024-01-01T00:01:00Z"
}
```

#### `DELETE /api/v1/documents/{document_id}`
Delete a document and its embeddings.

**Response:**
```json
{
  "document_id": "doc-123",
  "status": "deleted",
  "message": "Document and associated embeddings deleted successfully"
}
```

---

### Feedback Endpoints

#### `POST /api/v1/feedback`
Submit feedback on a query response.

**Request Body:**
```json
{
  "query_id": "uuid-here",
  "rating": 1,
  "comment": "Very helpful answer!",
  "tags": ["accurate", "complete"]
}
```

**Rating Scale:**
- `1`: Very helpful
- `0`: Neutral
- `-1`: Not helpful

**Response:**
```json
{
  "feedback_id": "uuid-here",
  "status": "recorded",
  "message": "Thank you for your feedback!"
}
```

---

### Analytics Endpoints

#### `GET /api/v1/analytics/overview`
Get system analytics overview.

**Response:**
```json
{
  "period": "last_30_days",
  "total_queries": 5420,
  "total_documents": 150,
  "average_response_time_ms": 950,
  "user_satisfaction": 0.87,
  "top_queries": [
    {"query": "vacation policy", "count": 234},
    {"query": "benefits", "count": 189}
  ],
  "model_usage": {
    "llama3-70b-8192": 4500,
    "mixtral-8x7b-32768": 920
  }
}
```

#### `GET /api/v1/analytics/queries`
Get detailed query analytics.

**Query Parameters:**
- `start_date`: ISO format date
- `end_date`: ISO format date
- `group_by`: day, week, month

**Response:**
```json
{
  "time_series": [
    {"date": "2024-01-01", "queries": 150, "avg_latency_ms": 920},
    {"date": "2024-01-02", "queries": 180, "avg_latency_ms": 945}
  ],
  "percentiles": {
    "p50": 850,
    "p90": 1200,
    "p99": 1800
  }
}
```

#### `GET /api/v1/analytics/evaluation`
Get evaluation metrics.

**Response:**
```json
{
  "ragas_scores": {
    "faithfulness": 0.92,
    "answer_relevancy": 0.89,
    "context_precision": 0.91,
    "context_recall": 0.88
  },
  "trulens_scores": {
    "groundedness": 0.94
  },
  "last_evaluated": "2024-01-01T00:00:00Z",
  "total_evaluations": 100
}
```

---

## Error Codes

| Status Code | Description |
|-------------|-------------|
| 200 | Success |
| 400 | Bad Request - Invalid input |
| 401 | Unauthorized - Invalid/missing auth token |
| 403 | Forbidden - Insufficient permissions |
| 404 | Not Found - Resource doesn't exist |
| 413 | Payload Too Large - File size exceeds limit |
| 429 | Too Many Requests - Rate limit exceeded |
| 500 | Internal Server Error |
| 503 | Service Unavailable |

---

## Rate Limits

| Endpoint | Limit |
|----------|-------|
| `/api/v1/query` | 60 requests/minute |
| `/api/v1/documents` | 10 requests/minute |
| `/api/v1/feedback` | 30 requests/minute |
| `/api/v1/analytics/*` | 20 requests/minute |

Rate limit headers included in response:
```
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 45
X-RateLimit-Reset: 1640000000
```

---

## WebSocket Support

For real-time updates during document processing:

```javascript
const ws = new WebSocket('ws://localhost:8000/api/v1/ws/documents');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Processing update:', data);
};
```

**Message Format:**
```json
{
  "document_id": "doc-123",
  "status": "chunking",
  "progress": 0.45,
  "message": "Creating text chunks..."
}
```

---

## SDK Examples

### Python
```python
import requests

API_KEY = "your_firebase_token"
BASE_URL = "http://localhost:8000"

headers = {"Authorization": f"Bearer {API_KEY}"}

# Query
response = requests.post(
    f"{BASE_URL}/api/v1/query",
    headers=headers,
    json={"query": "What is the vacation policy?"}
)
print(response.json()["answer"])

# Upload document
files = {"file": open("document.pdf", "rb")}
response = requests.post(
    f"{BASE_URL}/api/v1/documents",
    headers=headers,
    files=files
)
```

### JavaScript
```javascript
const BASE_URL = 'http://localhost:8000';
const token = 'your_firebase_token';

// Query
const response = await fetch(`${BASE_URL}/api/v1/query`, {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({ query: 'What is the vacation policy?' })
});
const data = await response.json();
console.log(data.answer);
```

For interactive API testing, visit: http://localhost:8000/docs
