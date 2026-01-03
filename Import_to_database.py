import re
import sqlite3

def get_next_employee_number(cursor):
    cursor.execute('SELECT MAX(employee_number) FROM employees')
    max_number = cursor.fetchone()[0]
    return 1 if max_number is None else max_number + 1

def import_employee_data(file_path: str, cursor: sqlite3.Cursor, conn: sqlite3.Connection) -> int:
    """
    Import employee data from a text file.
    File format: name|ssn|phone|email|salary (one employee per line)
    Returns the number of employees successfully imported.
    """
    imported_count = 0
    
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
            for line_num, line in enumerate(file, 1):
                line = line.strip()
                if not line:
                    continue
                    
                employee_data = line.split('|')
                if len(employee_data) < 5:
                    print(f"Line {line_num}: Skipping - insufficient data (expected 5 fields, got {len(employee_data)})")
                    continue

                name = employee_data[0].strip()
                ssn = employee_data[1].strip()
                phone = employee_data[2].strip()
                email = employee_data[3].strip()
                
                # Validate salary
                try:
                    salary = float(employee_data[4].strip())
                except ValueError:
                    print(f"Line {line_num}: Skipping - invalid salary format")
                    continue

                # Validate SSN format
                if not re.match(r"^\d{3}-\d{2}-\d{4}$", ssn):
                    print(f"Line {line_num}: Skipping - invalid SSN format (expected ###-##-####)")
                    continue

                # Check if the SSN already exists in the database
                cursor.execute('SELECT ssn FROM employees WHERE ssn = ?', (ssn,))
                if cursor.fetchone():
                    print(f"Line {line_num}: Skipping - duplicate SSN: {ssn}")
                    continue

                # Validate phone format
                if not re.match(r"^\d{3}-\d{3}-\d{4}$", phone):
                    print(f"Line {line_num}: Skipping - invalid phone format (expected ###-###-####)")
                    continue

                # Validate email format
                if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email):
                    print(f"Line {line_num}: Skipping - invalid email format")
                    continue

                # Get next employee number and insert
                employee_number = get_next_employee_number(cursor)
                
                try:
                    cursor.execute('''
                        INSERT INTO employees (name, ssn, phone, email, salary, employee_number)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (name, ssn, phone, email, salary, employee_number))
                    conn.commit()
                    imported_count += 1
                except sqlite3.IntegrityError as e:
                    print(f"Line {line_num}: Skipping - database error: {e}")
                    continue

    except FileNotFoundError:
        raise FileNotFoundError(f"File not found: {file_path}")
    except Exception as e:
        raise Exception(f"Error importing employees: {str(e)}")

    return imported_count