"""
This test basically creates a test in the tmp_path.
the test created by this test needs a ghost fixture - which isn't there.

Intention - To test a test case for the framework in progress through pytest- 
a scenario where a fixture required isn't available

to run - "pytest tests -s -v -k missing_fixture"

-k -> test name consists of missing_fixture in the name
"""

from pathlib import Path

from test_mesh.models import CollectedTest, Outcome
from test_mesh.runner import discover_files, load_execute_modules, run_test


# tmp_path is pytest's own fixture - creates a fresh folder and passes it
def test_missing_fixture_gives_one_error_result(tmp_path):
    # Arrange: write the sample suite
    source = "def test_needs_ghost(ghost):\n    assert True\n"
    (tmp_path / "test_sample.py").write_text(source)

    # Act: run your framework on that folder
    files = discover_files(tmp_path)     # discovery, given tmp_path
    results = load_execute_modules(files)    # execution, given files
    print(results)
    
    # Assert
    assert len(results) == 1      # the number of results is 1
    assert   results[0].status == Outcome.ERROR    # the first result's status is Outcome.ERROR
    assert results[0].error is not None


# this test tests run_test function from runner.py
# the single-test function, without involving any files. 
# It makes up one fake test by hand and checks how run_test handles it.
def test_run_test_returns_error_result_instead_of_raising():
    def fake_test(ghost):      # asks for a fixture nobody registered
        pass

    test = CollectedTest(
        test_id="fake::fake_test",
        test_file=Path("fake.py"),
        test_function=fake_test,
    )

    result = run_test(test)  # TODO: call run_test with `test`
    assert result.status == Outcome.ERROR      # TODO: the status is Outcome.ERROR

