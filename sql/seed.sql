-- Made-up people only.
-- Safe to run again: it clears the three tables first.

BEGIN;
-- Company 1 owns the employees below and the handbook chunks (both default to 1).
INSERT INTO companies (name) SELECT 'GitLab' WHERE NOT EXISTS (SELECT 1 FROM companies WHERE name = 'GitLab');
-- A second company, so we can prove the two cannot see each other.
INSERT INTO companies (name) SELECT 'Acme Corp' WHERE NOT EXISTS (SELECT 1 FROM companies WHERE name = 'Acme Corp');

DELETE FROM tickets;
DELETE FROM leave_balances;
DELETE FROM employees;

INSERT INTO employees (emp_id, name, email, phone, department) VALUES
('E101', 'Aarav Mehta',    'aarav.mehta@example.com',    '+91 90000 00101', 'Engineering'),
('E102', 'Diya Nair',      'diya.nair@example.com',      '+91 90000 00102', 'Engineering'),
('E103', 'Kabir Shah',     'kabir.shah@example.com',     '+91 90000 00103', 'Sales'),
('E104', 'Meera Iyer',     'meera.iyer@example.com',     '+91 90000 00104', 'HR'),
('E105', 'Rohan Das',      'rohan.das@example.com',      '+91 90000 00105', 'Finance'),
('E106', 'Sana Khan',      'sana.khan@example.com',      '+91 90000 00106', 'Engineering'),
('E107', 'Vikram Rao',     'vikram.rao@example.com',     '+91 90000 00107', 'IT'),
('E108', 'Ananya Gupta',   'ananya.gupta@example.com',   '+91 90000 00108', 'Sales'),
('E109', 'Joel Fernandes', 'joel.fernandes@example.com', '+91 90000 00109', 'IT'),
('E110', 'Tara Joshi',     'tara.joshi@example.com',     '+91 90000 00110', 'Finance');

INSERT INTO employees (emp_id, name, email, phone, department, company_id) VALUES
('E201', 'Nisha Verma', 'nisha.verma@example.com', '+91 90000 00201', 'Operations',
 (SELECT company_id FROM companies WHERE name = 'Acme Corp'));

INSERT INTO leave_balances (emp_id, total, used) VALUES
('E101', 18, 5), ('E102', 18, 7), ('E103', 18, 18), ('E104', 18, 2), ('E105', 18, 10),
('E106', 18, 0), ('E107', 18, 12), ('E108', 18, 9), ('E109', 18, 4), ('E110', 18, 15),
('E201', 20, 3);

INSERT INTO tickets (ticket_id, emp_id, issue, status) VALUES
('T201', 'E103', 'Cannot connect to VPN',           'closed'),
('T202', 'E101', 'Laptop battery drains quickly',   'open'),
('T203', 'E110', 'Account locked after wrong passwords', 'closed'),
('T204', 'E106', 'Request for a second monitor',    'open'),
('T205', 'E102', 'Laptop screen flickers',          'in progress'),
('T301', 'E201', 'Printer on floor 2 is jammed', 'open');
COMMIT;

