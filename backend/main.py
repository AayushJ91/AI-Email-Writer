from fastapi import FastAPI

from routes.email import router as mail_router

app = FastAPI(title="AI-Email-Writer")

app.include_router(mail_router)


@app.get("/")
def root() -> dict[str, str]:
    """Basic root endpoint."""
    return {"message": "AI-Email-Writer API is running"}


@app.get("/health")
def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok"}