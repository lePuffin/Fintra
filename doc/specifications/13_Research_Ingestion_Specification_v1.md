
# Digital Investment Firm
# Research Ingestion Specification v1.0

Status: Approved

## Philosophy

Autonomous discovery optimizes for finding the best ideas, not the most ideas.

Signal quality is prioritized over quantity.

## Supported Sources

### News
- Premium sources
- Free sources

### Regulatory Filings
- SEC
- ESMA
- UK regulators
- Canada
- Australia

Future regulators supported.

### Filing Types

- 10-K
- 10-Q
- 8-K
- Proxy filings
- Insider transactions

### Earnings Materials

- Earnings transcripts
- Earnings presentations

### Economic Data

- CPI
- Interest rates
- GDP
- Unemployment
- Central bank announcements

### Analyst Research

Supported.

### Social Media

Supported as signal source.

Not treated as factual source.

## Source Metadata

Store:
- Source
- Publisher
- URL
- Publication time
- Trust score

## Trust Engine

Example scores:

- SEC Filing = 100
- Company IR = 95
- Reuters = 90
- Social Media = Configurable

Trust scores are configurable.

## Ingestion Pipeline

Source
→ Ingestion
→ Deduplication
→ Classification
→ Fact Extraction
→ Entity Resolution
→ Trust Scoring
→ Thesis Linking
→ Embeddings
→ Storage

## Article Lifecycle

States:

- DISCOVERED
- INGESTED
- PROCESSED
- FACT_EXTRACTED
- LINKED
- ARCHIVED

## Transcript Handling

Store:
- Raw transcript
- Extracted facts

## Analyst Reports

Store:
- Analyst opinions
- Extracted facts

Keep separated.

## Social Media Handling

Produces:
- Signals
- Sentiment

Does not directly produce facts.

## Deduplication

Deduplicate at event level.

Example:

Multiple articles about the same earnings event are clustered into a single event.

## Event Model

Events are first-class entities.

Examples:

- Earnings release
- Guidance change
- Acquisition
- Regulatory action
- Rate decision

## Fact Extraction

Facts contain:

- Statement
- Confidence
- Source
- Trust score
- Timestamp
- Validity window

## Fact Confidence

Based on:

- Source trust
- Extraction confidence
- Cross-source confirmation

## Contradictory Facts

Contradictions are preserved.

Facts are versioned.

Facts are never overwritten.

## Entity Resolution

Master catalog supports:

- Company
- Security
- ETF
- Sector
- Country
- Currency
- Index
- Commodity

## Discovery Scoring

Range:
0-100

Inputs:

- Source quality
- Novelty
- Impact
- Relevance
- Cross-confirmation

## Lead Promotion

Discovery score determines promotion.

Thresholds configurable.

## Meeting Triggering

Meeting creation considers:

- Discovery score
- Confidence
- Available budget
- Existing exposure

## Fact Categories

Supported:

- Financial
- Management
- Product
- Regulatory
- Macro
- Market
- Risk

Expandable.

## Embeddings

Generated for:

- Articles
- Facts
- Events
- Reports
- Theses

## Human Research Injection

Supported.

Examples:

- Analyze security
- Analyze article
- Analyze PDF

Human requests bypass discovery scoring.

## Autonomous Discovery Budget

Budget controlled.

Limits:

- Token usage
- Tool usage
- Processing volume

Configurable.

## Thesis Discovery

Flow:

Signal
→ Lead
→ Candidate Thesis
→ Screening
→ Meeting
→ Thesis

## Storage

Persist:

- Raw content
- Metadata
- Facts
- Events
- Embeddings
- Links

## Governance

Controls:

- Source approval
- Trust scoring
- Discovery thresholds
- Budget limits

## Design Principles

1. Facts are first-class.
2. Events are first-class.
3. Contradictions are preserved.
4. Human requests have priority.
5. Discovery is budget-aware.
6. Signal quality beats quantity.
7. Knowledge remains traceable to sources.

End of Document
