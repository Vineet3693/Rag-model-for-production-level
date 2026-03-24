# Contributing to Enterprise RAG System

Thank you for your interest in contributing! This document provides guidelines for contributing.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/your-username/enterprise-rag-system.git`
3. Create a branch: `git checkout -b feature/your-feature-name`
4. Set up the development environment (see [Setup Guide](docs/setup_guide.md))

## Development Workflow

### Code Style

- Follow PEP 8 for Python code
- Use Black for formatting: `black backend/app`
- Use isort for imports: `isort backend/app`
- Run type checking: `mypy backend/app`

### Testing

- Write unit tests for new features
- Ensure all tests pass: `pytest backend/tests`
- Maintain or improve RAG evaluation scores

### Commit Messages

Follow conventional commits:
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `style:` Code style changes
- `refactor:` Code refactoring
- `test:` Test additions/changes
- `chore:` Maintenance tasks

Example: `feat: add hybrid retrieval with RRF fusion`

## Pull Request Process

1. Update documentation as needed
2. Add tests for new functionality
3. Run full test suite
4. Run RAG evaluation if core logic changed
5. Submit PR with description of changes
6. Address review feedback

## RAG Evaluation

For changes affecting retrieval or generation:

```bash
make eval
```

Ensure scores don't decrease significantly. Document any trade-offs.

## Questions?

Open an issue for questions or discussions about major changes.
