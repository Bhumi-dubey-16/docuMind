import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

def get_leave_balance(emp_id, company_id):
    with psycopg.connect(os.getenv("READONLY_DATABASE_URL")) as conn:
        row = conn.execute(
            """SELECT l.total, l.used FROM leave_balances l
               JOIN employees e ON e.emp_id = l.emp_id
               WHERE l.emp_id = %s AND e.company_id = %s""",
            (emp_id, company_id),
        ).fetchone()
    if row is None:
        return {"error": f"Employee {emp_id} not found"}

    total, used = row
    return {"emp_id": emp_id, "total": total, "used": used, "left": total - used}


def get_employee(emp_id, company_id):
    with psycopg.connect(os.getenv("READONLY_DATABASE_URL")) as conn:
        row = conn.execute(
            "SELECT name, email, phone, department FROM employees WHERE emp_id = %s AND company_id = %s",
            (emp_id, company_id),
        ).fetchone()
    if row is None:
        return {"error": f"Employee {emp_id} not found"}

    name, email, phone, department = row
    return {"emp_id": emp_id, "name": name, "email": email, "phone": phone, "department": department}


def get_ticket_status(ticket_id, company_id):
    with psycopg.connect(os.getenv("READONLY_DATABASE_URL")) as conn:
        row = conn.execute(
            """SELECT t.emp_id, t.issue, t.status FROM tickets t
               JOIN employees e ON e.emp_id = t.emp_id
               WHERE t.ticket_id = %s AND e.company_id = %s""",
            (ticket_id, company_id),
        ).fetchone()
    if row is None:
        return {"error": f"Ticket {ticket_id} not found"}

    emp_id, issue, status = row
    return {"ticket_id": ticket_id, "emp_id": emp_id, "issue": issue, "status": status}


if __name__ == "__main__":
    print(get_leave_balance("E102", 1))
    print(get_employee("E102", 1))
    print(get_ticket_status("T205", 1))
    print(get_ticket_status("T999", 1))