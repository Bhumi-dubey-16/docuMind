create extension if not exists vector;

create table companies(
  company_id bigint generated always as identity  primary key,
  name text not null unique
);
create table employees(
  emp_id  text primary key,
  name    text not null,
  email   text not null,
  phone text not null,
  department text not null,
  company_id BIGINT NOT NULL DEFAULT 1 REFERENCES companies(company_id)
);
create table users(
  user_id bigint generated always as identity  primary key,
  email text not null unique,
  password_hash text not null,
  company_id bigint not null references companies(company_id)
);


create table tickets(
  ticket_id text primary key,
  emp_id text not null references employees(emp_id),
  issue text not null,
  status text not null

);
create table leave_balances(
  emp_id text primary key references employees(emp_id),
  total int not null,
  used int not null
);
create table chunks(
  id bigint generated always as identity primary key,
  doc text not null,
  section text not null,
  content text not null,
  embedding vector(384) not null,
  company_id BIGINT NOT NULL DEFAULT 1 REFERENCES companies(company_id)
);