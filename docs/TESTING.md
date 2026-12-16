# Testing

The GitHub Actions pipeline installs the project dependencies, runs Ruff correctness checks (`F`, `E4`, `E7`, `E9`), and executes the pytest suite on Python 3.12 for pushes and pull requests to `main`.

Run the same checks locally from `backend/`:

```bash
pip install -e ".[dev]"
ruff check --select F,E4,E7,E9 app tests
pytest -q
```
