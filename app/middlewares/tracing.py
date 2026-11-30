"""Middleware de traçage des requêtes (Request ID et temps d'exécution)."""
import logging
import time
import uuid

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

logger = logging.getLogger("xweto.middlewares.tracing")


class RequestTracingMiddleware(BaseHTTPMiddleware):
    """Injecte un X-Request-ID unique et calcule le temps de traitement X-Process-Time."""

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        request.state.request_id = request_id

        start_time = time.perf_counter()
        client_ip = request.client.host if request.client else "unknown"

        try:
            response = await call_next(request)
        except Exception:
            process_time_ms = (time.perf_counter() - start_time) * 1000
            logger.error(
                "❌ %s - %s %s [req_id=%s] ÉCHEC en %.2fms",
                client_ip,
                request.method,
                request.url.path,
                request_id,
                process_time_ms,
            )
            raise

        process_time_ms = (time.perf_counter() - start_time) * 1000
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = f"{process_time_ms:.2f}ms"

        status_code = response.status_code
        status_icon = "✅" if status_code < 400 else ("⚠️" if status_code < 500 else "🔥")
        log_level = logging.INFO if status_code < 400 else (logging.WARNING if status_code < 500 else logging.ERROR)

        logger.log(
            log_level,
            "%s %s - %s %s -> %d en %.2fms [req_id=%s]",
            status_icon,
            client_ip,
            request.method,
            request.url.path,
            status_code,
            process_time_ms,
            request_id,
        )

        return response
