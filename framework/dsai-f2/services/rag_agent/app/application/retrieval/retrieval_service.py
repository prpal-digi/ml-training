from app.factories.embedding_factory import EmbeddingFactory
from app.factories.vector_store_factory import VectorStoreFactory
from app.domain.models.retrieval_result import RetrievalResult
from app.application.retrieval.context_builder import build_context
from qdrant_client.models import Filter, FieldCondition, MatchValue
from app.application.rerank.rerank_service import RerankService


class RetrievalService:

    def __init__(self, vector_store_type="qdrant", embedding_type="openai"):
        self.vector_store = VectorStoreFactory.create(vector_store_type)
        self.embedder = EmbeddingFactory.create(embedding_type)
        self.rerank_service = RerankService()

    def retrieve(
        self,
        collection_name: str,
        query: str,
        tenant_id: str,
        user_id: str | None,
        top_k: int = 5
        ) -> dict:

        # 1. Embed query
        query_vector = self.embedder.embed([query])[0]

        # 2. Collection guard
        if not self.vector_store.collection_exists(collection_name):
            return {"context": "", "hits": []}

        # 3. Metadata filter
        qdrant_filter = Filter(
            must=[
                FieldCondition(
                    key="tenant_id",
                    match=MatchValue(value=tenant_id)
                )
            ],
            should=[
                FieldCondition(
                    key="access_level",
                    match=MatchValue(value="public")
                ),
                FieldCondition(
                    key="user_id",
                    match=MatchValue(value=user_id)
                )
            ]
        )

        # 4. Vector search with filter
        results = self.vector_store.search(
            collection_name=collection_name,
            query_vector=query_vector,
            top_k=top_k,
            filters=qdrant_filter
        )

        # 5. Normalize
        retrieval_results = [
            RetrievalResult(
                id=str(r.id),
                score=r.score,
                payload=r.payload or {}
            )
            for r in results
        ]

        reranked_results = self.rerank_service.rerank(
            query=query,
            retrieved_chunks=retrieval_results,
            top_k=5
        )

        # 🔒 Safety fallback
        final_results = (
            reranked_results
            if reranked_results
            else retrieval_results
        )

        context = build_context(final_results)

        return {
            "context": context,
            #"hits": retrieval_results
            "hits": reranked_results
        }
