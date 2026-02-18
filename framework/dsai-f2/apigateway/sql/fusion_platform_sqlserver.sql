/* =========================================================
   CUSTOMERS
========================================================= */
CREATE TABLE customers (
    customer_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    customer_code NVARCHAR(100) NOT NULL UNIQUE,
    customer_name NVARCHAR(255) NOT NULL,
    contact_email NVARCHAR(255),
    contact_address NVARCHAR(500),
    contact_phone NVARCHAR(50),
    status NVARCHAR(50),
    created_at DATETIME2 DEFAULT SYSUTCDATETIME(),
    updated_at DATETIME2 DEFAULT SYSUTCDATETIME()
);

----------------------------------------------------------

CREATE TABLE users (
    user_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    customer_id BIGINT,
    first_name NVARCHAR(100),
    last_name NVARCHAR(100),
    username NVARCHAR(100) NOT NULL UNIQUE,
    password_hash NVARCHAR(255),
    email NVARCHAR(255),
    status NVARCHAR(50),
    last_login DATETIME2,
    created_at DATETIME2 DEFAULT SYSUTCDATETIME(),
    updated_at DATETIME2 DEFAULT SYSUTCDATETIME(),
);

----------------------------------------------------------

CREATE TABLE licenses (
    license_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    customer_id BIGINT NOT NULL,
    api_key NVARCHAR(255),
    api_key_type NVARCHAR(50),
    plan NVARCHAR(100),
    environment NVARCHAR(50),
    start_date DATE,
    end_date DATE,
    max_users INT,
    status NVARCHAR(50),
    created_at DATETIME2 DEFAULT SYSUTCDATETIME(),
    CONSTRAINT fk_licenses_customer
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

----------------------------------------------------------

CREATE TABLE storage_provider_config (
    storage_provider_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    customer_id BIGINT NOT NULL,
    provider NVARCHAR(50),
    bucket_name NVARCHAR(255),
    container_name NVARCHAR(255),
    base_path NVARCHAR(500),
    region NVARCHAR(100),
    project_id NVARCHAR(255),
    endpoint_url NVARCHAR(255),
    environment NVARCHAR(50),
    created_at DATETIME2 DEFAULT SYSUTCDATETIME(),
    updated_at DATETIME2 DEFAULT SYSUTCDATETIME(),
    CONSTRAINT fk_storage_customer
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

----------------------------------------------------------

CREATE TABLE file_storage (
    file_id UNIQUEIDENTIFIER PRIMARY KEY,
    customer_id BIGINT NOT NULL,
    uploaded_by BIGINT,
    file_name NVARCHAR(255),
    file_path NVARCHAR(MAX),
    file_size_bytes BIGINT,
    file_type NVARCHAR(50),
    storage_provider NVARCHAR(50),
    checksum NVARCHAR(128),
    access_level NVARCHAR(50),
    virus_scan_status NVARCHAR(50),
    virus_scan_date DATETIME2,
    status NVARCHAR(50),
    uploaded_at DATETIME2 DEFAULT SYSUTCDATETIME(),
    updated_at DATETIME2 DEFAULT SYSUTCDATETIME(),
    CONSTRAINT fk_fs_customer
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    CONSTRAINT fk_fs_user
        FOREIGN KEY (uploaded_by) REFERENCES users(user_id)
);

----------------------------------------------------------

CREATE TABLE file_upload_policies (
    policy_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    customer_id BIGINT NOT NULL,
    policy_name NVARCHAR(255),
    policy_description NVARCHAR(MAX),
    max_file_size_mb INT,
    allowed_file_types NVARCHAR(MAX),
    blocked_file_types NVARCHAR(MAX),
    max_files_per_user_daily INT,
    max_total_storage_gb DECIMAL(10,2),
    require_virus_scan BIT,
    is_active BIT,
    created_at DATETIME2 DEFAULT SYSUTCDATETIME(),
    updated_at DATETIME2 DEFAULT SYSUTCDATETIME(),
    CONSTRAINT fk_policy_customer
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

----------------------------------------------------------

CREATE TABLE user_tokens (
    token_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    user_id BIGINT NOT NULL,
    token NVARCHAR(MAX),
    token_expiration_time DATETIME2,
    created_at DATETIME2 DEFAULT SYSUTCDATETIME(),
    updated_at DATETIME2 DEFAULT SYSUTCDATETIME(),
    CONSTRAINT fk_tokens_user
        FOREIGN KEY (user_id) REFERENCES users(user_id)
);

----------------------------------------------------------

CREATE TABLE roles (
    role_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    role_name NVARCHAR(100),
    role_scope NVARCHAR(100),
    description NVARCHAR(255)
);
--------------------------------------------------------
CREATE TABLE user_roles (
  user_id     BIGINT NOT NULL,
  role_id     BIGINT NOT NULL,
  assigned_at DATETIME2 DEFAULT SYSDATETIME(),
  CONSTRAINT pk_user_roles PRIMARY KEY (user_id, role_id),
  CONSTRAINT fk_ur_user FOREIGN KEY (user_id) REFERENCES users(user_id),
  CONSTRAINT fk_ur_role FOREIGN KEY (role_id) REFERENCES roles(role_id)
);

----------------------------------------------------------

CREATE TABLE ai_models (
    ai_model_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    model_name NVARCHAR(255),
    provider NVARCHAR(50),
    model_url NVARCHAR(MAX),
    modality NVARCHAR(50),
    default_version NVARCHAR(50),
    created_at DATETIME2 DEFAULT SYSUTCDATETIME()
);

----------------------------------------------------------

CREATE TABLE ai_model_keys (
    api_key_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    customer_id BIGINT NOT NULL,
    ai_model_id BIGINT NOT NULL,
    api_key_encrypted NVARCHAR(MAX),
    is_active BIT,
    scope NVARCHAR(50),
    created_at DATETIME2 DEFAULT SYSUTCDATETIME(),
    CONSTRAINT fk_keys_customer
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    CONSTRAINT fk_keys_model
        FOREIGN KEY (ai_model_id) REFERENCES ai_models(ai_model_id)
);

----------------------------------------------------------

CREATE TABLE fusion_config (
    fusion_config_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    customer_id BIGINT NOT NULL,
    external_auth_required BIT,
    environment NVARCHAR(50),
    status NVARCHAR(50),
    created_at DATETIME2 DEFAULT SYSUTCDATETIME(),
    updated_at DATETIME2 DEFAULT SYSUTCDATETIME(),
    CONSTRAINT fk_fusion_customer
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

----------------------------------------------------------

CREATE TABLE service_enablement (
    service_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    fusion_config_id BIGINT NOT NULL,
    service_code NVARCHAR(100),
    service_name NVARCHAR(255),
    is_enabled BIT,
    created_at DATETIME2 DEFAULT SYSUTCDATETIME(),
    CONSTRAINT fk_service_fusion
        FOREIGN KEY (fusion_config_id) REFERENCES fusion_config(fusion_config_id)
);

----------------------------------------------------------

CREATE TABLE data_models (
    data_model_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    fusion_config_id BIGINT NOT NULL,
    data_model_name NVARCHAR(255),
    data_model_version NVARCHAR(50),
    storage_type NVARCHAR(50),
    is_active BIT,
    metadata NVARCHAR(MAX),
    created_at DATETIME2 DEFAULT SYSUTCDATETIME(),
    CONSTRAINT fk_data_model_fusion
        FOREIGN KEY (fusion_config_id) REFERENCES fusion_config(fusion_config_id)
);

----------------------------------------------------------

CREATE TABLE idp_config (
    idp_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    fusion_config_id BIGINT NOT NULL,
    provider NVARCHAR(50),
    protocol NVARCHAR(50),
    client_id NVARCHAR(255),
    client_secret_encrypted NVARCHAR(MAX),
    issuer_url NVARCHAR(MAX),
    redirect_url NVARCHAR(MAX),
    scopes NVARCHAR(MAX),
    metadata_xml NVARCHAR(MAX),
    config_json NVARCHAR(MAX),
    is_enabled BIT,
    created_at DATETIME2 DEFAULT SYSUTCDATETIME(),
    CONSTRAINT fk_idp_fusion
        FOREIGN KEY (fusion_config_id) REFERENCES fusion_config(fusion_config_id)
);
