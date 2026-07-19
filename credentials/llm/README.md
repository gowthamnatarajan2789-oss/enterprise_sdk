# LLM Provider Credentials

Credentials for **AI/LLM model serving endpoints** used to generate cluster configurations from natural language ticket descriptions.

## What These Are For

The orchestrator sends a prompt (ticket details + template) to an LLM endpoint and receives generated cluster configuration (YAML/JSON/HCL). These credentials authenticate calls to model serving APIs.

---

## Databricks Foundation Models (Recommended)

**Purpose:** Call Databricks Model Serving endpoints (Llama 3.1, DBRX, Mixtral) to generate configs.

| Variable | Description | How to Get |
|----------|-------------|------------|
| `DATABRICKS_HOST` | Workspace URL (e.g., `https://adb-xxx.azuredatabricks.net`) | From your workspace |
| `DATABRICKS_TOKEN` | Personal Access Token or OAuth token | Workspace > User Settings > Developer > Access Tokens |
| `DATABRICKS_SERVING_ENDPOINT` | Name of the model serving endpoint | Model Serving page in workspace |

**Available Models:**
| Model | Endpoint Name | Context Window | Best For |
|-------|--------------|----------------|----------|
| Llama 3.1 70B | `databricks-meta-llama-3-1-70b-instruct` | 128K | General config generation |
| Llama 3.1 405B | `databricks-meta-llama-3-1-405b-instruct` | 128K | Complex multi-service configs |
| DBRX | `databricks-dbrx-instruct` | 32K | Fast, cost-effective |
| Mixtral 8x7B | `databricks-mixtral-8x7b-instruct` | 32K | Lowest cost |

**Setup (Databricks Secrets):**
```bash
databricks secrets put-secret enterprise-sdk DATABRICKS_HOST --string-value "https://adb-xxx.azuredatabricks.net"
databricks secrets put-secret enterprise-sdk DATABRICKS_TOKEN --string-value "dapi..."
databricks secrets put-secret enterprise-sdk DATABRICKS_SERVING_ENDPOINT --string-value "databricks-meta-llama-3-1-70b-instruct"
```

**Usage in Code:**
```python
from credentials.secrets_manager import SecretsManager
secrets = SecretsManager(scope="enterprise-sdk")
llm_config = secrets.get_provider_config("databricks_llm")
# Returns: {"host": "...", "token": "...", "endpoint": "..."}
```

**Test Connection:**
```python
import requests
headers = {"Authorization": f"Bearer {llm_config['token']}"}
url = f"{llm_config['host']}/serving-endpoints/{llm_config['endpoint']}/invocations"
payload = {"messages": [{"role": "user", "content": "Say hello"}], "max_tokens": 10}
resp = requests.post(url, headers=headers, json=payload)
print(f"Status: {resp.status_code}")  # Should be 200
```

**Token Budget:**
- Typical cluster config request: ~200 input tokens + ~500 output tokens
- Cost: ~$0.002 per request at Llama 3.1 70B pricing
- See Token Calculator in the architecture notebook for detailed estimates

---

## OpenAI (Alternative)

**Purpose:** Use GPT-4/GPT-4o for config generation.

| Variable | Description | How to Get |
|----------|-------------|------------|
| `OPENAI_API_KEY` | API key | [OpenAI Platform](https://platform.openai.com/api-keys) |
| `OPENAI_MODEL` | Model name (default: `gpt-4`) | From OpenAI docs |
| `OPENAI_ORG_ID` | Organization ID (optional) | OpenAI settings |

**Setup:**
```bash
databricks secrets put-secret enterprise-sdk OPENAI_API_KEY --string-value "sk-..."
databricks secrets put-secret enterprise-sdk OPENAI_MODEL --string-value "gpt-4"
```

---

## Azure OpenAI (Alternative)

**Purpose:** Use Azure-hosted OpenAI models (for enterprise compliance).

| Variable | Description | How to Get |
|----------|-------------|------------|
| `AZURE_OPENAI_ENDPOINT` | Azure endpoint URL | Azure Portal > Your resource |
| `AZURE_OPENAI_KEY` | API key | Azure Portal > Keys and Endpoint |
| `AZURE_OPENAI_DEPLOYMENT` | Deployment name | Azure OpenAI Studio |
| `AZURE_OPENAI_API_VERSION` | API version (e.g., `2024-02-15-preview`) | Azure docs |

**Setup:**
```bash
databricks secrets put-secret enterprise-sdk AZURE_OPENAI_ENDPOINT --string-value "https://xxx.openai.azure.com"
databricks secrets put-secret enterprise-sdk AZURE_OPENAI_KEY --string-value "..."
databricks secrets put-secret enterprise-sdk AZURE_OPENAI_DEPLOYMENT --string-value "gpt-4-turbo"
```

---

## Security Notes

- Databricks tokens: Use short-lived OAuth tokens in production (not PATs)
- Never log prompt responses containing secrets (guardrail step2 enforces this)
- Rate limit awareness: Foundation Models have per-endpoint token limits
- For production, consider dedicated model serving endpoints (not shared pay-per-token)
