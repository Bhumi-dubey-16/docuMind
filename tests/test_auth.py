from fastapi.testclient import TestClient

from auth import check_password, current_user, hash_password, make_token
from main import app

client = TestClient(app)


def ask(headers):
    app.dependency_overrides.clear()  # use the real login check here
    return client.post("/ask", json={"question": "How do I enter PTO?"}, headers=headers)


def test_ask_without_token_is_refused():
    assert ask({}).status_code == 401


def test_ask_with_made_up_token_is_refused():
    assert ask({"Authorization": "Bearer not-a-real-token"}).status_code == 401


def test_real_token_carries_the_company():
    token = make_token(user_id=7, company_id=2)
    credentials = type("Credentials", (), {"credentials": token})
    assert current_user(credentials) == {"user_id": 7, "company_id": 2}


def test_password_is_not_stored_as_typed():
    stored = hash_password("correct horse")
    assert "correct horse" not in stored
    assert check_password("correct horse", stored)
    assert not check_password("wrong horse", stored)
