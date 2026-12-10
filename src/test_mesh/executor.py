import time
from collections.abc import (
    Callable,  # Required because of type annotation, test_function is a function
    # which is already callable
)

from .models import ExecutionResult, Outcome



def execute_test(test_id: str, test_func: Callable, *args, **kwargs) -> ExecutionResult:
    start = time.perf_counter()
    error, status = None, None
    try:
        test_func(*args, **kwargs)
        status = Outcome.PASS
    except AssertionError as excp:
        status = Outcome.FAIL
        error = f"{type(excp).__name__}: {excp}"
    except Exception as excp:
        status = Outcome.ERROR
        error = f"{type(excp).__name__}: {excp}"

    end = time.perf_counter()
    time_taken = end - start
    return ExecutionResult(test_id, status, time_taken, error)
