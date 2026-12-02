from fastapi import APIRouter, HTTPException, status
from schemas.email_schemas import (
    EmailGenerateRequest,
    EmailOutput,
    EmailRegenerateRequest,
)
from services import email
from groq import APIError, RateLimitError
from pydantic import ValidationError

router = APIRouter(prefix="/email", tags=["Emails"])

def _call_email_service(fn, payload):
    try:
        return fn(payload)
    except RateLimitError as exc:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit reached. Please try again in a moment.",
        ) from exc
    except (APIError, ValidationError) as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Failed to generate a valid email from the LLM service.",
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unexpected server error.",
        ) from exc

@router.post(
    "/generate",
    response_model=EmailOutput,
    status_code=status.HTTP_200_OK,
)
def generate_mail(body: EmailGenerateRequest) -> EmailOutput:
    """Generate a new email from the user's context, tone, and details."""
    return _call_email_service(email.generate_email, body)


@router.post(
    "/regenerate",
    response_model=EmailOutput,
    status_code=status.HTTP_200_OK,
)
def regenerate_mail(body: EmailRegenerateRequest) -> EmailOutput:
    """Regenerate or tweak an existing email using user feedback."""
    return _call_email_service(email.regen_email, body)