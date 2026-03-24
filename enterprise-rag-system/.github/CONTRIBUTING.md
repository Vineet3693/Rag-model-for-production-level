# Contributing to Enterprise RAG System

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing.

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Focus on what's best for the community

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/your-username/enterprise-rag-system.git`
3. Create a branch: `git checkout -b feature/your-feature-name`
4. Set up the development environment (see [Setup Guide](docs/setup_guide.md))

## Development Workflow

### 1. Install Dependencies
```bash
make setup
```

### 2. Make Changes
- Follow the existing code style
- Add tests for new functionality
- Update documentation as needed

### 3. Run Tests
```bash
# Unit tests
make test-unit

# Integration tests
make test-integration

# All tests
make test

# RAG evaluation
make eval
```

### 4. Lint and Format
```bash
make lint
make format
```

### 5. Commit Changes
We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add hybrid retrieval with RRF fusion
fix: resolve memory leak in embedding generation
docs: update API documentation
test: add unit tests for reranker module
refactor: simplify prompt builder logic
```

### 6. Push and Create PR
```bash
git push origin feature/your-feature-name
```

Then create a Pull Request on GitHub using the PR template.

## Pull Request Guidelines

### Before Submitting
- [ ] Code follows style guidelines
- [ ] Tests are added/updated
- [ ] Documentation is updated
- [ ] RAGAS scores meet thresholds
- [ ] No security vulnerabilities introduced

### PR Requirements
- Clear description of changes
- Reference to related issues
- Test results included
- Screenshots for UI changes (if applicable)

## RAG Evaluation Standards

All changes to the RAG pipeline must maintain or improve evaluation scores:

| Metric | Minimum Threshold |
|--------|------------------|
| Faithfulness | > 0.8 |
| Answer Relevancy | > 0.8 |
| Context Precision | > 0.7 |
| Context Recall | > 0.7 |

Run evaluation before submitting:
```bash
make eval
```

## Security Guidelines

- Never commit API keys or secrets
- Use environment variables for sensitive data
- Run security scans: `make security-scan`
- Report security issues privately

## Areas We Need Help

- 🧪 More comprehensive test coverage
- 📊 Additional evaluation datasets
- 🎨 UI/UX improvements
- 📚 Documentation enhancements
- 🔧 Performance optimizations
- 🌐 Internationalization

## Questions?

- Open an issue for bugs or feature requests
- Join discussions in GitHub Discussions
- Check existing documentation first

## Recognition

Contributors will be recognized in:
- README.md contributors section
- Release notes
- Annual contributor highlights

Thank you for contributing! 🚀
