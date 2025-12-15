# Contributing to Contributions Insights Toolkit

Thank you for your interest in contributing! This document provides guidelines and standards for contributing to this project.

## Code of Conduct

Be respectful, professional, and collaborative.

## Quality Standards

This project maintains **100% code quality** across 51 software engineering concepts. All contributions must meet these standards:

### Mandatory Requirements

1. **File Size**: ≤100 lines per file
2. **Method Size**: Public methods ≤5 lines, Private methods ≤10 lines
3. **Method Parameters**: ≤3 parameters (Uncle Bob's ideal)
4. **SOLID Principles**: 100% compliance
5. **Clean Code**: All principles applied
6. **Implementation Patterns**: Kent Beck's patterns
7. **Design Patterns**: GoF patterns where appropriate
8. **Cyclomatic Complexity**: Grade A only (1-5)
9. **Class Cohesion**: Single Responsibility Principle
10. **Type Hints**: 100% coverage
11. **Tests**: 100% pass rate, comprehensive coverage
12. **Documentation**: Clear, concise, complete

## Development Setup

```bash
# Clone the repository
git clone https://github.com/pavanduo/contributions-insights-toolkit.git
cd contributions-insights-toolkit

# Install dependencies
pip install -r requirements.txt

# Install dev dependencies
pip install pytest pytest-cov pytest-mock radon

# Run tests
pytest

# Check quality
python .pre-commit-checklist.py
```

## Contribution Workflow

### 1. Create a Feature Branch

```bash
git checkout -b feature/your-feature-name
```

### 2. Make Changes

- Follow the coding standards (see below)
- Write/update tests
- Update documentation
- Run quality checks

### 3. Pre-Commit Checklist

Before committing, ensure:

```bash
# Run all tests
pytest

# Check code quality (must be 100%)
python .pre-commit-checklist.py

# Verify file sizes
find src -name "*.py" -exec wc -l {} \; | awk '$1 > 100 {print "❌ " $2 " exceeds 100 lines (" $1 ")"}'
```

### 4. Commit

```bash
git add .
git commit -m "Type: Brief description

- Detailed change 1
- Detailed change 2

Addresses: #issue-number"
```

**Commit types**: feat, fix, docs, refactor, test, chore

### 5. Push and Create PR

```bash
git push origin feature/your-feature-name
```

Create a pull request with:
- Clear title (≤70 characters)
- Description of changes
- Verification steps
- Screenshots (if UI changes)

## Coding Standards

### Python Style

- Follow PEP 8
- Use meaningful variable names
- Prefer comprehensions over loops
- Use f-strings for formatting
- Type hints on all public methods

### Architecture

- **SLAP**: Single Level of Abstraction Principle
- **DRY**: Don't Repeat Yourself
- **SRP**: Single Responsibility Principle
- **Dependency Injection**: Use constructor injection
- **Hexagonal Architecture**: Interfaces as ports, implementations as adapters

### Refactoring Guidelines

1. **Extract Method**: Break down large methods
2. **Parameter Objects**: For >3 parameters
3. **Value Objects**: Encapsulate related data
4. **Polymorphism**: Replace conditionals where appropriate

### Testing

- Unit tests for all business logic
- Test file mirrors source file structure
- Use descriptive test names: `test_<behavior>_<condition>_<expected>`
- Mock external dependencies
- Aim for edge cases and error paths

## Documentation

Follow the **Diátaxis Framework**:

- **Tutorials**: `docs/guides/` - Learning-oriented
- **How-to Guides**: `docs/guides/`, `docs/hooks/` - Task-oriented
- **Reference**: `docs/design/` - Information-oriented
- **Explanation**: `docs/quality/` - Understanding-oriented

### Documentation Standards

- Clear, concise, complete
- No duplication (DRY)
- Single responsibility per document
- Cross-link related documents
- Use code examples
- Keep up-to-date with code changes

## Pull Request Review Process

### Automated Checks

- Pre-commit quality checks (11 metrics, must be 100%)
- All tests must pass
- No linter errors

### Manual Review

- Code quality and standards
- Test coverage and quality
- Documentation updates
- Architecture alignment

### Review Timeline

- Initial review within 2-3 business days
- Address feedback promptly
- Iterate until approved

## Questions or Issues?

- Check existing documentation in `docs/`
- Search existing issues
- Create a new issue with detailed description

## Recognition

Contributors will be acknowledged in:
- `CHANGELOG.md`
- Release notes
- Project documentation

Thank you for contributing to maintaining 100% code quality! 🎯
