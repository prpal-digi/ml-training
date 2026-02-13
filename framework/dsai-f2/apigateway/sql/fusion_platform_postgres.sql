-- =========================================================
-- ENUM TYPES
-- =========================================================
CREATE TYPE customer_status_enum AS ENUM ('ACTIVE','INACTIVE','SUSPENDED');
CREATE TYPE user_status_enum AS ENUM ('ACTIVE','INACTIVE');
CREATE TYPE license_status_enum AS ENUM ('ACTIVE','EXPIRED','SUSPENDED');
CREATE TYPE env_enum AS ENUM ('DEV','QA','PROD');
CREATE TYPE access_level_enum AS ENUM ('PRIVATE','CONFIDENTIAL','GLOBAL','TEMP');
CREATE TYPE virus_scan_status_enum AS ENUM ('PENDING','CLEAN','INFECTED');

-- =========================================================
-- CUSTOMERS
-- =========================================================
CREATE TABLE customers (
    customer_id BIGSERIAL PRIMARY KEY,
    customer_code VARCHAR(100) UNIQUE NOT NULL,
    customer_name VARCHAR(255) NOT NULL,
    contact_email VARCHAR(255),
    contact_address VARCHAR(500),
    contact_phone VARCHAR(50),
    status customer_status_enum,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- =========================================================
-- USERS
-- =========================================================
CREATE TABLE users (
    user_id BIGSERIAL PRIMARY KEY,
    customer_id BIGINT,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    username VARCHAR(100) UNIQUE,
    password_hash VARCHAR(255),
    email VARCHAR(255),
    status user_status_enum,
    last_login TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- =========================================================
-- LICENSES
-- =========================================================
CREATE TABLE licenses (
    license_id BIGSERIAL PRIMARY KEY,
    customer_id BIGINT REFERENCES customers(customer_id),
    api_key VARCHAR(255),
    api_key_type VARCHAR(50),
    plan VARCHAR(100),
    environment env_enum,
    start_date DATE,
    end_date DATE,
    max_users INT,
    status license_status_enum,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- =========================================================
-- STORAGE PROVIDER CONFIG
-- =========================================================
CREATE TABLE storage_provider_config (
    storage_provider_id BIGSERIAL PRIMARY KEY,
    customer_id BIGINT REFERENCES customers(customer_id),
    provider VARCHAR(50),
    bucket_name VARCHAR(255),
    container_name VARCHAR(255),
    base_path VARCHAR(500),
    region VARCHAR(100),
    project_id VARCHAR(255),
    endpoint_url VARCHAR(255),
    environment env_enum,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- =========================================================
-- FILE STORAGE
-- =========================================================
CREATE TABLE file_storage (
    file_id UUID PRIMARY KEY,
    customer_id BIGINT REFERENCES customers(customer_id),
    uploaded_by BIGINT REFERENCES users(user_id),
    file_name VARCHAR(255),
    file_path TEXT,
    file_size_bytes BIGINT,
    file_type VARCHAR(50),
    storage_provider VARCHAR(50),
    checksum VARCHAR(128),
    access_level access_level_enum,
    virus_scan_status virus_scan_status_enum,
    virus_scan_date TIMESTAMPTZ,
    status VARCHAR(50),
    uploaded_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- =========================================================
-- FILE UPLOAD POLICIES
-- =========================================================
CREATE TABLE file_upload_policies (
    policy_id BIGSERIAL PRIMARY KEY,
    customer_id BIGINT REFERENCES customers(customer_id),
    policy_name VARCHAR(255),
    policy_description TEXT,
    max_file_size_mb INT,
    allowed_file_types JSONB,
    blocked_file_types JSONB,
    max_files_per_user_daily INT,
    max_total_storage_gb DECIMAL(10,2),
    require_virus_scan BOOLEAN,
    is_active BOOLEAN,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- =========================================================
-- USER TOKENS
-- =========================================================
CREATE TABLE user_tokens (
    token_id BIGSERIAL PRIMARY KEY,
    user_id BIGINT REFERENCES users(user_id),
    token TEXT,
    token_expiration_time TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- =========================================================
-- ROLES
-- =========================================================
CREATE TABLE roles (
    role_id BIGSERIAL PRIMARY KEY,
    role_name VARCHAR(100),
    role_scope VARCHAR(100),
    description VARCHAR(255)
);
-- =========================================================
-- USER ROLES
-- =========================================================
CREATE TABLE user_roles (
  user_id     BIGINT NOT NULL,
  role_id     BIGINT NOT NULL,
  assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

  PRIMARY KEY (user_id, role_id),
  FOREIGN KEY (user_id) REFERENCES users(user_id),
  FOREIGN KEY (role_id) REFERENCES roles(role_id)
);



-- =========================================================
-- AI MODELS
-- =========================================================
CREATE TABLE ai_models (
    ai_model_id BIGSERIAL PRIMARY KEY,
    model_name VARCHAR(255),
    provider VARCHAR(50),
    model_url TEXT,
    modality VARCHAR(50),
    default_version VARCHAR(50),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- =========================================================
-- AI MODEL KEYS
-- =========================================================
CREATE TABLE ai_model_keys (
    api_key_id BIGSERIAL PRIMARY KEY,
    customer_id BIGINT REFERENCES customers(customer_id),
    ai_model_id BIGINT REFERENCES ai_models(ai_model_id),
    api_key_encrypted TEXT,
    is_active BOOLEAN,
    scope env_enum,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- =========================================================
-- FUSION CONFIG
-- =========================================================
CREATE TABLE fusion_config (
    fusion_config_id BIGSERIAL PRIMARY KEY,
    customer_id BIGINT REFERENCES customers(customer_id),
    external_auth_required BOOLEAN,
    environment env_enum,
    status VARCHAR(50),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- =========================================================
-- SERVICE ENABLEMENT
-- =========================================================
CREATE TABLE service_enablement (
    service_id BIGSERIAL PRIMARY KEY,
    fusion_config_id BIGINT REFERENCES fusion_config(fusion_config_id),
    service_code VARCHAR(100),
    service_name VARCHAR(255),
    is_enabled BOOLEAN,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- =========================================================
-- DATA MODELS
-- =========================================================
CREATE TABLE data_models (
    data_model_id BIGSERIAL PRIMARY KEY,
    fusion_config_id BIGINT REFERENCES fusion_config(fusion_config_id),
    data_model_name VARCHAR(255),
    data_model_version VARCHAR(50),
    storage_type VARCHAR(50),
    is_active BOOLEAN,
    metadata JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- =========================================================
-- IDP CONFIG
-- =========================================================
CREATE TABLE idp_config (
    idp_id BIGSERIAL PRIMARY KEY,
    fusion_config_id BIGINT REFERENCES fusion_config(fusion_config_id),
    provider VARCHAR(50),
    protocol VARCHAR(50),
    client_id VARCHAR(255),
    client_secret_encrypted TEXT,
    issuer_url TEXT,
    redirect_url TEXT,
    scopes JSONB,
    metadata_xml TEXT,
    config_json JSONB,
    is_enabled BOOLEAN,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
