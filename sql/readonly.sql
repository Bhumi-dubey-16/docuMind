-- Makes a login that can only READ the employee tables.
-- The password comes in as the psql variable pw, so it is not stored here.
CREATE ROLE helper_reader LOGIN PASSWORD :'pw';
GRANT CONNECT ON DATABASE documind TO helper_reader;
GRANT USAGE ON SCHEMA public TO helper_reader;
GRANT SELECT ON employees, leave_balances, tickets TO helper_reader;
