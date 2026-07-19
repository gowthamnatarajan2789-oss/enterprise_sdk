# Quick Reference Card

## Essential Commands

### GitHub Push (Do This First!)
```bash
# 1. Create repo at https://github.com/new
# 2. Run:
git push -u origin master
# 3. Enter GitHub credentials
```

### Install Dependencies
```bash
poetry install
```

### Start Development
```bash
poetry run uvicorn platform_etl.api.main:app --reload
# Then open http://localhost:8000/docs
```

### Run Tests
```bash
poetry run pytest tests/ -v
```

### Use Docker
```bash
docker-compose up -d
# Then http://localhost:8000
```

---

## File Locations

| What | Where |
|------|-------|
| Python Code | `src/platform_etl/` |
| Tests | `tests/` |
| Documentation | `docs/` |
| Configuration | `configs/` |
| Environment Variables | `.env` |
| Dependencies | `pyproject.toml` |
| Docker | `Dockerfile` + `docker-compose.yml` |

---

## Important URLs

| Service | URL | Notes |
|---------|-----|-------|
| API | `http://localhost:8000` | Main REST API |
| Swagger | `http://localhost:8000/docs` | Interactive API docs |
| GitHub Repo | `https://github.com/gowthamnatarajan2789-oss/enterprise_sdk` | Remote repository |
| Prometheus | `http://localhost:9090` | Metrics (Docker only) |
| Grafana | `http://localhost:3000` | Dashboards (admin/admin) |

---

## Key Files to Edit

1. `.env` - Add your API keys and credentials
2. `src/platform_etl/agents/` - Implement agent classes
3. `src/platform_etl/workflows/` - Define workflows
4. `tests/` - Write tests for your code

---

## Most Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| `poetry: command not found` | Install Poetry: `pip install poetry` |
| `Port 8000 in use` | Change port: `poetry run uvicorn ... --port 8001` |
| `Module not found` | Reinstall: `poetry install` |
| `Docker won't start` | Clean up: `docker-compose down -v && docker-compose up` |
| `Git push fails` | Create PAT: https://github.com/settings/tokens |

---

## Setup Checklist

- [ ] Create GitHub repository
- [ ] Push local code: `git push -u origin master`
- [ ] Install Poetry: `pip install poetry`
- [ ] Install dependencies: `poetry install`
- [ ] Configure environment: `cp .env.example .env`
- [ ] Edit `.env` with your API keys
- [ ] Start dev server: `poetry run uvicorn ...`
- [ ] Run tests: `poetry run pytest tests/`
- [ ] Review documentation in `docs/`

---

## Project Info

- **Location:** `C:\Users\GowthamR\Downloads\fwdyaml_creation\enterprise_sdk`
- **GitHub User:** gowthamnatarajan2789-oss
- **Python Version:** 3.9+
- **Package Manager:** Poetry
- **API Framework:** FastAPI
- **Test Framework:** Pytest
- **Container:** Docker & Docker Compose

---

**Keep this file handy for quick reference! ðŸ“Œ**

