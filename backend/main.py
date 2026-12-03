from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from groq import APIError, RateLimitError

from routes.email import router as mail_router
from services.email import check_llm_connection

app = FastAPI(title="AI-Email-Writer")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://ai-email-writer-frontend.vercel.app",
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(mail_router)


@app.get("/")
def root() -> dict[str, str]:
    """Basic root endpoint."""
    return {"message": "AI-Email-Writer API is running"}


@app.get("/health")
def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok"}


@app.get("/health/llm")
def llm_health_check() -> dict[str, str]:
    """Verify connectivity to the configured Groq LLM."""
    try:
        return check_llm_connection()
    except RateLimitError as exc:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="LLM rate limit reached.",
        ) from exc
    except APIError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"LLM connection failed: {exc}",
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unexpected error while checking LLM connection.",
        ) from exc