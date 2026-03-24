"""Analytics Models"""
from pydantic import BaseModel
from typing import Dict, Any, List
from datetime import datetime


class AnalyticsMetrics(BaseModel):
    total_queries: int
    total_documents: int
    avg_response_time: float
    cache_hit_rate: float
    user_count: int


class QueryStats(BaseModel):
    date: str
    query_count: int
    avg_response_time: float
    unique_users: int


class UsageReport(BaseModel):
    period_start: str
    period_end: str
    total_queries: int
    total_tokens_used: int
    top_queries: List[Dict[str, Any]]
    error_rate: float
