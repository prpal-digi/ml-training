"""
Import all models here so SQLAlchemy metadata is fully populated.
"""
from app.models.customer                import Customer
from app.models.user                    import User
from app.models.license                 import License
from app.models.file_storage            import FileStorage
from app.models.storage_provider_config import StorageProviderConfig
from app.models.idp_config              import IDPConfig
from app.models.fusion_config           import FusionConfig
from app.models.roles                   import Role, user_roles
from app.models.ai_models               import AIModel, AIModelKey
from app.models.tools_integration       import ToolsIntegration
from app.models.user_tokens             import UserToken
from app.models.file_upload_policies    import FileUploadPolicy
from app.models.service_enablement      import (
    ServiceEnablement, DataModel, OnboardingChecklist, CustomerOnboardingChecklist
)
