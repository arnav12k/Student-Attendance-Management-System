"""
main.py
Student Attendance Management System
GUI built with Tkinter, data stored in SQLite (via database.py)

Run this file to start the application:
    python main.py
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

import database as db


# ===========================================================================
# COLOR / STYLE CONSTANTS
# ===========================================================================

BG_COLOR = "#f0f2f5"
HEADER_COLOR = "#2c3e50"
ACCENT_COLOR = "#2980b9"
SUCCESS_COLOR = "#27ae60"
DANGER_COLOR = "#c0392b"
TEXT_COLOR = "#2c3e50"
WHITE = "#ffffff"

FONT_TITLE = ("Segoe UI", 20, "bold")
FONT_HEADING = ("Segoe UI", 14, "bold")
FONT_NORMAL = ("Segoe UI", 11)
FONT_BUTTON = ("Segoe UI", 11, "bold")


# ===========================================================================
# MAIN APPLICATION CLASS
# ===========================================================================

class AttendanceApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Student Attendance Management System")
        self.geometry("950x650")
        self.minsize(850, 600)
        self.configure(bg=BG_COLOR)

        db.initialize_database()

        self._build_header()
        self._build_nav()
        self._build_container()

        self.frames = {}
        for FrameClass in (
            DashboardFrame,
            AddStudentFrame,
            ViewStudentsFrame,
            MarkAttendanceFrame,
            AttendanceRecordsFrame,
            PercentageFrame,
        ):
            frame = FrameClass(self.container, self)
            self.frames[FrameClass.__name__] = frame
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)

        self.show_frame("DashboardFrame")

    # -----------------------------------------------------------------
    def _build_header(self):
        header = tk.Frame(self, bg=HEADER_COLOR, height=70)
        header.pack(side="top", fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="🎓 Student Attendance Management System",
            font=FONT_TITLE,
            bg=HEADER_COLOR,
            fg=WHITE,
            padx=20
        ).pack(side="left", pady=10)

        self.date_label = tk.Label(
            header,
            text=f"Today: {date.today().strftime('%d-%m-%Y')}",
            font=FONT_NORMAL,
            bg=HEADER_COLOR,
            fg="#bdc3c7",
            padx=20
        )
        self.date_label.pack(side="right", pady=10)

    def _build_nav(self):
        nav = tk.Frame(self, bg="#34495e", height=45)
        nav.pack(side="top", fill="x")
        nav.pack_propagate(False)

        nav_buttons = [
            ("Dashboard", "DashboardFrame"),
            ("Add Student", "AddStudentFrame"),
            ("View Students", "ViewStudentsFrame"),
            ("Mark Attendance", "MarkAttendanceFrame"),
            ("Attendance Records", "AttendanceRecordsFrame"),
            ("Attendance %", "PercentageFrame"),
        ]

        for text, frame_name in nav_buttons:
            btn = tk.Button(
                nav,
                text=text,
                font=("Segoe UI", 10, "bold"),
                bg="#34495e",
                fg=WHITE,
                activebackground=ACCENT_COLOR,
                activeforeground=WHITE,
                relief="flat",
                bd=0,
                cursor="hand2",
                command=lambda f=frame_name: self.show_frame(f)
            )
            btn.pack(side="left", fill="y", padx=2)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=ACCENT_COLOR))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg="#34495e"))

    def _build_container(self):
        self.container = tk.Frame(self, bg=BG_COLOR)
        self.container.pack(side="top", fill="both", expand=True)

    # -----------------------------------------------------------------
    def show_frame(self, name):
        frame = self.frames[name]
        if hasattr(frame, "on_show"):
            frame.on_show()
        frame.tkraise()


# ===========================================================================
# REUSABLE WIDGETS / HELPERS
# ===========================================================================

def make_label(parent, text, font=FONT_NORMAL, bg=BG_COLOR, fg=TEXT_COLOR, **kwargs):
    return tk.Label(parent, text=text, font=font, bg=bg, fg=fg, **kwargs)


def make_button(parent, text, command, bg=ACCENT_COLOR, fg=WHITE, width=18):
    btn = tk.Button(
        parent,
        text=text,
        command=command,
        font=FONT_BUTTON,
        bg=bg,
        fg=fg,
        activebackground=bg,
        activeforeground=fg,
        relief="flat",
        bd=0,
        width=width,
        height=2,
        cursor="hand2"
    )
    return btn


def make_treeview(parent, columns, headings, widths=None):
    """Create a styled ttk Treeview with a vertical scrollbar."""
    frame = tk.Frame(parent, bg=BG_COLOR)

    tree = ttk.Treeview(frame, columns=columns, show="headings", height=15)
    for i, col in enumerate(columns):
        tree.heading(col, text=headings[i])
        width = widths[i] if widths else 120
        tree.column(col, width=width, anchor="center")

    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)

    tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    return frame, tree


# ===========================================================================
# DASHBOARD FRAME
# ===========================================================================

class DashboardFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG_COLOR)
        self.controller = controller

        make_label(self, "Welcome to the Attendance System", font=FONT_TITLE).pack(pady=(40, 10))
        make_label(
            self,
            "Use the navigation bar above to manage students and attendance.",
            font=FONT_NORMAL
        ).pack(pady=(0, 30))

        self.stats_frame = tk.Frame(self, bg=BG_COLOR)
        self.stats_frame.pack(pady=10)

        self.card_total_students = self._make_card("Total Students", "0", ACCENT_COLOR)
        self.card_total_records = self._make_card("Attendance Records", "0", SUCCESS_COLOR)
        self.card_avg_percentage = self._make_card("Average Attendance %", "0%", "#8e44ad")

        self.card_total_students.grid(row=0, column=0, padx=15)
        self.card_total_records.grid(row=0, column=1, padx=15)
        self.card_avg_percentage.grid(row=0, column=2, padx=15)

        quick_frame = tk.Frame(self, bg=BG_COLOR)
        quick_frame.pack(pady=50)

        make_button(quick_frame, "+ Add Student", lambda: controller.show_frame("AddStudentFrame")).grid(row=0, column=0, padx=10)
        make_button(quick_frame, "Mark Attendance", lambda: controller.show_frame("MarkAttendanceFrame"), bg=SUCCESS_COLOR).grid(row=0, column=1, padx=10)
        make_button(quick_frame, "View Records", lambda: controller.show_frame("AttendanceRecordsFrame"), bg="#8e44ad").grid(row=0, column=2, padx=10)

    def _make_card(self, title, value, color):
        card = tk.Frame(self.stats_frame, bg=color, width=220, height=110)
        card.grid_propagate(False)
        tk.Label(card, text=value, font=("Segoe UI", 22, "bold"), bg=color, fg=WHITE).pack(pady=(20, 0))
        tk.Label(card, text=title, font=("Segoe UI", 10), bg=color, fg=WHITE).pack()
        card.value_label = card.winfo_children()[0]
        return card

    def on_show(self):
        students = db.get_all_students()
        total_students = len(students)

        all_records = db.get_attendance_records()
        total_records = len(all_records)

        percentages = db.calculate_all_percentages()
        if percentages:
            avg = sum(p[7] for p in percentages) / len(percentages)
        else:
            avg = 0.0

        self.card_total_students.value_label.config(text=str(total_students))
        self.card_total_records.value_label.config(text=str(total_records))
        self.card_avg_percentage.value_label.config(text=f"{avg:.1f}%")


# ===========================================================================
# ADD STUDENT FRAME
# ===========================================================================

class AddStudentFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG_COLOR)
        self.controller = controller

        make_label(self, "Add New Student", font=FONT_HEADING).pack(pady=(30, 20))

        form = tk.Frame(self, bg=BG_COLOR)
        form.pack(pady=10)

        make_label(form, "Full Name:").grid(row=0, column=0, sticky="e", padx=10, pady=12)
        self.name_entry = tk.Entry(form, font=FONT_NORMAL, width=30)
        self.name_entry.grid(row=0, column=1, pady=12)

        make_label(form, "Roll Number:").grid(row=1, column=0, sticky="e", padx=10, pady=12)
        self.roll_entry = tk.Entry(form, font=FONT_NORMAL, width=30)
        self.roll_entry.grid(row=1, column=1, pady=12)

        make_label(form, "Class / Section:").grid(row=2, column=0, sticky="e", padx=10, pady=12)
        self.class_entry = tk.Entry(form, font=FONT_NORMAL, width=30)
        self.class_entry.grid(row=2, column=1, pady=12)

        make_button(self, "Add Student", self.handle_add, bg=SUCCESS_COLOR).pack(pady=30)

        self.status_label = make_label(self, "", font=FONT_NORMAL)
        self.status_label.pack()

    def handle_add(self):
        name = self.name_entry.get().strip()
        roll_no = self.roll_entry.get().strip()
        student_class = self.class_entry.get().strip()

        if not name or not roll_no or not student_class:
            messagebox.showerror("Missing Information", "Please fill in all fields.")
            return

        success, message = db.add_student(name, roll_no, student_class)

        if success:
            messagebox.showinfo("Success", message)
            self.name_entry.delete(0, tk.END)
            self.roll_entry.delete(0, tk.END)
            self.class_entry.delete(0, tk.END)
            self.name_entry.focus()
        else:
            messagebox.showerror("Error", message)

    def on_show(self):
        self.name_entry.focus()


# ===========================================================================
# VIEW STUDENTS FRAME
# ===========================================================================

class ViewStudentsFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG_COLOR)
        self.controller = controller

        top_bar = tk.Frame(self, bg=BG_COLOR)
        top_bar.pack(fill="x", padx=30, pady=(20, 10))

        make_label(top_bar, "All Students", font=FONT_HEADING).pack(side="left")
        make_button(top_bar, "🔄 Refresh", self.load_students, bg=ACCENT_COLOR, width=12).pack(side="right")
        make_button(top_bar, "🗑 Delete Selected", self.delete_selected, bg=DANGER_COLOR, width=16).pack(side="right", padx=10)

        tree_container = tk.Frame(self, bg=BG_COLOR)
        tree_container.pack(fill="both", expand=True, padx=30, pady=10)

        columns = ("id", "name", "roll_no", "class")
        headings = ("ID", "Name", "Roll No.", "Class")
        widths = (60, 280, 150, 150)

        tree_frame, self.tree = make_treeview(tree_container, columns, headings, widths)
        tree_frame.pack(fill="both", expand=True)

    def load_students(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        students = db.get_all_students()
        for student in students:
            self.tree.insert("", tk.END, values=student)

        if not students:
            messagebox.showinfo("No Data", "No students found. Add a student first.")

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a student to delete.")
            return

        item = self.tree.item(selected[0])
        student_id, name = item["values"][0], item["values"][1]

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Delete student '{name}' and all their attendance records?"
        )
        if confirm:
            db.delete_student(student_id)
            messagebox.showinfo("Deleted", f"Student '{name}' deleted.")
            self.load_students()

    def on_show(self):
        self.load_students()


# ===========================================================================
# MARK ATTENDANCE FRAME
# ===========================================================================

class MarkAttendanceFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG_COLOR)
        self.controller = controller
        self.student_map = {}  # display string -> student_id

        make_label(self, "Mark Attendance", font=FONT_HEADING).pack(pady=(30, 20))

        form = tk.Frame(self, bg=BG_COLOR)
        form.pack(pady=10)

        make_label(form, "Select Student:").grid(row=0, column=0, sticky="e", padx=10, pady=12)
        self.student_combo = ttk.Combobox(form, font=FONT_NORMAL, width=40, state="readonly")
        self.student_combo.grid(row=0, column=1, pady=12)

        make_label(form, "Date (YYYY-MM-DD):").grid(row=1, column=0, sticky="e", padx=10, pady=12)
        self.date_entry = tk.Entry(form, font=FONT_NORMAL, width=42)
        self.date_entry.insert(0, date.today().isoformat())
        self.date_entry.grid(row=1, column=1, pady=12)

        btn_frame = tk.Frame(self, bg=BG_COLOR)
        btn_frame.pack(pady=30)

        make_button(btn_frame, "✓ Mark Present", lambda: self.handle_mark("Present"), bg=SUCCESS_COLOR).grid(row=0, column=0, padx=15)
        make_button(btn_frame, "✗ Mark Absent", lambda: self.handle_mark("Absent"), bg=DANGER_COLOR).grid(row=0, column=1, padx=15)

        self.status_label = make_label(self, "", font=FONT_NORMAL)
        self.status_label.pack(pady=10)

    def refresh_students(self):
        students = db.get_all_students()
        self.student_map = {}
        display_list = []

        for student_id, name, roll_no, student_class in students:
            display = f"{name} (Roll No: {roll_no}, {student_class})"
            self.student_map[display] = student_id
            display_list.append(display)

        self.student_combo["values"] = display_list
        if display_list:
            self.student_combo.current(0)
        else:
            self.student_combo.set("")

    def handle_mark(self, status):
        selected = self.student_combo.get()
        attendance_date = self.date_entry.get().strip()

        if not selected:
            messagebox.showerror("No Student", "Please add a student first, then select one.")
            return

        if not attendance_date:
            messagebox.showerror("Missing Date", "Please enter a date.")
            return

        try:
            date.fromisoformat(attendance_date)
        except ValueError:
            messagebox.showerror("Invalid Date", "Date must be in YYYY-MM-DD format.")
            return

        student_id = self.student_map[selected]
        success, message = db.mark_attendance(student_id, status, attendance_date)

        if success:
            color = SUCCESS_COLOR if status == "Present" else DANGER_COLOR
            self.status_label.config(text=f"{selected.split(' (')[0]} marked as {status} on {attendance_date}.", fg=color)
        else:
            messagebox.showerror("Error", message)

    def on_show(self):
        self.refresh_students()
        self.status_label.config(text="")


# ===========================================================================
# ATTENDANCE RECORDS FRAME
# ===========================================================================

class AttendanceRecordsFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG_COLOR)
        self.controller = controller
        self.student_map = {}

        top_bar = tk.Frame(self, bg=BG_COLOR)
        top_bar.pack(fill="x", padx=30, pady=(20, 10))

        make_label(top_bar, "Attendance Records", font=FONT_HEADING).pack(side="left")

        filter_frame = tk.Frame(self, bg=BG_COLOR)
        filter_frame.pack(fill="x", padx=30, pady=5)

        make_label(filter_frame, "Filter by Student:").pack(side="left", padx=(0, 10))
        self.student_combo = ttk.Combobox(filter_frame, font=FONT_NORMAL, width=35, state="readonly")
        self.student_combo.pack(side="left", padx=(0, 10))

        make_button(filter_frame, "Apply Filter", self.load_records, bg=ACCENT_COLOR, width=14).pack(side="left", padx=5)
        make_button(filter_frame, "Show All", self.load_all_records, bg="#7f8c8d", width=12).pack(side="left", padx=5)

        tree_container = tk.Frame(self, bg=BG_COLOR)
        tree_container.pack(fill="both", expand=True, padx=30, pady=10)

        columns = ("id", "name", "roll_no", "class", "date", "status")
        headings = ("ID", "Name", "Roll No.", "Class", "Date", "Status")
        widths = (50, 200, 100, 100, 120, 100)

        tree_frame, self.tree = make_treeview(tree_container, columns, headings, widths)
        tree_frame.pack(fill="both", expand=True)

    def refresh_student_filter(self):
        students = db.get_all_students()
        self.student_map = {}
        display_list = ["All Students"]

        for student_id, name, roll_no, student_class in students:
            display = f"{name} (Roll No: {roll_no})"
            self.student_map[display] = student_id
            display_list.append(display)

        self.student_combo["values"] = display_list
        self.student_combo.current(0)

    def load_all_records(self):
        self.student_combo.current(0)
        self._populate(db.get_attendance_records())

    def load_records(self):
        selected = self.student_combo.get()
        if selected == "All Students" or not selected:
            self._populate(db.get_attendance_records())
        else:
            student_id = self.student_map[selected]
            self._populate(db.get_attendance_records(student_id))

    def _populate(self, records):
        for row in self.tree.get_children():
            self.tree.delete(row)

        for record in records:
            self.tree.insert("", tk.END, values=record)

        if not records:
            messagebox.showinfo("No Data", "No attendance records found.")

    def on_show(self):
        self.refresh_student_filter()
        self.load_all_records()


# ===========================================================================
# ATTENDANCE PERCENTAGE FRAME
# ===========================================================================

class PercentageFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG_COLOR)
        self.controller = controller

        top_bar = tk.Frame(self, bg=BG_COLOR)
        top_bar.pack(fill="x", padx=30, pady=(20, 10))

        make_label(top_bar, "Attendance Percentage Report", font=FONT_HEADING).pack(side="left")
        make_button(top_bar, "🔄 Refresh", self.load_percentages, bg=ACCENT_COLOR, width=12).pack(side="right")

        tree_container = tk.Frame(self, bg=BG_COLOR)
        tree_container.pack(fill="both", expand=True, padx=30, pady=10)

        columns = ("id", "name", "roll_no", "class", "total", "present", "absent", "percentage")
        headings = ("ID", "Name", "Roll No.", "Class", "Total Days", "Present", "Absent", "Percentage")
        widths = (40, 180, 100, 100, 90, 80, 80, 100)

        tree_frame, self.tree = make_treeview(tree_container, columns, headings, widths)
        tree_frame.pack(fill="both", expand=True)

        self.tree.tag_configure("low", foreground=DANGER_COLOR)
        self.tree.tag_configure("good", foreground=SUCCESS_COLOR)

    def load_percentages(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        results = db.calculate_all_percentages()

        for record in results:
            percentage = record[7]
            tag = "low" if percentage < 75 else "good"
            display_record = list(record)
            display_record[7] = f"{percentage}%"
            self.tree.insert("", tk.END, values=display_record, tags=(tag,))

        if not results:
            messagebox.showinfo("No Data", "No students found. Add students first.")

    def on_show(self):
        self.load_percentages()


# ===========================================================================
# ENTRY POINT
# ===========================================================================

if __name__ == "__main__":
    app = AttendanceApp()
    app.mainloop()