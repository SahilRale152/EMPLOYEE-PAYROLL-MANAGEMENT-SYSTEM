import tkinter as tk
from tkinter import messagebox, ttk, simpledialog  # Add simpledialog here
import os
import tempfile
import mysql.connector
from mysql.connector import Error

# === Database Configuration ===
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',  # Change to your MySQL username
    'password': 'root',  # Change to your MySQL password
    'database': 'employee_payroll'
}

# === Database Functions ===
def create_connection():
    """Create a database connection to MySQL server"""
    connection = None
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
    except Error as e:
        messagebox.showerror("Database Error", f"Error connecting to MySQL: {e}")
    return connection

def execute_query(connection, query, params=None):
    """Execute a query to MySQL database"""
    cursor = connection.cursor()
    try:
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        connection.commit()
        return True
    except Error as e:
        messagebox.showerror("Query Error", f"Error executing query: {e}")
        return False
    finally:
        cursor.close()

def execute_read_query(connection, query, params=None):
    """Execute a read query and return results"""
    cursor = connection.cursor()
    result = None
    try:
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        result = cursor.fetchall()
        return result
    except Error as e:
        messagebox.showerror("Query Error", f"Error reading from database: {e}")
        return None
    finally:
        cursor.close()

def initialize_database():
    """Initialize database if it doesn't exist"""
    try:
        # Try to connect to the server without database first
        conn = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password']
        )
        cursor = conn.cursor()
        
        # Create database if it doesn't exist
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        conn.commit()
        cursor.close()
        conn.close()
        
        # Now connect with the database and create table
        conn = create_connection()
        if conn:
            query = '''
            CREATE TABLE IF NOT EXISTS employee (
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
            )
            '''
            execute_query(conn, query)
            conn.close()
            return True
    except Error as e:
        messagebox.showerror("Database Initialization Error", f"Failed to initialize database: {e}")
        return False

# === Window Setup ===
root = tk.Tk()
root.title("Employee Payroll Management System")
root.geometry("1200x700")  # Set a specific window size instead

# === Functions ===
def calculate_salary():
    try:
        total_days = int(entry_days.get())
        rate = float(entry_rate.get())
        absents = int(entries_right[5].get()) if entries_right[5].get() else 0
        medical = float(entries_right[4].get()) if entries_right[4].get() else 0
        
        # Calculate salary accounting for absent days
        worked_days = total_days - absents
        salary = (worked_days * rate) + medical
        
        entry_salary.config(state='normal')
        entry_salary.delete(0, tk.END)
        entry_salary.insert(0, f"{salary:.2f}")
        entry_salary.config(state='readonly')
    except ValueError:
        messagebox.showerror("Invalid input", "Enter valid numbers for all salary fields.")

def reset_fields():
    for entry in all_entries:
        if isinstance(entry, ttk.Combobox):
            entry.set("Male")
        elif isinstance(entry, tk.Text):
            entry.delete('1.0', tk.END)
        else:
            entry.config(state='normal')
            entry.delete(0, tk.END)
            entry.config(state='readonly' if entry == entry_salary else 'normal')

def save_details():
    # Get data from both frames
    emp_data = []
    for entry in entries_left:
        if isinstance(entry, tk.Text):
            emp_data.append(entry.get("1.0", tk.END).strip())
        elif isinstance(entry, ttk.Combobox):
            emp_data.append(entry.get())
        else:
            emp_data.append(entry.get())

    sal_data = [e.get() for e in entries_right]
    
    # Validate required fields
    if not emp_data[0]:  # Employee code
        messagebox.showerror("Error", "Employee Code is required!")
        return
    
    try:
        conn = create_connection()
        if conn:
            # Check if employee already exists
            check_query = "SELECT emp_code FROM employee WHERE emp_code = %s"
            exists = execute_read_query(conn, check_query, (emp_data[0],))
            
            if exists:
                # Update existing employee
                query = """
                UPDATE employee SET 
                designation = %s, name = %s, dob = %s, age = %s, experience = %s,
                gender = %s, contact = %s, email = %s, status = %s, address = %s,
                month = %s, year = %s, salary_per_day = %s, total_days = %s,
                medical = %s, absents = %s, net_salary = %s
                WHERE emp_code = %s
                """
                # Prepare data in the right order
                data = (
                    emp_data[1], emp_data[2], emp_data[3], 
                    int(emp_data[4]) if emp_data[4] else None, emp_data[5],
                    emp_data[6], emp_data[7], emp_data[8], emp_data[9], emp_data[10],
                    sal_data[0], sal_data[1], 
                    float(sal_data[2]) if sal_data[2] else None,
                    int(sal_data[3]) if sal_data[3] else None,
                    float(sal_data[4]) if sal_data[4] else None,
                    int(sal_data[5]) if sal_data[5] else None,
                    float(sal_data[6]) if sal_data[6] else None,
                    emp_data[0]  # Where clause
                )
                if execute_query(conn, query, data):
                    messagebox.showinfo("Success", "Employee data updated successfully!")
            else:
                # Insert new employee
                query = """
                INSERT INTO employee (
                    emp_code, designation, name, dob, age, experience,
                    gender, contact, email, status, address,
                    month, year, salary_per_day, total_days, medical, absents, net_salary
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                # Prepare data in the right order
                data = (
                    emp_data[0], emp_data[1], emp_data[2], emp_data[3], 
                    int(emp_data[4]) if emp_data[4] else None, emp_data[5],
                    emp_data[6], emp_data[7], emp_data[8], emp_data[9], emp_data[10],
                    sal_data[0], sal_data[1], 
                    float(sal_data[2]) if sal_data[2] else None,
                    int(sal_data[3]) if sal_data[3] else None,
                    float(sal_data[4]) if sal_data[4] else None,
                    int(sal_data[5]) if sal_data[5] else None,
                    float(sal_data[6]) if sal_data[6] else None
                )
                if execute_query(conn, query, data):
                    messagebox.showinfo("Success", "Employee data saved successfully!")
            
            conn.close()
    except Error as e:
        messagebox.showerror("Database Error", f"Failed to save employee data: {e}")

def generate_receipt():
    emp_data = []
    for entry in entries_left:
        if isinstance(entry, tk.Text):
            emp_data.append(entry.get("1.0", tk.END).strip())
        elif isinstance(entry, ttk.Combobox):
            emp_data.append(entry.get())
        else:
            emp_data.append(entry.get())

    sal_data = [e.get() for e in entries_right]

    receipt_win = tk.Toplevel(root)
    receipt_win.title("Salary Receipt")
    receipt_win.geometry("500x600")

    receipt_text = tk.Text(receipt_win, font=("Courier", 11), padx=20, pady=10)
    receipt_text.pack(expand=True, fill='both')

    receipt_text.insert(tk.END, "======= Employee Salary Receipt =======\n\n")
    receipt_text.insert(tk.END, f"Employee Code : {emp_data[0]}\n")
    receipt_text.insert(tk.END, f"Name          : {emp_data[2]}\n")
    receipt_text.insert(tk.END, f"Designation   : {emp_data[1]}\n")
    receipt_text.insert(tk.END, f"Contact       : {emp_data[7]}\n")
    receipt_text.insert(tk.END, f"Email         : {emp_data[8]}\n")
    receipt_text.insert(tk.END, f"Month         : {sal_data[0]}\n")
    receipt_text.insert(tk.END, f"Year          : {sal_data[1]}\n")
    receipt_text.insert(tk.END, f"Salary/Day    : {sal_data[2]}\n")
    receipt_text.insert(tk.END, f"Total Days    : {sal_data[3]}\n")
    receipt_text.insert(tk.END, f"Medical       : {sal_data[4]}\n")
    receipt_text.insert(tk.END, f"Absent Days   : {sal_data[5]}\n")
    receipt_text.insert(tk.END, f"Net Salary    : {sal_data[6]}\n")
    receipt_text.insert(tk.END, "\n=======================================\n")
    receipt_text.insert(tk.END, "         This is a system generated\n              salary receipt.\n")

    receipt_text.config(state='disabled')

    def print_file():
        content = receipt_text.get("1.0", tk.END)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".txt", mode="w", encoding="utf-8") as temp:
            temp.write(content)
            temp_path = temp.name
        os.startfile(temp_path, "print")  # Windows only

    tk.Button(receipt_win, text="Print Receipt", command=print_file, bg="green", fg="white").pack(pady=10)

def show_all_employees():
    try:
        conn = create_connection()
        if conn:
            query = "SELECT * FROM employee"
            employees = execute_read_query(conn, query)
            conn.close()
            
            if not employees:
                messagebox.showinfo("Info", "No employee data available.")
                return
            
            all_emp_win = tk.Toplevel(root)
            all_emp_win.title("All Employees")
            all_emp_win.geometry("1000x500")
            
            # Create treeview
            columns = [
                "Emp Code", "Designation", "Name", "DOB", "Age", "Experience",
                "Gender", "Contact", "Email", "Status", "Address",
                "Month", "Year", "Salary/Day", "Total Days", "Medical", "Absents", "Net Salary"
            ]
            
            tree = ttk.Treeview(all_emp_win)
            tree.pack(expand=True, fill="both")
            
            tree['columns'] = columns
            tree['show'] = 'headings'
            
            # Add vertical scrollbar
            vsb = ttk.Scrollbar(all_emp_win, orient="vertical", command=tree.yview)
            vsb.pack(side='right', fill='y')
            tree.configure(yscrollcommand=vsb.set)
            
            # Add horizontal scrollbar
            hsb = ttk.Scrollbar(all_emp_win, orient="horizontal", command=tree.xview)
            hsb.pack(side='bottom', fill='x')
            tree.configure(xscrollcommand=hsb.set)
            
            # Configure columns
            for i, col in enumerate(columns):
                tree.heading(i, text=col)
                tree.column(i, anchor="center", width=100)
            
            # Insert data
            for row in employees:
                tree.insert('', 'end', values=row)
    except Error as e:
        messagebox.showerror("Database Error", f"Failed to retrieve employee data: {e}")

def clear_all_employees():
    if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete ALL employee data?"):
        try:
            conn = create_connection()
            if conn:
                query = "DELETE FROM employee"
                if execute_query(conn, query):
                    messagebox.showinfo("Success", "All employee data has been deleted.")
                conn.close()
        except Error as e:
            messagebox.showerror("Database Error", f"Failed to delete employee data: {e}")

# Function to search for an employee
def search_employee():
    emp_code = tk.simpledialog.askstring("Search", "Enter Employee Code:")
    if not emp_code:
        return
        
    try:
        conn = create_connection()
        if conn:
            query = "SELECT * FROM employee WHERE emp_code = %s"
            result = execute_read_query(conn, query, (emp_code,))
            conn.close()
            
            if result:
                # Fill form with employee data
                employee = result[0]
                
                # Reset form first
                reset_fields()
                
                # Fill employee details (left frame)
                entries_left[0].insert(0, employee[0])  # emp_code
                entries_left[1].insert(0, employee[1])  # designation
                entries_left[2].insert(0, employee[2])  # name
                entries_left[3].insert(0, employee[3])  # dob
                entries_left[4].insert(0, str(employee[4]) if employee[4] else "")  # age
                entries_left[5].insert(0, employee[5])  # experience
                entries_left[6].set(employee[6])  # gender (combobox)
                entries_left[7].insert(0, employee[7])  # contact
                entries_left[8].insert(0, employee[8])  # email
                entries_left[9].insert(0, employee[9])  # status
                entries_left[10].insert("1.0", employee[10])  # address (text widget)
                
                # Fill salary details (right frame)
                entries_right[0].insert(0, employee[11])  # month
                entries_right[1].insert(0, employee[12])  # year
                entries_right[2].insert(0, str(employee[13]) if employee[13] else "")  # salary_per_day
                entries_right[3].insert(0, str(employee[14]) if employee[14] else "")  # total_days
                entries_right[4].insert(0, str(employee[15]) if employee[15] else "")  # medical
                entries_right[5].insert(0, str(employee[16]) if employee[16] else "")  # absents
                entry_salary.config(state='normal')
                entry_salary.insert(0, str(employee[17]) if employee[17] else "")  # net_salary
                entry_salary.config(state='readonly')
            else:
                messagebox.showinfo("Not Found", f"No employee found with code: {emp_code}")
    except Error as e:
        messagebox.showerror("Database Error", f"Failed to search employee data: {e}")

# Function to delete current employee
def delete_employee():
    emp_code = entries_left[0].get()
    if not emp_code:
        messagebox.showerror("Error", "No employee selected. Please search for an employee first.")
        return
        
    if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete employee {emp_code}?"):
        try:
            conn = create_connection()
            if conn:
                query = "DELETE FROM employee WHERE emp_code = %s"
                if execute_query(conn, query, (emp_code,)):
                    messagebox.showinfo("Success", f"Employee {emp_code} has been deleted.")
                    reset_fields()
                conn.close()
        except Error as e:
            messagebox.showerror("Database Error", f"Failed to delete employee: {e}")

# === Title ===
tk.Label(root, text="Employee Payroll Management System", font=("Helvetica", 24, "bold"), bg="black", fg="white").pack(fill="x")

# === Main Frame ===
main_frame = tk.Frame(root, bg="#f0f8ff", padx=20, pady=10)
main_frame.pack(fill="both", expand=True)
main_frame.columnconfigure(0, weight=1)
main_frame.columnconfigure(1, weight=1)

# === Left Section ===
left_frame = tk.LabelFrame(main_frame, text="Employee Details", font=("Arial", 16, "bold"), bg="#f9f9f9", padx=20, pady=20)
left_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

fields_left = [
    ("Employee Code", "Designation"),
    ("Name", "D.O.B"),
    ("Age", "Experience"),
    ("Gender", "Contact"),
    ("Email", "Status"),
    ("Address", "")
]

entries_left = []
for i, (label1, label2) in enumerate(fields_left):
    tk.Label(left_frame, text=label1, bg="#f9f9f9", font=("Arial", 12)).grid(row=i, column=0, sticky='w', pady=5)
    if label1 == "Gender":
        e1 = ttk.Combobox(left_frame, values=["Male", "Female", "Other"], width=23, state="readonly")
        e1.set("Male")
    elif label1 == "Address":
        e1 = tk.Text(left_frame, width=52, height=4)
        e1.grid(row=i, column=1, columnspan=3, pady=5)
        entries_left.append(e1)
        continue
    else:
        e1 = tk.Entry(left_frame, width=25)
    e1.grid(row=i, column=1, padx=10)

    if label2:
        tk.Label(left_frame, text=label2, bg="#f9f9f9", font=("Arial", 12)).grid(row=i, column=2, sticky='w')
        e2 = tk.Entry(left_frame, width=25)
        e2.grid(row=i, column=3, padx=10)
        entries_left.extend([e1, e2])
    else:
        entries_left.append(e1)

# === Right Section ===
right_frame = tk.LabelFrame(main_frame, text="Employee Salary Details", font=("Arial", 16, "bold"), bg="#e6ffe6", padx=20, pady=20)
right_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")

labels_right = ["Month", "Year", "Salary Per Day", "Total Days", "Medical", "Absents", "Net Salary"]
entries_right = []

for i, label in enumerate(labels_right):
    tk.Label(right_frame, text=label, bg="#e6ffe6", font=("Arial", 12)).grid(row=i, column=0, sticky='w', pady=5)
    e = tk.Entry(right_frame, width=30)
    e.grid(row=i, column=1, pady=5, padx=10)
    entries_right.append(e)

# === Buttons ===
btn_frame = tk.Frame(right_frame, bg="#e6ffe6")
btn_frame.grid(row=7, column=0, columnspan=2, pady=10)

btns = [
    ("Calculate", calculate_salary, "orange"),
    ("Save", save_details, "green"),
    ("Clear", reset_fields, "gray"),
    ("Search", search_employee, "blue"),
    ("Delete", delete_employee, "red"),
    ("Receipt", generate_receipt, "#007acc"),
    ("All Employees", show_all_employees, "purple"),
    ("Clear All", clear_all_employees, "#cc0000")
]

for i, (text, cmd, color) in enumerate(btns):
    tk.Button(btn_frame, text=text, command=cmd, bg=color, fg="white", width=12).grid(row=0, column=i, padx=5)

# === Salary Calculation Fields ===
entry_days = entries_right[3]
entry_rate = entries_right[2]
entry_salary = entries_right[6]
entry_salary.config(state='readonly')

all_entries = entries_left + entries_right

# === Footer ===
tk.Label(root, text="ProjectName: Employee Payroll Management System    |    Email Us: WebCode867@gmail.com", font=("Arial", 10), bg="black", fg="white").pack(fill="x", side="bottom")

# Initialize database when application starts
if initialize_database():
    messagebox.showinfo("Database", "Connected to MySQL database successfully")
else:
    messagebox.showerror("Database Error", "Failed to connect to MySQL database. Check your credentials.")

root.mainloop()