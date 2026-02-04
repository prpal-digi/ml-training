from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class RerankedChunk:
    id: str
    score: float
    payload: Dict[str, Any]
