-- Sample data. Only inserted when the tables are empty (see setup_database.py).

INSERT INTO departments (name, location) VALUES
    ('Engineering', 'Bengaluru'),
    ('Sales',       'Mumbai'),
    ('Marketing',   'Delhi'),
    ('Finance',     'Mumbai'),
    ('Human Resources', 'Pune');

INSERT INTO employees (first_name, last_name, email, job_title, department_id, salary, hire_date) VALUES
    ('Aarav',   'Sharma',   'aarav.sharma@example.com',   'Engineering Manager',  1, 98000, '2018-03-12'),
    ('Diya',    'Patel',    'diya.patel@example.com',     'Senior Developer',     1, 82000, '2019-07-01'),
    ('Rohan',   'Gupta',    'rohan.gupta@example.com',    'Developer',            1, 61000, '2021-01-18'),
    ('Ananya',  'Iyer',     'ananya.iyer@example.com',    'Developer',            1, 58000, '2022-05-09'),
    ('Kabir',   'Singh',    'kabir.singh@example.com',    'QA Engineer',          1, 47000, '2023-02-20'),
    ('Ishaan',  'Reddy',    'ishaan.reddy@example.com',   'DevOps Engineer',      1, 72000, '2020-09-14'),
    ('Meera',   'Nair',     'meera.nair@example.com',     'Sales Director',       2, 91000, '2017-11-03'),
    ('Vivaan',  'Joshi',    'vivaan.joshi@example.com',   'Account Executive',    2, 52000, '2021-08-23'),
    ('Saanvi',  'Kapoor',   'saanvi.kapoor@example.com',  'Account Executive',    2, 49500, '2022-10-10'),
    ('Arjun',   'Mehta',    'arjun.mehta@example.com',    'Sales Associate',      2, 38000, '2024-01-15'),
    ('Kiara',   'Desai',    'kiara.desai@example.com',    'Marketing Manager',    3, 76000, '2019-04-29'),
    ('Aditya',  'Rao',      'aditya.rao@example.com',     'Content Strategist',   3, 45000, '2022-03-07'),
    ('Myra',    'Kulkarni', 'myra.kulkarni@example.com',  'SEO Specialist',       3, 43000, '2023-06-19'),
    ('Reyansh', 'Bhat',     'reyansh.bhat@example.com',   'Finance Manager',      4, 88000, '2016-12-05'),
    ('Aadhya',  'Menon',    'aadhya.menon@example.com',   'Accountant',           4, 54000, '2020-02-17'),
    ('Vihaan',  'Chopra',   'vihaan.chopra@example.com',  'Financial Analyst',    4, 62000, '2021-11-01'),
    ('Navya',   'Pillai',   'navya.pillai@example.com',   'HR Manager',           5, 70000, '2018-08-27'),
    ('Atharv',  'Saxena',   'atharv.saxena@example.com',  'Recruiter',            5, 41000, '2023-09-11'),
    ('Anika',   'Verma',    'anika.verma@example.com',    'HR Coordinator',       5, 39000, '2024-04-02'),
    ('Shaurya', 'Malhotra', 'shaurya.malhotra@example.com','Data Engineer',       1, 79000, '2020-06-22');
