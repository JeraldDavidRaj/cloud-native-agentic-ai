
import re


MAX_OUTPUT_LENGTH = 4000

SENSITIVE_PATTERNS = [
    # Google API keys
    r"AIza[0-9A-Za-z_-]{30,}",

    # AWS access key IDs
    r"\bAKIA[0-9A-Z]{16}\b",

    # Private key headers
    r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"
]


def validate_output(response):

    # Check response type
    if not isinstance(response, str):
        return False, "Response must be text."

    # Reject empty responses
    if not response.strip():
        return False, "Response cannot be empty."

    # Check maximum response length
    if len(response) > MAX_OUTPUT_LENGTH:
        return False, "Response exceeds the maximum allowed length."

    # Check for potentially exposed credentials
    for pattern in SENSITIVE_PATTERNS:

        if re.search(pattern, response):
            return False, "Potential sensitive credential detected."

    return True, "Output validation successful."
