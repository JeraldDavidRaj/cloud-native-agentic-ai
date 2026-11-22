
from guardrails.rate_limiter import RateLimiter


# Configure rate limiter
limiter = RateLimiter(
    max_requests=5,
    time_window=60
)

user_id = "user_101"

print("\n========== RATE LIMITER TESTS ==========\n")


# Test 1: First five requests
print("Test 1: Sending five requests")

for i in range(5):

    result = limiter.is_allowed(user_id)

    print(f"Request {i + 1}: {result}")


# Test 2: Check remaining requests
print("\nTest 2: Remaining requests")

print(
    "Remaining:",
    limiter.remaining_requests(user_id)
)


# Test 3: Sixth request should be blocked
print("\nTest 3: Sending sixth request")

result = limiter.is_allowed(user_id)

print("Sixth request allowed:", result)


# Test 4: Different user
print("\nTest 4: Different user")

result = limiter.is_allowed("user_102")

print("New user request allowed:", result)


print("\n========== TESTING COMPLETED ==========")
