from typing import List
from app.domain.ports.embedding import EmbeddingProvider
import random


class OpenAIEmbeddingProvider(EmbeddingProvider):

    def embed(self, texts: List[str]) -> List[List[float]]:
        # v1 stub: generate fake vectors
        return [[random.random() for _ in range(1536)] for _ in texts]
