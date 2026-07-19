# Credentials Management

This folder manages all secrets and credentials for the Enterprise SDK workflow, organized by **usage category**.

## Folder Structure

```
credentials/
├── README.md                  # This file (overview + setup)
├── secrets_manager.py         # Unified secrets access utility
├── .env.template              # Template for all credentials
├── .env                       # Your actual creds (GITIGNORED)
│
├── mcp/README.md              # Jira, ServiceNow, Azure DevOps
├── tools/README.md            # GitHub, GitLab, Bitbucket
├── llm/README.md              # Databricks LLM, OpenAI, Azure OpenAI
└── notifications/README.md    # Email/SMTP, Slack, Teams, PagerDuty
```

## Which README to Read

| I need to... | Go to |
|-------------|------|
| Connect to Jira / ServiceNow / Azure DevOps | `mcp/README.md` |
| Create PRs on GitHub / GitLab / Bitbucket | `tools/README.md` |
| Call Databricks LLM / OpenAI / Azure OpenAI | `llm/README.md` |
| Send emails / Slack / Teams alerts | `notifications/README.md` |

## Setup (Choose One Method)

### Option 1: Databricks Secrets (Recommended)
```bash
databricks secrets create-scope enterprise-sdk
databricks secrets put-secret enterprise-sdk JIRA_API_TOKEN --string-value "..."
databricks secrets put-secret enterprise-sdk GITHUB_TOKEN --string-value "..."
```

### Option 2: Environment Variables
```bash
export JIRA_API_TOKEN="your-token"
export GITHUB_TOKEN="ghp_xxx"
```

### Option 3: .env File (Dev Only)
```bash
cp .env.template .env && nano .env
```

## Usage in Code

```python
from credentials.secrets_manager import SecretsManager

secrets = SecretsManager(scope="enterprise-sdk")
jira_config = secrets.get_provider_config("jira")
secrets.print_status()  # Shows what's configured
```

## Security Rules

1. NEVER commit `.env` with real credentials
2. ALWAYS use `SecretsManager` for credential access
3. ROTATE tokens every 90 days
4. Use Databricks Secrets for production
