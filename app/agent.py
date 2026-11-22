
from google import genai

from app.config import GEMINI_API_KEY, GEMINI_MODEL

from tools.registry import (
    get_tool_definitions,
    execute_tool,
)

from guardrails.prompt_security import detect_prompt_injection
from guardrails.pii_protection import mask_pii
from guardrails.rate_limiter import RateLimiter
from guardrails.output_validation import validate_output

from audit_logging.audit_logger import (
    log_event,
    generate_request_id
)


class AgentCore:

    def __init__(self):

        self.client = genai.Client(api_key=GEMINI_API_KEY)

        self.previous_interaction_id = None

        self.tools = get_tool_definitions()

        self.allowed_tools = {
            "calculate",
            "customer_lookup",
            "fetch_public_data"
        }

        # Rate limiting: 10 requests per 60 seconds
        self.rate_limiter = RateLimiter(
            max_requests=10,
            time_window=60
        )

        print("[Agent] Initialized successfully.")

    def chat(self, user_message):

        if not isinstance(user_message, str) or not user_message.strip():
            return "Please enter a valid message."

        # Generate a unique request ID
        request_id = generate_request_id()

        print(f"\n[Request ID] {request_id}")

        # Log incoming request
        log_event(
            "USER_REQUEST",
            {"message": user_message},
            request_id
        )

        # Local CLI session identifier
        session_id = "local-cli-session"

        # Rate limiting check
        if not self.rate_limiter.is_allowed(session_id):

            print("[Security] Rate limit exceeded.")

            log_event(
                "RATE_LIMIT_BLOCK",
                {
                    "session_id": session_id,
                    "limit": 10,
                    "time_window_seconds": 60
                },
                request_id
            )

            return (
                "Rate limit exceeded. You can send a maximum "
                "of 10 requests every 60 seconds. Please try again later."
            )

        # Prompt injection detection
        security_result = detect_prompt_injection(user_message)

        if not security_result["safe"]:

            print("[Security] Potential prompt injection detected.")

            log_event(
                "SECURITY_BLOCK",
                {"reason": security_result["reason"]},
                request_id
            )

            return (
                "Your request was blocked because it contains "
                "potentially unsafe instructions."
            )

        # Mask PII before sending to Gemini
        sanitized_message = mask_pii(user_message)

        try:

            interaction = self.client.interactions.create(
                model=GEMINI_MODEL,
                input=sanitized_message,
                tools=self.tools,
                previous_interaction_id=self.previous_interaction_id
            )

            # Process Gemini tool calls
            while True:

                function_calls = [
                    step for step in (interaction.steps or [])
                    if step.type == "function_call"
                ]

                if not function_calls:
                    break

                function_results = []

                for step in function_calls:

                    tool_name = step.name

                    print(f"\n[Agent] Requested tool: {tool_name}")

                    # Verify tool authorization
                    if tool_name not in self.allowed_tools:

                        print(
                            f"[Security] Unauthorized tool: {tool_name}"
                        )

                        result = {
                            "success": False,
                            "error": "Tool execution not permitted."
                        }

                        log_event(
                            "UNAUTHORIZED_TOOL",
                            {"tool_name": tool_name},
                            request_id
                        )

                    else:

                        # Record tool invocation
                        log_event(
                            "TOOL_CALL",
                            {
                                "tool_name": tool_name,
                                "arguments": step.arguments
                            },
                            request_id
                        )

                        try:

                            result = execute_tool(
                                tool_name,
                                step.arguments
                            )

                        except Exception:

                            print("[Agent] Tool execution error.")

                            result = {
                                "success": False,
                                "error": "Tool execution failed."
                            }

                    # Record tool result
                    log_event(
                        "TOOL_RESULT",
                        {
                            "tool_name": tool_name,
                            "result": result
                        },
                        request_id
                    )

                    print("[Agent] Tool result:", result)

                    function_results.append({
                        "type": "function_result",
                        "name": tool_name,
                        "call_id": step.id,
                        "result": str(result)
                    })

                # Send tool results back to Gemini
                interaction = self.client.interactions.create(
                    model=GEMINI_MODEL,
                    previous_interaction_id=interaction.id,
                    input=function_results,
                    tools=self.tools
                )

            # Store conversation context
            self.previous_interaction_id = interaction.id

            response = interaction.output_text or ""

            # Mask PII in Gemini response
            response = mask_pii(response)

            # Validate the final response
            is_valid, validation_message = validate_output(response)

            if not is_valid:

                print(
                    "[Security] Output validation failed:",
                    validation_message
                )

                log_event(
                    "OUTPUT_VALIDATION_BLOCK",
                    {
                        "reason": validation_message,
                        "response_length": (
                            len(response)
                            if isinstance(response, str)
                            else None
                        )
                    },
                    request_id
                )

                return (
                    "The generated response could not be delivered "
                    "because it did not pass security validation."
                )

            # Log validated response
            log_event(
                "AGENT_RESPONSE",
                {"response": response},
                request_id
            )

            return response

        except Exception as error:

            print("[Agent] Error:", error)

            log_event(
                "AGENT_ERROR",
                {"error": str(error)},
                request_id
            )

            return (
                "Sorry, an error occurred while processing "
                "your request. Please try again."
            )
