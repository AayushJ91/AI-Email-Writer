from dotenv import load_dotenv
from langchain_groq import ChatGroq
from pathlib import Path
import os
from schemas.email_schemas import (
    EmailGenerateRequest,
    EmailOutput,
    EmailRegenerateRequest
)
from services import llm_prompt


ENV_FILE = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=ENV_FILE)

MODEL = "openai/gpt-oss-20b"
API_KEY = os.getenv("LLM_API_KEY")
LLM = ChatGroq(model=MODEL, api_key=API_KEY, temperature=0.7)
struct_llm = LLM.with_structured_output(EmailOutput)

generate_chain = llm_prompt.generate_prompt | struct_llm
regen_chain = llm_prompt.regenerate_prompt | struct_llm

def generate_email(request: EmailGenerateRequest) -> EmailOutput:
    """Generate a new structured email from user input."""
    return generate_chain.invoke(
        {
            "context": request.context,
            "tone": request.tone,
            "details": request.details or "None provided",
        }
    )


def regen_email(req: EmailRegenerateRequest) -> EmailOutput:
    """Regenerate or tweak an existing email using user feedback."""
    return regen_chain.invoke(
        {
            "context": req.context,
            "tone": req.tone,
            "details": req.details or "None provided",
            "previous_subject": req.previous_email.subject,
            "previous_body": req.previous_email.body,
            "previous_closure": req.previous_email.closure,
            "addons": req.addons,
        }
    )


def check_llm_connection() -> dict[str, str]:
    """Verify the Groq LLM connection by sending a minimal test prompt."""
    response = LLM.invoke("Reply with only: OK")
    return {
        "status": "connected",
        "model": MODEL,
        "reply": str(response.content).strip(),
    }