# Groq LLM Integration Guide

## Overview
This guide covers setting up and configuring Groq API for the Enterprise RAG System.

## Prerequisites
- Groq account at https://console.groq.com
- API key generated

## Step 1: Get Groq API Key

1. Sign up at [Groq Console](https://console.groq.com)
2. Navigate to **API Keys** section
3. Click "Create API Key"
4. Copy and save your key securely
5. Add to `.env.local`:
   ```bash
   GROQ_API_KEY=gsk_xxxxxxxxxxxxxx
   ```

## Step 2: Available Models

Groq provides ultra-fast inference for open-source models:

| Model | Context Window | Use Case | Speed |
|-------|---------------|----------|-------|
| `llama3-70b-8192` | 8192 tokens | Main generation, complex reasoning | Very Fast |
| `llama3-8b-8192` | 8192 tokens | Query rewriting, simple tasks | Ultra Fast |
| `mixtral-8x7b-32768` | 32768 tokens | Long context, complex analysis | Fast |

## Step 3: Configure Models

Edit `config/groq_models.yaml`:

```yaml
groq:
  api_key: "${GROQ_API_KEY}"
  base_url: "https://api.groq.com/openai/v1"
  
models:
  primary:
    name: "llama3-70b-8192"
    temperature: 0.1
    max_tokens: 2048
    top_p: 0.95
    
  fast:
    name: "llama3-8b-8192"
    temperature: 0.3
    max_tokens: 512
    top_p: 0.9
    
  reasoning:
    name: "mixtral-8x7b-32768"
    temperature: 0.1
    max_tokens: 4096
    top_p: 0.95

retry:
  max_attempts: 3
  backoff_factor: 2
  timeout_seconds: 30
```

## Step 4: Model Selection Strategy

The system uses intelligent model selection:

### Automatic Selection
```python
from app.core.generation.model_selector import ModelSelector

selector = ModelSelector()

# Simple query rewriting
model = selector.select_for_task("query_rewrite")  # Returns llama3-8b

# Complex reasoning
model = selector.select_for_task("complex_reasoning")  # Returns mixtral

# Standard RAG generation
model = selector.select_for_task("rag_generation")  # Returns llama3-70b
```

### Manual Override
```python
# Force specific model
response = groq_client.generate(
    prompt=prompt,
    model="mixtral-8x7b-32768",
    temperature=0.1
)
```

## Step 5: Usage Examples

### Basic Generation
```python
from app.groq.llama3_70b import Llama3_70B

client = Llama3_70B()

response = client.generate(
    prompt="What is quantum computing?",
    max_tokens=500,
    temperature=0.1
)

print(response.content)
print(f"Tokens used: {response.usage.total_tokens}")
print(f"Generation time: {response.usage.response_time_ms}ms")
```

### Query Rewriting (Fast Model)
```python
from app.groq.llama3_8b import Llama3_8B

rewriter = Llama3_8B()

queries = rewriter.rewrite_query(
    original_query="vacation policy",
    context="employee handbook"
)

# Returns multiple rewritten queries for better retrieval
print(queries)
# ["What is the company vacation policy?", 
#  "How many vacation days do employees get?",
#  "Employee vacation time off policy"]
```

### Complex Reasoning (Mixtral)
```python
from app.groq.mixtral import Mixtral

reasoner = Mixtral()

analysis = reasoner.analyze(
    question="Compare the benefits of remote work vs office work",
    documents=retrieved_docs,
    max_tokens=2000
)

print(analysis.reasoning_chain)
print(analysis.final_answer)
```

## Step 6: Prompt Templates

Store prompts in `groq/prompts/`:

### System Prompt (`system_prompt.txt`)
```
You are an intelligent assistant powered by Groq's Llama3 model.
Answer questions based on the provided context.
If the answer is not in the context, say so clearly.
Always cite your sources.
```

### RAG Prompt (`rag_prompt.txt`)
```
Context:
{context}

Question: {question}

Answer the question using only the context above.
Include relevant quotes and cite document sources.
```

## Step 7: Error Handling & Fallbacks

Configure fallback behavior in `app/groq/fallback_handler.py`:

```python
from app.groq.fallback_handler import FallbackHandler

handler = FallbackHandler()

# Automatic retry with exponential backoff
response = handler.generate_with_retry(
    prompt=prompt,
    primary_model="llama3-70b-8192",
    fallback_model="mixtral-8x7b-32768"
)

# Handle rate limits
if response.is_rate_limited:
    wait_time = response.retry_after_seconds
    time.sleep(wait_time)
    response = handler.retry_with_backoff(prompt)
```

## Step 8: Performance Optimization

### Streaming Responses
```python
for chunk in client.generate_stream(prompt):
    print(chunk.content, end="", flush=True)
```

### Batch Processing
```python
prompts = ["query1", "query2", "query3"]
responses = await client.batch_generate(prompts, max_concurrency=5)
```

### Caching
```python
# Enable response caching
client.enable_cache(ttl=3600)  # Cache for 1 hour

# Cached responses are instant
response = client.generate(cached_prompt)
```

## Step 9: Monitoring & Cost Tracking

### Track Usage
```python
from app.monitoring.prometheus_metrics import GroqMetrics

metrics = GroqMetrics()

# Log each request
metrics.record_request(
    model="llama3-70b-8192",
    tokens_used=response.usage.total_tokens,
    latency_ms=response.usage.response_time_ms,
    success=True
)
```

### View Dashboard
Access Groq metrics in Grafana:
- Token usage over time
- Average latency per model
- Error rates
- Cost estimates

## Step 10: Rate Limits & Quotas

Groq API limits:
- **Requests per minute**: Varies by plan
- **Tokens per minute**: Based on model
- **Concurrent requests**: Limited

### Best Practices
1. Implement request queuing
2. Use caching aggressively
3. Choose appropriate model for task
4. Monitor usage dashboard
5. Set up alerts for quota warnings

## Troubleshooting

### Common Errors

**Authentication Failed:**
```
Error: Invalid API key
Solution: Verify GROQ_API_KEY in .env.local
```

**Rate Limit Exceeded:**
```
Error: 429 Too Many Requests
Solution: Implement exponential backoff, reduce request frequency
```

**Context Window Exceeded:**
```
Error: Maximum context length exceeded
Solution: Truncate input, use smaller chunks, or switch to Mixtral (32k)
```

**Model Not Found:**
```
Error: Model 'xxx' not found
Solution: Check model name spelling, verify availability
```

## Cost Optimization

1. **Use smaller models** for simple tasks (llama3-8b)
2. **Cache frequently asked queries**
3. **Optimize prompt length**
4. **Batch similar requests**
5. **Monitor and alert on spending**

## Next Steps

- Experiment with different temperature settings
- Fine-tune prompts for your use case
- Set up comprehensive monitoring
- Implement A/B testing for models
- Explore Groq's enterprise features

## Resources

- [Groq Documentation](https://console.groq.com/docs)
- [Groq API Reference](https://console.groq.com/docs/api-reference)
- [Llama3 Model Card](https://llama.meta.com/llama3/)
- [Mixtral Model Card](https://mistral.ai/news/mixtral-of-experts/)

For support, contact: support@groq.com
