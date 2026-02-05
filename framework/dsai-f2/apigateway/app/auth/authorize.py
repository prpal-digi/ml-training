#from app.db.db_operations import resolve_tenant_and_user
#__all__ = ["resolve_tenant_and_user"]
from app.db.factory import get_db

def validate_tenant_and_user(tenant, username, api_key):
    return get_db().validate_tenant_and_user(tenant, username, api_key)
