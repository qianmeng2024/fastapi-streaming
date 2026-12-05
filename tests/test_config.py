import logging
import os
import subprocess
import sys

import pytest

from app.config import BASE_DIR, _load_recursion_limit


FALLBACK_WARNING = "RECURSION_LIMIT must be a positive integer. Using 25."


@pytest.mark.parametrize(
    ("setting", "expected", "warns"),
    [
        (None, 25, False),
        ("", 25, False),
        (" \t ", 25, False),
        (" 40 ", 40, False),
        ("0", 25, True),
        ("-1", 25, True),
        ("2.5", 25, True),
    ],
)
def test_recursion_limit_configuration(setting, expected, warns, monkeypatch, caplog):
    if setting is None:
        monkeypatch.delenv("RECURSION_LIMIT", raising=False)
    else:
        monkeypatch.setenv("RECURSION_LIMIT", setting)

    with caplog.at_level(logging.WARNING, logger="app.config"):
        assert _load_recursion_limit() == expected

    assert caplog.messages == ([FALLBACK_WARNING] if warns else [])


def test_invalid_recursion_limit_keeps_offline_streaming_available():
    invalid_setting = "invalid-config-value"
    scenario = """
from fastapi.testclient import TestClient
from app.config import RECURSION_LIMIT
from app.main import app

assert RECURSION_LIMIT == 25
with TestClient(app) as client:
    response = client.post('/api/chat', json={
        'message': 'Explain streaming', 'mode': 'offline', 'delay_ms': 0,
    })
assert response.status_code == 200, response.text
assert response.text.rstrip().endswith('data: [DONE]'), response.text
assert '"type": "error"' not in response.text, response.text
"""
    result = subprocess.run(
        [sys.executable, "-X", "utf8", "-c", scenario],
        cwd=BASE_DIR,
        env={**os.environ, "RECURSION_LIMIT": invalid_setting},
        capture_output=True,
        encoding="utf-8",
        timeout=30,
    )

    assert result.returncode == 0, result.stderr
    assert FALLBACK_WARNING in result.stderr
    assert invalid_setting not in result.stderr
