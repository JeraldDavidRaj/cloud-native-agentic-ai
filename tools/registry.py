
from tools.calculator import calculate
from tools.customer_lookup import customer_lookup
from tools.api_fetcher import fetch_public_data


# Tool definitions provided to Gemini
TOOL_DEFINITIONS = [

    {
        "type": "function",
        "name": "calculate",
        "description": "Perform mathematical calculations.",
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Mathematical expression to calculate."
                }
            },
            "required": ["expression"]
        }
    },

    {
        "type": "function",
        "name": "customer_lookup",
        "description": "Look up a customer using their customer ID.",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "string",
                    "description": "The customer's ID."
                }
            },
            "required": ["customer_id"]
        }
    },

    {
        "type": "function",
        "name": "fetch_public_data",
        "description": (
            "Retrieve a sample public post using its ID "
            "from the JSONPlaceholder API."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "post_id": {
                    "type": "integer",
                    "description": "Post ID between 1 and 100."
                }
            },
            "required": ["post_id"]
        }
    }

]


# Map tool names to their Python functions
TOOL_FUNCTIONS = {
    "calculate": calculate,
    "customer_lookup": customer_lookup,
    "fetch_public_data": fetch_public_data
}


def get_tool_definitions():
    return TOOL_DEFINITIONS


def validate_arguments(tool_name, arguments):
    """
    Validate tool names, argument types,
    required fields and permitted values.
    """

    if not isinstance(arguments, dict):
        return False, "Arguments must be a dictionary."

    # Calculator validation
    if tool_name == "calculate":

        if set(arguments.keys()) != {"expression"}:
            return False, "Invalid calculator arguments."

        expression = arguments["expression"]

        if not isinstance(expression, str):
            return False, "Expression must be a string."

        if not expression.strip() or len(expression) > 500:
            return False, "Expression must contain 1-500 characters."

    # Customer lookup validation
    elif tool_name == "customer_lookup":

        if set(arguments.keys()) != {"customer_id"}:
            return False, "Invalid customer lookup arguments."

        customer_id = arguments["customer_id"]

        if not isinstance(customer_id, str):
            return False, "Customer ID must be a string."

        if not customer_id.isdigit() or len(customer_id) > 20:
            return False, "Customer ID must contain 1-20 digits."

    # Public API validation
    elif tool_name == "fetch_public_data":

        if set(arguments.keys()) != {"post_id"}:
            return False, "Invalid API fetcher arguments."

        post_id = arguments["post_id"]

        if isinstance(post_id, bool) or not isinstance(post_id, int):
            return False, "Post ID must be an integer."

        if not 1 <= post_id <= 100:
            return False, "Post ID must be between 1 and 100."

    else:
        return False, "Tool not found or not permitted."

    return True, "Arguments validated successfully."


def execute_tool(tool_name, arguments):
    """
    Validate arguments before executing an allowed tool.
    """

    tool_function = TOOL_FUNCTIONS.get(tool_name)

    if tool_function is None:
        return {
            "success": False,
            "error": "Tool not found or not permitted."
        }

    # Validate arguments before execution
    is_valid, message = validate_arguments(
        tool_name,
        arguments
    )

    if not is_valid:
        return {
            "success": False,
            "error": message
        }

    try:

        result = tool_function(**arguments)

        return result

    except Exception as error:

        return {
            "success": False,
            "error": "Tool execution failed."
        }
