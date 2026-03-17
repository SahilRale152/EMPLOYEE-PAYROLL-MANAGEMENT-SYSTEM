import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import mysql.connector
import subprocess

# --- Database Connection (Change your credentials here) ---
def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",  # 🔁 Replace with your actual MySQL password
        database="payroll_system"
    )

# --- Main Login Window ---
class LoginApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Login | Employee Payroll")
        self.root.geometry("500x400")
        self.root.resizable(False, False)

        # --- Gradient Background ---
        self.bg_canvas = tk.Canvas(root, width=500, height=400)
        self.bg_canvas.pack(fill="both", expand=True)
        self.gradient()

        # --- Frame ---
        self.frame = tk.Frame(self.bg_canvas, bg="white", bd=0)
        self.frame.place(relx=0.5, rely=0.5, anchor="center", width=350, height=300)

        # --- Icons (Optional) ---
        try:
            self.user_icon = ImageTk.PhotoImage(Image.open("icons/user.png").resize((20, 20)))
            self.pass_icon = ImageTk.PhotoImage(Image.open("icons/lock.png").resize((20, 20)))
        except:
            self.user_icon = self.pass_icon = None

        # --- Username ---
        tk.Label(self.frame, text="Username", bg="white", fg="black", font=("Arial", 10)).place(x=40, y=30)
        self.username = tk.Entry(self.frame, bd=2, relief="flat", highlightthickness=1, highlightbackground="lightgray")
        self.username.place(x=40, y=55, width=250, height=30)

        # --- Password ---
        tk.Label(self.frame, text="Password", bg="white", fg="black", font=("Arial", 10)).place(x=40, y=100)
        self.password = tk.Entry(self.frame, show="*", bd=2, relief="flat", highlightthickness=1, highlightbackground="lightgray")
        self.password.place(x=40, y=125, width=250, height=30)

        # --- Login Button ---
        self.login_btn = tk.Button(self.frame, text="Login", command=self.login, bg="#007BFF", fg="white",
                                   font=("Arial", 12), relief="flat", cursor="hand2")
        self.login_btn.place(x=110, y=180, width=120, height=35)

    def gradient(self):
        for i in range(0, 400):
            color = "#%02x%02x%02x" % (70 - i // 20, 130 + i // 10, 180 + i // 10)
            self.bg_canvas.create_line(0, i, 500, i, fill=color)

    def login(self):
        user = self.username.get()
        pw = self.password.get()

        if user == "" or pw == "":
            messagebox.showerror("Error", "Please fill all fields", parent=self.root)
            return

        try:
            conn = connect_db()
            cur = conn.cursor()
            cur.execute("SELECT * FROM users WHERE username=%s AND password=%s", (user, pw))
            result = cur.fetchone()
            conn.close()

            if result:
                messagebox.showinfo("Success", f"Welcome {user}", parent=self.root)
                self.root.destroy()
                subprocess.Popen(["python", "emp.py"])  # Launch your existing app
            else:
                messagebox.showerror("Error", "Invalid username or password", parent=self.root)

        except Exception as e:
            messagebox.showerror("Error", f"Database error:\n{str(e)}", parent=self.root)

# --- Run App ---
if __name__ == "__main__":
    root = tk.Tk()
    app = LoginApp(root)
    root.mainloop()
