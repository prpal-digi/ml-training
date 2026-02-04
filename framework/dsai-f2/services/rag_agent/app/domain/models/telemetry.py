from dataclasses import dataclass, field
from typing import List, Dict, Any
from datetime import datetime


@dataclass
class RetrievalTelemetry:
    correlation_id: str
    tenant_id: str
    user_id: str
    query: str
    retrieved_chunk_ids: List[str]
    retrieval_scores: List[float]
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class RerankTelemetry:
    correlation_id: str
    original_order: List[str]
    reranked_order: List[str]
    rerank_scores: List[float]
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class LlmTelemetry:
    correlation_id: str
    model: str
    prompt_tokens: int | None
    completion_tokens: int | None
    latency_ms: int
    answer: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
