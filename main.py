import json
import os
import tkinter as tk
from tkinter import ttk, messagebox

# =========================
# Student Model
# =========================
class Student:
    def __init__(self, student_id, name, grade):
        self.student_id = student_id
        self.name = name
        self.grade = grade

    def to_dict(self):
        return {
            "student_id": self.student_id,
            "name": self.name,
            "grade": self.grade
        }


# =========================
# Student Manager (Logic + File I/O)
# =========================
class StudentManager:
    def __init__(self, filename="students.json"):
        self.filename = filename
        self.students = []
        self.load_students()

    def load_students(self):
        if os.path.exists(self.filename):
            with open(self.filename, "r") as file:
                try:
                    data = json.load(file)
                    self.students = [Student(**s) for s in data]
                except json.JSONDecodeError:
                    self.students = []

    def save_students(self):
        with open(self.filename, "w") as file:
            json.dump([s.to_dict() for s in self.students], file, indent=4)

    def generate_id(self):
        if not self.students:
            return "01"
        last_id = max(int(s.student_id) for s in self.students)
        return f"{last_id + 1:02d}"

    def add_student(self, name, grade):
        student_id = self.generate_id()
        self.students.append(Student(student_id, name, grade))
        self.save_students()
        return student_id

    def update_student(self, student_id, name, grade):
        for s in self.students:
            if s.student_id == student_id:
                s.name = name
                s.grade = grade
                self.save_students()
                return True
        return False

    def delete_student(self, student_id):
        for s in self.students:
            if s.student_id == student_id:
                self.students.remove(s)
                self.save_students()
                return True
        return False


# =========================
# GUI Application
# =========================
class StudentApp:
    def __init__(self, root):
        self.manager = StudentManager()
        self.root = root
        self.root.title("Student Management System")
        self.root.geometry("700x480")
        self.root.configure(bg="#f4f6f8")

        # Title
        tk.Label(
            root,
            text="Student Management System",
            font=("Arial", 18, "bold"),
            bg="#f4f6f8",
            fg="#2c3e50"
        ).pack(pady=10)

        # Input Frame
        input_frame = tk.Frame(root, bg="#ecf0f1", padx=10, pady=10)
        input_frame.pack(fill="x", padx=20)

        tk.Label(input_frame, text="Student ID", bg="#ecf0f1").grid(row=0, column=0)
        tk.Label(input_frame, text="Name", bg="#ecf0f1").grid(row=0, column=1)
        tk.Label(input_frame, text="Grade", bg="#ecf0f1").grid(row=0, column=2)

        self.id_entry = tk.Entry(input_frame, state="readonly")
        self.name_entry = tk.Entry(input_frame)
        self.grade_entry = tk.Entry(input_frame)

        self.id_entry.grid(row=1, column=0, padx=5)
        self.name_entry.grid(row=1, column=1, padx=5)
        self.grade_entry.grid(row=1, column=2, padx=5)

        # Button Frame
        btn_frame = tk.Frame(root, bg="#f4f6f8")
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Add Student", width=15,
                  bg="#27ae60", fg="white",
                  command=self.add_student).grid(row=0, column=0, padx=5)

        tk.Button(btn_frame, text="Update Student", width=15,
                  bg="#2980b9", fg="white",
                  command=self.update_student).grid(row=0, column=1, padx=5)

        tk.Button(btn_frame, text="Delete Student", width=15,
                  bg="#c0392b", fg="white",
                  command=self.delete_student).grid(row=0, column=2, padx=5)

        # Table
        table_frame = tk.Frame(root)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.tree = ttk.Treeview(
            table_frame,
            columns=("ID", "Name", "Grade"),
            show="headings"
        )
        self.tree.heading("ID", text="ID")
        self.tree.heading("Name", text="Name")
        self.tree.heading("Grade", text="Grade")

        self.tree.column("ID", width=120)
        self.tree.column("Name", width=300)
        self.tree.column("Grade", width=120)

        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.load_selected)

        self.refresh_table()

    # -------------------------
    # Helper Functions
    # -------------------------
    def refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for s in self.manager.students:
            self.tree.insert("", "end", values=(s.student_id, s.name, s.grade))

    def clear_inputs(self):
        self.id_entry.configure(state="normal")
        self.id_entry.delete(0, tk.END)
        self.id_entry.configure(state="readonly")
        self.name_entry.delete(0, tk.END)
        self.grade_entry.delete(0, tk.END)

    def load_selected(self, event):
        selected = self.tree.selection()
        if not selected:
            return

        values = self.tree.item(selected[0], "values")

        self.id_entry.configure(state="normal")
        self.id_entry.delete(0, tk.END)
        self.id_entry.insert(0, values[0])
        self.id_entry.configure(state="readonly")

        self.name_entry.delete(0, tk.END)
        self.name_entry.insert(0, values[1])

        self.grade_entry.delete(0, tk.END)
        self.grade_entry.insert(0, values[2])

    # -------------------------
    # Button Actions
    # -------------------------
    def add_student(self):
        name = self.name_entry.get()
        grade = self.grade_entry.get()

        if not name or not grade:
            messagebox.showerror("Error", "Name and Grade are required")
            return

        new_id = self.manager.add_student(name, grade)
        messagebox.showinfo("Success", f"Student added with ID {new_id}")
        self.refresh_table()
        self.clear_inputs()

    def update_student(self):
        student_id = self.id_entry.get()
        name = self.name_entry.get()
        grade = self.grade_entry.get()

        if not student_id:
            messagebox.showerror("Error", "Select a student first")
            return

        if self.manager.update_student(student_id, name, grade):
            messagebox.showinfo("Success", "Student updated successfully")
            self.refresh_table()
            self.clear_inputs()
        else:
            messagebox.showerror("Error", "Student not found")

    def delete_student(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select a student first")
            return

        student_id = self.tree.item(selected[0], "values")[0]
        confirm = messagebox.askyesno("Confirm", "Delete selected student?")
        if confirm:
            self.manager.delete_student(student_id)
            self.refresh_table()
            self.clear_inputs()


# =========================
# Run Application
# =========================
if __name__ == "__main__":
    root = tk.Tk()
    app = StudentApp(root)
    root.mainloop()
