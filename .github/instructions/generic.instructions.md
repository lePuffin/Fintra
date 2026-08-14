---
description: Describe when these instructions should be loaded by the agent based on task context
# applyTo: 'Describe when these instructions should be loaded by the agent based on task context' # when provided, instructions will automatically be added to the request context when the pattern matches an attached file
---

# Fintra Development Rules

1. MASTER.md is the implementation roadmap.
2. Never skip phases without explicit justification.
3. Every implementation must contribute to the final architecture.
4. No disposable proof-of-concept code.
5. Do not duplicate domain logic between CLI, API and agents.
6. Agents must depend on abstractions, not concrete providers.
7. LLM providers must remain replaceable.
8. Data providers must remain replaceable.
9. Prefer structured Pydantic models for agent outputs.
10. Agent communication must be explicit and inspectable.
11. Every new capability requires tests.
12. Every phase must have an observable end-to-end result.
13. Do not implement future-phase functionality prematurely.
14. Keep infrastructure proportional to the current phase.
15. Update documentation when architecture changes.