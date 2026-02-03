# import requests
# import json
# from fastapi import HTTPException
# from app.config.config import HUGGINGFACE_API_KEY
# from app.model.models import TopicModelConfig

# def run_zero_shot_classification(text: str, config: TopicModelConfig, label_type: str = "candidate_labels") -> dict:
#     labels = getattr(config, label_type, None)
#     if not labels:
#         raise HTTPException(status_code=400, detail=f"No labels found for label type '{label_type}'.")
#     headers = {"Authorization": f"Bearer {HUGGINGFACE_API_KEY}"}
#     payload = {
#         "inputs": text,
#         "parameters": {label_type: labels, "multi_label": False}
#     }
#     try:
#         response = requests.post(config.model_url+config.model_name, headers=headers, json=payload, timeout=10)
#         response.raise_for_status()
#         return response.json()
#     except requests.exceptions.RequestException as e:
#         raise HTTPException(status_code=503, detail=f"External model inference failed: {e}")
#     except json.JSONDecodeError:
#         raise HTTPException(status_code=500, detail="Invalid response format from external model.")


# app/agents/inference.py

from typing import List, Dict, Any
from fastapi import HTTPException
from app.model.models import TopicModelConfig
from app.llm.factory.LLMFactory import LLMFactory

def run_zero_shot_classification(text: str, config: TopicModelConfig, label_type: str):
    labels = getattr(config, label_type, [])
    if not labels:
        raise HTTPException(400, f"Label type '{label_type}' not found.")

    llm = LLMFactory.get_llm_client()
    return llm.classify(text, labels)



