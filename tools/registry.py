
from tools.calculator import calculate
from tools.customer_lookup import customer_lookup
from tools.api_fetcher import fetch_public_data


# Define available tools for Gemini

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


# Connect tool names to Python functions

TOOL_FUNCTIONS = {
    "calculate": calculate,
    "customer_lookup": customer_lookup,
    "fetch_public_data": fetch_public_data
}


# Return tool definitions to Gemini

def get_tool_definitions():
    return TOOL_DEFINITIONS


# Execute the selected tool

def execute_tool(tool_name, arguments):

    tool_function = TOOL_FUNCTIONS.get(tool_name)

    if tool_function is None:
        return {
            "error": "Tool not found or not permitted."
        }

    try:
        return tool_function(**arguments)

    except Exception as error:
        return {
            "error": str(error)
        }
