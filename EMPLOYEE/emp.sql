CREATE DATABASE IF NOT EXISTS employee_payroll;

USE employee_payroll;

-- Drop tables if they exist
DROP TABLE IF EXISTS employee;

-- Create employee table
CREATE TABLE employee (
    emp_code VARCHAR(20) PRIMARY KEY,
    designation VARCHAR(50),
    name VARCHAR(100),
    dob VARCHAR(20),
    age INT,
    experience VARCHAR(50),
    gender VARCHAR(10),
    contact VARCHAR(20),
    email VARCHAR(100),
    status VARCHAR(50),
    address TEXT,
    month VARCHAR(20),
    year VARCHAR(10),
    salary_per_day DECIMAL(10,2),
    total_days INT,
    medical DECIMAL(10,2),
    absents INT,
    net_salary DECIMAL(10,2)
);


