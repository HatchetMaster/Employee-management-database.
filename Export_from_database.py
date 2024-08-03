from typing import List
from shared import Employee
import sqlite3

def export_employees_to_txt(employees: List[Employee], filename: str) -> None:
    try:
        with open(filename, 'w', encoding='utf-8') as file:
            for employee in employees:
                file.write(f"{employee.name}|{employee.ssn}|{employee.phone}|{employee.email}|{employee.salary}\n")
        print(f"Employee information exported successfully to {filename}!")
    except Exception as e:
        print(f"An error occurred while exporting data: {e}")
def main():
    from Employee_management_database import get_all_employees  # Import the function to get all employees from the database
    filename = input("Enter the file path to export employee information: ").strip()
    employees = get_all_employees()  # Retrieve the list of all employees
    export_employees_to_txt(employees, filename)

if __name__ == "__main__":
    main()