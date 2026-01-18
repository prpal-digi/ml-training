from datetime import datetime
from typing import Dict, Any


class RouterRequest:

    @staticmethod
    def build(msg: Dict[str, Any], agent_metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        agent_metadata = agent_metadata or {}

        # ----- Extract Top Level -----
        correlation_id = msg.get("correlation_id")
        request_type = msg.get("request_type")
        raw_query = msg.get("raw_text_query", "")

        channel_type = msg.get("channel_type")
        source_system = msg.get("source_system")
        locale = msg.get("locale")
        request_timestamp = msg.get("request_timestamp")
        session_id = msg.get("session_id")
        client_ip = msg.get("client_ip")

        execution_params = msg.get("execution_params", {})
        files = msg.get("files", [])

        # ----- Extract User Info -----
        user_info = msg.get("user_info", {})

        identity = user_info.get("identity", {})
        user_id = identity.get("user_id")
        user_email = identity.get("email")
        user_name = identity.get("name")
        tenant_id = identity.get("tenant_id")

        auth = user_info.get("auth", {})
        api_key = auth.get("api_key")
        use_idp = auth.get("use_idp", False)
        idp_type = auth.get("idp_type")
        idp_server = auth.get("idp_server", {})

        idp_issuer_url = idp_server.get("issuer_url")
        idp_client_id = idp_server.get("client_id")
        idp_client_secret = idp_server.get("client_secret")
        idp_scopes = idp_server.get("scopes", [])
        saml_metadata_url = idp_server.get("saml_metadata_url")

        id_token = auth.get("id_token")
        access_token = auth.get("access_token")
        internal_token = auth.get("internal_token")

        license_info = user_info.get("license", {})
        license_plan = license_info.get("plan")
        subscription_level = license_info.get("subscription_level")
        rate_limit = license_info.get("rate_limit")

        rbac = user_info.get("rbac", {})
        roles = rbac.get("roles", [])
        permissions = rbac.get("permissions", [])

        abac = user_info.get("abac", {})
        department = abac.get("department")
        country = abac.get("country")
        groups = abac.get("groups", [])
        security_level = abac.get("security_level")

        # ----- Extract Action -----
        action = msg.get("action", {})
        action_performed = action.get("actionPerformed")
        action_payload = action.get("payload", {})

        # ----- Build Router Request -----
        router_request = {
            "correlation_id": correlation_id,
            "request_type": request_type,
            "raw_text_query": raw_query,

            "user_info": {
                "identity": {
                    "user_id": user_id,
                    "email": user_email or None,
                    "name": user_name or None,
                    "tenant_id": tenant_id or None
                },
                "auth": {
                    "api_key": api_key or None,
                    "use_idp": use_idp or False,
                    "idp_type": idp_type or None,
                    "idp_server": {
                        "issuer_url": idp_issuer_url or None,
                        "client_id": idp_client_id or None,
                        "client_secret": idp_client_secret or None,
                        "scopes": idp_scopes or [],
                        "saml_metadata_url": saml_metadata_url or None
                    },
                    "id_token": id_token or None,
                    "access_token": access_token or None,
                    "internal_token": internal_token or None
                },
                "license": {
                    "tenant_id": tenant_id or None,
                    "plan": license_plan or None,
                    "subscription_level": subscription_level or None,
                    "rate_limit": rate_limit or None
                },
                "rbac": {
                    "roles": roles or [],
                    "permissions": permissions or []
                },
                "abac": {
                    "department": department or None,
                    "country": country or None,
                    "groups": groups or [],
                    "security_level": security_level or None
                }
            },

            "action": {
                "actionPerformed": action_performed or None,
                "payload": action_payload or {}
            },

            "files": files if files else [],

            "execution_params": {
                "agent_metadata": agent_metadata,
                **(execution_params or {})
            },

            "channel_type": channel_type or None,
            "source_system": source_system or None,
            "locale": locale or None,
            "request_timestamp": request_timestamp or datetime.utcnow().isoformat(),
            "session_id": session_id or None,
            "client_ip": client_ip or None
        }

        return router_request
