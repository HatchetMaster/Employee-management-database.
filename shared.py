import sqlite3

# Create an Employee class to represent employee objects
class Employee:
    def __init__(self, name, ssn, phone, email, salary, employee_number):
        self.name = name
        self.ssn = ssn
        self.phone = phone
        self.email = email
        self.salary = salary
        self.employee_number = employee_number

    def save_to_db(self, cursor, conn):
        try:
            cursor.execute('''
            INSERT INTO employees (name, ssn, phone, email, salary, employee_number)
            VALUES (?, ?, ?, ?, ?, ?)
            ''', (self.name, self.ssn, self.phone, self.email, self.salary, self.employee_number))
            conn.commit()
        except sqlite3.IntegrityError as e:
            raise Exception(f"Error saving employee {self.name}: {e}")

    def delete_from_db(self, cursor, conn):
        cursor.execute('DELETE FROM employees WHERE employee_number = ?', (self.employee_number,))
        conn.commit()

    def update_in_db(self, cursor, conn):
        cursor.execute('''
            UPDATE employees
            SET name = ?, ssn = ?, phone = ?, email = ?, salary = ?
            WHERE employee_number = ?
        ''', (self.name, self.ssn, self.phone, self.email, self.salary, self.employee_number))
        conn.commit()

def get_all_employees(cursor):
    cursor.execute('SELECT name, ssn, phone, email, salary, employee_number FROM employees')
    rows = cursor.fetchall()
    return [Employee(name, ssn, phone, email, salary, employee_number) for name, ssn, phone, email, salary, employee_number in rows]