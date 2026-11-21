
from google import genai

from app.config import GEMINI_API_KEY, GEMINI_MODEL

from tools.registry import (
    get_tool_definitions,
    execute_tool,
)

from guardrails.prompt_security import detect_prompt_injection
from guardrails.pii_protection import mask_pii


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

        # Step 2: Detect potential prompt injection
        security_result = detect_prompt_injection(user_message)

        if not security_result["safe"]:
            print("[Security] Potential prompt injection detected.")

            return (
                "Your request was blocked because it contains "
                "potentially unsafe instructions."
            )

        # Step 3: Mask personally identifiable information
        sanitized_message = mask_pii(user_message)

        # Step 4: Send sanitized input to Gemini
        try:

            interaction = self.client.interactions.create(
                model=GEMINI_MODEL,
                input=sanitized_message,
                tools=self.tools,
                previous_interaction_id=self.previous_interaction_id
            )

            # Step 5: Process function calls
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

                    # Step 6: Enforce application-side authorization
                    if tool_name not in self.allowed_tools:

                        print(
                            f"[Security] Unauthorized tool: {tool_name}"
                        )

                        result = {
                            "success": False,
                            "error": "Tool execution not permitted."
                        }

                    else:

                        # Step 7: Execute permitted tool
                        try:

                            result = execute_tool(
                                tool_name,
                                step.arguments
                            )

                        except Exception as error:

                            print("[Agent] Tool execution error:", error)

                            result = {
                                "success": False,
                                "error": "Tool execution failed."
                            }

                    print("[Agent] Tool result:", result)

                    # Step 8: Return tool result to Gemini
                    function_results.append({
                        "type": "function_result",
                        "name": tool_name,
                        "call_id": step.id,
                        "result": str(result)
                    })

                # Continue the interaction with tool results
                interaction = self.client.interactions.create(
                    model=GEMINI_MODEL,
                    previous_interaction_id=interaction.id,
                    input=function_results,
                    tools=self.tools
                )

            # Step 9: Save conversation context
            self.previous_interaction_id = interaction.id

            # Step 10: Validate final response
            response = interaction.output_text or ""

            if not isinstance(response, str) or not response.strip():
                return "I could not generate a response."

            # Apply PII masking to the final response
            response = mask_pii(response)

            return response

        except Exception as error:

            print("[Agent] Error:", error)

            return (
                "Sorry, an error occurred while processing "
                "your request. Please try again."
            )
