
import json

from audit_logging.audit_logger import (
    log_event,
    generate_request_id,
    LOG_FILE
)


# Generate a unique ID for this interaction
request_id = generate_request_id()

print("Generated Request ID:", request_id)


# Record the user request
log_event(
    "USER_REQUEST",
    {
        "message": "Calculate 250 * 40"
    },
    request_id
)


# Record tool invocation
log_event(
    "TOOL_CALL",
    {
        "tool_name": "calculate",
        "arguments": {
            "expression": "250 * 40"
        }
    },
    request_id
)


# Record tool result
log_event(
    "TOOL_RESULT",
    {
        "tool_name": "calculate",
        "result": 10000
    },
    request_id
)


# Record agent response
log_event(
    "AGENT_RESPONSE",
    {
        "response": "The answer is 10000."
    },
    request_id
)


print("\nAudit logging test completed.")
print("Checking generated events:\n")


# Read the log file and display only this request's events
with LOG_FILE.open("r", encoding="utf-8") as file:

    for line in file:

        event = json.loads(line)

        # .get() safely handles older events without request IDs
        if event.get("request_id") == request_id:

            print(json.dumps(event, indent=4))


print("\nRequest tracking test completed successfully.")
