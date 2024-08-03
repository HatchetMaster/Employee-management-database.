import sqlite3
import random

conn = sqlite3.connect('employees.db')
cursor = conn.cursor()

# Create an Employee class to represent employee objects
class Employee:
    def __init__(self, name, ssn, phone, email, salary, employee_id=None):
        # Initialize employee attributes
        self.name = name
        self.ssn = ssn
        self.phone = phone
        self.email = email
        self.salary = salary
        self.id = employee_id or self.generate_employee_id()

    def save_to_db(self):
        try:
            cursor.execute('''
            INSERT INTO employees (name, ssn, phone, email, salary, id)
            VALUES (?, ?, ?, ?, ?, ?)
            ''', (self.name, self.ssn, self.phone, self.email, self.salary, self.id))
            conn.commit()
        except sqlite3.IntegrityError as e:
            print(f"Error saving employee {self.name}: {e}")

    def delete_from_db(self):
        conn = sqlite3.connect('employees.db')
        cursor = conn.cursor()
        cursor.execute('DELETE FROM employees WHERE employee_number = ?', (self.employee_number,))
        conn.commit()
        conn.close()

    def update_in_db(self, cursor):
        cursor.execute('''
            UPDATE employees
            SET name = ?, ssn = ?, phone = ?, email = ?, salary = ?
            WHERE employee_number = ?
        ''', (self.name, self.ssn, self.phone, self.email, self.salary, self.employee_number))
        conn.commit()

    def generate_employee_id(self):
        while True:
            employee_id = random.randint(100, 999)
            if not self.check_id_exists(employee_id):
                return employee_id
    
    def check_id_exists(self, employee_id):
        cursor.execute('SELECT id FROM employees WHERE id = ?', (employee_id,))
        return cursor.fetchone() is not None

def get_all_employees():
    cursor.execute('SELECT name, ssn, phone, email, salary, id FROM employees')
    rows = cursor.fetchall()
    return [Employee(name, ssn, phone, email, salary, employee_id) for name, ssn, phone, email, salary, employee_id in rows]