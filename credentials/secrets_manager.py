"""
Enterprise SDK - Secrets Manager
================================
Centralized credential management with fallback chain:
  1. Databricks Secrets (production - recommended)
  2. Environment variables (CI/CD, Docker)
  3. .env file (local development only)

Usage:
    from credentials.secrets_manager import SecretsManager

    secrets = SecretsManager(scope="enterprise-sdk")
    
    # Get a credential (tries Databricks secrets first, then env, then .env file)
    jira_token = secrets.get("JIRA_API_TOKEN")
    github_token = secrets.get("GITHUB_TOKEN")
    
    # Get all credentials for a provider
    jira_config = secrets.get_provider_config("jira")
    # Returns: {"domain_prefix": "...", "email": "...", "api_token": "...", "project_key": "..."}

Setup (Databricks Secrets - Recommended for Production):
    # One-time setup via Databricks CLI:
    databricks secrets create-scope enterprise-sdk
    databricks secrets put-secret enterprise-sdk JIRA_API_TOKEN
    databricks secrets put-secret enterprise-sdk GITHUB_TOKEN
    databricks secrets put-secret enterprise-sdk DATABRICKS_TOKEN
    databricks secrets put-secret enterprise-sdk SMTP_PASSWORD
"""

import os
from typing import Any, Dict, Optional
from pathlib import Path


class SecretsManager:
    """
    Unified secrets access with priority fallback:
    Databricks Secrets > Environment Variables > .env file
    """

    # Maps friendly names to provider-specific credential groups
    PROVIDER_KEYS = {
        "jira": {
            "domain_prefix": "JIRA_DOMAIN_PREFIX",
            "email": "JIRA_EMAIL",
            "api_token": "JIRA_API_TOKEN",
            "project_key": "JIRA_PROJECT_KEY",
        },
        "github": {
            "token": "GITHUB_TOKEN",
            "owner": "GITHUB_OWNER",
            "repo": "GITHUB_REPO",
            "base_branch": "GITHUB_BASE_BRANCH",
        },
        "databricks_llm": {
            "host": "DATABRICKS_HOST",
            "token": "DATABRICKS_TOKEN",
            "endpoint": "DATABRICKS_SERVING_ENDPOINT",
        },
        "smtp": {
            "host": "SMTP_HOST",
            "port": "SMTP_PORT",
            "username": "SMTP_USERNAME",
            "password": "SMTP_PASSWORD",
            "from_addr": "SMTP_FROM",
            "to_address": "SMTP_TO_ADDRESS",
        },
        "slack": {
            "webhook_url": "SLACK_WEBHOOK_URL",
        },
        "teams": {
            "webhook_url": "TEAMS_WEBHOOK_URL",
        },
        "servicenow": {
            "instance": "SNOW_INSTANCE",
            "username": "SNOW_USERNAME",
            "password": "SNOW_PASSWORD",
        },
    }

    def __init__(self, scope: str = "enterprise-sdk", env_file: str = None):
        """
        Args:
            scope: Databricks secret scope name
            env_file: Path to .env file (auto-detected if None)
        """
        self.scope = scope
        self._dbutils = None
        self._env_cache = {}

        # Try to get dbutils for Databricks Secrets
        try:
            from pyspark.sql import SparkSession
            spark = SparkSession.getActiveSession()
            if spark:
                self._dbutils = __import__("IPython").get_ipython().user_ns.get("dbutils")
        except Exception:
            pass

        # Load .env file as fallback (development only)
        if env_file:
            self._load_env_file(env_file)
        else:
            # Auto-detect .env in common locations
            for candidate in [
                Path("credentials/.env"),
                Path(".env"),
                Path.home() / ".enterprise_sdk" / ".env",
            ]:
                if candidate.exists():
                    self._load_env_file(str(candidate))
                    break

    def get(self, key: str, default: str = None) -> Optional[str]:
        """
        Get a secret value with fallback chain:
        1. Databricks Secrets (scope/key)
        2. Environment variable
        3. .env file cache
        4. default value
        
        Args:
            key: The secret key name (e.g., "JIRA_API_TOKEN")
            default: Fallback value if not found anywhere
        
        Returns:
            Secret value or default
        """
        # Priority 1: Databricks Secrets
        if self._dbutils:
            try:
                value = self._dbutils.secrets.get(scope=self.scope, key=key)
                if value:
                    return value
            except Exception:
                pass  # Secret not found in this scope, try next

        # Priority 2: Environment variable
        env_value = os.environ.get(key)
        if env_value:
            return env_value

        # Priority 3: .env file cache
        if key in self._env_cache:
            return self._env_cache[key]

        return default

    def get_provider_config(self, provider: str) -> Dict[str, str]:
        """
        Get all credentials for a specific provider.
        
        Args:
            provider: Provider name ("jira", "github", "databricks_llm", "smtp", etc.)
        
        Returns:
            Dict of credential key -> value for that provider
        
        Raises:
            ValueError if provider is unknown
        """
        if provider not in self.PROVIDER_KEYS:
            available = list(self.PROVIDER_KEYS.keys())
            raise ValueError(f"Unknown provider: {provider}. Available: {available}")

        config = {}
        for friendly_name, env_key in self.PROVIDER_KEYS[provider].items():
            value = self.get(env_key)
            if value:
                config[friendly_name] = value
        return config

    def validate_provider(self, provider: str) -> Dict[str, bool]:
        """
        Check which credentials are available for a provider.
        Returns dict of key -> is_available (True/False).
        
        Usage:
            status = secrets.validate_provider("jira")
            # {"domain_prefix": True, "email": True, "api_token": True, "project_key": False}
        """
        if provider not in self.PROVIDER_KEYS:
            raise ValueError(f"Unknown provider: {provider}")

        status = {}
        for friendly_name, env_key in self.PROVIDER_KEYS[provider].items():
            value = self.get(env_key)
            status[friendly_name] = value is not None and len(value) > 0
        return status

    def get_source(self, key: str) -> str:
        """
        Identify WHERE a secret is being loaded from.
        Useful for debugging credential issues.
        
        Returns: "databricks_secrets", "environment", "env_file", or "not_found"
        """
        if self._dbutils:
            try:
                value = self._dbutils.secrets.get(scope=self.scope, key=key)
                if value:
                    return "databricks_secrets"
            except Exception:
                pass

        if os.environ.get(key):
            return "environment"

        if key in self._env_cache:
            return "env_file"

        return "not_found"

    def _load_env_file(self, filepath: str):
        """Parse a .env file into the cache (KEY=VALUE format)"""
        try:
            with open(filepath, "r") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    if "=" in line:
                        key, _, value = line.partition("=")
                        key = key.strip()
                        value = value.strip().strip('"').strip("'")
                        if key and value:
                            self._env_cache[key] = value
        except FileNotFoundError:
            pass

    def print_status(self):
        """Print credential availability status for all providers."""
        print("=" * 60)
        print("CREDENTIALS STATUS")
        print("=" * 60)
        print(f"  Secret scope: {self.scope}")
        print(f"  Databricks Secrets available: {self._dbutils is not None}")
        print(f"  .env file loaded: {len(self._env_cache) > 0} ({len(self._env_cache)} keys)")
        print()

        for provider in self.PROVIDER_KEYS:
            status = self.validate_provider(provider)
            all_ok = all(status.values())
            icon = "\u2705" if all_ok else "\u26a0\ufe0f"
            print(f"  {icon} {provider.upper()}:")
            for key, available in status.items():
                src = self.get_source(self.PROVIDER_KEYS[provider][key]) if available else "---"
                mark = "\u2713" if available else "\u2717"
                print(f"      {mark} {key}: {'configured' if available else 'MISSING'} (source: {src})")
            print()
