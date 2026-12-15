-- Sample HR schema: departments and the employees who work in them.
-- Run by scripts/setup_database.py as the admin user.

CREATE TABLE IF NOT EXISTS departments (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL UNIQUE,
    location    VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS employees (
    id              SERIAL PRIMARY KEY,
    first_name      VARCHAR(50)  NOT NULL,
    last_name       VARCHAR(50)  NOT NULL,
    email           VARCHAR(120) NOT NULL UNIQUE,
    job_title       VARCHAR(100) NOT NULL,
    department_id   INTEGER      NOT NULL REFERENCES departments(id),
    salary          NUMERIC(10, 2) NOT NULL CHECK (salary > 0),
    hire_date       DATE         NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_employees_department_id ON employees(department_id);

-- Column comments end up in the schema the AI reads, which helps it write better SQL.
COMMENT ON TABLE departments IS 'Company departments';
COMMENT ON TABLE employees IS 'Company employees; each belongs to one department';
COMMENT ON COLUMN employees.salary IS 'Yearly salary in USD';
COMMENT ON COLUMN employees.hire_date IS 'Date the employee joined the company';
