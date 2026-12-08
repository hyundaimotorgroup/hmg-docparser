"""SDK-independent response errors with safe, fixed diagnostic codes."""

import re


POOL_TIMEOUT_PATTERN = re.compile(
    r"Pool#acquire\(Duration\) has been pending for more than the configured timeout of ([0-9]{1,9})ms"
)


def pool_timeout_details(status, message):
    """Return only a confirmed cause and duration, never provider text."""
    match = POOL_TIMEOUT_PATTERN.search(message) if status == 500 else None
    return {"code": "pool_acquire_timeout", "pool_timeout_ms": int(match[1])} if match else {}


class RequestRetryBudget:
    """One owner counts total attempts separately from ordinary failures."""

    def __init__(self, ordinary_attempts=3):
        self.ordinary_attempts = min(max(int(ordinary_attempts), 1), 3)
        self.max_attempts = 1 if self.ordinary_attempts == 1 else 5
        self.ordinary_failures = 0

    def delay(self, attempt, *, pool_timeout, retryable, ordinary_delay=0.0):
        if not pool_timeout:
            self.ordinary_failures += 1
        if (not retryable or attempt >= self.max_attempts
                or (not pool_timeout and self.ordinary_failures >= self.ordinary_attempts)):
            return None
        return (5.0, 10.0, 20.0, 30.0)[attempt - 1] if pool_timeout else ordinary_delay


class EmptyModelResponse(ValueError):
    def __init__(self, code: str = "empty_text_response"):
        if code not in {"empty_text_response", "empty_structured_output"}:
            raise ValueError("invalid empty response code")
        self.code = code
        super().__init__(code)
