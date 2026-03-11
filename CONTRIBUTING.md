# Contributing to File Printer

Thank you for considering contributing to File Printer! This document provides guidelines and instructions for contributing.

## Code of Conduct

Please be respectful and considerate in all interactions. We welcome contributors of all backgrounds and experience levels.

## How to Contribute

### Reporting Bugs

1. **Check existing issues** to avoid duplicates
2. **Use the bug report template** when creating a new issue
3. **Include**:
   - Operating system and version
   - Python version (`python --version`)
   - File Printer version (`file-printer --version`)
   - Steps to reproduce
   - Expected vs actual behavior
   - Relevant error messages or logs

### Suggesting Features

1. **Check existing issues** for similar suggestions
2. **Describe the use case** - why is this feature needed?
3. **Propose a solution** if you have one in mind

### Pull Requests

1. **Fork the repository** and create your branch from `main`
2. **Install development dependencies**: `pip install -e ".[dev]"`
3. **Make your changes** with clear, focused commits
4. **Add tests** for new functionality
5. **Run the test suite**: `pytest`
6. **Run linting**: `ruff check .`
7. **Run type checking**: `mypy file_printer`
8. **Update documentation** if needed
9. **Submit a pull request** with a clear description

## Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/file-printer.git
cd file-printer

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# or: venv\Scripts\activate  # Windows

# Install in development mode with dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run linting
ruff check .

# Run type checking
mypy file_printer
```

## Commit Messages

Follow conventional commit format for clear history:

```
type(scope): description

[optional body]

[optional footer]
```

### Types

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code changes that neither fix bugs nor add features
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

### Examples

```
feat(printer): add support for TSC label printers

fix(config): handle missing config directory gracefully

docs(readme): add troubleshooting section for CUPS

test(printer): add unit tests for Windows raw printing
```

## Code Style

- Follow PEP 8 guidelines
- Use type hints for function parameters and return values
- Write docstrings for public functions and classes
- Keep functions focused and reasonably sized
- Use meaningful variable and function names

### Example

```python
def print_file(
    file_path: Path,
    printer_name: str,
    copies: int = 1,
    timeout: int = 30,
) -> bool:
    """
    Print a file to the specified printer.
    
    Args:
        file_path: Path to the file to print.
        printer_name: Name of the target printer.
        copies: Number of copies to print.
        timeout: Print job timeout in seconds.
    
    Returns:
        True if print job was submitted successfully.
    
    Raises:
        PrinterError: If printing fails.
    """
    ...
```

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=file_printer --cov-report=html

# Run specific test file
pytest tests/test_printer.py

# Run specific test
pytest tests/test_printer.py::test_detect_file_type
```

### Writing Tests

- Place tests in the `tests/` directory
- Name test files `test_*.py`
- Name test functions `test_*`
- Use fixtures for common setup
- Mock external dependencies (printers, subprocess calls)

```python
import pytest
from pathlib import Path
from file_printer.printer import detect_file_type

def test_detect_file_type_zpl():
    # Create a temporary ZPL file
    # Assert correct detection
    pass

@pytest.fixture
def mock_printer(mocker):
    # Mock printer functionality
    pass
```

## Documentation

- Update README.md for user-facing changes
- Add docstrings to new functions and classes
- Include examples for new features
- Keep the CHANGELOG.md updated (if exists)

## Questions?

Feel free to open an issue for any questions about contributing.

Thank you for contributing! 🎉
