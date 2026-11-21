
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from guardrails.pii_protection import mask_pii


PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOG_DIRECTORY = PROJECT_ROOT / "logs"
LOG_FILE = LOG_DIRECTORY / "audit.jsonl"


def generate_request_id():
    """Generate a unique ID for a user request."""
    return str(uuid.uuid4())


def sanitize_data(data):

    if isinstance(data, str):
        return mask_pii(data)

    if isinstance(data, dict):
        return {
            key: sanitize_data(value)
            for key, value in data.items()
        }

    if isinstance(data, list):
        return [
            sanitize_data(item)
            for item in data
        ]

    return data


def log_event(event_type, details=None, request_id=None):
    """Write a structured audit event to the JSONL file."""

    try:

        LOG_DIRECTORY.mkdir(
            parents=True,
            exist_ok=True
        )

        event = {
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),

            "request_id": request_id,

            "event_type": event_type,

            "details": sanitize_data(
                details or {}
            )
        }

        with LOG_FILE.open(
            "a",
            encoding="utf-8"
        ) as file:

            file.write(
                json.dumps(event) + "\n"
            )

    except Exception as error:

        print("[Audit Logging Error]:", error)
