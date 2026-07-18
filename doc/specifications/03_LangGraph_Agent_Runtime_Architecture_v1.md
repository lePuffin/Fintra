# Digital Investment Firm
# LangGraph & Agent Runtime Architecture v1.0

Status: Approved

Core decisions:

- Chairman Agent controls meeting flow
- Portfolio Manager has executive authority
- Agents can interrupt within configured budgets
- Continuous voting enabled
- Strong role biases
- Context includes thesis, portfolio, history, memories and market context
- Top-K RAG retrieval
- Shared + personal memory
- Memory updates can occur at any time
- Role-based tool access
- MCP servers are first-class citizens
- Immediate tool execution
- Parallel research tasks supported
- Autonomous discovery with mandatory screening
- Autonomous monitoring may reduce or close positions
- Monitoring cannot open new positions
- Automatic execution allowed
- Retry + fallback model strategy
- Per-role fallback configuration
- Checkpointing and crash recovery required
- Human intervention allowed at any time
- Configurable meeting timeout
- Reputation system enabled
- Personality evolution allowed
- Memory transfer during replacement
- Continuous vote/confidence tracking
- Budget awareness required

LangGraph topology:

Meeting Start
→ Context Assembly
→ Chairman
→ Discussion Loop
→ Tool Usage
→ Vote Updates
→ Consensus Tracking
→ Portfolio Decision
→ Execution
→ Report Generation
→ Memory Update
→ Meeting End

Runtime stack:

- LangGraph
- FastAPI
- PostgreSQL
- pgvector
- LangFuse
- React

Status: Ready for implementation design.
