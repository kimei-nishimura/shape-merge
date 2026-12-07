from pathlib import Path

import pytest


@pytest.fixture
def shape_files():
    fixtures = Path(__file__).parent / "fixtures"
    head = fixtures / "head.xml"
    body = fixtures / "body.xml"
    if not head.is_file() or not body.is_file():
        pytest.skip(
            "Provide tests/fixtures/head.xml and tests/fixtures/body.xml "
            "to run shape-file tests."
        )
    return head, body
