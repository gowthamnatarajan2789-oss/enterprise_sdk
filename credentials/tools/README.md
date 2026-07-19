# Tools Credentials

Credentials for **source control and CI/CD tools** used by the workflow to create branches, commit configs, and open pull requests.

## What These Are For

The orchestrator uses SCM (Source Control Management) tools to publish generated configurations as reviewable pull requests. These credentials authenticate Git operations.

---

## GitHub

**Purpose:** Create branches, commit generated YAML/JSON configs, open PRs for human review, detect PR merge events.

| Variable | Description | How to Get |
|----------|-------------|------------|
| `GITHUB_TOKEN` | Personal Access Token (PAT) or GitHub App token | [Generate PAT](https://github.com/settings/tokens) |
| `GITHUB_OWNER` | Repository owner (org or username) | From repo URL |
| `GITHUB_REPO` | Target repository name for config PRs | From repo URL |
| `GITHUB_BASE_BRANCH` | Base branch PRs are opened against (default: `main`) | Your repo's default branch |

**Permissions Required (PAT - Fine-grained):**
- Contents: Read and Write
- Pull Requests: Read and Write
- Metadata: Read

**Permissions Required (PAT - Classic):**
- `repo` (Full control of private repositories)

**Setup (Databricks Secrets):**
```bash
databricks secrets put-secret enterprise-sdk GITHUB_TOKEN --string-value "ghp_xxx..."
databricks secrets put-secret enterprise-sdk GITHUB_OWNER --string-value "your-org"
databricks secrets put-secret enterprise-sdk GITHUB_REPO --string-value "cluster-configs"
databricks secrets put-secret enterprise-sdk GITHUB_BASE_BRANCH --string-value "main"
```

**Usage in Code:**
```python
from credentials.secrets_manager import SecretsManager
secrets = SecretsManager(scope="enterprise-sdk")
github_config = secrets.get_provider_config("github")
# Returns: {"token": "...", "owner": "...", "repo": "...", "base_branch": "main"}
```

**Test Connection:**
```python
import requests
headers = {"Authorization": f"Bearer {github_config['token']}"}
resp = requests.get(f"https://api.github.com/repos/{github_config['owner']}/{github_config['repo']}", headers=headers)
print(f"Status: {resp.status_code}")  # Should be 200
```

---

## GitLab (Alternative)

**Purpose:** Same as GitHub but for GitLab-hosted repositories.

| Variable | Description | How to Get |
|----------|-------------|------------|
| `GITLAB_TOKEN` | Project or Personal Access Token | GitLab > Settings > Access Tokens |
| `GITLAB_PROJECT_ID` | Numeric project ID | From project settings |
| `GITLAB_BASE_URL` | GitLab instance URL (default: `https://gitlab.com`) | Your instance |

**Permissions Required:**
- `api` scope (for full API access)
- Or `read_repository` + `write_repository`

**Setup:**
```bash
databricks secrets put-secret enterprise-sdk GITLAB_TOKEN --string-value "glpat-xxx..."
databricks secrets put-secret enterprise-sdk GITLAB_PROJECT_ID --string-value "12345"
databricks secrets put-secret enterprise-sdk GITLAB_BASE_URL --string-value "https://gitlab.company.com"
```

---

## Bitbucket (Alternative)

**Purpose:** Same as GitHub but for Bitbucket-hosted repositories.

| Variable | Description | How to Get |
|----------|-------------|------------|
| `BITBUCKET_USERNAME` | Bitbucket username | Your account |
| `BITBUCKET_APP_PASSWORD` | App password | Bitbucket > Settings > App Passwords |
| `BITBUCKET_WORKSPACE` | Workspace slug | From your URL |
| `BITBUCKET_REPO` | Repository slug | From repo URL |

**Setup:**
```bash
databricks secrets put-secret enterprise-sdk BITBUCKET_USERNAME --string-value "user"
databricks secrets put-secret enterprise-sdk BITBUCKET_APP_PASSWORD --string-value "..."
```

---

## Security Best Practices

- Use fine-grained PATs with minimum scope (not classic tokens with full `repo` access)
- For organizations, prefer GitHub App tokens over personal PATs
- Set token expiration to 90 days or less
- Use a dedicated bot/service account, not personal accounts
- Restrict target repo access to only the config repository
