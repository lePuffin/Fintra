# Fintra
# Evidence & Knowledge Graph Specification v1.0

**Status:** Approved

## Purpose

Define Fintra's knowledge representation model so that every investment decision is supported by structured, explainable and auditable evidence rather than only conversations.

---

# 1. Core Philosophy

The Knowledge Graph is the long-term evidence and reasoning layer.

Agents reason over knowledge.

Knowledge is never destroyed, only versioned or superseded.

---

# 2. Knowledge Lifecycle

Evidence
↓
Atomic Fact
↓
Hypothesis
↓
Claim
↓
Conclusion
↓
Investment Thesis
↓
Decision

Each stage is independently versioned and traceable.

---

# 3. Core Entities

- Evidence
- Atomic Fact
- Hypothesis
- Claim
- Conclusion
- Investment Thesis
- Decision

---

# 4. Evidence Types

Supported evidence includes:

- SEC Filing
- Earnings Call
- News Article
- Press Release
- Financial Statement
- Macro Report
- Analyst Report
- Economic Indicator
- Insider Transaction
- Market Data
- Technical Indicator
- Social Sentiment
- Internal Analysis
- Historical Performance
- Portfolio State
- User Observation

New evidence types may be registered through plugins.

---

# 5. Atomic Facts

Evidence may generate multiple atomic facts.

Store:
- Original source
- Extracted fact
- Extraction metadata
- Confidence
- Provenance

Both the original document and extracted facts are preserved.

---

# 6. Hypotheses

Hypotheses represent plausible but unverified ideas.

They:
- Trigger further research
- May be challenged
- May become Claims
- May expire without promotion

---

# 7. Claims

Claims are reusable knowledge units.

Examples:
- Revenue growth accelerating
- Margins improving
- Valuation attractive

Claims may support or contradict other claims.

---

# 8. Conclusions

Conclusions aggregate validated claims into investment reasoning.

They feed Investment Theses.

---

# 9. Contradictions

Contradictory evidence is never discarded.

The graph stores:
- Supporting evidence
- Opposing evidence
- Unresolved conflicts

---

# 10. Source Reliability

Every source accumulates independent reliability metrics.

Examples:
- Historical accuracy
- Freshness
- Coverage
- Consistency

Provider reliability is tracked separately.

---

# 11. Confidence

Confidence is computed using:

- Evidence quality
- Source reliability
- Agreement between evidence
- Model confidence
- Quantitative model outputs

Confidence propagates through the graph.

---

# 12. Relationships

Knowledge nodes may reference:

- Securities
- Portfolios
- Meetings
- Reports
- Trades
- Watchlists
- Agents
- Claims
- Evidence

---

# 13. Temporal Validity

Every node stores:
- Valid From
- Valid To

Historical knowledge remains queryable.

---

# 14. Confidence Decay

Confidence may decay over time according to configurable policies.

Older evidence does not automatically become invalid.

---

# 15. Missing Evidence

Unknown information is represented explicitly.

Missing evidence may trigger additional research tasks.

---

# 16. Explainability

Every thesis and decision exposes:
- Top supporting evidence
- Top opposing evidence
- Remaining uncertainties
- Confidence explanation

---

# 17. Memory Integration

Agent, Shared and Firm Memory reference Knowledge Graph node identifiers rather than storing duplicated text.

---

# 18. Knowledge Evolution

Knowledge is immutable.

Incorrect knowledge is:
- Superseded
- Deprecated
- Linked to corrective evidence

Never deleted.

---

# 19. Cross-Thesis Reuse

Claims, hypotheses and facts may be reused across multiple securities and investment theses.

---

# 20. Knowledge Categories

Categories include:

- Market
- Company
- Portfolio
- Risk
- Macro
- Strategy
- Execution
- Organizational

---

# 21. Automatic Extraction

Every capability may produce Knowledge Graph nodes automatically.

Extraction is part of the research pipeline.

---

# 22. Quality Metrics

Each node tracks:

- Completeness
- Confidence
- Freshness
- Source Count
- Verification Count
- Usage Count

---

# 23. Institutional Knowledge Hierarchy

Knowledge Graph
↓
Firm Memory
↓
Shared Memory
↓
Agent Memory

Objective knowledge remains independent from agent personalities.

---

# 24. Graph Queries

The graph must support questions such as:

- Why did we buy this security?
- Which evidence supported this claim?
- Which claims changed over time?
- Which decisions relied on outdated evidence?
- Which hypotheses remain unresolved?

---

# 25. Guiding Principles

- Evidence before opinion.
- Facts before claims.
- Hypotheses before conclusions.
- Knowledge is versioned, never overwritten.
- Every investment decision must be explainable through traversable graph relationships.
- Institutional knowledge is continuously accumulated and reused.

End of Document
