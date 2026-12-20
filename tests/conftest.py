"""Lets the tests run without a database, AI models or an API key.

The real agent loads models and calls an AI service, so a fake module stands in for it.
pytest runs this file before the tests.
"""
import os
import sys
import types

import pytest

os.environ.setdefault("GROQ_API_KEY", "test-key")
os.environ["JWT_SECRET"] = "test-secret-only-used-by-the-tests-0123456789"

fake_agent = types.ModuleType("agent")
fake_agent.run_agent = lambda question, company_id: "Fake answer"
sys.modules["agent"] = fake_agent


@pytest.fixture(autouse=True)
def logged_in():
    """Each test starts as a logged-in user, without a database."""
    from auth import current_user
    from main import app

    app.dependency_overrides[current_user] = lambda: {"user_id": 1, "company_id": 1}
    yield
    app.dependency_overrides.clear()
