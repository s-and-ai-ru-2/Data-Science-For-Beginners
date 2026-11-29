"""Client-consent gate: a local state machine for a model-sampling request.

A server asks a client to "sample" a model, which here means asking a model
for output. This is not the same as pandas ``DataFrame.sample()``. The client
that owns the request decides: approve it or deny it.

Rules:
1. A denied request never calls the model stub.
2. An approved request calls the model stub exactly once.
3. A finished request (COMPLETED or DENIED) cannot be decided again.

Everything is local and SIMULATED. There is no real model, no network and no
real client device. Python 3 standard library only.

Run:  python3 example.py
"""

from enum import Enum
from typing import List, Optional, Tuple

FAKE_REPLY = "SIMULATED reply: 3 example rows"


class FakeModel:
    """SIMULATED model stub. It is not a real model.

    It returns the same fixed string every time and counts its calls, so
    tests can check how often the model was used.
    """

    def __init__(self) -> None:
        self.call_count = 0

    def sample(self, prompt: str) -> str:
        """Record one call and return the fixed reply."""
        self.call_count += 1
        return FAKE_REPLY


class RequestState(Enum):
    """The states a sampling request can be in."""

    PENDING = "PENDING"
    APPROVED = "APPROVED"  # short internal step while the stub runs
    DENIED = "DENIED"
    COMPLETED = "COMPLETED"


class ConsentError(Exception):
    """Base error for a decision that is not allowed."""


class InvalidTransition(ConsentError):
    """Raised when a request is decided when it is not PENDING."""


class NotOwner(ConsentError):
    """Raised when a client that does not own the request tries to decide."""


def _require_text(name: str, value: object) -> None:
    """Raise ValueError unless value is a non-empty string."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")


class SamplingRequest:
    """One server request to sample a model on one client.

    The request starts PENDING. Only the owning client can decide it, and it
    can be decided only once.
    """

    def __init__(self, request_id: str, client_id: str, prompt: str,
                 model: FakeModel) -> None:
        _require_text("request_id", request_id)
        _require_text("client_id", client_id)
        if not isinstance(prompt, str):
            raise ValueError("prompt must be a string")
        self.request_id = request_id
        self.client_id = client_id
        self.prompt = prompt
        self.model = model
        self.state = RequestState.PENDING
        self.result: Optional[str] = None

    def _check_can_decide(self, client_id: str) -> None:
        """Check the owner first, then the state. Change nothing."""
        if client_id != self.client_id:
            raise NotOwner(
                f"client {client_id!r} does not own request {self.request_id!r}"
            )
        if self.state is not RequestState.PENDING:
            raise InvalidTransition(
                f"request {self.request_id!r} is already {self.state.value}"
            )

    def approve(self, client_id: str) -> str:
        """Approve: call the stub exactly once, store the result, COMPLETED."""
        self._check_can_decide(client_id)
        self.state = RequestState.APPROVED
        self.result = self.model.sample(self.prompt)
        self.state = RequestState.COMPLETED
        return self.result

    def deny(self, client_id: str) -> None:
        """Deny: never call the stub; the request ends DENIED."""
        self._check_can_decide(client_id)
        self.state = RequestState.DENIED


Row = Tuple[int, str, str, int]


def run_worked_example() -> List[Row]:
    """Run one fixed scenario and return (step, event, state, stub_calls) rows.

    Each request gets its own FakeModel, so stub_calls counts the calls for
    that request only.
    """
    rows: List[Row] = []

    def log(event: str, request: SamplingRequest) -> None:
        rows.append((len(rows) + 1, event, request.state.value,
                     request.model.call_count))

    def try_decide(action: str, request: SamplingRequest,
                   client_id: str) -> None:
        event = f"{action} {request.request_id} by {client_id}"
        try:
            getattr(request, action)(client_id)
        except ConsentError as error:
            event += f" (rejected: {type(error).__name__})"
        log(event, request)

    # Request A: approve, then try to approve again.
    req_a = SamplingRequest("req-A", "client-1", "summarise word counts",
                            FakeModel())
    log("create req-A for client-1", req_a)
    try_decide("approve", req_a, "client-1")
    try_decide("approve", req_a, "client-1")

    # Request B: wrong client tries first, owner denies, then tries approve.
    req_b = SamplingRequest("req-B", "client-2", "summarise word counts",
                            FakeModel())
    log("create req-B for client-2", req_b)
    try_decide("approve", req_b, "client-9")
    try_decide("deny", req_b, "client-2")
    try_decide("approve", req_b, "client-2")

    return rows


def format_table(rows: List[Row]) -> str:
    """Turn worked-example rows into a Markdown table."""
    lines = ["| step | event | state | stub_calls |",
             "|---:|---|---|---:|"]
    for step, event, state, calls in rows:
        lines.append(f"| {step} | {event} | {state} | {calls} |")
    return "\n".join(lines)


if __name__ == "__main__":
    print("Client-consent gate worked example (FakeModel is SIMULATED)")
    print()
    print(format_table(run_worked_example()))
