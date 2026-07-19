"""Settings and configuration management"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment"""
    
    # Application
    app_name: str = "enterprise_sdk"
    app_version: str = "0.1.0"
    environment: str = "development"
    debug: bool = False
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_prefix: str = "/api/v1"
    
    # Database
    database_url: Optional[str] = None
    mongodb_url: Optional[str] = None
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    
    # LLM Providers
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4"
    azure_openai_api_key: Optional[str] = None
    azure_openai_endpoint: Optional[str] = None
    google_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    
    # AWS
    aws_access_key_id: Optional[str] = None
    aws_secret_access_key: Optional[str] = None
    aws_region: str = "us-east-1"
    
    # Azure
    azure_subscription_id: Optional[str] = None
    azure_tenant_id: Optional[str] = None
    azure_client_id: Optional[str] = None
    azure_client_secret: Optional[str] = None
    
    # Databricks
    databricks_host: Optional[str] = None
    databricks_token: Optional[str] = None
    
    # Snowflake
    snowflake_account: Optional[str] = None
    snowflake_user: Optional[str] = None
    snowflake_password: Optional[str] = None
    snowflake_database: Optional[str] = None
    
    # Logging
    log_level: str = "INFO"
    log_format: str = "json"
    
    # Security
    secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 24
    
    # Observability
    jaeger_enabled: bool = True
    jaeger_agent_host: str = "localhost"
    jaeger_agent_port: int = 6831
    prometheus_enabled: bool = True
    prometheus_port: int = 8001
    
    # Features
    enable_rag: bool = True
    enable_vector_store: bool = True
    enable_cache: bool = True
    enable_monitoring: bool = True
    enable_telemetry: bool = True

    # Workflow Profiles
    workflow_profile: str = "dev-default"
    workflow_profile_file: str = "configs/workflow_profiles.yaml"
    workflow_tenant: str = "default"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()

