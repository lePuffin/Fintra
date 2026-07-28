from __future__ import annotations

import json
import logging
import sys
import threading
import time
import uuid
from collections import defaultdict
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Protocol

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from fintra_backend.foundation.settings import Settings

REQUEST_ID_HEADER = "X-Request-ID"
_request_id: threading.local = threading.local()


class RuntimeEventExporter(Protocol):
    def record_runtime_event(self, *, name: str, payload: dict[str, object]) -> None: ...


@dataclass(slots=True)
class LangfuseExporter:
    """Dependency-free Langfuse-style exporter.

    This emits structured events to a dedicated logger so deployments can forward
    the stream to Langfuse or a compatible collector without adding a hard SDK
    dependency to the runtime.
    """

    host: str
    public_key: str | None = None
    secret_key: str | None = None
    _logger: logging.Logger = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self._logger = logging.getLogger("fintra.langfuse")

    def record_runtime_event(self, *, name: str, payload: dict[str, object]) -> None:
        event_payload: dict[str, object] = {
            "provider": "langfuse",
            "host": self.host,
            "event_name": name,
            "payload": payload,
        }
        if self.public_key is not None:
            event_payload["public_key_present"] = True
        if self.secret_key is not None:
            event_payload["secret_key_present"] = True
        self._logger.info("langfuse_event=%s", json.dumps(event_payload, sort_keys=True))


def create_langfuse_exporter(settings: Settings) -> RuntimeEventExporter | None:
    if not settings.langfuse_enabled:
        return None
    return LangfuseExporter(
        host=settings.langfuse_host,
        public_key=settings.langfuse_public_key,
        secret_key=settings.langfuse_secret_key,
    )


def current_request_id() -> str | None:
    return getattr(_request_id, "value", None)


class JsonLogFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, object] = {
            "timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        request_id = current_request_id()
        if request_id is not None:
            payload["request_id"] = request_id
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload)


def configure_logging(settings: Settings) -> None:
    handler = logging.StreamHandler(sys.stdout)
    if settings.log_json:
        handler.setFormatter(JsonLogFormatter())
    else:
        handler.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s")
        )
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(settings.log_level.upper())


class MetricsRegistry:
    """Minimal, dependency-free Prometheus-compatible metrics registry."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._request_counts: dict[tuple[str, str, str], int] = defaultdict(int)
        self._latency_sum: dict[tuple[str, str], float] = defaultdict(float)
        self._latency_count: dict[tuple[str, str], int] = defaultdict(int)

    def observe_request(self, method: str, path: str, status: int, duration_s: float) -> None:
        with self._lock:
            self._request_counts[(method, path, str(status))] += 1
            self._latency_sum[(method, path)] += duration_s
            self._latency_count[(method, path)] += 1

    def render(self) -> str:
        lines: list[str] = []
        with self._lock:
            lines.append("# HELP http_requests_total Total HTTP requests.")
            lines.append("# TYPE http_requests_total counter")
            for (method, path, status), count in sorted(self._request_counts.items()):
                lines.append(
                    f'http_requests_total{{method="{method}",path="{path}",'
                    f'status="{status}"}} {count}'
                )
            lines.append("# HELP http_request_duration_seconds_sum Total request duration.")
            lines.append("# TYPE http_request_duration_seconds_sum counter")
            for (method, path), total in sorted(self._latency_sum.items()):
                lines.append(
                    f'http_request_duration_seconds_sum{{method="{method}",'
                    f'path="{path}"}} {total:.6f}'
                )
            lines.append("# HELP http_request_duration_seconds_count Request count for latency.")
            lines.append("# TYPE http_request_duration_seconds_count counter")
            for (method, path), count in sorted(self._latency_count.items()):
                lines.append(
                    f'http_request_duration_seconds_count{{method="{method}",'
                    f'path="{path}"}} {count}'
                )
        return "\n".join(lines) + "\n"


class ObservabilityMiddleware(BaseHTTPMiddleware):
    """Assigns a request id, propagates it, logs, and records metrics."""

    def __init__(self, app: object, metrics: MetricsRegistry) -> None:
        super().__init__(app)  # type: ignore[arg-type]
        self._metrics = metrics
        self._logger = logging.getLogger("fintra.request")

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        request_id = request.headers.get(REQUEST_ID_HEADER) or str(uuid.uuid4())
        _request_id.value = request_id
        start = time.perf_counter()
        try:
            response = await call_next(request)
        finally:
            duration = time.perf_counter() - start
        path = request.scope.get("route").path if request.scope.get("route") else request.url.path  # type: ignore[union-attr]
        self._metrics.observe_request(request.method, path, response.status_code, duration)
        response.headers[REQUEST_ID_HEADER] = request_id
        self._logger.info(
            "%s %s -> %s (%.1fms)",
            request.method,
            path,
            response.status_code,
            duration * 1000,
        )
        _request_id.value = None
        return response
