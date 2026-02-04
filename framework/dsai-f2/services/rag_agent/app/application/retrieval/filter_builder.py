from qdrant_client.models import Filter, FieldCondition, MatchValue


class QdrantFilterBuilder:

    @staticmethod
    def build(
        tenant_id: str,
        user_id: str | None = None,
        include_private: bool = True
    ) -> Filter:
        """
        Builds Qdrant filter enforcing access rules.
        """

        must_conditions = [
            FieldCondition(
                key="tenant_id",
                match=MatchValue(value=tenant_id)
            )
        ]

        should_conditions = [
            FieldCondition(
                key="access_level",
                match=MatchValue(value="public")
            )
        ]

        if include_private and user_id:
            should_conditions.append(
                FieldCondition(
                    key="user_id",
                    match=MatchValue(value=user_id)
                )
            )

        return Filter(
            must=must_conditions,
            should=should_conditions
        )
