# Contributing to Playwright Chat Automator

Thank you for considering contributing. Here's how you can help.

## Ways to Contribute

### Report Issues

- **Selector breakage**: Chat interfaces change. Report when selectors stop working.
- **Bugs**: Unexpected behavior, crashes, or errors.
- **Documentation**: Unclear instructions or missing information.

Open an issue with:
- What you expected to happen
- What actually happened
- Steps to reproduce
- Platform/OS details

### Add Platform Support

The most valuable contribution is adding selectors for new platforms.

See [docs/adding-platforms.md](docs/adding-platforms.md) for the process.

### Improve Documentation

- Fix typos or unclear explanations
- Add examples
- Improve troubleshooting guides

### Code Contributions

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Development Setup

```bash
git clone https://github.com/astrolabe-labs/playwright-chat-automator.git
cd playwright-chat-automator
pip install -e ".[dev]"
playwright install chromium
```

## Code Style

- Python 3.10+ features are fine
- Type hints appreciated
- Keep functions focused and documented
- Match existing code style

## Pull Request Process

1. Update documentation if needed
2. Add yourself to contributors if you'd like
3. Describe what your PR does and why
4. Link related issues

## Questions?

Open an issue with the "question" label.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
