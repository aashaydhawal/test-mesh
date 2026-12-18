The tests under this folder - is the outer Judge :) 

Layer	                          What it is	                             Job

pytest	             The outer judge (tests/test_execution.py)	       Runs your test and says pass or fail for test-mesh(framework) itself

pytest runs your test function. That function writes a sample file and feeds it to test-mesh. Then it checks what test-mesh gives back.

## Why test the framework with a throwaway sample file
- Rule: a test framework must never silently drop a test. Every collected
  test yields exactly one result (PASS / FAIL / ERROR).
- Three layers: pytest (judge) -> test-mesh (under test) -> sample suite
  (input, written into tmp_path inside the test).
- Scenario 1: a test requests an undefined fixture.
  Before: except branch prints and drops it -> 0 results, run looks green.
  After:  one ERROR result with a clear message.
- Test shape: write sample -> discover_files -> load_execute_modules ->
  assert len == 1 and status == Outcome.ERROR.
- Why test first: reproduces the bug, defines "fixed", and guards the
  upcoming refactor (execution unit) and async rewrite.


## tmp_path is a folder that pytest creates for one test and throws away afterwards. It's empty when your test starts. Your test can put files in it, and pytest cleans it up later. Nothing touches your real repo.

