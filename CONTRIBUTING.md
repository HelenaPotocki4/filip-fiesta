# Contributing to {{PROJECT_NAME}}

Thank you for considering contributing! This document provides guidelines for contributions.

## Getting Started

1. **Fork** the repository
2. **Clone** your fork locally
3. **Create a branch** for your feature or fix: `git checkout -b feature/your-feature`
4. **Make changes** following the project standards
5. **Test** your changes thoroughly
6. **Commit** with descriptive messages (see below)
7. **Push** your branch and open a **Pull Request**

## Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/YOUR_PROJECT.git
cd YOUR_PROJECT

# Create feature branch
git checkout -b feature/my-feature

# Install dependencies (language-specific)
# Python: pip install -r requirements.txt
# Node.js: npm install
# Go: go mod download
# .NET: dotnet restore
```

## Commit Messages

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add user authentication module
fix: resolve date calculation error
docs: update API documentation
refactor: extract validation logic
test: add integration tests for reports
chore: update dependencies
```

## Code Standards

- Follow the project's coding style (see `.editorconfig`)
- Add type hints/annotations where applicable
- Write tests for new functionality
- Update documentation for user-facing changes
- See `.github/copilot-instructions.md` for detailed standards

## Pull Request Guidelines

- **Title**: Use conventional commit format (`feat: description`)
- **Description**: Explain what and why, not just how
- **Size**: Keep PRs focused — one feature or fix per PR
- **Tests**: Include tests that verify the change
- **Docs**: Update docs if behavior changes

## Reporting Bugs

Use the [Bug Report](../../issues/new?template=bug-report.yml) issue template.

## Suggesting Features

Use the [Feature Request](../../issues/new?template=create-specification.yml) issue template.

## Code of Conduct

See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) for community guidelines.

## Questions?

Open a [Discussion](../../discussions) or check existing documentation in `docs/`.
