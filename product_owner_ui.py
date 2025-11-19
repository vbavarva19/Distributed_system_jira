# product_owner_ui.py
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional

from tuple_space import TupleSpace, IdGenerator

# Each bug tuple: (bug_id, title, priority, status, assigned_to)

class ProductOwnerUI:
    def __init__(self, master: tk.Tk | tk.Toplevel, ts: TupleSpace, ids: IdGenerator):
        self.master = master
        self.ts = ts
        self.ids = ids

        self.master.title("Product Owner - Bug Intake")

        # ---------- Top form ----------
        form = ttk.Frame(master, padding=10)
        form.pack(fill="x")

        ttk.Label(form, text="Title:").grid(row=0, column=0, sticky="w")
        self.title_var = tk.StringVar()
        self.title_entry = ttk.Entry(form, textvariable=self.title_var, width=50)
        self.title_entry.grid(row=0, column=1, columnspan=3, sticky="we", padx=6)

        ttk.Label(form, text="Priority:").grid(row=1, column=0, sticky="w", pady=(6,0))
        self.priority_var = tk.StringVar(value="Medium")
        self.priority_combo = ttk.Combobox(
            form,
            textvariable=self.priority_var,
            values=["Low", "Medium", "High"],
            state="readonly",
            width=12
        )
        self.priority_combo.grid(row=1, column=1, sticky="w", padx=6, pady=(6,0))

        add_btn = ttk.Button(form, text="Add Bug", command=self.add_bug)
        add_btn.grid(row=1, column=2, sticky="w", padx=6, pady=(6,0))

        refresh_btn = ttk.Button(form, text="Refresh List", command=self.refresh_list)
        refresh_btn.grid(row=1, column=3, sticky="e", padx=6, pady=(6,0))

        form.columnconfigure(1, weight=1)

        # ---------- Table ----------
        table_frame = ttk.Frame(master, padding=(10, 0, 10, 10))
        table_frame.pack(fill="both", expand=True)

        self.table = ttk.Treeview(
            table_frame,
            columns=("id", "title", "priority", "status", "assignee"),
            show="headings",
            height=12,
        )
        self.table.heading("id", text="ID")
        self.table.heading("title", text="Title")
        self.table.heading("priority", text="Priority")
        self.table.heading("status", text="Status")
        self.table.heading("assignee", text="Assigned To")

        self.table.column("id", width=60, anchor="center")
        self.table.column("title", width=380)
        self.table.column("priority", width=90, anchor="center")
        self.table.column("status", width=110, anchor="center")
        self.table.column("assignee", width=120, anchor="center")

        self.table.pack(fill="both", expand=True)

        self.refresh_list()
        self.title_entry.focus()

    def add_bug(self) -> None:
        title = self.title_var.get().strip()
        prio = self.priority_var.get()
        if not title:
            messagebox.showwarning("Missing title", "Please enter a bug title.")
            return

        bug_id = self.ids.next()
        bug = (bug_id, title, prio, "Open", "Unassigned")
        self.ts.out(bug)
        self.title_var.set("")
        self.priority_var.set("Medium")
        self.refresh_list()

    def refresh_list(self) -> None:
        # Clear table
        for row in self.table.get_children():
            self.table.delete(row)
        # Load all tuples (no filter)
        for bug in self.ts.rd_all():
            bug_id, title, prio, status, assignee = bug
            self.table.insert("", "end", values=(bug_id, title, prio, status, assignee))


# Allow running this file alone for a quick test
def _demo():
    from tuple_space import TupleSpace, IdGenerator
    root = tk.Tk()
    ts = TupleSpace()
    ids = IdGenerator()
    ProductOwnerUI(root, ts, ids)
    root.mainloop()

if __name__ == "__main__":
    _demo()
