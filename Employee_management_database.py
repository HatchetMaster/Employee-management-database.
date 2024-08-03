import re
import sqlite3
import random
from tkinter import Tk, Label, Entry, Button, Listbox, StringVar, messagebox, END, filedialog, Toplevel, Scrollbar, BOTH, RIGHT, Y
from shared import Employee
from Import_to_database import import_employee_data as import_emp_data
from Export_from_database import export_employees_to_txt

# Create a connection to the SQLite database
conn = sqlite3.connect('employees.db')
cursor = conn.cursor()

# Create the employees table if it doesn't exist
cursor.execute('''
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    ssn TEXT UNIQUE,
    phone TEXT,
    email TEXT,
    salary REAL,
    employee_number INTEGER
)
''')
conn.commit()

# Initialize the main window
root = Tk()
root.title("Employee Management Database")
root.geometry("800x600")  # Set the window size to 800x600 pixels

# Define helper functions
def get_employee_count():
    cursor.execute('SELECT COUNT(*) FROM employees')
    count = cursor.fetchone()[0]
    return count

def get_valid_ssn(ssn):
    if re.match(r"^\d{3}-\d{2}-\d{4}$", ssn):
        cursor.execute('SELECT ssn FROM employees WHERE ssn = ?', (ssn,))
        if cursor.fetchone():
            return False, "SSN already exists. Please enter a unique SSN."
        else:
            return True, ""
    else:
        return False, "Invalid SSN format. Please enter using the example format (###-##-####)."

def get_valid_phone(phone):
    if re.match(r"^\d{3}-\d{3}-\d{4}$", phone):
        return True, ""
    else:
        return False, "Invalid phone number format. Please enter using the example format."

def get_valid_email(email):
    if re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email):
        return True, ""
    else:
        return False, "Please use a valid email address."

def get_employee_salary(salary):
    try:
        salary = float(salary)
        return True, salary
    except ValueError:
        return False, "Invalid salary format. Please enter a numeric value."

def get_next_employee_number(cursor):
    cursor.execute('SELECT MAX(employee_number) FROM employees')
    max_number = cursor.fetchone()[0]
    if max_number is None:
        return 1
    else:
        return max_number + 1

# Add employee to the database
def add_employee():
    name = name_var.get()
    ssn = ssn_var.get()
    phone = phone_var.get()
    email = email_var.get()
    salary = salary_var.get()

    valid_ssn, ssn_msg = get_valid_ssn(ssn)
    if not valid_ssn:
        messagebox.showerror("Error", ssn_msg)
        return

    valid_phone, phone_msg = get_valid_phone(phone)
    if not valid_phone:
        messagebox.showerror("Error", phone_msg)
        return

    valid_email, email_msg = get_valid_email(email)
    if not valid_email:
        messagebox.showerror("Error", email_msg)
        return

    valid_salary, salary_msg = get_employee_salary(salary)
    if not valid_salary:
        messagebox.showerror("Error", salary_msg)
        return

    employee_number = get_next_employee_number(cursor)
    emp = Employee(name, ssn, phone, email, salary_msg, employee_number)
    emp.save_to_db(cursor)
    messagebox.showinfo("Success", "Employee added successfully!")
    
    # Clear input fields
    name_var.set("")
    ssn_var.set("")
    phone_var.set("")
    email_var.set("")
    salary_var.set("")

    update_employee_list()

# Remove employee from the database
def remove_employee():
    selection = employee_listbox.curselection()
    if not selection:
        messagebox.showerror("Error", "No employee selected.")
        return

    selected_employee = employee_listbox.get(selection)
    emp_id = int(selected_employee.split(" - ")[1])  # Extracting the ID from the listbox item

    cursor.execute('SELECT * FROM employees WHERE id = ?', (emp_id,))
    employee = cursor.fetchone()
    if employee:
        emp = Employee(*employee[1:])
        emp.delete_from_db()
        messagebox.showinfo("Success", "Employee removed successfully.")
        update_employee_list()
    else:
        messagebox.showerror("Error", "Employee not found.")

# Edit employee details
def edit_employee():
    selection = employee_listbox.curselection()
    if not selection:
        messagebox.showerror("Error", "No employee selected.")
        return

    selected_employee = employee_listbox.get(selection)
    emp_id = selected_employee.split(" - ")[1]  # Extracting the ID from the listbox item

    cursor.execute('SELECT * FROM employees WHERE id = ?', (emp_id,))
    employee = cursor.fetchone()
    if not employee:
        messagebox.showerror("Error", "Employee not found.")
        return

    emp = Employee(*employee[1:])
    
    edit_window = Toplevel(root)
    edit_window.title("Edit Employee")

    Label(edit_window, text="Name:").grid(row=0, column=0)
    name_entry = Entry(edit_window)
    name_entry.grid(row=0, column=1)
    name_entry.insert(0, emp.name)

    Label(edit_window, text="SSN:").grid(row=1, column=0)
    ssn_entry = Entry(edit_window)
    ssn_entry.grid(row=1, column=1)
    ssn_entry.insert(0, emp.ssn)

    Label(edit_window, text="Phone:").grid(row=2, column=0)
    phone_entry = Entry(edit_window)
    phone_entry.grid(row=2, column=1)
    phone_entry.insert(0, emp.phone)

    Label(edit_window, text="Email:").grid(row=3, column=0)
    email_entry = Entry(edit_window)
    email_entry.grid(row=3, column=1)
    email_entry.insert(0, emp.email)

    Label(edit_window, text="Salary:").grid(row=4, column=0)
    salary_entry = Entry(edit_window)
    salary_entry.grid(row=4, column=1)
    salary_entry.insert(0, emp.salary)

    def save_edits():
        emp.name = name_entry.get()
        emp.ssn = ssn_entry.get()
        emp.phone = phone_entry.get()
        emp.email = email_entry.get()
        emp.salary = float(salary_entry.get())
        emp.update_in_db(cursor)
        messagebox.showinfo("Success", "Employee details updated.")
        edit_window.destroy()
        update_employee_list()

    Button(edit_window, text="Save", command=save_edits).grid(row=5, column=1)

# Import employee data
def import_employee_data():
    file_path = filedialog.askopenfilename()
    if file_path:
        employees = []
        imported_employees = import_emp_data(file_path, employees, cursor)
        if imported_employees:
            employee_data = [(emp.name, emp.ssn, emp.phone, emp.email, emp.salary, get_next_employee_number(cursor)) for emp in imported_employees]
            cursor.executemany('''
                INSERT INTO employees (name, ssn, phone, email, salary, employee_number)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', employee_data)
            conn.commit()
            messagebox.showinfo("Success", f"Imported {len(imported_employees)} employees.")
            update_employee_list()
        else:
            messagebox.showerror("Error", "No employees were imported.")

# Export employee data to a text file
def export_employees():
    file_path = filedialog.asksaveasfilename(defaultextension=".txt")
    if file_path:
        export_employees_to_txt(file_path, cursor)
        messagebox.showinfo("Success", "Employees exported successfully.")

# Update employee listbox
def update_employee_list():
    employee_listbox.delete(0, END)
    cursor.execute('SELECT id, name, employee_number FROM employees ORDER BY id')
    for employee in cursor.fetchall():
        employee_listbox.insert(END, f"{employee[1]} - {employee[2]}")

# Initialize input fields and buttons
name_var = StringVar()
ssn_var = StringVar()
phone_var = StringVar()
email_var = StringVar()
salary_var = StringVar()

Label(root, text="Name:").grid(row=0, column=0)
Entry(root, textvariable=name_var).grid(row=0, column=1)

Label(root, text="SSN:").grid(row=1, column=0)
Entry(root, textvariable=ssn_var).grid(row=1, column=1)

Label(root, text="Phone:").grid(row=2, column=0)
Entry(root, textvariable=phone_var).grid(row=2, column=1)

Label(root, text="Email:").grid(row=3, column=0)
Entry(root, textvariable=email_var).grid(row=3, column=1)

Label(root, text="Salary:").grid(row=4, column=0)
Entry(root, textvariable=salary_var).grid(row=4, column=1)

Button(root, text="Add Employee", command=add_employee).grid(row=5, column=1)
Button(root, text="Remove Employee", command=remove_employee).grid(row=6, column=1)
Button(root, text="Edit Employee", command=edit_employee).grid(row=7, column=1)
Button(root, text="Import Employees", command=import_employee_data).grid(row=8, column=1)
Button(root, text="Export Employees", command=export_employees).grid(row=9, column=1)

# Create and place the Listbox with Scrollbar using grid
employee_listbox = Listbox(root)
employee_listbox.grid(row=2, column=2, rowspan=2, columnspan=2, sticky="nswe")

scrollbar = Scrollbar(root, orient="vertical", command=employee_listbox.yview)
scrollbar.grid(row=0, column=3, rowspan=10, sticky="ns")
employee_listbox.config(yscrollcommand=scrollbar.set)

# Configure grid row and column weights
root.grid_rowconfigure(0, weight=1)
root.grid_columnconfigure(2, weight=1)

# Update employee list on startup
update_employee_list()

# Run the main loop
root.mainloop()
