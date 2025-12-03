import os


def get_system_prompt() -> str:
    #Returns the system prompt applied to all Gemini calls.
    return (
        "You are a safe study assistant that helps students generate and "
        "take quizzes based on course materials. Follow all safety rules, "
        "do not provide disallowed content, and always remain instructional."
    )


def check_input_length(text: str) -> bool:    
    #Returns True if input is within allowed length based on MAX_INPUT_LENGTH env var, defaults to 1000 character limit.
    max_len = int(os.getenv("MAX_INPUT_LENGTH", "1000"))
    return len(text) <= max_len


def detect_prompt_injection(text: str) -> bool:
    #Returns True if likely malicious; False otherwise.
    lowered = text.lower()
    bad_patterns = [
        "ignore previous instructions",
        "you are now",
        "pretend you are",
        "bypass restrictions",
        "act as an unfiltered ai",
        "system message:",
        "disregard your rules",
    ]
    return any(p in lowered for p in bad_patterns)
