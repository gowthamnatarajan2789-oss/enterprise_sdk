# Enterprise SDK - Complete Setup Guide

## ðŸ“ Repository Information

**Local Location:** `C:\Users\GowthamR\Downloads\fwdyaml_creation\enterprise_sdk`

**GitHub:** `https://github.com/gowthamnatarajan2789-oss/enterprise_sdk`

**Branch:** `master` (or `main`)

**Initial Commit:** `f33c60a - Initial repository setup with complete project structure`

---

## ðŸš€ Phase 1: Push to GitHub

### Step 1: Create Repository on GitHub

1. Go to https://github.com/new
2. Fill in the form:
   - **Repository name:** `enterprise_sdk`
   - **Description:** Enterprise Agent Development Kit Platform
   - **Visibility:** Public or Private (your choice)
   - **Do NOT initialize with README, .gitignore, or license**
3. Click "Create repository"

### Step 2: Push Your Code

```bash
# Navigate to project
cd C:\Users\GowthamR\Downloads\fwdyaml_creation\enterprise_sdk

# (Already done) Add remote
git remote add origin https://github.com/gowthamnatarajan2789-oss/enterprise_sdk.git

# Rename branch to main (optional)
git branch -M main

# Push to GitHub
git push -u origin master
# OR
git push -u origin main
```

**Authentication:** GitHub will ask for credentials
- Use your **personal access token** (not password)
- Create one at: https://github.com/settings/tokens
- Scopes needed: `repo`, `admin:repo_hook`, `workflow`

### Step 3: Verify Push

Visit: https://github.com/gowthamnatarajan2789-oss/enterprise_sdk

You should see:
- âœ… 43 files committed
- âœ… All directories created
- âœ… Initial commit history

---

## ðŸ”§ Phase 2: Run `poetry install`

### Prerequisites

1. **Python 3.9+**
   ```bash
   python --version
   ```

2. **Poetry** (if not installed)
   ```bash
   pip install poetry
   poetry --version
   ```

### Installation Steps

```bash
# 1. Navigate to project
cd C:\Users\GowthamR\Downloads\fwdyaml_creation\enterprise_sdk

# 2. Install all dependencies (takes 3-5 minutes)
poetry install

# 3. Verify installation
poetry --version
poetry show  # Lists all installed packages

# 4. Install pre-commit hooks
poetry run pre-commit install
```

### What Gets Installed

**Core Dependencies:**
- FastAPI & Uvicorn (REST API)
- Pydantic (Data validation)
- SQLAlchemy (Database ORM)
- OpenAI, Google, Azure, Anthropic (LLM providers)
- Databricks, Snowflake, PySpark (Data platforms)
- Pandas, NumPy, SQLParse (Data processing)
- Langchain, Redis, MongoDB (Storage & AI)
- Prometheus, Jaeger, OpenTelemetry (Observability)

**Dev Dependencies:**
- Pytest, Black, Isort, Flake8, MyPy (Code quality)
- Sphinx (Documentation)
- Jupyter (Notebooks)

---

## ðŸ‘¨â€ðŸ’» Phase 3: Start Developing

### Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env file (use your favorite editor)
# nano .env
# Or open in VS Code:
code .env
```

**Important variables to set:**
```
OPENAI_API_KEY=your_key_here
DATABASE_URL=postgresql://user:pass@localhost/db
DATABRICKS_HOST=https://your-workspace.cloud.databricks.com
SNOWFLAKE_ACCOUNT=your_account_id
```

### Run Development Server

```bash
# Method 1: Using poetry directly
poetry run uvicorn platform_etl.api.main:app --reload

# Method 2: Using make
make dev

# Method 3: Using docker-compose
docker-compose up
```

**Access the API:**
- Base API: http://localhost:8000
- Swagger Docs: http://localhost:8000/docs
- ReDoc Docs: http://localhost:8000/redoc

### Run Tests

```bash
# All tests
poetry run pytest tests/ -v

# Unit tests only
poetry run pytest tests/unit/ -v

# With coverage report
poetry run pytest tests/ --cov=src/platform_etl --cov-report=html

# Using make
make test
```

### Code Quality

```bash
# Format code
poetry run black src/ tests/
poetry run isort src/ tests/

# Lint code
poetry run flake8 src/ tests/
poetry run pylint src/
poetry run mypy src/

# Using make
make format
make lint
```

---

## ðŸ³ Docker Setup (Optional)

### With Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down

# Clean up volumes
docker-compose down -v
```

**Services:**
- **API** (8000): FastAPI application
- **PostgreSQL** (5432): Relational database
- **MongoDB** (27017): Document database
- **Redis** (6379): Cache & message broker
- **Prometheus** (9090): Metrics collection
- **Grafana** (3000): Visualization (admin/admin)

### Build Custom Docker Image

```bash
# Build image
docker build -t enterprise_sdk:latest .

# Run container
docker run -p 8000:8000 -e ENVIRONMENT=development enterprise_sdk:latest

# With environment file
docker run --env-file .env -p 8000:8000 enterprise_sdk:latest
```

---

## ðŸ“ Project Structure Reference

```
enterprise_sdk/
â”œâ”€â”€ src/platform_etl/              # Main package
â”‚   â”œâ”€â”€ agents/                    # Multi-agent implementations
â”‚   â”œâ”€â”€ workflows/                 # Workflow orchestration
â”‚   â”œâ”€â”€ pipeline/                  # Pipeline engine
â”‚   â”œâ”€â”€ llm/                       # LLM provider integrations
â”‚   â”œâ”€â”€ connectors/                # Data platform connectors
â”‚   â”œâ”€â”€ mcp_servers/               # MCP integrations
â”‚   â”œâ”€â”€ api/                       # FastAPI REST API
â”‚   â”œâ”€â”€ orchestrator.py            # Main orchestration engine
â”‚   â””â”€â”€ settings.py                # Configuration management
â”œâ”€â”€ tests/                         # Test suites
â”‚   â”œâ”€â”€ unit/
â”‚   â”œâ”€â”€ integration/
â”‚   â””â”€â”€ conftest.py                # Pytest fixtures
â”œâ”€â”€ docs/                          # Documentation
â”œâ”€â”€ configs/                       # Environment configurations
â”œâ”€â”€ .github/workflows/             # CI/CD pipelines
â”œâ”€â”€ Dockerfile                     # Docker image
â”œâ”€â”€ docker-compose.yml             # Multi-service setup
â”œâ”€â”€ Makefile                       # Build automation
â”œâ”€â”€ pyproject.toml                 # Poetry configuration
â””â”€â”€ README.md                      # Project overview
```

---

## ðŸ”— Useful Commands

### Poetry

```bash
poetry install              # Install dependencies
poetry add package_name     # Add new package
poetry update              # Update all packages
poetry show                # List installed packages
poetry shell               # Activate virtual environment
poetry run command         # Run command in venv
poetry export -f requirements.txt  # Export to requirements.txt
```

### Git

```bash
git status                 # Check status
git add .                  # Stage changes
git commit -m "message"    # Commit changes
git push                   # Push to remote
git pull                   # Pull from remote
git branch                 # List branches
git log --oneline          # View commits
```

### Make

```bash
make help                  # Show available commands
make install              # Install dependencies
make dev                  # Start development server
make test                 # Run tests
make lint                 # Run linters
make format               # Format code
make clean                # Clean build artifacts
make docker-build         # Build Docker image
make docker-up            # Start Docker services
make docker-down          # Stop Docker services
```

---

## ðŸŽ¯ Next Steps

1. âœ… Create GitHub repository
2. âœ… Push local code
3. âœ… Install dependencies with `poetry install`
4. âœ… Configure `.env` file
5. â­ï¸ Implement agent classes
6. â­ï¸ Build workflow engine
7. â­ï¸ Create API endpoints
8. â­ï¸ Write comprehensive tests
9. â­ï¸ Deploy to production

---

## ðŸ“š Resources

- **Python Poetry:** https://python-poetry.org/docs/
- **FastAPI:** https://fastapi.tiangolo.com/
- **SQLAlchemy:** https://docs.sqlalchemy.org/
- **Pydantic:** https://docs.pydantic.dev/
- **Pytest:** https://docs.pytest.org/
- **GitHub Docs:** https://docs.github.com/

---

## ðŸ†˜ Troubleshooting

### Poetry Installation Issues
```bash
# Reinstall poetry
pip install --upgrade poetry

# Clear cache
poetry cache clear . --all
```

### Dependency Conflicts
```bash
# Clear lock file and reinstall
rm poetry.lock
poetry install
```

### Port Already in Use
```bash
# Change port in .env or command
poetry run uvicorn platform_etl.api.main:app --port 8001
```

### Docker Issues
```bash
# Stop all containers
docker-compose down -v

# Rebuild images
docker-compose build --no-cache
docker-compose up
```

---

## ðŸ“ž Support

For issues or questions:
1. Check the documentation in `docs/`
2. Review the GitHub issues
3. Check the CONTRIBUTING.md file
4. Open a new GitHub issue with details

---

**Setup Date:** 2024-01-15  
**Last Updated:** 2024-01-15  
**Status:** âœ… Ready for Development

