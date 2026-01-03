from typing import List
from shared import Employee
import sqlite3

def export_employees_to_txt(file_path, cursor):
    """
    Export all employees to a text file.
    Format: name|ssn|phone|email|salary|employee_number (one employee per line)
    """
    cursor.execute('SELECT name, ssn, phone, email, salary, employee_number FROM employees ORDER BY employee_number')
    employees = cursor.fetchall()
    
    with open(file_path, 'w', encoding='utf-8') as file:
        for emp in employees:
            file.write(f"{emp[0]}|{emp[1]}|{emp[2]}|{emp[3]}|{emp[4]}|{emp[5]}\n")
def main():
    from Employee_management_database import get_all_employees  # Import the function to get all employees from the database
    filename = input("Enter the file path to export employee information: ").strip()
    employees = get_all_employees()  # Retrieve the list of all employees
    export_employees_to_txt(employees, filename)

if __name__ == "__main__":
    main()