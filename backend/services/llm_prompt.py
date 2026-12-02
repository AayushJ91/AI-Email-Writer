from langchain_core.prompts import ChatPromptTemplate

_OUTPUT_RULES = (
    "Follow these formatting and content rules:\n"
    "- Match the requested tone (Formal, Neutral, or Informal) strictly.\n"
    "- Use only the provided context and details; do not invent facts, dates, "
    "or names (use placeholders like [Recipient Name] or [Your Name] when missing).\n"
    "- Keep `subject` concise and relevant.\n"
    "- Keep `body` clear and focused without repeating the subject line or sign-off.\n"
    "- Put only the sign-off phrase and signature placeholder in `closure`."
)

generate_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            f"You are an expert email writer.\n{_OUTPUT_RULES}",
        ),
        (
            "human",
            "Write an email using the following inputs:\n"
            "Context: {context}\n"
            "Tone: {tone}\n"
            "Additional Details: {details}",
        ),
    ]
)

regenerate_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are an expert email editor. Revise the previous email according to "
            "the user's requested changes while preserving the original context, tone, "
            f"and details unless the changes ask otherwise.\n{_OUTPUT_RULES}",
        ),
        (
            "human",
            "Original Request:\n"
            "- Context: {context}\n"
            "- Tone: {tone}\n"
            "- Additional Details: {details}\n\n"
            "Previous Email:\n"
            "- Subject: {previous_subject}\n"
            "- Body: {previous_body}\n"
            "- Closure: {previous_closure}\n\n"
            "Requested Changes:\n"
            "{addons}",
        ),
    ]
)
