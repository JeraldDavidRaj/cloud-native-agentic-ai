
from tools.registry import (
    validate_arguments,
    execute_tool
)


print("\n========== TOOL VALIDATION TESTS ==========\n")


# Test 1: Valid calculator arguments
print("Test 1: Valid calculator arguments")

print(
    validate_arguments(
        "calculate",
        {"expression": "25 * 4"}
    )
)


# Test 2: Invalid calculator arguments
print("\nTest 2: Invalid calculator arguments")

print(
    validate_arguments(
        "calculate",
        {"expression": 123}
    )
)


# Test 3: Valid customer ID
print("\nTest 3: Valid customer ID")

print(
    validate_arguments(
        "customer_lookup",
        {"customer_id": "101"}
    )
)


# Test 4: Invalid customer ID
print("\nTest 4: Invalid customer ID")

print(
    validate_arguments(
        "customer_lookup",
        {"customer_id": "ABC"}
    )
)


# Test 5: Valid API post ID
print("\nTest 5: Valid API post ID")

print(
    validate_arguments(
        "fetch_public_data",
        {"post_id": 1}
    )
)


# Test 6: Invalid API post ID
print("\nTest 6: Invalid API post ID")

print(
    validate_arguments(
        "fetch_public_data",
        {"post_id": 150}
    )
)


# Test 7: Unexpected tool
print("\nTest 7: Unauthorized tool")

print(
    validate_arguments(
        "delete_database",
        {}
    )
)


# Test 8: Actual calculator execution
print("\nTest 8: Calculator execution")

print(
    execute_tool(
        "calculate",
        {"expression": "25 * 4"}
    )
)


print("\n========== TESTING COMPLETED ==========")
