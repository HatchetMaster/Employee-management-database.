
from typing import List
from shared import Employee
import re
import sqlite3

def import_employee_data(file_path: str, employees: List[Employee], cursor: sqlite3.Cursor) -> List[Employee]:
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

                    employee = Employee(name, ssn, phone, email, salary)
                    employees.append(employee)
                else:
                    print(f"Skipping line: {line.strip()}. Insufficient data.")

        for emp in employees:
            print(f"Employee: {emp.name}, SSN: {emp.ssn}, Email: {emp.email}")
            choice = input("Is this information correct? (y/n): ").strip().lower()
            if choice != "y":
                print("Please correct the information for this employee.")
                emp.name = input("Name (first last): ").strip()
                emp.ssn = get_valid_input("SSN (###-##-####): ", r"^\d{3}-\d{2}-\d{4}$", "Invalid SSN format.")
                emp.phone = get_valid_input("Phone (###-###-####): ", r"^\d{3}-\d{3}-\d{4}$", "Invalid phone number format.")
                emp.email = get_valid_input("Email: ", r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", "Invalid email format.")
                emp.salary = get_employee_salary()

    except FileNotFoundError:
        print(f"Error: File {file_path} not found.")

    return employees