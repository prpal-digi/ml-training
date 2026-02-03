from fastapi import HTTPException
import requests
import json 
from app.llm.factory.LLMAdapter import LLMAdapter

class HuggingFaceAdapter(LLMAdapter):
    def __init__(self, config: dict):
        self.model = config["model_name"]
        self.api_key = config["api_key"]
        self.url = config["model_url"]
        
        print(f"[HuggingFace] Initialized with model: {self.model}")
        print(f"[HuggingFace] URL: {self.url}")

    def classify(self, text, labels):
        print("=" * 80)
        print("[HuggingFace] CLASSIFY CALLED")
        print(f"[HuggingFace] Input text: {text}")
        print(f"[HuggingFace] Labels: {labels}")
        print(f"[HuggingFace] Labels type: {type(labels)}")
        print(f"[HuggingFace] Number of labels: {len(labels) if isinstance(labels, list) else 'N/A'}")
        
        payload = {
            "inputs": text,
            "parameters": {
                "candidate_labels": labels,
                "multi_label": False
            }
        }
        
        full_url = self.url + self.model
        print(f"[HuggingFace] Full URL: {full_url}")
        print(f"[HuggingFace] Payload: {json.dumps(payload, indent=2)}")
        
        headers = {"Authorization": f"Bearer {self.api_key}"}
        
        try:
            response = requests.post(full_url, headers=headers, json=payload, timeout=10)
            
            print(f"[HuggingFace] Response Status: {response.status_code}")
            print(f"[HuggingFace] Response Headers: {dict(response.headers)}")
            print(f"[HuggingFace] Response Body: {response.text[:1000]}")
            
            response.raise_for_status()
            
            result = response.json()
            print(f"[HuggingFace] Parsed Result: {json.dumps(result, indent=2)}")
            print("=" * 80)
            
            return result
            
        except requests.exceptions.RequestException as e:
            print(f"[HuggingFace ERROR] Request failed: {str(e)}")
            print(f"[HuggingFace ERROR] Response text: {response.text if 'response' in locals() else 'No response'}")
            raise HTTPException(status_code=503, detail=f"External model inference failed: {e}")
        except json.JSONDecodeError as e:
            print(f"[HuggingFace ERROR] JSON decode failed: {str(e)}")
            print(f"[HuggingFace ERROR] Response text: {response.text}")
            raise HTTPException(status_code=500, detail="Invalid response format from external model.")

    async def generate(self, prompt: str) -> str:
        # Dummy implementation to satisfy abstract method
        return str(self.classify(prompt, []))