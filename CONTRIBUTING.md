# Contributing to Sistema Impressão 3D

Thank you for considering contributing to our project! This document provides guidelines and instructions for contributing.

## Code of Conduct

- Be respectful to all community members
- Provide constructive feedback
- Respect differences of opinion
- Help keep discussions professional

## Getting Started

### Prerequisites
- Python >= 3.11
- Docker & Docker Compose
- Git
- GitHub Account

### Setup Development Environment

```bash
# Fork and clone repository
git clone https://github.com/your-username/impressao3d.git
cd "Projeto_de_Impressão 3D"

# Add upstream remote
git remote add upstream https://github.com/original-repo/impressao3d.git

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install development dependencies
pip install -r requirements.txt
pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install
```

## Development Workflow

### 1. Create Feature Branch

```bash
# Update from upstream
git fetch upstream
git checkout -b feature/your-feature upstream/main

# Or for bug fixes
git checkout -b fix/bug-description upstream/main
```

### 2. Make Changes

```bash
# Follow code style (Black, Flake8, Mypy)
# Write tests for new functionality
# Update documentation if needed

# Example:
# - Modify source files
# - Add tests in tests/ directory
# - Update relevant docs
```

### 3. Test Your Changes

```bash
# Run tests
pytest tests/ -v --cov

# Run linting
flake8 .
black --check .
mypy api_p3_integration.py

# Run security checks
bandit -r .

# Test with docker-compose
docker-compose up -d
docker-compose exec api pytest tests/ -v
docker-compose down
```

### 4. Commit Changes

```bash
# Use conventional commits
git add .
git commit -m "feat: add new feature"
# or
git commit -m "fix: resolve issue with X"
# or
git commit -m "docs: update deployment guide"
# or
git commit -m "test: add tests for feature X"
```

**Commit Types:**
- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation changes
- `test:` - Add or update tests
- `refactor:` - Code refactoring
- `perf:` - Performance improvement
- `chore:` - Build, CI, dependencies
- `style:` - Code style (formatting)

### 5. Push and Create Pull Request

```bash
# Push to your fork
git push origin feature/your-feature

# Create PR on GitHub
# Add description, screenshots, etc.
# Reference related issues
```

## Code Style

### Python Code Style

We use:
- **Black** for code formatting
- **Flake8** for linting
- **Mypy** for type checking
- **Isort** for import sorting

```bash
# Format code
black .

# Check formatting
black --check .

# Sort imports
isort .

# Lint
flake8 .

# Type check
mypy api_p3_integration.py
```

### Pre-commit Hooks

```yaml
# .pre-commit-config.yaml example
repos:
  - repo: https://github.com/psf/black
    hooks:
      - id: black
  - repo: https://github.com/PyCQA/flake8
    hooks:
      - id: flake8
  - repo: https://github.com/pre-commit/mirrors-mypy
    hooks:
      - id: mypy
```

## Testing

### Write Tests

```python
# tests/test_api.py
import pytest
from api_rest import app
from fastapi.testclient import TestClient

@pytest.fixture
def client():
    return TestClient(app)

def test_health_check(client):
    response = client.get("/health/live")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
```

### Run Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=. --cov-report=html

# Run specific test
pytest tests/test_api.py::test_health_check -v

# Run with markers
pytest tests/ -v -m "not slow"
```

### Test Coverage

We aim for >= 70% code coverage. Check coverage:

```bash
pytest tests/ --cov=. --cov-report=html
# View report: htmlcov/index.html
```

## Documentation

### Update Documentation

- Update relevant `.md` files
- Add docstrings to new functions
- Update API documentation if endpoints change
- Include examples for complex features

### Documentation Style

```python
def process_print_job(job_id: str, settings: dict) -> dict:
    """
    Process a 3D print job with specified settings.
    
    Args:
        job_id: Unique identifier for the print job
        settings: Dictionary with print settings (temperature, speed, etc.)
    
    Returns:
        Dictionary with processing results and job status
    
    Raises:
        ValueError: If job_id is invalid or settings missing required keys
        
    Example:
        >>> result = process_print_job("job_123", {"temp": 210, "speed": 50})
        >>> print(result["status"])
        'processing'
    """
    pass
```

## Pull Request Guidelines

### PR Title

Use clear, descriptive titles:
- ✅ `feat: add print job scheduling system`
- ✅ `fix: resolve database connection timeout`
- ❌ `fix stuff`
- ❌ `updates`

### PR Description

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Performance improvement

## Related Issues
Closes #123

## Testing
How was this tested?

## Screenshots (if applicable)
Add screenshots for UI changes

## Checklist
- [ ] Code follows style guidelines
- [ ] Tests added/updated
- [ ] Documentation updated
- [ ] No new warnings generated
- [ ] Tested locally with docker-compose
```

### PR Review Process

1. **Automated Checks**
   - CI/CD pipeline passes
   - Code coverage maintained
   - Security scans pass

2. **Code Review**
   - At least 1 approval required
   - Address review comments
   - Maintain conversation

3. **Merge**
   - Squash commits or rebase (clean history)
   - Delete branch after merge
   - Close related issues

## Reporting Bugs

### Bug Report Template

```markdown
## Description
Clear description of the bug

## Steps to Reproduce
1. Step one
2. Step two
3. ...

## Expected Behavior
What should happen

## Actual Behavior
What actually happened

## Environment
- OS: [e.g., Windows 11, Ubuntu 22.04]
- Python Version: [e.g., 3.11.0]
- Docker Version: [if applicable]

## Screenshots
[if applicable]

## Additional Context
[any other relevant information]
```

## Feature Requests

```markdown
## Description
Clear description of the requested feature

## Use Case
Why is this feature needed?

## Proposed Solution
How should it work?

## Alternatives Considered
Other approaches

## Additional Context
Any other relevant information
```

## Release Process

Releases are managed by maintainers:

1. Update VERSION file
2. Update CHANGELOG.md
3. Create git tag: `git tag v4.0.0`
4. Push tag: `git push origin v4.0.0`
5. GitHub Actions creates release

## Community

- **Discussions**: GitHub Discussions
- **Issues**: GitHub Issues
- **Email**: dev@impressao3d.com
- **Discord**: [Community Server Link]

## License

By contributing, you agree that your contributions will be licensed under the project's license.

## Questions?

Feel free to:
- Create a GitHub Discussion
- Open an issue with [QUESTION] tag
- Contact maintainers directly

Thank you for contributing! 🎉
