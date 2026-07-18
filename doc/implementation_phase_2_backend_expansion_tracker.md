# Fintra Phase 2 Tracker: Backend Expansion

Status: Ready for execution

Purpose:

Extend the completed Phase 1 vertical slice into a fuller backend platform that better matches the service, reporting, and state-management specifications.

Primary goal:

Replace thin slice shortcuts with durable backend capabilities while keeping the API and event contracts stable.

## Exit Criteria

- Meeting messages, participants, and decisions are fully persisted and retrievable
- Reports are generated and versioned
- Tool traces and agent costs are stored and queryable
- Meeting state, thesis state, event state, and report state agree
- The backend can run a realistic non-LLM meeting flow end to end with persisted artifacts

## Milestone 1: Backend Domain Completion

- [x] `P2-T01` Persist meeting participants during meeting creation
Done when:
- participant rows are created and queryable
- meeting history is no longer vote-only

- [x] `P2-T02` Persist meeting messages through repository and service layers
Done when:
- discussion messages are stored
- message type is preserved
- history endpoints can return messages chronologically

- [x] `P2-T03` Add thesis version persistence
Done when:
- thesis versions are stored separately from thesis header state
- current version and historical versions are both queryable

## Milestone 2: Reporting

- [ ] `P2-T04` Add report and report-version schema models and migrations
Done when:
- reports and report versions exist in schema
- migration tests cover them

- [ ] `P2-T05` Implement report repository and report service
Done when:
- report creation and versioning work
- report summaries can be linked to meetings and theses

- [ ] `P2-T06` Generate deterministic report output for the current runtime path
Done when:
- report markdown and JSON are persisted after a meeting closes
- report content includes votes, decision, and rationale

## Milestone 3: Observability Persistence

- [ ] `P2-T07` Add tool trace persistence and retrieval
Done when:
- tool traces can be stored with meeting and agent linkage
- event and tool activity records can be queried together

- [ ] `P2-T08` Add agent cost persistence and aggregation helpers
Done when:
- meeting cost and per-agent cost can be retrieved
- placeholder runtime can emit cost records even if values are synthetic initially

## Milestone 4: API Completion for Existing Backend State

- [ ] `P2-T09` Expand meeting history endpoint to return messages, votes, and final decision state
Done when:
- history is not limited to votes
- clients can reconstruct the meeting timeline

- [ ] `P2-T10` Add report endpoints to the API slice
Done when:
- report listing and retrieval work
- report version retrieval is supported

- [ ] `P2-T11` Add portfolio read endpoints for positions and exposure
Done when:
- current portfolio state can be queried without test-only helpers

## Milestone 5: Internal Structure Alignment

- [ ] `P2-T12` Split monolithic backend modules into clearer app-layer boundaries
Scope:
- api
- application
- domain
- db
- runtime
Done when:
- modules follow explicit boundaries
- imports remain acyclic

- [ ] `P2-T13` Add an application-service layer for orchestration logic
Done when:
- FastAPI handlers stop coordinating repositories directly
- orchestration lives outside transport code

## Milestone 6: Phase Quality Gates

- [ ] `P2-T14` Add integration tests for report creation and retrieval
- [ ] `P2-T15` Add integration tests for full meeting history reconstruction
- [ ] `P2-T16` Add integration tests for portfolio read models

## Suggested Execution Order

1. `P2-T01` to `P2-T03`
2. `P2-T04` to `P2-T06`
3. `P2-T07` to `P2-T08`
4. `P2-T09` to `P2-T11`
5. `P2-T12` to `P2-T16`

## Parallelizable Work

- `P2-T07` and `P2-T08` can run in parallel with report work after the schema additions land
- `P2-T14` to `P2-T16` can begin once their target features exist

## Do Not Start Phase 3 Until

- reports exist as real persisted resources
- meeting history is reconstructible from backend state
- portfolio reads are available through supported endpoints
