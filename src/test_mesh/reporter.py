from test_mesh.models import ExecutionResult


def report_results(results: list[ExecutionResult]) -> tuple:
    total = len(results)
    passed, failed, exceptions = 0, 0, 0
    for item in results:
        if item.status == "PASS":
            passed += 1
        elif item.status == "FAIL":
            failed += 1
        elif item.status == "ERROR":
            exceptions += 1

    return total, passed, failed, exceptions


def formatter(total, passed, failed, exceptions, total_time):
    print("======RUN SUMMARY======")
    print()
    print(f" {total} tests: {passed} passed, {failed} failed, {exceptions} error in {total_time:.3f} seconds")
        

    
    