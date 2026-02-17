# Contributing to Splitwise Clone

Thank you for considering contributing! Here's how to get started.

## Getting Started

1. Fork the repository
2. Clone your fork:
   ```bash
   git clone https://github.com/<your-username>/splitwise-clone.git
   cd splitwise-clone
   ```
3. Create a feature branch:
   ```bash
   git checkout -b feature/my-feature
   ```

## Development Setup

See the [README](README.md) for local development instructions.

## Code Style

- **Python**: Follow PEP 8. Use type hints. Run `mypy app` for type checking.
- **TypeScript**: Follow the existing ESLint configuration. Run `npm run lint`.

## Running Tests

```bash
# All tests
make test

# With coverage
make test-coverage

# Type checks
make type-check
```

## Pull Request Process

1. Ensure all tests pass and type checks succeed (`make all`)
2. Update documentation if your changes affect the API or architecture
3. Keep PRs focused — one feature or fix per PR
4. Write a clear PR description explaining _what_ and _why_

## Reporting Issues

Open an issue with:
- Steps to reproduce
- Expected vs actual behavior
- Environment details (OS, Python/Node versions)

## License

By contributing, you agree that your contributions will be licensed under the [MIT License](LICENSE).
