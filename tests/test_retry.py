
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from file_monitor import perform_with_retry


def test_operation_succeeds_first_attempt():
    calls = []

    def operation():
        calls.append(1)

    result = perform_with_retry(operation)

    assert result is True
    assert len(calls) == 1


def test_operation_succeeds_after_retries(monkeypatch):
    calls = []

    def operation():
        calls.append(1)

        if len(calls) < 3:
            raise OSError("Temporary failure")

    monkeypatch.setattr("file_monitor.time.sleep", lambda _: None)

    result = perform_with_retry(operation, retries=3)

    assert result is True
    assert len(calls) == 3


def test_operation_fails_after_maximum_retries(monkeypatch):
    calls = []

    def operation():
        calls.append(1)
        raise OSError("Permanent failure")

    monkeypatch.setattr("file_monitor.time.sleep", lambda _: None)

    result = perform_with_retry(operation, retries=3)

    assert result is False
    assert len(calls) == 3


def test_zero_retries_returns_false():
    def operation():
        raise OSError("Failure")

    result = perform_with_retry(operation, retries=0)

    assert result is False
