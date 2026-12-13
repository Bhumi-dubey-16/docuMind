import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

def get_leave_balance(emp_id):
    with psycopg.connect(os.getenv("READONLY_DATABASE_URL")) as conn:
        row = conn.execute(
            "SELECT total, used FROM leave_balances WHERE emp_id = %s",
            (emp_id,),
        ).fetchone()
    if row is None:
        return {"error": f"Employee {emp_id} not found"}

    total, used = row
    return {"emp_id": emp_id, "total": total, "used": used, "left": total - used}


def get_employee(emp_id):
    with psycopg.connect(os.getenv("READONLY_DATABASE_URL")) as conn:
        row = conn.execute(
            "SELECT name, email, phone, department FROM employees WHERE emp_id = %s",
            (emp_id,),
        ).fetchone()
    if row is None:
        return {"error": f"Employee {emp_id} not found"}

    name, email, phone, department = row
    return {"emp_id": emp_id, "name": name, "email": email, "phone": phone, "department": department}


def get_ticket_status(ticket_id):
    with psycopg.connect(os.getenv("READONLY_DATABASE_URL")) as conn:
        row = conn.execute(
            "SELECT emp_id, issue, status FROM tickets WHERE ticket_id = %s",
            (ticket_id,),
        ).fetchone()
    if row is None:
        return {"error": f"Ticket {ticket_id} not found"}

    emp_id, issue, status = row
    return {"ticket_id": ticket_id, "emp_id": emp_id, "issue": issue, "status": status}


if __name__ == "__main__":
    print(get_leave_balance("E102"))
    print(get_employee("E102"))
    print(get_ticket_status("T205"))
    print(get_ticket_status("T999"))