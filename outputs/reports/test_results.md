[1m============================= test session starts ==============================[0m
platform linux -- Python 3.13.5, pytest-9.0.2, pluggy-1.6.0 -- /opt/pyvenv/bin/python
cachedir: .pytest_cache
metadata: {'Python': '3.13.5', 'Platform': 'Linux-6.18.64-x86_64-with-glibc2.41', 'Packages': {'pytest': '9.0.2', 'pluggy': '1.6.0'}, 'Plugins': {'anyio': '4.13.0', 'ddtrace': '4.4.0', 'Faker': '40.1.2', 'asyncio': '1.3.0', 'cov': '7.0.0', 'json-report': '1.5.0', 'metadata': '3.1.1'}, 'PLATFORM': 'linux/amd64', 'CI': 'true'}
rootdir: /mnt/data/rebuild/DSA4153_Group6_FinalProject-main
plugins: anyio-4.13.0, ddtrace-4.4.0, Faker-40.1.2, asyncio-1.3.0, cov-7.0.0, json-report-1.5.0, metadata-3.1.1
asyncio: mode=Mode.STRICT, debug=False, asyncio_default_fixture_loop_scope=None, asyncio_default_test_loop_scope=function
[1mcollecting ... [0mcollected 8 items

tests/test_workflow.py::test_missing_acquisition_file_raises [32mPASSED[0m[32m      [ 12%][0m
tests/test_workflow.py::test_numpy_yoy_calculation_and_zero_guard [32mPASSED[0m[32m [ 25%][0m
tests/test_workflow.py::test_numpy_rejects_missing_columns [32mPASSED[0m[32m        [ 37%][0m
tests/test_workflow.py::test_integration_joins_region_year_and_reports_unmatched [32mPASSED[0m[32m [ 50%][0m
tests/test_workflow.py::test_integration_aggregates_professional_categories_before_join [32mPASSED[0m[32m [ 62%][0m
tests/test_workflow.py::test_efficiency_benchmark_verifies_equal_results [32mPASSED[0m[32m [ 75%][0m
tests/test_workflow.py::test_complete_workflow [32mPASSED[0m[32m                    [ 87%][0m
tests/test_workflow.py::test_visualization_outputs [32mPASSED[0m[32m                [100%][0m

[32m============================== [32m[1m8 passed[0m[32m in 11.07s[0m[32m ==============================[0m
