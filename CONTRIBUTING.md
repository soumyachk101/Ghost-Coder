# Contributing to Ghost-Coder

First off, thank you for considering contributing to Ghost-Coder! It's people like you that make Ghost-Coder such a great tool for the developer community.

## Code of Conduct

By participating in this project, you are expected to uphold our Code of Conduct. (Link to your Code of Conduct if you have one).

## How Can I Contribute?

### Reporting Bugs

- **Check if the bug has already been reported** by searching on GitHub under [Issues](https://github.com/soumyachk101/Ghost-Coder/issues).
- If you can't find an open issue addressing the problem, [open a new one](https://github.com/soumyachk101/Ghost-Coder/issues/new). Be sure to include a title and clear description, as much relevant information as possible, and a code sample or an executable test case demonstrating the expected behavior that is not occurring.

### Suggesting Enhancements

- **Check if the enhancement has already been suggested** by searching on GitHub under [Issues](https://github.com/soumyachk101/Ghost-Coder/issues).
- If it hasn't, [open a new one](https://github.com/soumyachk101/Ghost-Coder/issues/new) and describe the feature you'd like to see.

### Pull Requests

1.  Fork the repo and create your branch from `main`.
2.  If you've added code that should be tested, add tests.
3.  If you've changed APIs, update the documentation.
4.  Ensure the test suite passes.
5.  Make sure your code lints.
6.  Issue that pull request!

## Styleguides

### Python Styleguide

- We follow [PEP 8](https://www.python.org/dev/peps/pep-0008/).
- Use `black` for formatting and `ruff` for linting.

### TypeScript Styleguide

- Use `prettier` for formatting.
- Follow the existing coding patterns in the Next.js frontend.

## Development Setup

1.  Clone the repository.
2.  Follow the **Quick Start** instructions in the `README.md`.
3.  Ensure you have `pytest` installed for backend tests:
    ```bash
    pip install pytest httpx
    ```

## Testing

To run backend tests:
```bash
pytest backend/tests
```

---

*Ghost-Coder Team*
