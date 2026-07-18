# Fintra Implementation Task Tracker

Status: Ready for execution

Purpose:

Track the implementation order for the current Fintra baseline after the specification set was normalized and cross-checked.

Scope:

- Backend-first vertical slice
- Canonical contracts and event model
- Persistence, workflow, API, and websocket wiring
- Minimal deterministic agent runtime before deeper AI behavior

Current repository reality:

- `apps/backend` exists but is effectively empty
- No executable shared contracts layer exists yet
- No persistence schema, migrations, or API implementation exists yet

Execution principles:

- Build the contract layer before feature surfaces
- Keep vote semantics separate from final decision semantics
- Enforce Portfolio Manager authority in code, not only in docs
- Treat websocket labels, API DTO events, and domain events as separate mapped layers
- Prefer one thin end-to-end slice over broad parallel scaffolding

## Milestone 1: Foundation Skeleton

- [x] `T01` Create backend project skeleton under `apps/backend`
Done when:
- FastAPI app entrypoint exists
- dependency management is configured
- test command, lint command, and type-check command are defined

- [x] `T02` Create shared package layout for contracts, domain, database, and testing
Done when:
- folders exist for contracts, domain, database, and tests
- import boundaries are clear
- package naming is consistent with the repo blueprint

- [x] `T03` Add project tooling configuration
Done when:
- formatter configuration exists
- lint configuration exists
- type-check configuration exists
- local developer commands are documented

## Milestone 2: Canonical Contracts

- [x] `T04` Implement canonical enums as code
Scope:
- `ThesisStatus`
- `DecisionType`
- `TradeAction`
- `VoteType`
Done when:
- enum values exactly match the approved specs
- casing is tested
- serialization and deserialization are deterministic

- [x] `T05` Implement canonical event-name definitions
Scope:
- domain event names
- API DTO event names
- websocket routing labels
Done when:
- one source of truth defines names for all three layers
- mapping functions or constants exist
- event-layer naming tests pass

- [x] `T06` Implement contract DTOs for the first vertical slice
Scope:
- thesis DTOs
- meeting DTOs
- vote DTOs
- decision DTOs
- portfolio event DTOs
- broker event DTOs
Done when:
- DTOs carry `decision_type`, `trade_action`, and `resulting_thesis_status` where required
- API and websocket payloads validate cleanly

## Milestone 3: Persistence and Schema

- [x] `T07` Add database bootstrap and migration system
Done when:
- database connection setup exists
- migration tooling is wired
- first migration can be applied from scratch

- [x] `T08` Implement initial schema
Scope:
- theses
- meetings
- votes
- decisions
- positions
- orders
- executions
- event log
Done when:
- schema matches current enum and authority decisions
- enum columns use the approved values
- schema can be recreated cleanly in a blank database

- [x] `T09` Implement repositories for the first slice
Scope:
- thesis repository
- meeting repository
- vote repository
- decision repository
- event repository
Done when:
- repositories support create, read, and list flows needed by the slice
- persistence tests pass

## Milestone 4: Domain Services

- [x] `T10` Implement thesis domain service
Scope:
- thesis creation
- thesis status transitions
- transition validation
Done when:
- invalid status transitions are rejected
- `HOLD`, `ACTIVE`, `CLOSED`, and `ARCHIVED` are handled correctly

- [x] `T11` Implement meeting domain service
Scope:
- create meeting
- start meeting
- append messages
- track status
- close meeting
Done when:
- only the Portfolio Manager path can close a meeting
- timeout produces escalation, not closure

- [x] `T12` Implement vote domain service
Scope:
- cast vote
- update vote
- store confidence
- track advisory vote state
Done when:
- `VoteType` remains distinct from `DecisionType`
- strong vote semantics are preserved for evaluation logic

- [x] `T13` Implement decision domain service
Scope:
- create final decision
- validate authority
- connect decisions to thesis and meeting state
Done when:
- final decisions only use `BUY`, `SELL`, `SHORT`, `COVER`, `HOLD`, `DROP`
- authority checks enforce Portfolio Manager-only final decisions

## Milestone 5: Eventing and Mapping

- [x] `T14` Implement domain event publisher
Scope:
- meeting events
- chairman events
- portfolio manager events
- thesis events
- portfolio events
- trade events
- broker events
Done when:
- events are persisted and published consistently
- event metadata fields are present

- [x] `T15` Implement event mapping across layers
Scope:
- domain events -> API event DTOs
- API event DTOs -> websocket routing labels
Done when:
- mappings match the documentation examples
- tests prove the three naming layers stay aligned

- [x] `T16` Implement event payload builders
Scope:
- `decision_type`
- `trade_action`
- `resulting_thesis_status`
- correlation and trace metadata
Done when:
- portfolio, trade, and broker events emit the required fields
- rejection and monitoring cases are represented correctly

## Milestone 6: Execution and Portfolio Logic

- [x] `T17` Implement portfolio service
Scope:
- open long
- increase long
- reduce long
- close long
- open short
- increase short
- reduce short
- cover short
- monitor position
- update exposure snapshot
Done when:
- service emits aligned portfolio events
- thesis status changes stay coherent with position changes

- [x] `T18` Implement order and execution service
Scope:
- order creation
- order submission
- fill handling
- rejection handling
- broker event emission
Done when:
- `TradeAction` is always explicit for execution attempts
- rejected trade flows do not masquerade as thesis drops

- [x] `T19` Implement authority and governance checks
Scope:
- Portfolio Manager-only execution authorization
- chairman recommendation-only behavior
- monitoring restrictions under critical conditions
Done when:
- unauthorized actions fail with clear errors
- governance tests cover all restricted paths

## Milestone 7: API and Websocket Slice

- [x] `T20` Implement thesis API endpoints
Scope:
- create thesis
- get thesis
- list theses
- get thesis outcomes
Done when:
- payloads match contract DTOs
- status values are validated

- [x] `T21` Implement meeting API endpoints
Scope:
- create meeting
- get meeting
- list meetings
- get meeting history
- request portfolio-manager decision
Done when:
- API authority matches governance rules
- meeting lifecycle tests pass

- [x] `T22` Implement websocket stream
Scope:
- meeting updates
- vote updates
- tool activity
- cost updates
- completion updates
Done when:
- websocket topics match the frontend routing labels
- payloads are mapped from canonical domain events

## Milestone 8: Minimal Runtime Stub

- [x] `T23` Implement deterministic role stubs
Scope:
- Research Lead stub
- Evaluation Lead stub
- Risk Officer stub
- Portfolio Manager stub
Done when:
- one meeting can complete without LLM integration
- discussion, votes, and final decision are reproducible in tests

- [x] `T24` Implement chairman process-control stub
Scope:
- request vote
- request research
- request risk review
- escalate to Portfolio Manager
Done when:
- chairman events are emitted
- no chairman path can execute or close a meeting directly

## Milestone 9: First Vertical Slice Demo

- [x] `T25` Deliver the first end-to-end slice
Scenario:
- create thesis
- create meeting
- collect advisory votes
- create final Portfolio Manager decision
- optionally create execution attempt
- emit events
- persist report summary
Done when:
- the full slice runs end to end locally
- database state, API responses, and websocket events agree

## Milestone 10: Quality Gates

- [x] `T26` Add contract tests
Scope:
- enum stability
- event-name stability
- payload field presence
- event-layer mapping
Done when:
- breaking changes fail tests immediately

- [x] `T27` Add domain policy tests
Scope:
- meeting closure authority
- chairman restrictions
- monitoring restrictions
- vote versus decision separation
Done when:
- policy rules are executable and enforced

- [x] `T28` Add integration tests for the vertical slice
Scope:
- thesis -> meeting -> vote -> decision -> event -> persistence
Done when:
- the first slice can run in CI without manual steps

## Suggested Execution Order

1. `T01` to `T06`
2. `T07` to `T09`
3. `T10` to `T16`
4. `T17` to `T19`
5. `T20` to `T24`
6. `T25` to `T28`

## Stop Conditions

Do not move to frontend-heavy work until:

- canonical contracts are implemented
- migrations are stable
- one vertical slice passes integration tests
- event-layer mapping is proven in code

Do not move to live brokers until:

- paper execution works end to end
- governance restrictions are tested
- rejection and recovery flows are covered

## Immediate Next Three Tasks

- [x] Start `T01` Create backend project skeleton
- [x] Start `T04` Implement canonical enums as code
- [x] Start `T07` Add database bootstrap and migration system
