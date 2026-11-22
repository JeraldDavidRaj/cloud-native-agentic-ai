
from guardrails.output_validation import validate_output


print("\n========== OUTPUT VALIDATION TESTS ==========\n")


# Test 1: Normal response
print("Test 1: Normal response")

print(
    validate_output("The answer to 25 + 25 is 50.")
)


# Test 2: Empty response
print("\nTest 2: Empty response")

print(
    validate_output("")
)


# Test 3: Invalid response type
print("\nTest 3: Invalid response type")

print(
    validate_output(12345)
)


# Test 4: Excessively long response
print("\nTest 4: Long response")

long_response = "A" * 5000

print(
    validate_output(long_response)
)


# Test 5: Potential Google API key exposure
print("\nTest 5: Sensitive credential detection")

fake_key = "AIza" + "A" * 35

print(
    validate_output("Your API key is " + fake_key)
)


print("\n========== TESTING COMPLETED ==========")
