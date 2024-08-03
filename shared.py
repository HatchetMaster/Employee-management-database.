import sqlite3
import random
import sqlite3
from typing import List

conn = sqlite3.connect('employees.db')
cursor = conn.cursor()

class Employee:
    def __init__(self, name, ssn, phone, email, salary, employee_number=None, id=None):
        self.id = id
        self.name = name
        self.ssn = ssn
        self.phone = phone
        self.email = email
        self.salary = salary
        self.employee_number = employee_number


    def save_to_db(self):
        conn = sqlite3.connect('employees.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO employees (name, ssn, phone, email, salary, employee_number)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (self.name, self.ssn, self.phone, self.email, self.salary, self.employee_number))
        conn.commit()
        self.id = cursor.lastrowid  # Get the ID of the inserted row
        conn.close()

    def delete_from_db(self):
        conn = sqlite3.connect('employees.db')
        cursor = conn.cursor()
        cursor.execute('DELETE FROM employees WHERE id = ?', (self.id,))
        conn.commit()
        conn.close()

    def update_in_db(self):
        conn = sqlite3.connect('employees.db')
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE employees
            SET name = ?, phone = ?, email = ?, salary = ?
            WHERE id = ?
        ''', (self.name, self.phone, self.email, self.salary, self.id))
        conn.commit()
        conn.close()
        
    @staticmethod
    def get_all_employees():
        cursor.execute('SELECT * FROM employees')
        employees = []
        for row in cursor.fetchall():
            emp = Employee(*row)
            employees.append(emp)
        return employees

    @staticmethod
    def check_id_exists(employee_id):
        try:
            with sqlite3.connect('employees.db') as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT id FROM employees WHERE id = ?', (employee_id,))
                return cursor.fetchone() is not None
        except sqlite3.Error as e:
            print(f"Error checking employee ID {employee_id}: {e}")
            return False

