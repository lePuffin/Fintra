# Fintra Observability Dashboard Seed

Status: Drafted and ready for import into Grafana-compatible dashboards.

Purpose:

Provide an initial dashboard layout for the metrics exposed by `/metrics` and the runtime event stream emitted by `fintra.langfuse` logs.

## Metrics Panels

1. Request volume

- Query: `sum by (method, path, status) (rate(http_requests_total[5m]))`
- Visualization: stacked time series

1. Request latency (average)

- Query: `sum by (method, path) (rate(http_request_duration_seconds_sum[5m])) / sum by (method, path) (rate(http_request_duration_seconds_count[5m]))`
- Visualization: line chart

1. Error ratio

- Query: `sum(rate(http_requests_total{status=~"5.."}[5m])) / sum(rate(http_requests_total[5m]))`
- Visualization: gauge

1. Endpoint saturation

- Query: `topk(10, sum by (path) (rate(http_requests_total[5m])))`
- Visualization: bar chart

1. Runtime cost by meeting (from persisted cost endpoint/log ETL)

- Source: meeting cost persistence and exported logs
- Visualization: table (`meeting_id`, `total_cost`, `window`)

1. Runtime cost by agent

- Source: agent cost persistence and exported logs
- Visualization: stacked bar (`agent_id`, `cost`)

## Log Panels

1. Langfuse runtime events (logger: `fintra.langfuse`)

- Filter: `event_name in ["tool.trace", "agent.cost"]`
- Fields: `meeting_id`, `agent_id`, `tool_name`, `cost`, `duration_ms`

1. Request tracing

- Filter: logger `fintra.request`
- Fields: `request_id`, `method`, `path`, `status`, `duration_ms`

## Dashboard Variables

- `env`: `local|staging|production`
- `service`: default `fintra-backend`
- `path`: endpoint path filter

## Operational Targets

- P95 latency < 500ms for `/health`, `/ready`, `/api/v1/*`
- 5xx ratio < 1% over 10m window
- No missing runtime cost records during active meetings
