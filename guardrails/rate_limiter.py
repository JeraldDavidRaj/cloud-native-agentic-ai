
import time
from collections import defaultdict, deque
from threading import Lock


class RateLimiter:

    def __init__(self, max_requests=10, time_window=60):

        self.max_requests = max_requests
        self.time_window = time_window

        # Store request timestamps separately for each user
        self.requests = defaultdict(deque)

        # Protect shared data during concurrent requests
        self.lock = Lock()

    def is_allowed(self, user_id):

        current_time = time.monotonic()

        with self.lock:

            user_requests = self.requests[user_id]

            # Remove expired requests
            while (
                user_requests
                and current_time - user_requests[0] >= self.time_window
            ):
                user_requests.popleft()

            # Check whether the user exceeded the limit
            if len(user_requests) >= self.max_requests:
                return False

            # Record the current request
            user_requests.append(current_time)

            return True

    def remaining_requests(self, user_id):

        current_time = time.monotonic()

        with self.lock:

            user_requests = self.requests[user_id]

            # Remove expired requests
            while (
                user_requests
                and current_time - user_requests[0] >= self.time_window
            ):
                user_requests.popleft()

            return max(
                0,
                self.max_requests - len(user_requests)
            )
