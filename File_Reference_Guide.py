# Databricks notebook source
# DBTITLE 1,Enterprise SDK - Complete File Reference Guide
# MAGIC %md
# MAGIC # Enterprise SDK - Complete File Reference Guide
# MAGIC
# MAGIC This guide documents **every file and directory** in the `enterprise_sdk` repository. For each component, it explains:
# MAGIC - **What it does** (purpose)
# MAGIC - **How to use it** (code examples)
# MAGIC - **How to extend it** (add new providers/formats)
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ## Quick Navigation
# MAGIC
# MAGIC | Section | Purpose |
# MAGIC |---------|--------|
# MAGIC | [Root Config Files](#root) | Project setup, dependencies, CI/CD |
# MAGIC | [src/platform_etl/](#src) | Core application code |
# MAGIC | [src/.../agents/](#agents) | Specialized AI agents |
# MAGIC | [src/.../mcp_servers/](#mcp) | External system integrations |
# MAGIC | [src/.../llm/](#llm) | LLM provider integrations |
# MAGIC | [configs/](#configs) | Environment configurations |
# MAGIC | [skills/](#skills) | Per-step agent skills |
# MAGIC | [guardrails/](#guardrails) | Per-step safety constraints |
# MAGIC | [docs/](#docs) | Architecture and workflow docs |
# MAGIC | [tests/](#tests) | Unit, integration, system tests |
# MAGIC | [deployments/](#deployments) | Docker, K8s, Terraform |

# COMMAND ----------

# DBTITLE 1,Root Configuration Files
# MAGIC %md
# MAGIC ## Root Configuration Files <a id="root"></a>
# MAGIC
# MAGIC ### Project Setup
# MAGIC
# MAGIC | File | Purpose | How to Use |
# MAGIC |------|---------|------------|
# MAGIC | `pyproject.toml` | **Package definition** - Dependencies, build config, tool settings (black, isort, mypy, pytest) | `poetry install` to install all deps. Edit `[tool.poetry.dependencies]` to add new packages. |
# MAGIC | `requirements.txt` | Pip-compatible dependency list (mirror of pyproject.toml) | `pip install -r requirements.txt` for non-Poetry environments |
# MAGIC | `.env.example` | **Template for secrets** - Copy to `.env` and fill in API keys | `cp .env.example .env` then edit with your Jira/GitHub/Databricks tokens |
# MAGIC | `Makefile` | Common commands shortcut | `make test`, `make lint`, `make run` |
# MAGIC
# MAGIC ### CI/CD & Git
# MAGIC
# MAGIC | File | Purpose | How to Use |
# MAGIC |------|---------|------------|
# MAGIC | `.github/workflows/ci-cd.yml` | **GitHub Actions pipeline** - Run tests, lint, build on every PR | Triggers on push/PR to main. Add deployment steps for your workflow. |
# MAGIC | `.pre-commit-config.yaml` | Pre-commit hooks (black, isort, flake8) | `pre-commit install` to enable auto-formatting on commit |
# MAGIC | `.gitignore` | Files excluded from version control | Add your local config files, credentials, etc. |
# MAGIC | `.dockerignore` | Files excluded from Docker builds | Keep Docker images small by excluding tests, docs, etc. |
# MAGIC
# MAGIC ### Deployment
# MAGIC
# MAGIC | File | Purpose | How to Use |
# MAGIC |------|---------|------------|
# MAGIC | `Dockerfile` | Container image definition | `docker build -t enterprise_sdk .` |
# MAGIC | `docker-compose.yml` | Multi-service orchestration (API + Redis + Postgres) | `docker-compose up -d` for local development |
# MAGIC
# MAGIC ### Documentation
# MAGIC
# MAGIC | File | Purpose |
# MAGIC |------|--------|
# MAGIC | `README.md` | Project overview, quick start, architecture summary |
# MAGIC | `QUICKSTART.md` | Essential commands card - copy-paste ready |
# MAGIC | `SETUP.md` | Detailed setup instructions |
# MAGIC | `CONTRIBUTING.md` | Contribution guidelines |
# MAGIC | `CHANGELOG.md` | Version history |
# MAGIC | `SECURITY.md` | Security policy and reporting |
# MAGIC | `LICENSE` | MIT License |

# COMMAND ----------

# DBTITLE 1,Core Application Code - src/platform_etl/
# MAGIC %md
# MAGIC ## Core Application Code <a id="src"></a>
# MAGIC
# MAGIC ### `src/platform_etl/` - Main Package
# MAGIC
# MAGIC | File/Directory | Purpose | Status | How to Use/Extend |
# MAGIC |---------------|---------|--------|-------------------|
# MAGIC | `orchestrator.py` | **Core workflow engine** - Registers agents/workflows, manages execution lifecycle | ✅ Implemented | Import and extend `Orchestrator` class. Register your workflows with `register_workflow()`. See architecture notebook for enhanced version. |
# MAGIC | `settings.py` | Application settings (Pydantic BaseSettings) | 📦 Scaffold | Define env vars here: `JIRA_BASE_URL`, `GITHUB_TOKEN`, etc. Auto-loads from `.env` |
# MAGIC | `api/main.py` | **FastAPI application** - REST API for triggering workflows | 📦 Scaffold | `uvicorn platform_etl.api.main:app --reload`. Add endpoints for webhook callbacks. |
# MAGIC | `api/routers/` | API route definitions | 📦 Scaffold | Add `workflow_router.py` with POST /workflows/trigger |
# MAGIC | `api/schemas/` | Pydantic request/response models | 📦 Scaffold | Define `WorkflowTriggerRequest`, `WorkflowStatusResponse` |
# MAGIC | `api/middleware/` | Auth, logging, rate limiting middleware | 📦 Scaffold | Add OAuth/PAT validation middleware |
# MAGIC | `api/dependencies/` | FastAPI dependency injection | 📦 Scaffold | Provider instances, DB sessions |
# MAGIC
# MAGIC ### Key Directories
# MAGIC
# MAGIC | Directory | Purpose | What to Implement |
# MAGIC |-----------|---------|------------------|
# MAGIC | `config/` | Configuration loading and validation | Config parser that reads `workflow_config.yaml` and instantiates providers |
# MAGIC | `execution/` | Workflow execution context and state | `WorkflowState` persistence (JSON file, Redis, or database) |
# MAGIC | `pipeline/` | Pipeline definition and step chaining | Define step sequences, dependency graph, retry logic |
# MAGIC | `state/` | State machine for workflow transitions | FSM: initialized → ticket_ingested → config_generated → pr_created → approved → completed |
# MAGIC | `tools/` | Reusable tools available to agents | YAML validator, Git helpers, API clients |
# MAGIC | `utils/` | Shared utilities | Logging, retry decorators, string helpers |
# MAGIC | `memory/` | Agent memory (conversation history) | Store previous generations for context |
# MAGIC | `cache/` | Result caching | Cache LLM outputs to avoid regeneration |
# MAGIC | `logging/` | Structured logging (structlog) | JSON-structured logs for observability |
# MAGIC | `monitoring/` | Prometheus metrics, health checks | Track workflow success rates, latencies |
# MAGIC | `telemetry/` | OpenTelemetry distributed tracing | Trace across Jira → LLM → GitHub calls |

# COMMAND ----------

# DBTITLE 1,Agents - Specialized AI Agents
# MAGIC %md
# MAGIC ## Agents <a id="agents"></a>
# MAGIC
# MAGIC ### `src/platform_etl/agents/` - Specialized Agent Implementations
# MAGIC
# MAGIC Each agent is a self-contained module that handles one aspect of the workflow.
# MAGIC
# MAGIC | Agent | Purpose | Your Workflow Role | Implementation Priority |
# MAGIC |-------|---------|-------------------|------------------------|
# MAGIC | `base/` | **Base agent class** - Shared behavior, tool access, LLM integration | Foundation for all agents | 🟢 HIGH - implement first |
# MAGIC | `planner/` | Analyzes ticket and creates execution plan | Parses Jira ticket → extracts cluster requirements | 🟢 HIGH |
# MAGIC | `engineer/` | Generates code/config based on plan | Generates cluster YAML/JSON from requirements | 🟢 HIGH |
# MAGIC | `reviewer/` | Validates generated output | Validates config against Databricks API schema | 🟢 HIGH |
# MAGIC | `deployment/` | Manages PR creation and deployment | Creates GitHub branch/PR | 🟢 HIGH |
# MAGIC | `human_loop/` | Manages human approval gates | Waits for PR merge signal | 🟢 HIGH |
# MAGIC | `architect/` | Designs system architecture | Could design multi-cluster topologies | 🟡 MEDIUM |
# MAGIC | `documentation/` | Generates docs | Auto-generate runbook for new cluster | 🟡 MEDIUM |
# MAGIC | `governance/` | Ensures compliance | Validate tags, naming conventions, security | 🟡 MEDIUM |
# MAGIC | `security/` | Security scanning | Check for exposed secrets, validate IAM | 🟡 MEDIUM |
# MAGIC | `cost/` | Cost optimization | Recommend cheaper node types, spot instances | 🟡 MEDIUM |
# MAGIC | `testing/` | Test generation | Generate integration tests for cluster | 🔵 LOW |
# MAGIC | `migration/` | Data migration planning | Not needed for cluster creation | 🔵 LOW |
# MAGIC | `spark/` | Spark-specific operations | Spark config optimization | 🔵 LOW |
# MAGIC | `sql/` | SQL operations | Not needed for cluster creation | 🔵 LOW |
# MAGIC
# MAGIC ### How to Implement an Agent
# MAGIC
# MAGIC ```python
# MAGIC # src/platform_etl/agents/planner/__init__.py
# MAGIC
# MAGIC from ..base import BaseAgent
# MAGIC
# MAGIC class PlannerAgent(BaseAgent):
# MAGIC     """Parses ticket description and extracts structured cluster requirements."""
# MAGIC     
# MAGIC     def __init__(self, llm_provider, config=None):
# MAGIC         super().__init__(name="planner", llm=llm_provider, config=config)
# MAGIC     
# MAGIC     def execute(self, ticket_request: TicketRequest) -> Dict:
# MAGIC         """Extract structured requirements from natural language ticket."""
# MAGIC         prompt = f"""
# MAGIC         Extract cluster configuration requirements from this ticket:
# MAGIC         Title: {ticket_request.title}
# MAGIC         Description: {ticket_request.description}
# MAGIC         
# MAGIC         Return a structured JSON with: cluster_name, node_type, workers, spark_version, tags
# MAGIC         """
# MAGIC         return self.llm.generate(prompt)
# MAGIC ```

# COMMAND ----------

# DBTITLE 1,MCP Servers - External Integrations
# MAGIC %md
# MAGIC ## MCP Servers <a id="mcp"></a>
# MAGIC
# MAGIC ### `src/platform_etl/mcp_servers/` - External System Integrations
# MAGIC
# MAGIC MCP (Model Context Protocol) servers provide standardized interfaces to external systems.
# MAGIC
# MAGIC | Server | Purpose | Your Workflow Use | Status |
# MAGIC |--------|---------|-------------------|--------|
# MAGIC | `jira/` | **Jira API integration** | Read tickets, update status, add comments/links | 📦 Scaffold → implement with `TicketProvider` ABC |
# MAGIC | `github/` | **GitHub API integration** | Create branches, commit files, open PRs | 📦 Scaffold → implement with `SCMProvider` ABC |
# MAGIC | `databricks/` | **Databricks workspace API** | Call model serving endpoints, manage clusters | 📦 Scaffold → implement with `LLMProvider` ABC |
# MAGIC | `confluence/` | Confluence wiki integration | Auto-publish cluster documentation | 📦 Optional |
# MAGIC | `gitlab/` | GitLab alternative to GitHub | Use if your org uses GitLab | 📦 Optional |
# MAGIC | `base/` | Base MCP server class | Inherit for any new integration | 📦 Scaffold |
# MAGIC
# MAGIC ### Other MCP Servers (for data platform work, not cluster creation)
# MAGIC
# MAGIC | Server | Purpose |
# MAGIC |--------|--------|
# MAGIC | `aws/` | AWS services (S3, Lambda, etc.) |
# MAGIC | `azure/` | Azure services (Blob, Key Vault, etc.) |
# MAGIC | `gcp/` | Google Cloud services |
# MAGIC | `snowflake/` | Snowflake data warehouse |
# MAGIC | `sqlserver/` | SQL Server databases |
# MAGIC | `oracle/` | Oracle databases |
# MAGIC | `postgres/` | PostgreSQL databases |
# MAGIC | `mongodb/` | MongoDB databases |
# MAGIC | `fabric/` | Microsoft Fabric |
# MAGIC
# MAGIC ### How to Implement an MCP Server
# MAGIC
# MAGIC ```python
# MAGIC # src/platform_etl/mcp_servers/jira/__init__.py
# MAGIC
# MAGIC from ..base import BaseMCPServer
# MAGIC
# MAGIC class JiraMCPServer(BaseMCPServer):
# MAGIC     """Jira MCP server providing ticket operations."""
# MAGIC     
# MAGIC     def __init__(self, base_url, email, api_token):
# MAGIC         super().__init__(name="jira")
# MAGIC         self.provider = JiraTicketProvider(base_url, email, api_token)
# MAGIC     
# MAGIC     def get_tools(self):
# MAGIC         return [
# MAGIC             {"name": "get_ticket", "fn": self.provider.get_ticket},
# MAGIC             {"name": "update_status", "fn": self.provider.update_status},
# MAGIC             {"name": "add_comment", "fn": self.provider.add_comment},
# MAGIC         ]
# MAGIC ```

# COMMAND ----------

# DBTITLE 1,LLM Providers - AI Model Integrations
# MAGIC %md
# MAGIC ## LLM Providers <a id="llm"></a>
# MAGIC
# MAGIC ### `src/platform_etl/llm/` - Language Model Integrations
# MAGIC
# MAGIC | Provider | Purpose | Best For | Status |
# MAGIC |----------|---------|----------|--------|
# MAGIC | `providers/openai/` | OpenAI GPT-4/3.5 | General config generation | 📦 Scaffold |
# MAGIC | `providers/azure_openai/` | Azure-hosted OpenAI | Enterprise Azure environments | 📦 Scaffold |
# MAGIC | `providers/anthropic/` | Claude (Anthropic) | Long-context configs | 📦 Scaffold |
# MAGIC | `providers/bedrock/` | AWS Bedrock models | AWS-native workflows | 📦 Scaffold |
# MAGIC | `providers/gemini/` | Google Gemini | Multi-modal inputs | 📦 Scaffold |
# MAGIC | `providers/vertex/` | Google Vertex AI | Enterprise Google Cloud | 📦 Scaffold |
# MAGIC | `providers/ollama/` | Local open-source models | Offline/air-gapped environments | 📦 Scaffold |
# MAGIC
# MAGIC ### Recommended: Databricks Foundation Models
# MAGIC
# MAGIC For your workflow, use **Databricks Model Serving** which provides:
# MAGIC - Pay-per-token pricing
# MAGIC - Built-in governance and audit logging
# MAGIC - Low-latency within Databricks workspace
# MAGIC - Support for Llama 3.1, DBRX, Mixtral
# MAGIC
# MAGIC ```python
# MAGIC # Use the DatabricksLLMProvider from the architecture notebook
# MAGIC provider = DatabricksLLMProvider(
# MAGIC     host="https://adb-xxx.azuredatabricks.net",
# MAGIC     token=dbutils.secrets.get("scope", "databricks-token"),
# MAGIC     endpoint="databricks-meta-llama-3-1-70b-instruct"
# MAGIC )
# MAGIC config = provider.generate(CLUSTER_CREATION_PROMPT_YAML, context={"ticket": ticket})
# MAGIC ```

# COMMAND ----------

# DBTITLE 1,Skills and Guardrails - Per-Step Definitions
# MAGIC %md
# MAGIC ## Skills <a id="skills"></a>
# MAGIC
# MAGIC ### `skills/` - Agent Skill Definitions
# MAGIC
# MAGIC Skills define **what each workflow step is allowed and expected to do**. They are markdown files that agent frameworks (like Databricks AI agents) consume.
# MAGIC
# MAGIC | File | Purpose | Key Responsibilities |
# MAGIC |------|---------|---------------------|
# MAGIC | `skills/step1/SKILL.md` | **Jira Initialization** | Create tracking issue, record issue key, notify operator |
# MAGIC | `skills/step2/SKILL.md` | **LLM Config Generation** | Load prompt template, call Databricks endpoint, validate output |
# MAGIC | `skills/step3/SKILL.md` | **GitHub PR Creation** | Write config file, create branch, open PR, capture PR URL |
# MAGIC | `skills/step4/SKILL.md` | **Jira Closeout** | Transition to done, send final notification, cleanup state |
# MAGIC
# MAGIC ### How Skills Work
# MAGIC The orchestrator loads the appropriate skill at each step, giving the agent:
# MAGIC - Clear scope boundaries (what it CAN do)
# MAGIC - Explicit constraints (what it MUST NOT do)
# MAGIC - Input/output contracts
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ## Guardrails <a id="guardrails"></a>
# MAGIC
# MAGIC ### `guardrails/` - Safety Constraints per Step
# MAGIC
# MAGIC Guardrails are YAML files that define **hard limits** on each step.
# MAGIC
# MAGIC | File | Allowed Actions | Blocked Actions | Failure Mode |
# MAGIC |------|----------------|-----------------|-------------|
# MAGIC | `guardrails/step1/guardrails.yaml` | create_jira_issue, persist_issue_key, send_status_email | duplicate_issue_creation, secret_exposure | **hard_stop** |
# MAGIC | `guardrails/step2/guardrails.yaml` | load_prompt, call_endpoint, validate_yaml, persist_yaml | log_bearer_tokens, accept_non_yaml | **hard_stop** |
# MAGIC | `guardrails/step3/guardrails.yaml` | create_branch, write_file, commit, open_pr | commit_without_validation, overwrite_branch | **hard_stop** |
# MAGIC | `guardrails/step4/guardrails.yaml` | read_transitions, execute_done, send_notification, cleanup | close_without_key, force_invalid_transition | **hard_stop** |
# MAGIC
# MAGIC ### How to Add Guardrails for New Steps
# MAGIC
# MAGIC ```yaml
# MAGIC # guardrails/step5/guardrails.yaml
# MAGIC name: step5-human-approval-wait
# MAGIC version: 1
# MAGIC allowed_actions:
# MAGIC   - poll_pr_status
# MAGIC   - check_merge_event
# MAGIC   - send_reminder_notification
# MAGIC blocked_actions:
# MAGIC   - auto_approve_pr
# MAGIC   - bypass_human_review
# MAGIC   - merge_without_approval
# MAGIC failure_mode: hard_stop
# MAGIC notes:
# MAGIC   - Timeout after 24 hours and escalate
# MAGIC   - Never auto-merge, always require human action
# MAGIC ```

# COMMAND ----------

# DBTITLE 1,Configs, Docs, Tests, Deployments
# MAGIC %md
# MAGIC ## Configuration Files <a id="configs"></a>
# MAGIC
# MAGIC ### `configs/` - Environment-Specific Settings
# MAGIC
# MAGIC | File | Purpose | Key Settings |
# MAGIC |------|---------|-------------|
# MAGIC | `configs/development.yaml` | Local development | Debug=true, local Redis/Postgres, streaming enabled |
# MAGIC | `configs/test.yaml` | Test environments | Mock providers, fast timeouts |
# MAGIC | `configs/staging.yaml` | Pre-production | Real providers, reduced scale |
# MAGIC | `configs/production.yaml` | Production | Full scale, monitoring enabled, strict guardrails |
# MAGIC
# MAGIC **Usage:** Set `ENV=development` and the config loader picks the right file.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ## Documentation <a id="docs"></a>
# MAGIC
# MAGIC ### `docs/` - Architecture and Guides
# MAGIC
# MAGIC | Directory | Contents |
# MAGIC |-----------|----------|
# MAGIC | `docs/architecture/` | System design, data flow diagrams, component interactions |
# MAGIC | `docs/agents/` | Per-step agent documentation (Step 1-4 READMEs) |
# MAGIC | `docs/workflows/` | Workflow definitions, step sequencing, conventions |
# MAGIC | `docs/api/` | REST API documentation (OpenAPI/Swagger) |
# MAGIC | `docs/deployment/` | Deployment guides (Docker, K8s, Databricks Jobs) |
# MAGIC | `docs/diagrams/` | Architecture diagrams |
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ## Tests <a id="tests"></a>
# MAGIC
# MAGIC ### `tests/` - Test Suites
# MAGIC
# MAGIC | Directory | Purpose | How to Run |
# MAGIC |-----------|---------|------------|
# MAGIC | `tests/unit/` | Unit tests for individual components | `pytest tests/unit/ -v` |
# MAGIC | `tests/integration/` | Integration tests (real API calls) | `pytest tests/integration/ -v --env staging` |
# MAGIC | `tests/system/` | End-to-end system tests | `pytest tests/system/ -v` |
# MAGIC | `tests/performance/` | Load and performance testing | `pytest tests/performance/` |
# MAGIC | `tests/agents/` | Agent-specific tests | `pytest tests/agents/` |
# MAGIC | `tests/llm/` | LLM response validation tests | `pytest tests/llm/` |
# MAGIC | `tests/mcp/` | MCP server integration tests | `pytest tests/mcp/` |
# MAGIC | `tests/pipeline/` | Pipeline execution tests | `pytest tests/pipeline/` |
# MAGIC | `tests/spark/` | Spark operation tests | `pytest tests/spark/` |
# MAGIC | `tests/sql/` | SQL generation tests | `pytest tests/sql/` |
# MAGIC | `tests/workflows/` | Workflow orchestration tests | `pytest tests/workflows/` |
# MAGIC | `tests/benchmark/` | Benchmark comparisons | `pytest tests/benchmark/` |
# MAGIC | `tests/fixtures/` | Shared test fixtures | Imported by conftest.py |
# MAGIC | `tests/mock_data/` | Sample data for tests | JSON/YAML mock responses |
# MAGIC | `tests/conftest.py` | Pytest configuration and shared fixtures | Auto-loaded by pytest |
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ## Deployments <a id="deployments"></a>
# MAGIC
# MAGIC ### `deployments/` - Infrastructure Templates
# MAGIC
# MAGIC | Directory | Purpose | How to Use |
# MAGIC |-----------|---------|------------|
# MAGIC | `deployments/docker/` | Docker configurations | Additional Dockerfiles, compose overrides |
# MAGIC | `deployments/kubernetes/` | K8s manifests | Deploy as K8s service with `kubectl apply` |
# MAGIC | `deployments/terraform/` | IaC for cloud resources | Provision required infrastructure (Redis, networking, etc.) |

# COMMAND ----------

# DBTITLE 1,Enhanced Workflow - What to Implement Next
# MAGIC %md
# MAGIC ## What to Implement Next - Priority Order
# MAGIC
# MAGIC Based on your workflow requirements, here's the recommended implementation order:
# MAGIC
# MAGIC ### Phase 1: Core Providers (Week 1-2)
# MAGIC
# MAGIC | # | Task | File to Create | Depends On |
# MAGIC |---|------|---------------|------------|
# MAGIC | 1 | Provider base classes | `src/platform_etl/providers/base.py` | Nothing |
# MAGIC | 2 | Jira ticket provider | `src/platform_etl/providers/ticket/jira_provider.py` | #1 |
# MAGIC | 3 | Databricks LLM provider | `src/platform_etl/providers/llm/databricks_provider.py` | #1 |
# MAGIC | 4 | YAML/JSON serializers | `src/platform_etl/providers/serializer/yaml_serializer.py` | #1 |
# MAGIC | 5 | GitHub SCM provider | `src/platform_etl/providers/scm/github_provider.py` | #1 |
# MAGIC | 6 | Email notifier | `src/platform_etl/providers/notification/email_notifier.py` | #1 |
# MAGIC
# MAGIC ### Phase 2: Orchestrator + Workflow (Week 2-3)
# MAGIC
# MAGIC | # | Task | File to Create | Depends On |
# MAGIC |---|------|---------------|------------|
# MAGIC | 7 | Enhanced orchestrator | `src/platform_etl/orchestrator.py` (replace) | #1-6 |
# MAGIC | 8 | Workflow config loader | `src/platform_etl/config/workflow_config.py` | #7 |
# MAGIC | 9 | State management | `src/platform_etl/state/workflow_state.py` | #7 |
# MAGIC | 10 | Human loop handler | `src/platform_etl/providers/human_loop/polling_handler.py` | #5 |
# MAGIC
# MAGIC ### Phase 3: API + Deployment (Week 3-4)
# MAGIC
# MAGIC | # | Task | File to Create | Depends On |
# MAGIC |---|------|---------------|------------|
# MAGIC | 11 | REST API trigger endpoint | `src/platform_etl/api/routers/workflow.py` | #7 |
# MAGIC | 12 | Webhook callback endpoint | `src/platform_etl/api/routers/webhooks.py` | #10 |
# MAGIC | 13 | Databricks Job wrapper | Notebook or Job config | #7 |
# MAGIC | 14 | Tests | `tests/unit/test_providers.py` | All |
# MAGIC
# MAGIC ### Phase 4: Extensibility (Week 4+)
# MAGIC
# MAGIC | # | Task | Notes |
# MAGIC |---|------|-------|
# MAGIC | 15 | ServiceNow provider | If needed for your org |
# MAGIC | 16 | JSON/HCL serializers | Additional output formats |
# MAGIC | 17 | GitLab SCM provider | If migrating from GitHub |
# MAGIC | 18 | Slack/Teams notifier | Additional channels |
# MAGIC | 19 | Webhook-based human loop | More efficient than polling |
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ## Running the Workflow on Databricks
# MAGIC
# MAGIC ### Option A: As a Databricks Job (Recommended)
# MAGIC ```python
# MAGIC # Trigger via Databricks Jobs scheduler or REST API
# MAGIC # Run on serverless or job cluster
# MAGIC from platform_etl.orchestrator import EnhancedOrchestrator
# MAGIC from platform_etl.config import load_workflow_config
# MAGIC
# MAGIC config = load_workflow_config("/Workspace/configs/workflow_config.yaml")
# MAGIC orchestrator = EnhancedOrchestrator.from_config(config)
# MAGIC result = orchestrator.execute_workflow(ticket_id=dbutils.widgets.get("ticket_id"))
# MAGIC ```
# MAGIC
# MAGIC ### Option B: As a FastAPI Service
# MAGIC ```bash
# MAGIC # Deploy as Databricks App or external service
# MAGIC uvicorn platform_etl.api.main:app --host 0.0.0.0 --port 8000
# MAGIC
# MAGIC # Trigger via POST
# MAGIC curl -X POST http://localhost:8000/workflows/trigger \
# MAGIC   -H "Content-Type: application/json" \
# MAGIC   -d '{"ticket_id": "PROJ-123", "output_format": "yaml"}'
# MAGIC ```
# MAGIC
# MAGIC ### Option C: Notebook-driven (Quick start)
# MAGIC ```python
# MAGIC # Interactive execution from this notebook
# MAGIC # See the architecture notebook for the full runnable example
# MAGIC ```

# COMMAND ----------


