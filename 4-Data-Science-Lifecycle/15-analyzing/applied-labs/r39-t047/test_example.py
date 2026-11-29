"""Tests for the client-consent gate worked example (standard library only).

Run from the repository root:
python3 -m unittest discover -s 4-Data-Science-Lifecycle/15-analyzing/applied-labs/r39-t047 -p "test_*.py"
"""

import os
import unittest

from example import (
    FAKE_REPLY,
    FakeModel,
    InvalidTransition,
    NotOwner,
    RequestState,
    SamplingRequest,
    format_table,
    run_worked_example,
)

# The exact worked example. The same rows are copied into README.md.
EXPECTED_WORKED_EXAMPLE = [
    (1, "create req-A for client-1", "PENDING", 0),
    (2, "approve req-A by client-1", "COMPLETED", 1),
    (3, "approve req-A by client-1 (rejected: InvalidTransition)",
     "COMPLETED", 1),
    (4, "create req-B for client-2", "PENDING", 0),
    (5, "approve req-B by client-9 (rejected: NotOwner)", "PENDING", 0),
    (6, "deny req-B by client-2", "DENIED", 0),
    (7, "approve req-B by client-2 (rejected: InvalidTransition)",
     "DENIED", 0),
]

README_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "README.md")


def make_request():
    """Return a fresh PENDING request owned by client-1 and its stub."""
    model = FakeModel()
    request = SamplingRequest("req-1", "client-1", "summarise", model)
    return request, model


class NormalTests(unittest.TestCase):
    def test_new_request_is_pending(self):
        request, model = make_request()
        self.assertIs(request.state, RequestState.PENDING)
        self.assertEqual(model.call_count, 0)
        self.assertIsNone(request.result)

    def test_approve_calls_stub_once_and_completes(self):
        request, model = make_request()
        returned = request.approve("client-1")
        self.assertEqual(model.call_count, 1)  # approve calls stub once
        self.assertIs(request.state, RequestState.COMPLETED)
        self.assertEqual(request.result, FAKE_REPLY)
        self.assertEqual(returned, FAKE_REPLY)

    def test_deny_never_calls_stub(self):
        request, model = make_request()
        request.deny("client-1")
        self.assertEqual(model.call_count, 0)
        self.assertIs(request.state, RequestState.DENIED)
        self.assertIsNone(request.result)


class BoundaryTests(unittest.TestCase):
    def test_second_approve_after_completed_raises(self):
        request, model = make_request()
        request.approve("client-1")
        with self.assertRaises(InvalidTransition):
            request.approve("client-1")
        self.assertEqual(model.call_count, 1)
        self.assertIs(request.state, RequestState.COMPLETED)

    def test_approve_after_denied_raises(self):
        request, model = make_request()
        request.deny("client-1")
        with self.assertRaises(InvalidTransition):
            request.approve("client-1")
        self.assertEqual(model.call_count, 0)
        self.assertIs(request.state, RequestState.DENIED)

    def test_deny_after_completed_raises(self):
        request, model = make_request()
        request.approve("client-1")
        with self.assertRaises(InvalidTransition):
            request.deny("client-1")
        self.assertEqual(model.call_count, 1)
        self.assertIs(request.state, RequestState.COMPLETED)

    def test_deny_after_denied_raises(self):
        request, model = make_request()
        request.deny("client-1")
        with self.assertRaises(InvalidTransition):
            request.deny("client-1")
        self.assertEqual(model.call_count, 0)
        self.assertIs(request.state, RequestState.DENIED)


class FailureTests(unittest.TestCase):
    def test_wrong_client_approve_changes_nothing(self):
        request, model = make_request()
        with self.assertRaises(NotOwner):
            request.approve("client-2")
        self.assertIs(request.state, RequestState.PENDING)
        self.assertEqual(model.call_count, 0)
        self.assertIsNone(request.result)

    def test_wrong_client_deny_changes_nothing(self):
        request, model = make_request()
        with self.assertRaises(NotOwner):
            request.deny("client-2")
        self.assertIs(request.state, RequestState.PENDING)
        self.assertEqual(model.call_count, 0)

    def test_owner_can_still_decide_after_wrong_client(self):
        request, model = make_request()
        with self.assertRaises(NotOwner):
            request.approve("client-2")
        request.approve("client-1")
        self.assertEqual(model.call_count, 1)
        self.assertIs(request.state, RequestState.COMPLETED)

    def test_empty_request_id_raises_value_error(self):
        for bad in ["", "   ", None]:
            with self.subTest(request_id=bad):
                with self.assertRaises(ValueError):
                    SamplingRequest(bad, "client-1", "summarise", FakeModel())

    def test_empty_client_id_raises_value_error(self):
        for bad in ["", "   ", None]:
            with self.subTest(client_id=bad):
                with self.assertRaises(ValueError):
                    SamplingRequest("req-1", bad, "summarise", FakeModel())


class RegressionTests(unittest.TestCase):
    def test_worked_example_matches_expected_rows(self):
        self.assertEqual(run_worked_example(), EXPECTED_WORKED_EXAMPLE)

    def test_readme_contains_expected_table(self):
        with open(README_PATH, encoding="utf-8") as handle:
            readme = handle.read()
        self.assertIn(format_table(EXPECTED_WORKED_EXAMPLE), readme)


if __name__ == "__main__":
    unittest.main()
