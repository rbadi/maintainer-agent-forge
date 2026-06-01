# Agent Protocol

An agent is a small component that implements:

```python
run(context: RunContext) -> AgentResult
```

## Inputs

The run context includes:

- repository root
- maintainer mission
- read-only tool facade
- policy engine
- shared run metadata

## Outputs

An agent result includes:

- findings with evidence keys
- proposed actions
- observations
- human-readable notes

## Proposed Actions

Actions are proposals, not mutations. The policy engine decides whether an
action is allowed, requires approval, or should be blocked.

This keeps the default system safe for open-source maintainers who want agentic
analysis without silent repository changes.
