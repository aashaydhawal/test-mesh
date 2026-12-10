from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from pathlib import Path


@dataclass
class CollectedTest:
    """A test function found during collection, ready to be executed.

    Attributes:
        test_id: Unique identifier, in the form ``path::function_name``.
        test_file: File the test was collected from.
        test_function: The callable to run.
    """
    test_id: str
    test_file: Path
    test_function: Callable[..., object]


class Outcome(str, Enum):
    """Outcome of executing one test.

    Attributes:
        PASS: when the test passes.
        FAIL: when the test failed.
        ERROR: FAIL means an AssertionError was raised, and ERROR means any other exception
    """
    PASS = "PASS"
    FAIL = "FAIL"
    ERROR = "ERROR"


# example usage -> Outcome.PASS == "PASS" -> True


@dataclass  # generates that initialization method automatically, based on the annotated fields
class ExecutionResult:
    """A test function result format once executed.

    Attributes:
        test_id: Unique identifier, in the form ``path::function_name``.
        status: Outcome(the outcome of the test (PASS, FAIL or ERROR))
        duration: Duration it(the test) ran 
        error: Optional field, to capture error if any. "ExceptionType: message for FAIL and ERROR, 
        None for PASS"
    """
    test_id: str
    status: Outcome
    duration: float  # (in seconds)
    error: str | None = None  # error field is optional and defaults to None

