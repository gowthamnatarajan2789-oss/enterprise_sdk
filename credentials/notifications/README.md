# Notification Credentials

Credentials for **notification and alerting channels** used to inform stakeholders about workflow progress.

## What These Are For

The orchestrator sends notifications at key stages:
- PR created (awaiting review)
- PR merged (config deployed)
- Workflow failed (error alert)
- Ticket closed (completion summary)

Multiple channels can be active simultaneously (email + Slack + Teams).

---

## Email (SMTP)

**Purpose:** Send email notifications for workflow events (PR created, approved, failed).

| Variable | Description | How to Get |
|----------|-------------|------------|
| `SMTP_HOST` | SMTP server hostname | IT/Admin provides |
| `SMTP_PORT` | SMTP port (usually 587 for TLS) | IT/Admin provides |
| `SMTP_USERNAME` | SMTP auth username | Service account email |
| `SMTP_PASSWORD` | SMTP auth password or app password | Generate app password |
| `SMTP_FROM` | Sender email address ("From" field) | Usually same as username |
| `SMTP_TO_ADDRESS` | Default recipient(s), comma-separated | Team distribution list |

**Common SMTP Hosts:**
| Provider | Host | Port | Notes |
|----------|------|------|-------|
| Microsoft 365 | `smtp.office365.com` | 587 | Requires app password if MFA enabled |
| Gmail | `smtp.gmail.com` | 587 | Requires app password |
| AWS SES | `email-smtp.us-east-1.amazonaws.com` | 587 | Use IAM SMTP creds |
| SendGrid | `smtp.sendgrid.net` | 587 | Use API key as password |

**Setup (Databricks Secrets):**
```bash
databricks secrets put-secret enterprise-sdk SMTP_HOST --string-value "smtp.office365.com"
databricks secrets put-secret enterprise-sdk SMTP_PORT --string-value "587"
databricks secrets put-secret enterprise-sdk SMTP_USERNAME --string-value "automation@company.com"
databricks secrets put-secret enterprise-sdk SMTP_PASSWORD --string-value "..."
databricks secrets put-secret enterprise-sdk SMTP_FROM --string-value "automation@company.com"
databricks secrets put-secret enterprise-sdk SMTP_TO_ADDRESS --string-value "team@company.com,lead@company.com"
```

**Usage in Code:**
```python
from credentials.secrets_manager import SecretsManager
secrets = SecretsManager(scope="enterprise-sdk")
smtp_config = secrets.get_provider_config("smtp")
# Returns: {"host": "...", "port": "587", "username": "...", "password": "...", ...}
```

**Test Connection:**
```python
import smtplib
with smtplib.SMTP(smtp_config['host'], int(smtp_config['port'])) as server:
    server.starttls()
    server.login(smtp_config['username'], smtp_config['password'])
    print("SMTP connection successful!")
```

---

## Slack

**Purpose:** Send real-time notifications to Slack channels.

| Variable | Description | How to Get |
|----------|-------------|------------|
| `SLACK_WEBHOOK_URL` | Incoming Webhook URL | [Create here](https://api.slack.com/messaging/webhooks) |

**Setup:**
1. Go to your Slack workspace > Apps > Incoming Webhooks
2. Create a webhook for your target channel (e.g., `#data-eng-alerts`)
3. Copy the webhook URL

```bash
databricks secrets put-secret enterprise-sdk SLACK_WEBHOOK_URL --string-value "https://hooks.slack.com/services/T.../B.../xxx"
```

**Test:**
```python
import requests
requests.post(secrets.get("SLACK_WEBHOOK_URL"), json={"text": "Enterprise SDK test notification"})
```

---

## Microsoft Teams

**Purpose:** Send notifications to Teams channels via Incoming Webhook connector.

| Variable | Description | How to Get |
|----------|-------------|------------|
| `TEAMS_WEBHOOK_URL` | Incoming Webhook connector URL | Teams channel > Connectors |

**Setup:**
1. Go to your Teams channel > ... > Connectors
2. Add "Incoming Webhook" connector
3. Name it (e.g., "Enterprise SDK Bot")
4. Copy the webhook URL

```bash
databricks secrets put-secret enterprise-sdk TEAMS_WEBHOOK_URL --string-value "https://outlook.office.com/webhook/xxx"
```

---

## PagerDuty (Optional - for critical failures)

**Purpose:** Escalate workflow failures that need immediate attention.

| Variable | Description | How to Get |
|----------|-------------|------------|
| `PAGERDUTY_ROUTING_KEY` | Events API v2 routing key | PagerDuty > Services > Integrations |

**When to Use:** Configure for `failure_mode: hard_stop` guardrail violations.

---

## Notification Routing Matrix

| Event | Email | Slack | Teams | PagerDuty |
|-------|-------|-------|-------|----------|
| PR created | Yes | Yes | Yes | No |
| PR merged | Yes | Yes | Yes | No |
| Ticket closed | Yes | Optional | Optional | No |
| Workflow failed | Yes | Yes | Yes | **Yes** |
| Budget exceeded | Yes | Yes | Yes | Optional |

---

## Security Notes

- Webhook URLs are secrets — treat them like passwords
- Use dedicated service accounts for SMTP (not personal email)
- Enable MFA on email accounts, use app passwords for SMTP
- Slack/Teams webhooks can be rotated by deleting and recreating the connector
