import re

from fastapi import APIRouter, HTTPException

from schemas.documentation_request import DocumentationRequest
from services.documentation_service import documentation_service


RETRY_AFTER_PATTERN = re.compile(
    r"try again in\s+(?:(\d+)m)?([\d.]+)s",
    flags=re.IGNORECASE
)

def _extract_retry_after_seconds(error_message: str) -> int | None:
    match = RETRY_AFTER_PATTERN.search(error_message)
    if match:
        minutes = int(match.group(1) or 0)
        seconds = float(match.group(2))
        return int(minutes * 60 + seconds)

    return None


def _is_rate_limit_error(exc: Exception) -> bool:
    current = exc

    while current is not None:
        status_code = getattr(current, "status_code", None)
        if current.__class__.__name__ == "RateLimitError" or status_code == 429:
            return True
        current = current.__cause__

    return False


def _build_rate_limit_exception(exc: Exception) -> HTTPException | None:
    if not _is_rate_limit_error(exc):
        return None

    retry_seconds = _extract_retry_after_seconds(str(exc))

    if retry_seconds is None:
        return HTTPException(
            status_code=429,
            detail="LLM rate limit exceeded. Please retry shortly."
        )

    return HTTPException(
        status_code=429,
        detail=f"LLM rate limit exceeded. Retry after {retry_seconds} seconds.",
        headers={"Retry-After": str(retry_seconds)}
    )


router = APIRouter(
    prefix="/documentation",
    tags=["Documentation Agent"]
)


@router.post("/generate")
def generate_documentation(
    request: DocumentationRequest
):
    try:
        return documentation_service.generate(request)
    except Exception as exc:
        rate_limit_exception = _build_rate_limit_exception(exc)
        if rate_limit_exception is not None:
            raise rate_limit_exception from exc

        raise