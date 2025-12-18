from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
import json


class FeatureValue(BaseModel):
    feature_name: str = Field(..., description="The name of the feature.")
    current_value: float = Field(..., description="The current value of the feature.")

class FlinkEvent(BaseModel):
    correlation_id: str = Field(..., description="Unique ID to trace the request.")
    user_id: Optional[str] = Field(None, description="User ID associated with the request.")
    user_roles: Optional[List[str]] = Field(default_factory=list, description="Roles assigned to the user.")
    raw_query: Optional[str] = Field(None, description="The original text query (if available).")
    features: Optional[List[FeatureValue]] = Field(None, description="Feature data for anomaly detection.")
    raw_image_b64: Optional[str] = Field(None, description="Base64-encoded image, if provided.")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional metadata.")



class AnomalyFeature(BaseModel):
    feature_name: str = Field(..., description="Name of the feature (e.g., 'API_Call_Rate').")
    current_value: float = Field(..., description="The current observed numerical value.")

class AnomalyInput(BaseModel):
    correlation_id: str = Field(..., description="Unique ID to trace the request.")
    features: List[AnomalyFeature] = Field(..., description="List of numerical features for detection.")

class AnomalyModelConfig(BaseModel):
    detect_anomaly_path: str
    anomaly_threshold: float

    @classmethod
    def from_json(cls, path: str) -> "AnomalyModelConfig":
        with open(path, "r") as f:
            data = json.load(f)
        return cls(**data)

class AnomalyOutput(BaseModel):
    correlation_id: str = Field(..., description="Original request ID for tracing.")
    is_anomaly: bool = Field(..., description="True if the features are flagged as anomalous.")
    primary_metric: str = Field(..., description="The feature primarily responsible for the flag.")
    anomaly_score: float = Field(..., description="The score/probability assigned to the features (0.0 to 1.0).")
    details: Dict[str, str] = Field(..., description="Contextual details of the detection.")
