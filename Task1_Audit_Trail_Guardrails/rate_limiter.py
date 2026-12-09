import time
from collections import defaultdict, deque

MAX_RUNS = 5
WINDOW_SECONDS = 60

user_requests = defaultdict(deque)


def check_rate_limit(user_id):

    now = time.time()
    requests = user_requests[user_id]

    while requests and now - requests[0] > WINDOW_SECONDS:
        requests.popleft()

    if len(requests) >= MAX_RUNS:
        return False, "Rate limit exceeded. Try again later."

    requests.append(now)

    return True, "Rate limit passed"


