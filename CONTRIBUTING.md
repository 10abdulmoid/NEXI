# Contributing to NEX-I

Thank you for your interest in contributing to NEX-I! This document provides guidelines for contributing to the project.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/YOUR_USERNAME/NEXI.git`
3. Create a new branch: `git checkout -b feature/your-feature-name`
4. Make your changes
5. Test thoroughly
6. Commit your changes: `git commit -m 'Add some feature'`
7. Push to your fork: `git push origin feature/your-feature-name`
8. Open a Pull Request

## Development Setup

```bash
# Clone the repository
git clone https://github.com/10abdulmoid/NEXI.git
cd NEXI

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your credentials
```

## Code Style

- Follow PEP 8 for Python code
- Use meaningful variable and function names
- Add docstrings to all functions and classes
- Comment complex logic
- Keep functions small and focused

## Testing

Before submitting a PR:

1. Test with different camera sources
2. Verify detection accuracy
3. Test alert system
4. Check error handling
5. Ensure no hardcoded credentials

## Pull Request Process

1. Update README.md if needed
2. Update documentation for new features
3. Add comments for complex code
4. Ensure all tests pass
5. Request review from maintainers

## Reporting Bugs

Create an issue with:

- Clear title and description
- Steps to reproduce
- Expected vs actual behavior
- System information
- Error messages/logs
- Screenshots if applicable

## Feature Requests

Create an issue describing:

- The problem it solves
- Proposed solution
- Alternative solutions considered
- Additional context

## Security Issues

**DO NOT** create public issues for security vulnerabilities.
Email security concerns directly to the maintainer.

## Code of Conduct

- Be respectful and inclusive
- Accept constructive criticism
- Focus on what's best for the community
- Show empathy towards others

## Questions?

Feel free to open an issue for questions or reach out to the maintainers.

Thank you for contributing! 🎉
