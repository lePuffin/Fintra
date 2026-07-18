# Digital Investment Firm
# Memory & Knowledge System Specification v1.0

Status: Approved

## Philosophy

Remember the right things, not everything.

Knowledge must evolve, decay, consolidate and improve over time.

## Memory Layers

### L1 Conversation Memory
Stores:
- Meeting messages
- Agent messages
- Human interactions
- Tool outputs

Retention:
Configurable.

After expiration:
- Archive
- Summarize

### L2 Working Memory
Meeting-local memory.

Stores:
- Active context
- Current facts
- Current votes
- Current reasoning

Destroyed after meeting completion.

### L3 Agent Memory
Agent-specific memory.

Stores:
- Lessons
- Observations
- Expertise
- Historical insights

Transferred during agent replacement.

### L4 Firm Knowledge Memory
Shared organizational knowledge.

Stores:
- Lessons
- Mistakes
- Success patterns
- Failure patterns
- Policies
- Best practices

### L5 Fact Graph
Stores relationships between:
- Companies
- Securities
- Sectors
- Theses
- Articles
- Meetings
- Positions
- Facts

## Fact Model

Every fact contains:
- Statement
- Confidence
- Source
- Trust score
- Created date
- Valid from
- Valid to
- Version

Facts become inactive rather than deleted.

## Memory Importance

Score:
0-100

Used for:
- Retrieval
- Retention
- Consolidation

## Memory Confidence

Score:
0-100

Independent from importance.

## Retrieval

Hybrid retrieval:

- Vector similarity
- Graph relationships
- Recency
- Importance
- Confidence
- Reputation weighting

Top-K retrieval.

## Knowledge Consolidation

Runs nightly.

Produces:
- Lessons
- Warnings
- Success patterns
- Failure patterns

## Thesis Memory

Stores:
- Assumptions
- Facts
- Decisions
- Outcomes
- Reviews
- Reports

## Knowledge Decay

Knowledge weight decreases over time.

Knowledge is not deleted.

## Contradictory Knowledge

Contradictory memories may coexist.

Knowledge is versioned and never overwritten.

## Memory Ownership

Agents may write:
- Personal memory
- Shared memory

Governed by policy.

## Human Knowledge Injection

Supported.

Examples:
- Policies
- Principles
- Market observations
- Strategic guidance

## Memory Transfer

Transfers:
- Lessons
- Expertise
- Relevant observations

Does not transfer personality.

## Auditing

Every memory stores:
- Creator
- Timestamp
- Source
- Reason
- Version

## Fact Graph Relationships

Examples:

Company → Security
Security → Thesis
Thesis → Meeting
Meeting → Decision
Decision → Position
Position → Outcome
Article → Fact
Fact → Thesis

## Storage

Relational:
PostgreSQL

Vector:
HNSW

Graph:
Knowledge graph tables

## Memory Categories

- Observation
- Lesson
- Mistake
- Success
- Warning
- Policy
- Assumption
- Pattern

## Reputation Influence

Reputation affects:
- Retrieval ranking
- Memory weighting

Does not suppress access.

## Search

Supports:
- Semantic search
- Keyword search
- Graph traversal
- Hybrid search

## Governance

Controls:
- Retention
- Promotion
- Consolidation
- Transfer
- Deletion policies

Archival preferred over deletion.

## Principles

1. Facts are first-class citizens.
2. Knowledge is versioned.
3. Contradictions are preserved.
4. Retrieval is hybrid.
5. Memory survives replacement.
6. Importance outweighs volume.
7. The firm learns continuously.

End of Document
