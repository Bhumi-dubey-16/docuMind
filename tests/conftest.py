"""Lets the tests run without a database, AI models or an API key.

The real agent loads models and calls an AI service, so a fake module stands in for it.
pytest runs this file before the tests.
"""
import os
import sys
import types

os.environ.setdefault("GROQ_API_KEY", "test-key")

fake_agent = types.ModuleType("agent")
fake_agent.run_agent = lambda question: "Fake answer"
sys.modules["agent"] = fake_agent
