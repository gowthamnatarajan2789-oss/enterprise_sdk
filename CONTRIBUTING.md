# Contributing to Enterprise SDK

Thank you for your interest in contributing to the Enterprise SDK! We welcome contributions from the community.

## Code of Conduct

This project and everyone participating in it is governed by our [Code of Conduct](CODE_OF_CONDUCT.md). By participating, you are expected to uphold this code.

## Getting Started

1. Fork the repository
2. Clone your fork locally:
   ```bash
   git clone https://github.com/yourusername/enterprise_sdk.git
   cd enterprise_sdk
   ```

3. Create a virtual environment and install dependencies:
   ```bash
   poetry install
   poetry run pre-commit install
   ```

4. Create a feature branch:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## Development Workflow

### Code Style

We use the following tools for code quality:
- **black** for code formatting
- **isort** for import sorting
- **flake8** for style guide enforcement
- **mypy** for type checking
- **pylint** for additional checks

Run all formatters and linters:
```bash
make format
make lint
```

### Testing

Write tests for all new features. We aim for >80% code coverage.

```bash
# Run all tests
make test

# Run specific test file
pytest tests/unit/test_example.py -v

# Run with coverage report
pytest tests/ --cov=src/platform_etl --cov-report=html
```

### Commit Messages

Follow the conventional commits format:
```
<type>(<scope>): <subject>

<body>

<footer>
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `chore`

Example:
```
feat(agents): add planner agent implementation

Implement the planner agent with task analysis and workflow generation.
- Analyze requirements from user input
- Generate execution plans
- Support for complex multi-step workflows

Closes #123
```

## Pull Request Process

1. Update the CHANGELOG.md with details of changes
2. Ensure all tests pass: `make test`
3. Ensure code is properly formatted: `make format lint`
4. Update documentation if needed
5. Create a descriptive pull request with context
6. Link related issues

## Areas for Contribution

- Agent implementations
- Connector implementations for new data platforms
- LLM provider integrations
- UI/Dashboard development
- Documentation improvements
- Test coverage improvements
- Performance optimizations

## Questions?

- Open an issue for bugs or feature requests
- Check existing documentation in the `docs/` folder
- Review examples in the `examples/` folder

Thank you for contributing! ðŸš€

