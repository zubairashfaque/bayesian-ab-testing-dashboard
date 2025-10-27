# Contributing to Bayesian A/B Testing Dashboard

Thank you for your interest in contributing! This guide will help you get started.

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or higher
- Poetry (for dependency management)
- Git

### Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd 09-bayesian-ab-dashboard
   ```

2. **Install Poetry** (if not already installed):
   ```bash
   curl -sSL https://install.python-poetry.org | python3 -
   ```

3. **Install dependencies:**
   ```bash
   poetry install
   ```
   This will:
   - Create a virtual environment
   - Install all dependencies (257 packages)
   - Set up dev tools (pytest, black, mypy, etc.)

4. **Activate the virtual environment:**
   ```bash
   poetry shell
   ```

## 🧪 Running Tests

Run all tests:
```bash
poetry run pytest
```

Run with coverage:
```bash
poetry run pytest --cov=src --cov-report=html
```

Run specific test file:
```bash
poetry run pytest tests/unit/test_data_loader.py -v
```

## 🎨 Code Style

We use:
- **Black** for code formatting
- **isort** for import sorting
- **Flake8** for linting
- **MyPy** for type checking

Format code:
```bash
poetry run black src/ tests/
poetry run isort src/ tests/
```

Check linting:
```bash
poetry run flake8 src/ tests/
poetry run mypy src/
```

## 📂 Project Structure

```
09-bayesian-ab-dashboard/
├── src/                    # Source code
│   ├── data/              # Data pipeline
│   ├── models/            # Bayesian models
│   ├── visualization/     # Plots and charts
│   └── utils/             # Utilities
├── tests/                 # Unit tests
├── streamlit_app/         # Dashboard application
├── examples/              # Example scripts
├── conf/                  # Hydra configurations
└── data/                  # Data directory (DVC tracked)
```

## 🔧 Development Workflow

1. **Create a new branch:**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**

3. **Write tests:**
   - Add tests in `tests/unit/` or `tests/integration/`
   - Ensure >80% coverage

4. **Run tests:**
   ```bash
   poetry run pytest
   ```

5. **Format code:**
   ```bash
   poetry run black src/ tests/
   poetry run isort src/ tests/
   ```

6. **Commit changes:**
   ```bash
   git add .
   git commit -m "Description of changes"
   ```

7. **Push and create PR:**
   ```bash
   git push origin feature/your-feature-name
   ```

## 📝 Commit Message Guidelines

Use clear, descriptive commit messages:

```
type: Brief description (max 50 chars)

Longer explanation if needed (wrap at 72 chars)

- Bullet points for multiple changes
- Use present tense ("Add feature" not "Added feature")
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `test`: Adding or updating tests
- `refactor`: Code refactoring
- `style`: Formatting changes
- `perf`: Performance improvements

## 🧪 Adding New Tests

Create test files in `tests/unit/` or `tests/integration/`:

```python
# tests/unit/test_new_module.py
import pytest
from your_module import YourClass

class TestYourClass:
    def test_functionality(self):
        obj = YourClass()
        result = obj.method()
        assert result == expected_value
```

Use fixtures from `tests/conftest.py` for common test data.

## 📊 Adding New Features

### Data Pipeline
1. Add module to `src/data/`
2. Write unit tests
3. Update documentation

### Bayesian Models
1. Add module to `src/models/`
2. Follow PyMC conventions
3. Add convergence diagnostics
4. Write tests with mock data

### Visualization
1. Add plots to `src/visualization/plots.py`
2. Support both Matplotlib and Plotly
3. Add docstrings with examples

### Dashboard Pages
1. Add page to `streamlit_app/pages/`
2. Follow existing layout patterns
3. Add tooltips and help text

## 📚 Documentation

- **Docstrings**: Use Google style
  ```python
  def function(arg1: int, arg2: str) -> bool:
      """
      Brief description.

      Args:
          arg1: Description of arg1.
          arg2: Description of arg2.

      Returns:
          Description of return value.

      Raises:
          ValueError: When something goes wrong.
      """
  ```

- **Type hints**: Use for all functions
- **Comments**: Explain "why" not "what"

## 🐛 Reporting Issues

When reporting issues, include:
- Python version
- Poetry version
- Error message and traceback
- Steps to reproduce
- Expected vs actual behavior

## ❓ Questions?

- Open an issue for bugs
- Create a discussion for questions
- Check existing issues first

## 📜 License

This project is for educational and portfolio purposes.

---

**Thank you for contributing!** 🎉
