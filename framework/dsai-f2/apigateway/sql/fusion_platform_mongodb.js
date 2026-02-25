/* =========================================================
   DATABASE
========================================================= */
use fusion_platform;

/* =========================================================
   CUSTOMERS
========================================================= */
db.createCollection("customers", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["customer_code", "customer_name", "status"],
      properties: {
        customer_code: { bsonType: "string" },
        customer_name: { bsonType: "string" },
        contact_email: { bsonType: "string" },
        contact_address: { bsonType: "string" },
        contact_phone: { bsonType: "string" },
        status: { enum: ["ACTIVE", "INACTIVE", "SUSPENDED"] },
        created_at: { bsonType: "date" },
        updated_at: { bsonType: "date" }
      }
    }
  }
});
db.customers.createIndex({ customer_code: 1 }, { unique: true });

/* =========================================================
   USERS
========================================================= */
db.createCollection("users", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["customer_id", "username", "status"],
      properties: {
        customer_id: { bsonType: "objectId" },
        username: { bsonType: "string" },
        first_name: { bsonType: "string" },
        last_name: { bsonType: "string" },
        email: { bsonType: "string" },
        status: { enum: ["ACTIVE", "INACTIVE"] },
        last_login: { bsonType: "date" },
        created_at: { bsonType: "date" },
        updated_at: { bsonType: "date" }
      }
    }
  }
});
db.users.createIndex({ customer_id: 1, username: 1 }, { unique: true });

/* =========================================================
   LICENSES
========================================================= */
db.createCollection("licenses", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["customer_id", "api_key", "status"],
      properties: {
        customer_id: { bsonType: "objectId" },
        api_key: { bsonType: "string" },
        api_key_type: { enum: ["INTERNAL", "EXTERNAL"] },
        plan: { bsonType: "string" },
        environment: { enum: ["DEV", "QA", "PROD"] },
        start_date: { bsonType: "date" },
        end_date: { bsonType: "date" },
        max_users: { bsonType: "int" },
        status: { enum: ["ACTIVE", "EXPIRED", "SUSPENDED"] },
        created_at: { bsonType: "date" }
      }
    }
  }
});
db.licenses.createIndex({ customer_id: 1, api_key: 1 }, { unique: true });

/* =========================================================
   STORAGE PROVIDER CONFIG
========================================================= */
db.createCollection("storage_provider_config", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["customer_id", "provider", "environment"],
      properties: {
        customer_id: { bsonType: "objectId" },
        provider: { enum: ["LOCAL", "AWS", "AZURE", "GCP"] },
        base_path: { bsonType: "string" },
        bucket_name: { bsonType: "string" },
        container_name: { bsonType: "string" },
        region: { bsonType: "string" },
        environment: { enum: ["DEV", "QA", "PROD"] },
        created_at: { bsonType: "date" }
      }
    }
  }
});
db.storage_provider_config.createIndex({ customer_id: 1, environment: 1 });

/* =========================================================
   FILE STORAGE
========================================================= */
db.createCollection("file_storage", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["customer_id", "file_name", "file_path", "access_level"],
      properties: {
        customer_id: { bsonType: "objectId" },
        uploaded_by: { bsonType: "objectId" },
        file_name: { bsonType: "string" },
        file_path: { bsonType: "string" },
        file_size_bytes: { bsonType: "long" },
        file_type: { bsonType: "string" },
        access_level: { enum: ["PRIVATE", "CONFIDENTIAL", "GLOBAL", "TEMP"] },
        storage_provider: { bsonType: "string" },
        checksum: { bsonType: "string" },
        virus_scan_status: { enum: ["PENDING", "CLEAN", "INFECTED"] },
        uploaded_at: { bsonType: "date" }
      }
    }
  }
});
db.file_storage.createIndex({ customer_id: 1, uploaded_at: -1 });

/* =========================================================
   FILE UPLOAD POLICIES
========================================================= */
db.createCollection("file_upload_policies", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["customer_id", "policy_name"],
      properties: {
        customer_id: { bsonType: "objectId" },
        policy_name: { bsonType: "string" },
        max_file_size_mb: { bsonType: "int" },
        allowed_file_types: { bsonType: "array" },
        blocked_file_types: { bsonType: "array" },
        require_virus_scan: { bsonType: "bool" },
        is_active: { bsonType: "bool" }
      }
    }
  }
});

/* =========================================================
   USER TOKENS
========================================================= */
db.createCollection("user_tokens", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["user_id", "token", "token_expiration_time"],
      properties: {
        user_id: { bsonType: "objectId" },
        token: { bsonType: "string" },
        token_expiration_time: { bsonType: "date" },
        created_at: { bsonType: "date" }
      }
    }
  }
});
db.user_tokens.createIndex({ user_id: 1 });
db.user_tokens.createIndex(
  { token_expiration_time: 1 },
  { expireAfterSeconds: 0 }
);

db.createCollection("roles", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["_id", "role_name"],
      properties: {
        _id: {
          bsonType: "long",
          description: "role_id (primary key)"
        },
        role_name: {
          bsonType: "string",
          description: "role name"
        },
        role_scope: {
          bsonType: "string"
        },
        description: {
          bsonType: "string"
        }
      }
    }
  }
});

db.roles.createIndex(
  { role_name: 1, role_scope: 1 },
  { unique: true }
)

db.createCollection("user_roles", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["user_id", "role_id"],
      properties: {
        user_id: {
          bsonType: "long",
          description: "references users._id"
        },
        role_id: {
          bsonType: "long",
          description: "references roles._id"
        },
        assigned_at: {
          bsonType: "date",
          description: "assignment timestamp"
        }
      }
    }
  }
});

db.user_roles.createIndex(
  { user_id: 1, role_id: 1 },
  { unique: true }
)

/* =========================================================
   AI MODELS
========================================================= */
db.createCollection("ai_models", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["model_name", "provider"],
      properties: {
        model_name: { bsonType: "string" },
        provider: { bsonType: "string" },
        modality: { bsonType: "string" },
        default_version: { bsonType: "string" }
      }
    }
  }
});

/* =========================================================
   AI MODEL KEYS
========================================================= */
db.createCollection("ai_model_keys", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["customer_id", "ai_model_id"],
      properties: {
        customer_id: { bsonType: "objectId" },
        ai_model_id: { bsonType: "objectId" },
        api_key_encrypted: { bsonType: "string" },
        is_active: { bsonType: "bool" },
        scope: { enum: ["DEV", "QA", "PROD"] }
      }
    }
  }
});

/* =========================================================
   IDP CONFIG
========================================================= */
db.createCollection("idp_config", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["provider", "protocol"],
      properties: {
        provider: { bsonType: "string" },
        protocol: { enum: ["OIDC", "SAML"] },
        client_id: { bsonType: "string" },
        issuer_url: { bsonType: "string" },
        config_json: { bsonType: "object" },
        is_enabled: { bsonType: "bool" }
      }
    }
  }
});
