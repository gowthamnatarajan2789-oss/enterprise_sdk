# MCP Server Credentials

Credentials for **external ticketing and project management systems** accessed via MCP (Model Context Protocol) servers.

## What These Are For

MCP servers connect the orchestrator to external systems that provide ticket/request data and receive status updates. These credentials authenticate the SDK to read tickets, update statuses, add comments, and transition workflows.

---

## Jira

**Purpose:** Read cluster creation requests, update ticket status (In Progress/Done), link PRs, add comments.

| Variable | Description | How to Get |
|----------|-------------|------------|
| `JIRA_DOMAIN_PREFIX` | Your Atlassian subdomain (e.g., `yourcompany` for `yourcompany.atlassian.net`) | From your Jira URL |
| `JIRA_EMAIL` | Email associated with your Atlassian account | Your login email |
| `JIRA_API_TOKEN` | API token for authentication | [Generate here](https://id.atlassian.com/manage-profile/security/api-tokens) |
| `JIRA_PROJECT_KEY` | Project key where tasks are created (e.g., `KAN`, `DENG`) | From project settings |

**Permissions Required:**
- Browse Projects
- Create Issues
- Transition Issues
- Add Comments
- Edit Issues (to add links)

**Setup (Databricks Secrets):**
```bash
databricks secrets put-secret enterprise-sdk JIRA_DOMAIN_PREFIX --string-value "yourcompany"
databricks secrets put-secret enterprise-sdk JIRA_EMAIL --string-value "you@company.com"
databricks secrets put-secret enterprise-sdk JIRA_API_TOKEN --string-value "ATATT3x..."
databricks secrets put-secret enterprise-sdk JIRA_PROJECT_KEY --string-value "KAN"
```

**Usage in Code:**
```python
from credentials.secrets_manager import SecretsManager
secrets = SecretsManager(scope="enterprise-sdk")
jira_config = secrets.get_provider_config("jira")
# Returns: {"domain_prefix": "...", "email": "...", "api_token": "...", "project_key": "..."}
```

---

## ServiceNow

**Purpose:** Alternative to Jira. Read service requests (sc_request), update states, add work notes.

| Variable | Description | How to Get |
|----------|-------------|------------|
| `SNOW_INSTANCE` | ServiceNow instance hostname (e.g., `yourcompany.service-now.com`) | From your instance URL |
| `SNOW_USERNAME` | ServiceNow username with API access | Admin creates service account |
| `SNOW_PASSWORD` | Password for the service account | From ServiceNow admin |

**Permissions Required:**
- `rest_api_explorer` role
- Read/Write access to `sc_request` table
- Ability to update `state` and `work_notes` fields

**Setup:**
```bash
databricks secrets put-secret enterprise-sdk SNOW_INSTANCE --string-value "yourcompany.service-now.com"
databricks secrets put-secret enterprise-sdk SNOW_USERNAME --string-value "svc_automation"
databricks secrets put-secret enterprise-sdk SNOW_PASSWORD --string-value "..."
```

---

## Azure DevOps

**Purpose:** Alternative to Jira. Read work items, update states, add comments.

| Variable | Description | How to Get |
|----------|-------------|------------|
| `ADO_ORGANIZATION` | Azure DevOps organization name | From your DevOps URL |
| `ADO_PROJECT` | Project name | From project settings |
| `ADO_PAT_TOKEN` | Personal Access Token | [Generate here](https://dev.azure.com/_usersSettings/tokens) |

**Permissions Required:**
- Work Items: Read, Write, Manage

**Setup:**
```bash
databricks secrets put-secret enterprise-sdk ADO_ORGANIZATION --string-value "myorg"
databricks secrets put-secret enterprise-sdk ADO_PROJECT --string-value "myproject"
databricks secrets put-secret enterprise-sdk ADO_PAT_TOKEN --string-value "..."
```

---

## Security Notes

- Rotate API tokens every 90 days
- Use service accounts, not personal accounts
- Scope permissions to minimum required
- Never commit tokens to Git (use `.gitignore`)
- Audit access via Databricks audit logs
