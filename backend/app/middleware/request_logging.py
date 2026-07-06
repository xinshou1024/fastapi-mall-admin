import logging
import time

from fastapi import FastAPI, Request

logger = logging.getLogger("app.request")


def register_request_logging(app: FastAPI) -> None:
    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        start_time = time.perf_counter()
        status_code = 500

        try:
            response = await call_next(request)
            status_code = response.status_code
            return response
        finally:
            duration = (time.perf_counter() - start_time) * 1000
            client_host = request.client.host if request.client else "-"

            logger.info(
                "method=%s path=%s status=%d duration=%.2fms client=%s",
                request.method,
                request.url.path,
                status_code,
                duration,
                client_host,
            )
