"""Adapter fixture: no app, no fake successes.

Set ROSTER_TEST_ADAPTER=path.to.module:run_case to enable application tests.
The callable must accept a dictionary from data/t2_cases.json, provision any
isolated data required by that case, call the real system, and return a dict
of observed fields matching the normalization contract documented in README.
"""
import importlib
import os
import pytest


@pytest.fixture
def app_runner():
    endpoint = os.environ.get('ROSTER_TEST_ADAPTER', '').strip()
    if not endpoint:
        pytest.skip('No application adapter configured (set ROSTER_TEST_ADAPTER)')
    if ':' not in endpoint:
        pytest.fail('ROSTER_TEST_ADAPTER must be module:callable')
    module_name, function_name = endpoint.split(':', 1)
    try:
        fn = getattr(importlib.import_module(module_name), function_name)
    except (ImportError, AttributeError) as exc:
        pytest.fail(f'Unable to load application adapter {endpoint}: {exc}')
    if not callable(fn):
        pytest.fail(f'Application adapter {endpoint} is not callable')
    return fn


@pytest.fixture
def ui_page(request):
    """Optional Playwright browser page, only for UI/demo tests.

    This does not affect the 80 application-adapter test cases.
    """
    import importlib.util
    if not os.getenv('APP_URL'):
        pytest.skip('UI tests need APP_URL and seeded test records')
    if importlib.util.find_spec('pytest_playwright') is None:
        pytest.skip('UI tests need pytest-playwright installed')
    return request.getfixturevalue('page')