============================= test session starts ==============================
platform linux -- Python 3.13.5, pytest-9.0.2, pluggy-1.6.0 -- /opt/pyvenv/bin/python
cachedir: .pytest_cache
metadata: {'Python': '3.13.5', 'Platform': 'Linux-6.18.64-x86_64-with-glibc2.41', 'Packages': {'pytest': '9.0.2', 'pluggy': '1.6.0'}, 'Plugins': {'anyio': '4.13.0', 'ddtrace': '4.4.0', 'Faker': '40.1.2', 'asyncio': '1.3.0', 'cov': '7.0.0', 'json-report': '1.5.0', 'metadata': '3.1.1'}, 'PLATFORM': 'linux/amd64', 'CI': 'true'}
rootdir: /mnt/data/workproj/DSA4153_Group6_FinalProject-main
plugins: anyio-4.13.0, ddtrace-4.4.0, Faker-40.1.2, asyncio-1.3.0, cov-7.0.0, json-report-1.5.0, metadata-3.1.1
asyncio: mode=Mode.STRICT, debug=False, asyncio_default_fixture_loop_scope=None, asyncio_default_test_loop_scope=function
collecting ... collected 8 items

tests/test_workflow.py::test_missing_acquisition_file_raises PASSED      [ 12%]
tests/test_workflow.py::test_numpy_yoy_calculation_and_zero_guard PASSED [ 25%]
tests/test_workflow.py::test_numpy_rejects_missing_columns PASSED        [ 37%]
tests/test_workflow.py::test_integration_joins_overlapping_years_and_reports_unmatched PASSED [ 50%]
tests/test_workflow.py::test_integration_rejects_duplicate_year_aggregation_key PASSED [ 62%]
tests/test_workflow.py::test_efficiency_benchmark_verifies_equal_results PASSED [ 75%]
tests/test_workflow.py::test_complete_workflow PASSED                    [ 87%]
tests/test_workflow.py::test_visualization_outputs PASSED                [100%]

============================== 8 passed in 7.95s ===============================
