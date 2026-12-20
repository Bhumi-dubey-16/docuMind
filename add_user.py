"""Adds a user to a company that already exists. Run by whoever manages the server.

Usage: uv run add_user.py GitLab someone@example.com
"""
import getpass
import sys

from auth import connect, hash_password

if len(sys.argv) != 3:
    sys.exit("Usage: uv run add_user.py <company name> <email>")
company, email = sys.argv[1], sys.argv[2].strip().lower()

password = getpass.getpass("Password (8 characters or more): ")
if not 8 <= len(password.encode()) <= 72:
    sys.exit("The password must be 8 to 72 characters")

with connect() as conn:
    row = conn.execute("SELECT company_id FROM companies WHERE name = %s", (company,)).fetchone()
    if row is None:
        sys.exit(f"No company called {company}")
    conn.execute(
        "INSERT INTO users (email, password_hash, company_id) VALUES (%s, %s, %s)",
        (email, hash_password(password), row[0]),
    )
print(f"Added {email} to {company}")
