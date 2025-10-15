import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, timedelta
from db import connect_db
import re
import csv

# ===================== LOGIN WINDOW =====================
def login_window():
    login = tk.Tk()
    login.title("Login - Gym Management System")
    login.geometry("300x200")

    tk.Label(login, text="Username").pack(pady=5)
    username = tk.Entry(login)
    username.pack(pady=5)

    tk.Label(login, text="Password").pack(pady=5)
    password = tk.Entry(login, show="*")
    password.pack(pady=5)

    def check_login():
        if username.get() == "admin" and password.get() == "1234":
            login.destroy()
            main_window()
        else:
            messagebox.showerror("Login Failed", "Invalid username or password")

    tk.Button(login, text="Login", command=check_login, bg="green", fg="white").pack(pady=10)
    login.mainloop()


# ===================== MAIN APP =====================
def main_window():
    root = tk.Tk()
    root.title("Gym Management System")
    root.geometry("1000x600")

    # ================== VARIABLES ===================
    name_var = tk.StringVar()
    age_var = tk.StringVar()
    gender_var = tk.StringVar(value="Male")
    contact_var = tk.StringVar()
    email_var = tk.StringVar()
    plan_var = tk.StringVar(value="Monthly")
    search_var = tk.StringVar()

    # ================== VALIDATION ==================
    def validate_input():
        if not name_var.get().strip() or not age_var.get().strip() or not contact_var.get().strip():
            messagebox.showwarning("Input Error", "All fields are required")
            return False
        if not age_var.get().isdigit() or int(age_var.get()) <= 0:
            messagebox.showwarning("Input Error", "Age must be a positive number")
            return False
        if not re.match(r"^\d{10}$", contact_var.get()):
            messagebox.showwarning("Input Error", "Contact must be 10 digits")
            return False
        if email_var.get() and not re.match(r"[^@]+@[^@]+\.[^@]+", email_var.get()):
            messagebox.showwarning("Input Error", "Invalid email format")
            return False
        return True

    # ================== FUNCTIONS ===================
    def calculate_expiry(plan):
        if plan == "Monthly":
            return date.today() + timedelta(days=30)
        elif plan == "Quarterly":
            return date.today() + timedelta(days=90)
        else:
            return date.today() + timedelta(days=365)

    def add_member():
        if not validate_input():
            return
        con = connect_db()
        cursor = con.cursor()
        join_date = date.today()
        expiry_date = calculate_expiry(plan_var.get())
        query = """INSERT INTO members(name, age, gender, contact, email, join_date, expiry_date, plan)
                   VALUES(%s,%s,%s,%s,%s,%s,%s,%s)"""
        cursor.execute(query, (name_var.get(), age_var.get(), gender_var.get(),
                               contact_var.get(), email_var.get(), join_date, expiry_date, plan_var.get()))
        con.commit()
        con.close()
        messagebox.showinfo("Success", "Member added successfully!")
        clear_fields()
        load_members()
        update_dashboard()

    def load_members():
        for row in tree.get_children():
            tree.delete(row)
        con = connect_db()
        cursor = con.cursor()
        cursor.execute("SELECT * FROM members")
        rows = cursor.fetchall()
        for row in rows:
            tree.insert("", tk.END, values=row)
        con.close()

    def delete_member():
        selected = tree.focus()
        if not selected:
            messagebox.showwarning("Select Record", "Please select a member to delete")
            return
        data = tree.item(selected)["values"]
        member_id = data[0]
        con = connect_db()
        cursor = con.cursor()
        cursor.execute("DELETE FROM members WHERE id=%s", (member_id,))
        con.commit()
        con.close()
        messagebox.showinfo("Deleted", "Member deleted successfully")
        load_members()
        update_dashboard()

    def clear_fields():
        name_var.set("")
        age_var.set("")
        gender_var.set("Male")
        contact_var.set("")
        email_var.set("")
        plan_var.set("Monthly")

    def search_member():
        search_term = search_var.get().strip()
        for row in tree.get_children():
            tree.delete(row)
        con = connect_db()
        cursor = con.cursor()
        cursor.execute("SELECT * FROM members WHERE name LIKE %s OR contact LIKE %s OR plan LIKE %s",
                       (f"%{search_term}%", f"%{search_term}%", f"%{search_term}%"))
        rows = cursor.fetchall()
        for row in rows:
            tree.insert("", tk.END, values=row)
        con.close()

    def update_member():
        selected = tree.focus()
        if not selected:
            messagebox.showwarning("Select Record", "Please select a member to update")
            return
        data = tree.item(selected)["values"]
        member_id = data[0]
        if not validate_input():
            return
        con = connect_db()
        cursor = con.cursor()
        expiry_date = calculate_expiry(plan_var.get())
        cursor.execute("""UPDATE members SET name=%s, age=%s, gender=%s, contact=%s, 
                          email=%s, plan=%s, expiry_date=%s WHERE id=%s""",
                       (name_var.get(), age_var.get(), gender_var.get(),
                        contact_var.get(), email_var.get(), plan_var.get(), expiry_date, member_id))
        con.commit()
        con.close()
        messagebox.showinfo("Updated", "Member updated successfully")
        load_members()
        update_dashboard()

    def on_row_select(event):
        selected = tree.focus()
        if not selected:
            return
        data = tree.item(selected)["values"]
        name_var.set(data[1])
        age_var.set(data[2])
        gender_var.set(data[3])
        contact_var.set(data[4])
        email_var.set(data[5])
        plan_var.set(data[7])

    def export_to_csv():
        con = connect_db()
        cursor = con.cursor()
        cursor.execute("SELECT * FROM members")
        rows = cursor.fetchall()
        with open("members.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Name", "Age", "Gender", "Contact", "Email", "Join Date", "Expiry Date", "Plan"])
            writer.writerows(rows)
        con.close()
        messagebox.showinfo("Export", "Data exported to members.csv successfully!")

    def update_dashboard():
        con = connect_db()
        cursor = con.cursor()

        cursor.execute("SELECT COUNT(*) FROM members")
        total = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM members WHERE plan='Monthly'")
        monthly = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM members WHERE plan='Quarterly'")
        quarterly = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM members WHERE plan='Yearly'")
        yearly = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM members WHERE expiry_date < CURDATE()")
        expired = cursor.fetchone()[0]

        con.close()

        total_label.config(text=f"Total Members: {total}")
        monthly_label.config(text=f"Monthly: {monthly}")
        quarterly_label.config(text=f"Quarterly: {quarterly}")
        yearly_label.config(text=f"Yearly: {yearly}")
        expired_label.config(text=f"Expired: {expired}")


    # ================== DASHBOARD ===================
    dashboard = tk.Frame(root, bg="#e6e6e6")
    dashboard.pack(fill="x", padx=10, pady=5)

    total_label = tk.Label(dashboard, text="Total Members: 0", bg="#e6e6e6", font=("Arial", 12, "bold"))
    monthly_label = tk.Label(dashboard, text="Monthly: 0", bg="#e6e6e6", font=("Arial", 12))
    quarterly_label = tk.Label(dashboard, text="Quarterly: 0", bg="#e6e6e6", font=("Arial", 12))
    yearly_label = tk.Label(dashboard, text="Yearly: 0", bg="#e6e6e6", font=("Arial", 12))
    expired_label = tk.Label(dashboard, text="Expired: 0", bg="#e6e6e6", font=("Arial", 12, "bold"), fg="red")

    total_label.pack(side="left", padx=20)
    monthly_label.pack(side="left", padx=20)
    quarterly_label.pack(side="left", padx=20)
    yearly_label.pack(side="left", padx=20)
    expired_label.pack(side="left", padx=20)


    # ================== SEARCH BAR ===================
    search_frame = tk.Frame(root)
    search_frame.pack(fill="x", padx=10, pady=5)
    tk.Entry(search_frame, textvariable=search_var, width=30).pack(side="left", padx=5)
    tk.Button(search_frame, text="Search", command=search_member, bg="lightblue").pack(side="left")
    tk.Button(search_frame, text="Show All", command=load_members, bg="lightgray").pack(side="left", padx=5)
    tk.Button(search_frame, text="Export CSV", command=export_to_csv, bg="orange").pack(side="right")

    # ================== FORM ===================
    form = tk.LabelFrame(root, text="Add / Edit Member", padx=10, pady=10)
    form.pack(fill="x", padx=10, pady=5)

    labels = ["Name", "Age", "Gender", "Contact", "Email", "Plan"]
    vars_ = [name_var, age_var, gender_var, contact_var, email_var, plan_var]

    for i, text in enumerate(labels):
        tk.Label(form, text=text + ":").grid(row=i // 3, column=(i % 3) * 2)
        if text == "Gender":
            ttk.Combobox(form, textvariable=vars_[i], values=["Male", "Female"], width=18).grid(row=i // 3, column=(i % 3) * 2 + 1, padx=5)
        elif text == "Plan":
            ttk.Combobox(form, textvariable=vars_[i], values=["Monthly", "Quarterly", "Yearly"], width=18).grid(row=i // 3, column=(i % 3) * 2 + 1, padx=5)
        else:
            tk.Entry(form, textvariable=vars_[i], width=20).grid(row=i // 3, column=(i % 3) * 2 + 1, padx=5)

    tk.Button(form, text="Add", command=add_member, bg="green", fg="white", width=12).grid(row=2, column=0, pady=10)
    tk.Button(form, text="Update", command=update_member, bg="blue", fg="white", width=12).grid(row=2, column=1)
    tk.Button(form, text="Delete", command=delete_member, bg="red", fg="white", width=12).grid(row=2, column=2)
    tk.Button(form, text="Clear", command=clear_fields, bg="gray", fg="white", width=12).grid(row=2, column=3)

    # ================== TREEVIEW ===================
    tree_frame = tk.Frame(root)
    tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
    columns = ("ID", "Name", "Age", "Gender", "Contact", "Email", "Join Date", "Expiry Date", "Plan")
    tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=110)
    tree.pack(fill="both", expand=True, side="left")

    scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    tree.configure(yscroll=scrollbar.set)
    scrollbar.pack(side="right", fill="y")

    tree.bind("<<TreeviewSelect>>", on_row_select)

    load_members()
    update_dashboard()
    root.mainloop()


# ========== Run App ==========
login_window()
