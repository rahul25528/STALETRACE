import pytest

from backend.delta_debugger import DeltaDebugger
from backend.failure_predicate import Outcome


def test_remove_unnecessary_items():

    def predicate(items):

        if 2 in items and 5 in items:

            return Outcome.FAIL

        return Outcome.PASS

    debugger = DeltaDebugger(predicate)

    result = debugger.minimize(
        [1, 2, 3, 4, 5, 6]
    )

    assert result["items"] == [2, 5]

    assert result["original_count"] == 6

    assert result["minimized_count"] == 2

    assert result["removed_count"] == 4

    assert result["one_minimal"] is True


def test_unresolved_candidates():

    def predicate(items):

        if "write" in items and "read" not in items:

            return Outcome.UNRESOLVED

        if "read" in items and "write" in items:

            return Outcome.FAIL

        return Outcome.PASS

    debugger = DeltaDebugger(predicate)

    result = debugger.minimize(
        ["read", "noise", "write"]
    )

    assert result["items"] == [
        "read",
        "write"
    ]

    assert result["outcomes"]["UNRESOLVED"] > 0

    assert result["one_minimal"] is True


def test_already_minimal_sequence():

    def predicate(items):

        if items == [1, 2, 3]:

            return Outcome.FAIL

        return Outcome.PASS

    result = DeltaDebugger(
        predicate
    ).minimize([1, 2, 3])

    assert result["items"] == [1, 2, 3]

    assert result["removed_count"] == 0

    assert result["reduction_percent"] == 0

    assert result["one_minimal"] is True


def test_empty_sequence_can_fail():

    def predicate(items):

        return Outcome.FAIL

    result = DeltaDebugger(
        predicate
    ).minimize([1, 2, 3])

    assert result["items"] == []

    assert result["minimized_count"] == 0

    assert result["reduction_percent"] == 100

    assert result["one_minimal"] is True


def test_empty_original_sequence():

    result = DeltaDebugger(
        lambda items: Outcome.FAIL
    ).minimize([])

    assert result["items"] == []

    assert result["original_count"] == 0

    assert result["reduction_percent"] == 0


@pytest.mark.parametrize(
    "outcome",
    [Outcome.PASS, Outcome.UNRESOLVED]
)
def test_reject_non_failing_baseline(outcome):

    debugger = DeltaDebugger(
        lambda items: outcome
    )

    with pytest.raises(
        ValueError,
        match="Original sequence must reproduce"
    ):

        debugger.minimize([1, 2, 3])


def test_preserve_order_and_duplicates():

    def predicate(items):

        if items.count("A") < 2 or "B" not in items:

            return Outcome.PASS

        if not (
            items.index("A")
            < items.index("B")
            < len(items) - 1 - items[::-1].index("A")
        ):

            return Outcome.PASS

        return Outcome.FAIL

    result = DeltaDebugger(
        predicate
    ).minimize(
        ["noise", "A", "B", "noise", "A"]
    )

    assert result["items"] == [
        "A", "B", "A"
    ]


def test_attempt_statistics():

    calls = []

    def predicate(items):

        outcome = (
            Outcome.FAIL
            if 3 in items
            else Outcome.PASS
        )

        calls.append(outcome)

        return outcome

    result = DeltaDebugger(
        predicate
    ).minimize([1, 2, 3, 4, 5])

    assert result["items"] == [3]

    assert result["attempts"] == len(calls)

    assert result["attempts"] == sum(
        result["outcomes"].values()
    )

    for outcome in Outcome:

        assert (
            result["outcomes"][outcome.value]
            == calls.count(outcome)
        )


def test_deterministic_and_no_input_mutation():

    def predicate(items):

        if 2 in items and 4 in items:

            return Outcome.FAIL

        return Outcome.PASS

    original = [1, 2, 3, 4, 5]

    debugger = DeltaDebugger(predicate)

    first_result = debugger.minimize(original)

    second_result = debugger.minimize(original)

    assert first_result == second_result

    assert original == [1, 2, 3, 4, 5]

    assert first_result["items"] == [2, 4]