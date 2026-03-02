"""
Admin gateway — IDP Config request/response schemas
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from datetime import datetime
from enum import Enum


class IDPProvider(str, Enum):
    OKTA     = "OKTA"
    AZURE_AD = "AZURE_AD"
    KEYCLOAK = "KEYCLOAK"


class IDPProtocol(str, Enum):
    OIDC = "OIDC"
    SAML = "SAML"


class CreateIDPConfigRequest(BaseModel):
    fusion_config_id:        int
    provider:                IDPProvider
    protocol:                IDPProtocol
    client_id:               Optional[str]       = None
    client_secret:           Optional[str]       = None    # will be encrypted before storing
    issuer_url:              Optional[str]       = None
    redirect_url:            Optional[str]       = None
    scopes:                  Optional[List[str]] = None
    saml_metadata_url:       Optional[str]       = None
    config_json:             Optional[Dict[str, Any]] = None
    is_enabled:              Optional[bool]      = True


class UpdateIDPConfigRequest(BaseModel):
    client_id:     Optional[str]       = None
    client_secret: Optional[str]       = None
    issuer_url:    Optional[str]       = None
    redirect_url:  Optional[str]       = None
    scopes:        Optional[List[str]] = None
    is_enabled:    Optional[bool]      = None


class IDPConfigResponse(BaseModel):
    idp_id:           int
    fusion_config_id: Optional[int]  = None
    provider:         Optional[str]  = None
    protocol:         Optional[str]  = None
    client_id:        Optional[str]  = None
    issuer_url:       Optional[str]  = None
    redirect_url:     Optional[str]  = None
    scopes:           Optional[List[str]] = None
    is_enabled:       Optional[bool] = None
    created_at:       Optional[datetime] = None

    model_config = {"from_attributes": True}
