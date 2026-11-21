
from google import genai

from app.config import GEMINI_API_KEY, GEMINI_MODEL
from tools.calculator import calculate


class AgentCore:

    def __init__(self):

        # Initialize Gemini client
        self.client = genai.Client(
            api_key=GEMINI_API_KEY
        )

        # Maintain conversation context
        self.previous_interaction_id = None

        # Declare the calculator tool for Gemini
        self.calculator_tool = {
            "type": "function",
            "name": "calculate",
            "description": (
                "Use this tool to perform mathematical "
                "calculations accurately."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": (
                            "Mathematical expression to calculate, "
                            "such as 25 * 40 or (100 + 50) / 3."
                        )
                    }
                },
                "required": ["expression"]
            }
        }

    def chat(self, user_message):

        # Send user message to Gemini
        interaction = self.client.interactions.create(
            model=GEMINI_MODEL,
            input=user_message,
            tools=[self.calculator_tool],
            previous_interaction_id=self.previous_interaction_id
        )

        # Process tool calls returned by Gemini
        while True:

            function_calls = [
                step for step in (interaction.steps or [])
                if step.type == "function_call"
            ]

            if not function_calls:
                break

            # Collect results for all requested tool calls
            function_results = []

            for step in function_calls:

                if step.name == "calculate":

                    print("\n[Agent] Calling calculator tool...")

                    # Execute calculator
                    result = calculate(
                        step.arguments["expression"]
                    )

                    print("[Agent] Calculator result:", result)

                    # Prepare result for Gemini
                    function_results.append({
                        "type": "function_result",
                        "name": step.name,
                        "call_id": step.id,
                        "result": str(result)
                    })

            if not function_results:
                break

            # Send tool results back to Gemini
            interaction = self.client.interactions.create(
                model=GEMINI_MODEL,
                previous_interaction_id=interaction.id,
                input=function_results,
                tools=[self.calculator_tool]
            )

        # Save latest interaction ID
        self.previous_interaction_id = interaction.id

        # Return final response
        return interaction.output_text
