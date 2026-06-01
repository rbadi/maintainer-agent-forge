# Contributing

Thanks for helping improve Maintainer Agent Forge.

## Local Setup

```bash
python -m pip install -e .
python -m unittest discover -s tests
```

## Design Rules

- Keep the default workflow read-only.
- Add tests for new agent behavior.
- Make findings evidence-backed.
- Put write-like operations behind policy decisions.
- Prefer deterministic behavior unless a model-backed provider is explicitly
  selected by the user.

## Pull Requests

Good pull requests include:

- the maintainer workflow being improved
- test coverage or an evaluation fixture
- documentation for new agent capabilities
- clear policy behavior for any proposed action
