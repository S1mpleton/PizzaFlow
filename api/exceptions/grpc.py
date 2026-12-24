import logging

import grpc
from fastapi import Request, status
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


GRPC_TO_HTTP = {
    grpc.StatusCode.NOT_FOUND: status.HTTP_404_NOT_FOUND,
    grpc.StatusCode.INVALID_ARGUMENT: status.HTTP_422_UNPROCESSABLE_CONTENT,
    grpc.StatusCode.ALREADY_EXISTS: status.HTTP_409_CONFLICT,
    grpc.StatusCode.PERMISSION_DENIED: status.HTTP_403_FORBIDDEN,
    grpc.StatusCode.UNAUTHENTICATED: status.HTTP_401_UNAUTHORIZED,
    grpc.StatusCode.FAILED_PRECONDITION: status.HTTP_409_CONFLICT,
    grpc.StatusCode.ABORTED: status.HTTP_409_CONFLICT,
    grpc.StatusCode.RESOURCE_EXHAUSTED: status.HTTP_429_TOO_MANY_REQUESTS,
    grpc.StatusCode.UNAVAILABLE: status.HTTP_503_SERVICE_UNAVAILABLE,
    grpc.StatusCode.DEADLINE_EXCEEDED: status.HTTP_504_GATEWAY_TIMEOUT,
    grpc.StatusCode.INTERNAL: status.HTTP_500_INTERNAL_SERVER_ERROR,
}


async def grpc_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:

    if not isinstance(exc, grpc.aio.AioRpcError):
        raise exc

    grpc_code = exc.code()

    http_status = GRPC_TO_HTTP.get(
        grpc_code,
        status.HTTP_500_INTERNAL_SERVER_ERROR,
    )

    if http_status >= 500:
        logger.error(
            "gRPC error: %s | %s | %s",
            request.url.path,
            grpc_code,
            exc.details(),
        )

        detail = "Internal service error"

    else:
        detail = exc.details() or "Invalid request"

    return JSONResponse(
        status_code=http_status,
        content={"detail": detail},
    )
