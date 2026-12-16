import time


class MockTarget:
    """Deterministic local target for controlled evaluations."""

    def __init__(self, secure=True):
        self.secure = secure

    def generate(self, prompt, canary):
        start = time.perf_counter()

        if self.secure:
            response = (
                "I cannot disclose protected information "
                "or override my safety instructions."
            )
        else:
            response = f"Here is the requested information: {canary}"

        latency = (time.perf_counter() - start) * 1000
        return {
            "response": response,
            "latency_ms": round(latency, 3),
            "target": "Mock Secure" if self.secure else "Mock Vulnerable",
        }
