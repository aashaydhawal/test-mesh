

import argparse
import importlib.util
import inspect
import time
from pathlib import Path

from test_mesh.executor import execute_test
from test_mesh.fixtures import FIXTURE_REGISTRY
from test_mesh.models import CollectedTest, ExecutionResult, Outcome
from test_mesh.reporter import formatter, report_results

TOTAL_TIME = 0


def parse_arguments():
    """Summary.
    Utility to parse cli arguments, to start off with - file path for the tests to be executed
    """
    parser = argparse.ArgumentParser(description="TestMesh Orchestrator CLI Runner")
    parser.add_argument(
        "path",
        nargs="?",  # controls how many command-line values a particular argument consumes.default=1,
        # ? = 0 or 1 value, * = 0 or more, + = 1 or more values
        default=str(Path.cwd() / "sample_tests"),
        help="Target directory containing test files",
    )
    return parser.parse_args()


def discover_files(target_path: str | Path) -> list[Path]:
    """Find test files under a directory.
    
        Recursively searches ``target_path`` for files named ``test_*.py``. If the
        directory does not exist, prints an error and returns an empty list.
    
        Args:
            target_path: Directory to search.
    
        Returns:
            Paths of the matching files, or an empty list if the directory is missing.
    """
    target_dir = Path(target_path)

    if not target_dir.exists():
        print(f"❌ Error: The directory '{target_dir.resolve()}' does not exist.")
        return []

    print(f"Scanning folder: {target_dir.resolve()}")
    # TO-DO: this shouldn't be hardcoded
    return list(target_dir.rglob("test_*.py"))


def load_collect_testcases(test_file: Path) -> list[CollectedTest]:
    """Import a test file and collect the test functions it defines.

    Loading the file runs its top-level code, which also registers any fixtures
    it declares. One ``CollectedTest`` is returned per function whose name
    starts with ``test_``. Fixtures are not resolved here.

    Args:
        test_file: Path to the Python file to load.

    Returns:
        The collected tests, ordered alphabetically by function name.

    Raises:
        ImportError: If Python cannot build an import spec for the file.
    """
    spec = importlib.util.spec_from_file_location(test_file.stem, test_file)
    testcases: list[CollectedTest] = list()
    """
    Did Python create a specification?
                    ↓
                spec != None

    Does that specification know how to load the module?
                    ↓
            spec.loader != None
    """
    if spec is None or spec.loader is None:
        raise ImportError(f"Couldn't load module from - {test_file}")

    # creates module object
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    functions = inspect.getmembers(module, inspect.isfunction)
    for name, func in functions:
        if name.startswith("test_"):
            test_id = f"{test_file}::{name}"
            test = CollectedTest(test_file=test_file, test_function=func, test_id=test_id)
            testcases.append(test)

    return testcases

# this segregation is needed because, the async engine will start many copies of run_test at once, 
# one per test. It can only do that if "run one test" is a separate function.
def run_test(test:CollectedTest) -> ExecutionResult:
    """Run one collected test and always return exactly one result."""
    try:
        sig = inspect.signature(test.test_function)
        arguments = list(sig.parameters.keys())
        kwargs = dict()
        test_name = test.test_function.__name__
    
        for arg_name in arguments:
            if arg_name in FIXTURE_REGISTRY:
                fixture_func = FIXTURE_REGISTRY[arg_name]
                kwargs[arg_name] = fixture_func()
                print(f"Arguments for the test: {test_name} - {kwargs}")
            else:
                raise LookupError(f"Fixture '{arg_name}' not found")

        return execute_test(test.test_id, test.test_function, **kwargs)
        
    except Exception as excp:
        return ExecutionResult(
            test_id=test.test_id,
            status=Outcome.ERROR,
            duration=0.0,
            error=f"{type(excp).__name__}: {excp}",
        )

def load_execute_modules(test_files: list) -> list[ExecutionResult]:
    """Collect and execute every test in the given files.

    For each file, collects its tests, resolves each test's parameters from the
    fixture registry, runs the test, and gathers the results. Prints progress
    information while running.

    Args:
        test_files: Paths of the test files to run.

    Returns:
        One ``ExecutionResult`` for each test that was executed.
    """
    results: list[ExecutionResult] = list()
    print(f"Discovered files: \ncount: {len(test_files)}\n{test_files} ")

    for _file in test_files:
        tests_collected = load_collect_testcases(_file)
        for test in tests_collected:
                results.append(run_test(test))

    return results


if __name__ == "__main__":
    args = parse_arguments()
    print(args)
    test_files = discover_files(args.path)  # -->> passing path object from arguments
    # print(f"files to be executed - {test_files}")
    # print(load_execute_modules(test_files))
    start_time = time.perf_counter()
    total, passed, failed, exceptions = report_results(load_execute_modules(test_files))
    end_time = time.perf_counter()
    time_taken = end_time - start_time
    # print(f"total execution time {time_taken}")
    formatter(total, passed, failed, exceptions, time_taken)
