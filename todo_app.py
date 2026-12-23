import json
import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime
from pathlib import Path

DATA_FILE = Path(__file__).with_name("tasks.json")


class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("TaskFlow | To-Do List")
        self.root.geometry("940x650")
        self.root.minsize(780, 540)
        self.root.configure(bg="#f3f6fb")
        self.tasks = self.load_tasks()
        self.filter_value = tk.StringVar(value="All")
        self.search_value = tk.StringVar()
        self.build_ui()
        self.refresh_tasks()

    def load_tasks(self):
        if DATA_FILE.exists():
            try:
                return json.loads(DATA_FILE.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                messagebox.showwarning("Data warning", "Could not read tasks.json. Starting with an empty list.")
        return []

    def save_tasks(self):
        DATA_FILE.write_text(json.dumps(self.tasks, indent=2), encoding="utf-8")

    def build_ui(self):
        header = tk.Frame(self.root, bg="#172554", padx=28, pady=22)
        header.pack(fill="x")
        tk.Label(header, text="TASKFLOW", font=("Segoe UI", 11, "bold"),
                 fg="#93c5fd", bg="#172554").pack(anchor="w")
        tk.Label(header, text="Plan your day. Get things done.", font=("Segoe UI", 23, "bold"),
                 fg="white", bg="#172554").pack(anchor="w", pady=(5, 0))
        tk.Label(header, text="A simple task manager built with Python and Tkinter",
                 font=("Segoe UI", 10), fg="#cbd5e1", bg="#172554").pack(anchor="w", pady=(4, 0))

        body = tk.Frame(self.root, bg="#f3f6fb", padx=28, pady=20)
        body.pack(fill="both", expand=True)

        form = tk.LabelFrame(body, text="  Add a new task  ", font=("Segoe UI", 10, "bold"),
                             bg="white", fg="#334155", padx=14, pady=12)
        form.pack(fill="x")
        self.task_entry = ttk.Entry(form, font=("Segoe UI", 11))
        self.task_entry.pack(side="left", fill="x", expand=True, ipady=7, padx=(0, 10))
        self.task_entry.bind("<Return>", lambda _event: self.add_task())
        ttk.Button(form, text="＋ Add task", command=self.add_task).pack(side="left", ipady=4)

        toolbar = tk.Frame(body, bg="#f3f6fb")
        toolbar.pack(fill="x", pady=(16, 10))
        tk.Label(toolbar, text="YOUR TASKS", font=("Segoe UI", 11, "bold"),
                 bg="#f3f6fb", fg="#334155").pack(side="left")
        self.search_entry = ttk.Entry(toolbar, textvariable=self.search_value, width=24)
        self.search_entry.pack(side="right", ipady=5)
        self.search_entry.bind("<KeyRelease>", lambda _event: self.refresh_tasks())
        tk.Label(toolbar, text="Search  ", bg="#f3f6fb", fg="#64748b").pack(side="right")

        filters = tk.Frame(body, bg="#f3f6fb")
        filters.pack(fill="x", pady=(0, 10))
        for label in ("All", "Pending", "Completed"):
            ttk.Radiobutton(filters, text=label, value=label, variable=self.filter_value,
                            command=self.refresh_tasks).pack(side="left", padx=(0, 12))

        table_frame = tk.Frame(body, bg="white", highlightbackground="#dbe3ef", highlightthickness=1)
        table_frame.pack(fill="both", expand=True)
        columns = ("task", "status", "created")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        self.tree.heading("task", text="TASK")
        self.tree.heading("status", text="STATUS")
        self.tree.heading("created", text="CREATED")
        self.tree.column("task", width=560, anchor="w")
        self.tree.column("status", width=130, anchor="center")
        self.tree.column("created", width=150, anchor="center")
        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)
        scroll.pack(side="right", fill="y", padx=(0, 6), pady=8)
        self.tree.tag_configure("completed", foreground="#64748b")
        self.tree.tag_configure("pending", foreground="#0f172a")

        actions = tk.Frame(body, bg="#f3f6fb")
        actions.pack(fill="x", pady=(14, 0))
        ttk.Button(actions, text="Mark completed", command=self.complete_task).pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="Edit task", command=self.edit_task).pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="Delete task", command=self.delete_task).pack(side="left")
        self.count_label = tk.Label(actions, text="", bg="#f3f6fb", fg="#64748b",
                                    font=("Segoe UI", 9))
        self.count_label.pack(side="right")

        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=34, background="white",
                        fieldbackground="white", borderwidth=0)
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"),
                        background="#eaf0f8", foreground="#334155", padding=9)
        style.configure("TButton", font=("Segoe UI", 9, "bold"), padding=(12, 7))
        style.configure("TRadiobutton", background="#f3f6fb", font=("Segoe UI", 9))

    def add_task(self):
        title = self.task_entry.get().strip()
        if not title:
            messagebox.showinfo("Task required", "Please enter a task before adding.")
            return
        self.tasks.append({
            "id": max([t.get("id", 0) for t in self.tasks], default=0) + 1,
            "title": title,
            "completed": False,
            "created": datetime.now().strftime("%d %b %Y")
        })
        self.save_tasks()
        self.task_entry.delete(0, tk.END)
        self.refresh_tasks()

    def selected_task(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("Select a task", "Please select a task first.")
            return None
        task_id = int(selection[0])
        return next((task for task in self.tasks if task["id"] == task_id), None)

    def complete_task(self):
        task = self.selected_task()
        if task is None:
            return
        task["completed"] = not task["completed"]
        self.save_tasks()
        self.refresh_tasks()

    def edit_task(self):
        task = self.selected_task()
        if task is None:
            return
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit task")
        dialog.geometry("420x160")
        dialog.configure(bg="white")
        dialog.transient(self.root)
        dialog.grab_set()
        tk.Label(dialog, text="Update task description", bg="white",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=20, pady=(18, 8))
        entry = ttk.Entry(dialog, font=("Segoe UI", 10))
        entry.pack(fill="x", padx=20, ipady=6)
        entry.insert(0, task["title"])
        entry.focus_set()

        def save_edit():
            updated = entry.get().strip()
            if not updated:
                messagebox.showinfo("Task required", "Task description cannot be empty.", parent=dialog)
                return
            task["title"] = updated
            self.save_tasks()
            self.refresh_tasks()
            dialog.destroy()

        ttk.Button(dialog, text="Save changes", command=save_edit).pack(pady=14)
        entry.bind("<Return>", lambda _event: save_edit())

    def delete_task(self):
        task = self.selected_task()
        if task is None:
            return
        if messagebox.askyesno("Delete task", f'Delete "{task["title"]}"?'):
            self.tasks.remove(task)
            self.save_tasks()
            self.refresh_tasks()

    def refresh_tasks(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        query = self.search_value.get().strip().lower()
        selected_filter = self.filter_value.get()
        visible = []
        for task in self.tasks:
            status = "Completed" if task["completed"] else "Pending"
            if selected_filter == "Pending" and task["completed"]:
                continue
            if selected_filter == "Completed" and not task["completed"]:
                continue
            if query and query not in task["title"].lower():
                continue
            visible.append(task)
            self.tree.insert("", "end", iid=str(task["id"]),
                             values=(task["title"], status, task["created"]),
                             tags=("completed" if task["completed"] else "pending",))
        completed = sum(1 for task in self.tasks if task["completed"])
        self.count_label.config(text=f"{len(self.tasks)} total  •  {completed} completed  •  {len(self.tasks)-completed} pending")


if __name__ == "__main__":
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()
