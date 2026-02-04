from app.infrastructure.embeddings.openai_embedding import OpenAIEmbeddingProvider


class EmbeddingFactory:

    @staticmethod
    def create(provider: str):
        provider = provider.lower()

        if provider == "openai":
            return OpenAIEmbeddingProvider()

        raise ValueError(f"Unsupported embedding provider: {provider}")
