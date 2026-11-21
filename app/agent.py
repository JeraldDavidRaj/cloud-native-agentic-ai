
from google import genai
from uuid import uuid4

from app.config import GEMINI_API_KEY, GEMINI_MODEL

from tools.registry import (
    get_tool_definitions,
    execute_tool,
)

from guardrails.prompt_security import detect_prompt_injection
from guardrails.pii_protection import mask_pii

from audit_logging.audit_logger import (
    log_event,
    generate_request_id
)


class AgentCore:

    def __init__(self):

        # Initialize Gemini client
        self.client = genai.Client(
            api_key=GEMINI_API_KEY
        )

        # Maintain conversation context
        self.previous_interaction_id = None

        # Load registered tools
        self.tools = get_tool_definitions()

        # Application-side tool allow-list
        self.allowed_tools = {
            "calculate",
            "customer_lookup",
            "fetch_public_data"
        }

        print("[Agent] Initialized successfully.")

    def chat(self, user_message):

        # Step 1: Validate user input
        if not isinstance(user_message, str) or not user_message.strip():
            return "Please enter a valid message."

        # Step 2: Generate a unique Request ID
        request_id = generate_request_id()

        print(f"\n[Request ID] {request_id}")

        # Step 3: Record incoming request
        log_event(
            "USER_REQUEST",
            {
                "message": user_message
            },
            request_id
        )

        # Step 4: Detect potential prompt injection
        security_result = detect_prompt_injection(user_message)

        if not security_result["safe"]:

            print("[Security] Potential prompt injection detected.")

            log_event(
                "SECURITY_BLOCK",
                {
                    "reason": security_result["reason"]
                },
                request_id
            )

            return (
                "Your request was blocked because it contains "
                "potentially unsafe instructions."
            )

        # Step 5: Mask personally identifiable information
        sanitized_message = mask_pii(user_message)

        try:

            # Step 6: Send sanitized input to Gemini
            interaction = self.client.interactions.create(
                model=GEMINI_MODEL,
                input=sanitized_message,
                tools=self.tools,
                previous_interaction_id=self.previous_interaction_id
            )

            # Step 7: Process function calls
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

                    print(
                        f"\n[Agent] Requested tool: {tool_name}"
                    )

                    # Step 8: Check tool authorization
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
                            {
                                "tool_name": tool_name
                            },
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

                        # Step 9: Execute permitted tool
                        try:

                            result = execute_tool(
                                tool_name,
                                step.arguments
                            )

                        except Exception as error:

                            print(
                                "[Agent] Tool execution error:",
                                error
                            )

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

                    # Step 10: Return tool result to Gemini
                    function_results.append({
                        "type": "function_result",
                        "name": tool_name,
                        "call_id": step.id,
                        "result": str(result)
                    })

                # Continue interaction with tool results
                interaction = self.client.interactions.create(
                    model=GEMINI_MODEL,
                    previous_interaction_id=interaction.id,
                    input=function_results,
                    tools=self.tools
                )

            # Step 11: Save conversation context
            self.previous_interaction_id = interaction.id

            # Step 12: Validate final response
            response = interaction.output_text or ""

            if not isinstance(response, str) or not response.strip():

                log_event(
                    "EMPTY_RESPONSE",
                    {
                        "message": "Gemini returned an empty response."
                    },
                    request_id
                )

                return "I could not generate a response."

            # Step 13: Mask PII in final response
            response = mask_pii(response)

            # Step 14: Record successful response
            log_event(
                "AGENT_RESPONSE",
                {
                    "response": response
                },
                request_id
            )

            return response

        except Exception as error:

            print("[Agent] Error:", error)

            # Record application error
            log_event(
                "AGENT_ERROR",
                {
                    "error": str(error)
                },
                request_id
            )

            return (
                "Sorry, an error occurred while processing "
                "your request. Please try again."
            )
