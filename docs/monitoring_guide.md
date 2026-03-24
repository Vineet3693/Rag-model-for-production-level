# Monitoring Setup Guide

## Overview
This guide covers the complete monitoring setup for the Enterprise RAG System using Prometheus, Grafana, Arize AI, and WhyLabs.

## Table of Contents
1. [Prometheus Setup](#prometheus-setup)
2. [Grafana Dashboards](#grafana-dashboards)
3. [Arize AI Integration](#arize-ai-integration)
4. [WhyLabs Integration](#whylabs-integration)
5. [Alert Configuration](#alert-configuration)

## Prometheus Setup

### Installation
```bash
docker-compose up -d prometheus
```

### Configuration
Edit `monitoring/prometheus/prometheus.yml` to add scrape targets:
- Backend metrics endpoint: `localhost:8000/metrics`
- Node exporter: `localhost:9100/metrics`

### Key Metrics Tracked
- `rag_queries_total` - Total query count
- `rag_query_latency_bucket` - Query latency histogram
- `rag_cache_hits` - Cache hit counter
- `rag_retrieval_precision` - Retrieval precision score
- `groq_requests_total` - Groq API requests
- `firebase_auth_active_users` - Active Firebase users

## Grafana Dashboards

### Access
- URL: http://localhost:3000
- Default credentials: admin/admin

### Available Dashboards
1. **RAG Overview** (`rag_overview.json`)
   - Query latency (P95)
   - Query throughput
   - Error rate gauge
   - Cache hits
   - Retrieval precision
   - Generation faithfulness

2. **Groq Performance** (`groq_metrics.json`)
   - API latency (P50, P95, P99)
   - Request rate
   - Token usage
   - Time to first token
   - Rate limit status

3. **Firebase Metrics** (`firebase_metrics.json`)
   - Firestore read/write latency
   - Storage throughput
   - Active users
   - Auth failure rate

4. **Retrieval Metrics** (`retrieval_metrics.json`)
   - Precision/Recall/NDCG
   - Retrieval latency breakdown
   - Cache hit rate
   - Vector index size

5. **Error Tracking** (`error_tracking.json`)
   - Error rates by type
   - Error trends
   - Top error messages

## Arize AI Integration

### Setup
1. Create account at https://arize.com
2. Get API key and space key
3. Update `.env.local`:
```bash
ARIZE_API_KEY=your_key
ARIZE_SPACE_KEY=your_space_key
```

### Features
- **Drift Detection**: Monitors feature and prediction drift
- **Performance Tracking**: Latency, throughput, error rates
- **Data Quality**: Completeness, uniqueness, cardinality checks
- **Embedding Monitoring**: Clustering and outlier detection

### Configuration
See `monitoring/arize/arize_config.yaml` for detailed settings.

## WhyLabs Integration

### Setup
1. Create account at https://whylabs.ai
2. Get API key and org ID
3. Update `.env.local`:
```bash
WHYLABS_API_KEY=your_key
WHYLABS_ORG_ID=your_org_id
```

### Features
- **Data Profiling**: Automatic schema inference
- **Quality Monitoring**: Completeness, distribution, outliers
- **Drift Detection**: PSI, KS-test, Chi-square methods
- **Alerting**: Slack, email, PagerDuty integration

### Configuration
See `monitoring/whylabs/whylabs_config.yaml` for detailed settings.

## Alert Configuration

### Prometheus Alerts
Configured in `monitoring/prometheus/alert_rules.yml`:
- High error rate (>5%)
- High latency (P95 > 1s)
- Low availability (<99%)
- Cache miss rate spike

### Notification Channels
1. **Slack**: Webhook URL in `.env.local`
2. **Email**: Configure SMTP in Grafana
3. **PagerDuty**: Routing key in `.env.local`

### Alert Thresholds
| Metric | Warning | Critical |
|--------|---------|----------|
| Error Rate | 2% | 5% |
| P95 Latency | 500ms | 1000ms |
| Availability | 99.5% | 99% |
| Drift Score | 0.1 | 0.2 |

## Troubleshooting

### Prometheus not scraping
- Check target health at http://localhost:9090/targets
- Verify network connectivity
- Check authentication if using secure endpoints

### Grafana dashboards empty
- Ensure Prometheus is running and scraping
- Check metric names match dashboard queries
- Verify time range selection

### Alerts not firing
- Check alert rules in Prometheus
- Verify notification channel configuration
- Check cooldown periods

## Best Practices
1. Set up alerting before going to production
2. Review dashboards daily for anomalies
3. Tune thresholds based on baseline behavior
4. Document incident responses for each alert type
5. Regularly review and update monitoring configuration
