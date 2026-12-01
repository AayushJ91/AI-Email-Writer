from fastapi import APIRouter, HTTPException, status
from schemas.email_schemas import (
    EmailGenerateRequest,
    EmailOutput,
    EmailRegenerateRequest,
)

router = APIRouter(prefix="/email", tags=["Emails"])


@router.post(
    "/generate",
    response_model=EmailOutput,
    status_code=status.HTTP_200_OK,
)
def generate_mail(body: EmailGenerateRequest) -> EmailOutput:
    """Generate a new email from the user's context, tone, and details."""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Email generation service not implemented yet",
    )


@router.post(
    "/regenerate",
    response_model=EmailOutput,
    status_code=status.HTTP_200_OK,
)
def regenerate_mail(body: EmailRegenerateRequest) -> EmailOutput:
    """Regenerate or tweak an existing email using user feedback."""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Email regeneration service not implemented yet",
    )