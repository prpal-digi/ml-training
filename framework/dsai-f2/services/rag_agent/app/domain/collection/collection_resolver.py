# app/domain/collection/collection_resolver.py

from app.domain.models.collection_context import CollectionContext
from app.domain.models.rag_request import RAGRequest


class CollectionResolver:
    DEFAULT_TEMP_TTL = 86400  # 24 hours

    @staticmethod
    def resolve(request: RAGRequest) -> CollectionContext:
        tenant_id = request.tenant_id
        user_id = request.user_id

        # Detect access level (v1: assume uniform access_level per request)
        access_level = CollectionResolver._detect_access_level(request)

        # -------- Injection or Mixed --------
        if request.request_type in ("injection", "mixed"):

            # Private data → always user-scoped
            if access_level == "private":
                return CollectionContext(
                    collection_name=(
                        f"tenant_{tenant_id}_user_{user_id}_collection"
                    ).lower(),
                    collection_type="user",
                    tenant_id=tenant_id,
                    user_id=user_id,
                    ttl_seconds=None,
                    ephemeral=False
                )

            # Public data → shared collection
            if request.persist:
                return CollectionContext(
                    collection_name=(
                        f"tenant_{tenant_id}_shared_collection"
                    ).lower(),
                    collection_type="shared",
                    tenant_id=tenant_id,
                    user_id=None,
                    ttl_seconds=None,
                    ephemeral=False
                )

            # Non-persistent → temp collection
            return CollectionContext(
                collection_name=f"temp_{request.correlation_id}".lower(),
                collection_type="temp",
                tenant_id=tenant_id,
                user_id=user_id,
                ttl_seconds=CollectionResolver.DEFAULT_TEMP_TTL,
                ephemeral=True
            )

        # -------- Retrieval only --------
        return CollectionContext(
            collection_name=f"tenant_{tenant_id}_shared_collection".lower(),
            collection_type="shared",
            tenant_id=tenant_id,
            user_id=None,
            ttl_seconds=None,
            ephemeral=False
        )

    @staticmethod
    def _detect_access_level(request: RAGRequest) -> str:
        """
        If any file is private → treat request as private
        """
        for f in request.files:
            if f.access_level and f.access_level.lower() == "private":
                return "private"
        return "public"
