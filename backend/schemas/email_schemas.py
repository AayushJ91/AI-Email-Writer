from typing import Literal
from pydantic import BaseModel, Field


class EmailGenerateRequest(BaseModel):
    """Input payload for generating a new email."""

    context: str = Field(
        ...,
        min_length=1,
        description="Core topic or purpose of the email",
    )
    tone: Literal["Formal", "Neutral", "Informal"] = Field(
        ...,
        description="Desired writing tone for the email",
    )
    details: str | None = Field(
        default=None,
        description="Optional extra details about the email or event",
    )


class EmailOutput(BaseModel):
    """Structured email returned by the LLM and API."""

    subject: str = Field(..., description="Concise email subject line")
    body: str = Field(
        ...,
        description="Main email body without repeating the subject line or sign-off",
    )
    closure: str = Field(
        ...,
        description="Sign-off phrase and placeholder signature, e.g. 'Best regards,\\n[Your Name]'",
    )


class EmailRegenerateRequest(EmailGenerateRequest):
    """Input payload for regenerating or tweaking an existing email."""

    previous_email: EmailOutput = Field(
        ...,
        description="Previously generated email to revise",
    )
    addons: str = Field(
        ...,
        min_length=1,
        description="Instructions or feedback for how to modify the previous email",
    )
