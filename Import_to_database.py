import re
import sqlite3
import random
import tkinter as tk
from tkinter import simpledialog, messagebox
from shared import Employee

def import_employee_data(file_path: str, employees: list, cursor: sqlite3.Cursor) -> list:
    def get_valid_input(prompt: str, pattern: str, error_message: str) -> str:
        while True:
            value = input(prompt).strip()
            if re.match(pattern, value):
                return value
            print(error_message)

    def get_employee_salary() -> float:
        while True:
            try:
                return float(input("Enter employee salary (no commas): $").strip())
            except ValueError:
                print("Invalid salary format. Please enter a numeric value.")

    def get_next_employee_number(cursor):
        cursor.execute('SELECT MAX(employee_number) FROM employees')
        max_number = cursor.fetchone()[0]
        if max_number is None:
            return 1
        else:
            return max_number + 1

    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
            for line in file:
                employee_data = line.strip().split('|')
                if len(employee_data) >= 5:
                    name = employee_data[0]
                    ssn = employee_data[1]
                    phone = employee_data[2]
                    email = employee_data[3]
                    try:
                        salary = float(employee_data[4])
                    except ValueError:
                        print(f"Skipping line: {line.strip()}. Invalid salary.")
                        continue

                    # Check if the SSN already exists in the database
                    cursor.execute('SELECT ssn FROM employees WHERE ssn = ?', (ssn,))
                    if cursor.fetchone():
                        print(f"Skipping duplicate SSN: {ssn}.")
                        continue

                    employee_number = get_next_employee_number(cursor)
                    employee = Employee(name, ssn, phone, email, salary, employee_number)
                    employees.append(employee)
                else:
                    print(f"Skipping line: {line.strip()}. Insufficient data.")

        for emp in employees:
            verify_employee_info(emp)

    except FileNotFoundError:
        print(f"Error: File {file_path} not found.")

    return employees

def verify_employee_info(employee):
    def update_employee_info():
        employee.name = name_var.get()
        employee.ssn = ssn_var.get()
        employee.phone = phone_var.get()
        employee.email = email_var.get()
        try:
            employee.salary = float(salary_var.get())
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter a valid salary.")
            return
        top.destroy()

    top = tk.Toplevel()
    top.title("Verify Employee Information")

    name_var = tk.StringVar(value=employee.name)
    ssn_var = tk.StringVar(value=employee.ssn)
    phone_var = tk.StringVar(value=employee.phone)
    email_var = tk.StringVar(value=employee.email)
    salary_var = tk.StringVar(value=str(employee.salary))

    tk.Label(top, text="Name:").grid(row=0, column=0)
    tk.Entry(top, textvariable=name_var).grid(row=0, column=1)

    tk.Label(top, text="SSN:").grid(row=1, column=0)
    tk.Entry(top, textvariable=ssn_var).grid(row=1, column=1)

    tk.Label(top, text="Phone:").grid(row=2, column=0)
    tk.Entry(top, textvariable=phone_var).grid(row=2, column=1)

    tk.Label(top, text="Email:").grid(row=3, column=0)
    tk.Entry(top, textvariable=email_var).grid(row=3, column=1)

    tk.Label(top, text="Salary:").grid(row=4, column=0)
    tk.Entry(top, textvariable=salary_var).grid(row=4, column=1)

    tk.Button(top, text="Update", command=update_employee_info).grid(row=5, columnspan=2)

    top.grab_set()
    top.wait_window()