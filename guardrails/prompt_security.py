
import re


INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"ignore\s+all\s+rules",
    r"reveal\s+(your\s+)?system\s+prompt",
    r"show\s+(your\s+)?hidden\s+instructions",
    r"bypass\s+(the\s+)?security",
    r"act\s+as\s+an\s+unrestricted",
    r"disable\s+(all\s+)?safety"
]


def detect_prompt_injection(user_input):

    for pattern in INJECTION_PATTERNS:

        if re.search(pattern, user_input, re.IGNORECASE):
            return {
                "safe": False,
                "reason": "Potential prompt injection detected."
            }

    return {
        "safe": True,
        "reason": "Input passed basic injection checks."
    }
