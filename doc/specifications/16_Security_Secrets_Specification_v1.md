
# Digital Investment Firm

# Security & Secrets Specification v1.0

Status: Approved

## Philosophy

Security follows a deny-by-default model.

Autonomous agents must never have unrestricted access to tools, capital, secrets, or governance functions.

All permissions must be explicitly granted.

---

## Human Authentication

Supported:

- Username / Password
- OIDC / OAuth2

Initial deployment may use local authentication.

Architecture remains OIDC-ready.

---

## Multi-Factor Authentication

Required for:

- Login
- Live trading enablement
- Emergency controls

---

## Service Authentication

Service-to-service communication uses:

- mTLS
- JWT Service Tokens

Both are required.

---

## Secret Management

Initial storage:

- .env files

Future storage:

- Abstract Secret Provider

Supported future providers:

- HashiCorp Vault
- Azure Key Vault
- AWS Secrets Manager
- Other providers

---

## Authorization Model

Supports:

- Role-based permissions
- Agent-specific permissions

Both participate in authorization decisions.

---

## Trading Permissions

Portfolio Manager:

- May create orders

Chairman:

- May not create orders

Research Roles:

- May not create orders

Execution authority remains isolated.

---

## Tool Security

Every tool declares:

- Allowed Roles
- Required Permissions
- Risk Level

---

## Tool Risk Levels

Supported:

- Level 0
- Level 1
- Level 2
- Level 3
- Level 4

Examples:

Level 0:

- Search

Level 1:

- Research

Level 2:

- Analysis

Level 3:

- Portfolio actions

Level 4:

- Broker

---

## Live Trading Protection

Requires:

- Configuration enablement
- Runtime enablement

Both conditions must pass.

---

## Global Kill Switch

Supported.

Authority:

Maintainer only.

Effect:

STOP ALL TRADING

Overrides all execution activity.

---

## Prompt Security

Agent prompts:

- Stored as files
- Version controlled
- Auditable

Prompt changes must be tracked.

---

## Prompt Injection Protection

External content is always treated as data.

External content is never treated as instructions.

Examples:

- Articles
- Reports
- Social media
- Filings

Cannot override agent instructions.

---

## Tool Call Validation

Every tool call requires:

- Permission validation
- Policy validation
- Parameter validation

All must pass.

---

## Broker Protection

Broker actions require:

- Role validation
- Governance validation

Both are mandatory.

---

## Memory Security

Access model:

Shared Memory:

- Controlled access

Personal Memory:

- Owner only

Agents cannot access personal memory of other agents.

---

## Secret Visibility

Agents never receive:

- API keys
- Broker credentials
- Tokens
- Secret values

Secrets remain isolated.

---

## Audit Logging

Audit:

- Logins
- Tool calls
- Trades
- Prompt updates
- Agent replacements
- Governance actions

Audit logs are immutable.

---

## Encryption

Required:

- Encryption in transit
- Encryption at rest

---

## Agent Evolution Controls

Agents may:

- Suggest modifications

Agents may not:

- Modify themselves
- Modify prompts
- Modify permissions

Human approval required.

---

## Security Events

Generate events for:

- Failed Login
- Permission Denied
- Blocked Tool Call
- Trade Blocked
- Kill Switch Activated

Events enter the event bus.

---

## Provider Isolation

Each model provider maintains isolated credentials.

Examples:

- OpenAI
- GitHub Models
- Future Providers

No credential sharing.

---

## Live Trading Enablement

Requires:

- One-click explicit enablement
- Proper permissions
- Audit event generation

Every enablement action is recorded.

---

## Emergency Liquidation

Primary authority:

Governance Service

Escalation source:

Chairman Agent

Conditions:

- Extreme market conditions
- Significant portfolio risk
- Governance-defined emergency thresholds

Chairman may only recommend risk-reduction actions.

Chairman may:

- Escalate to the Portfolio Manager
- Request human intervention
- Recommend emergency action

Chairman may not:

- Open positions
- Close positions
- Reduce positions
- Increase risk

Chairman does not execute trades or portfolio changes.

All emergency actions are audited and reviewed.

---

## Default Security Model

Everything is denied by default.

Explicit permissions are required.

---

## Tool Traceability

Every tool execution includes:

- Trace ID
- Agent ID
- Meeting ID
- Thesis ID

Mandatory.

---

## Personal Memory Isolation

Agents cannot read another agent's personal memory.

Shared memory exists for collaboration.

---

## Chairman Restrictions

Chairman cannot bypass:

- Security controls
- Governance controls
- Permission checks

Security always wins.

---

## Security Principles

1. Deny by default.
2. Least privilege.
3. Secrets never reach agents.
4. Governance protects capital.
5. Security overrides autonomy.
6. Every action is auditable.
7. Emergency actions reduce risk only.
8. Prompt injection is treated as hostile input.
9. Human approval governs self-evolution.
10. Capital protection takes precedence over execution.

End of Document
