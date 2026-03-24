# RAG Evaluation Guide

## Overview
This guide explains how to evaluate your RAG system using multiple frameworks: RAGAS, TruLens, and DeepEval.

## Evaluation Metrics

### RAGAS Metrics
- **Faithfulness**: Does the answer follow from the context?
- **Answer Relevancy**: Is the answer relevant to the question?
- **Context Precision**: Are relevant documents ranked higher?
- **Context Recall**: Did we retrieve all relevant information?

### TruLens Metrics
- **Groundedness**: Is the answer grounded in retrieved context?
- **Relevance**: Is the response relevant to the query?
- **Coherence**: Is the response well-written and logical?

### DeepEval Metrics
- **Correctness**: Is the answer factually correct?
- **Faithfulness**: Consistency with source material
- **Answer Relevancy**: Relevance to the question
- **Contextual Relevancy**: Quality of retrieved context

## Quick Start

### Run All Evaluations
```bash
cd enterprise-rag-system

# Run complete evaluation suite
python evaluation/scripts/run_ragas.py
python evaluation/scripts/run_trulens.py
python evaluation/scripts/run_deepeval.py

# Generate comprehensive report
python evaluation/scripts/generate_report.py
```

## RAGAS Evaluation

### Setup
```bash
pip install ragas datasets
```

### Run Evaluation
```bash
python evaluation/scripts/run_ragas.py \
  --dataset evaluation/datasets/golden_dataset.json \
  --model llama3-70b-8192 \
  --output evaluation/reports/ragas_report_latest.json
```

### Configuration
Edit `evaluation/ragas_config.yaml`:

```yaml
metrics:
  faithfulness:
    enabled: true
    threshold: 0.7
    
  answer_relevancy:
    enabled: true
    threshold: 0.75
    
  context_precision:
    enabled: true
    threshold: 0.7
    
  context_recall:
    enabled: true
    threshold: 0.7

llm:
  model: "llama3-70b-8192"
  temperature: 0.1
  
embeddings:
  model: "BAAI/bge-large-en-v1.5"

dataset:
  path: "evaluation/datasets/golden_dataset.json"
  sample_size: 100
```

### Example Results
```json
{
  "faithfulness": 0.92,
  "answer_relevancy": 0.89,
  "context_precision": 0.91,
  "context_recall": 0.88,
  "overall_score": 0.90
}
```

## TruLens Evaluation

### Setup
```bash
pip install trulens-eval
```

### Run Evaluation
```bash
python evaluation/scripts/run_trulens.py \
  --config evaluation/trulens_config.yaml \
  --output evaluation/reports/trulens_report_latest.json
```

### Configuration
Edit `evaluation/trulens_config.yaml`:

```yaml
evaluator:
  groundedness:
    enabled: true
    threshold: 0.75
    
  relevance:
    enabled: true
    threshold: 0.8
    
  coherence:
    enabled: true
    threshold: 0.85

database:
  type: "sqlite"
  path: "./trulens.db"

dashboard:
  enabled: true
  port: 8501
```

### Launch Dashboard
```bash
trulens_eval_dashboard --port 8501
```

## DeepEval Evaluation

### Setup
```bash
pip install deepeval
```

### Run Tests
```bash
python evaluation/scripts/run_deepeval.py \
  --test-file backend/tests/evaluation/test_deepeval_cases.py \
  --output evaluation/reports/deepeval_report.json
```

### Write Test Cases
```python
from deepeval import assert_test
from deepeval.metrics import FaithfulnessMetric, AnswerRelevancyMetric
from deepeval.test_case import LLMTestCase

def test_vacation_policy_query():
    metric = FaithfulnessMetric(threshold=0.7)
    
    test_case = LLMTestCase(
        input="What is the vacation policy?",
        actual_output="Employees get 20 days of PTO.",
        retrieval_context=["Employees are entitled to 20 days..."]
    )
    
    assert_test(test_case, [metric])
```

### Configuration
Edit `evaluation/deepeval_config.yaml`:

```yaml
metrics:
  faithfulness:
    threshold: 0.7
    model: "gpt-4"
    
  answer_relevancy:
    threshold: 0.75
    
  contextual_relevancy:
    threshold: 0.7

reporting:
  format: "json"
  include_details: true
```

## Golden Dataset Creation

### Format
`evaluation/datasets/golden_dataset.json`:

```json
{
  "examples": [
    {
      "id": "q1",
      "question": "What is the vacation policy?",
      "expected_answer": "Employees receive 20 days of paid time off annually.",
      "context": ["Employee handbook section 5.2: Vacation Policy..."],
      "source_documents": ["handbook.pdf#page15"],
      "difficulty": "easy",
      "category": "hr_policy"
    }
  ]
}
```

### Create from Production Data
```bash
python scripts/seed_test_data.py \
  --source firestore \
  --output evaluation/datasets/golden_dataset.json \
  --sample-size 100
```

## Continuous Evaluation

### CI/CD Integration
Add to `.github/workflows/rag-evaluation.yml`:

```yaml
name: RAG Evaluation

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  evaluate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Run RAGAS
        run: python evaluation/scripts/run_ragas.py
        
      - name: Check Scores
        run: |
          python -c "
          import json
          with open('evaluation/reports/ragas_report_latest.json') as f:
            scores = json.load(f)
          assert scores['faithfulness'] > 0.7, 'Faithfulness too low'
          assert scores['answer_relevancy'] > 0.75, 'Relevancy too low'
          "
```

### Scheduled Evaluations
Run daily evaluations:

```bash
# Add to crontab
0 2 * * * cd /path/to/project && python evaluation/scripts/run_ragas.py >> logs/evaluation.log 2>&1
```

## Performance Optimization

### Batch Evaluation
```python
from evaluation.scripts.run_ragas import batch_evaluate

results = batch_evaluate(
    queries=test_queries,
    batch_size=10,
    max_workers=4
)
```

### Caching Results
```bash
# Enable result caching
export RAGAS_CACHE_DIR="./cache/ragas"
python evaluation/scripts/run_ragas.py --use-cache
```

## Interpreting Results

### Score Thresholds

| Metric | Excellent | Good | Needs Improvement |
|--------|-----------|------|-------------------|
| Faithfulness | > 0.9 | 0.7-0.9 | < 0.7 |
| Answer Relevancy | > 0.85 | 0.7-0.85 | < 0.7 |
| Context Precision | > 0.85 | 0.7-0.85 | < 0.7 |
| Context Recall | > 0.85 | 0.7-0.85 | < 0.7 |
| Groundedness | > 0.9 | 0.75-0.9 | < 0.75 |

### Common Issues & Solutions

**Low Faithfulness:**
- Improve prompt engineering
- Add stronger guardrails
- Use better reranking

**Low Context Recall:**
- Increase top_k retrieval
- Improve chunking strategy
- Use hybrid search

**Low Answer Relevancy:**
- Better query rewriting
- Improve prompt templates
- Fine-tune temperature

## Generating Reports

### Comprehensive Report
```bash
python evaluation/scripts/generate_report.py \
  --include-ragas \
  --include-trulens \
  --include-deepeval \
  --output evaluation/reports/evaluation_summary.json \
  --format html
```

### Report Contents
- Overall system score
- Metric breakdown
- Trend analysis
- Failed test cases
- Recommendations

### View HTML Report
```bash
open evaluation/reports/evaluation_summary.html
```

## A/B Testing

### Compare Configurations
```bash
# Test different chunk sizes
python evaluation/scripts/run_ragas.py --chunk-size 256 --output results_chunk_256.json
python evaluation/scripts/run_ragas.py --chunk-size 512 --output results_chunk_512.json
python evaluation/scripts/run_ragas.py --chunk-size 1024 --output results_chunk_1024.json

# Compare results
python -c "
import pandas as pd
results = pd.read_json('results_chunk_*.json', lines=True)
print(results.groupby('chunk_size').mean())
"
```

## Best Practices

1. **Evaluate regularly**: Run evaluations weekly or after major changes
2. **Use diverse test cases**: Cover different query types and difficulties
3. **Track trends**: Monitor metrics over time, not just absolute values
4. **Set thresholds**: Define minimum acceptable scores
5. **Investigate failures**: Analyze low-scoring examples manually
6. **Iterate**: Use insights to improve retrieval and generation

## Resources

- [RAGAS Documentation](https://docs.ragas.io)
- [TruLens Documentation](https://truera.com/trulens/)
- [DeepEval Documentation](https://docs.confident-ai.com/)
- [RAG Evaluation Best Practices](https://arxiv.org/abs/2309.01431)

For questions: evaluation@enterprise-rag.local
