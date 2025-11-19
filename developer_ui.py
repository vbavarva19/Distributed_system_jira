# developer_ui.py
import tkinter as tk
from tkinter import ttk, messagebox
from tuple_space import TupleSpace

class DeveloperUI:
    def __init__(self, master: tk.Tk | tk.Toplevel, ts: TupleSpace, dev_name: str):
        self.master = master
        self.ts = ts
        self.dev_name = dev_name

        self.master.title(f"Developer - {dev_name}")

        # ---------- Buttons ----------
        btn_frame = ttk.Frame(master, padding=10)
        btn_frame.pack(fill="x")

        pick_btn = ttk.Button(btn_frame, text="Pick Bug", command=self.pick_bug)
        pick_btn.pack(side="left", padx=5)

        resolve_btn = ttk.Button(btn_frame, text="Resolve Bug", command=self.resolve_bug)
        resolve_btn.pack(side="left", padx=5)

        refresh_btn = ttk.Button(btn_frame, text="Refresh List", command=self.refresh_list)
        refresh_btn.pack(side="right", padx=5)

        # ---------- Table ----------
        self.table = ttk.Treeview(
            master,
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

    # ---------------- Helpers ----------------
    def get_selected_bug(self):
        sel = self.table.selection()
        if not sel:
            return None
        values = self.table.item(sel[0], "values")
        return sel[0], values if values else None

    def refresh_list(self):
        # Clear table
        for row in self.table.get_children():
            self.table.delete(row)
        # Load all tuples
        for bug in self.ts.rd_all():
            bug_id, title, prio, status, assignee = bug
            self.table.insert("", "end", values=(bug_id, title, prio, status, assignee))

    # ---------------- Actions ----------------
    def pick_bug(self):
        """
        Atomically grab the first Open & Unassigned bug, then reinsert as
        (id, title, prio, "In Progress", self.dev_name).
        """
        bug = self.ts.inp((None, None, None, "Open", "Unassigned"))
        if not bug:
            messagebox.showinfo("Info", "No available bug to pick.")
            return
        bug_id, title, prio, _, _ = bug
        self.ts.out((bug_id, title, prio, "In Progress", self.dev_name))
        self.refresh_list()

    def resolve_bug(self):
        """
        Mark the selected, assigned-to-me bug as Resolved without clearing selection.
        If the tuple changed concurrently, fall back to full refresh.
        """
        sel = self.table.selection()
        if not sel:
            messagebox.showwarning("Warning", "Select a bug first.")
            return

        row_id = sel[0]
        values = self.table.item(row_id, "values")
        if not values:
            messagebox.showwarning("Warning", "Select a bug first.")
            return

        bug_id_str, title, prio, status, assignee = values
        bug_id = int(bug_id_str)

        if assignee != self.dev_name:
            messagebox.showwarning("Not yours", "You can only resolve bugs assigned to you.")
            return

        old = (bug_id, title, prio, status, assignee)
        new = (bug_id, title, prio, "Resolved", self.dev_name)

        replaced = self.ts.replace(old, new)
        if not replaced:
            # Underlying tuple changed; refresh to sync UI with data
            messagebox.showinfo("Info", "Bug changed; reloading list.")
            self.refresh_list()
            return

        # Update only this row so selection stays
        self.table.item(row_id, values=(bug_id, title, prio, "Resolved", self.dev_name))


# Quick demo if you run this file directly
def _demo():
    from tuple_space import TupleSpace, IdGenerator
    root = tk.Tk()
    ts = TupleSpace()
    ids = IdGenerator()

    # Preload one bug for testing
    ts.out((ids.next(), "Search not working", "High", "Open", "Unassigned"))

    ui = DeveloperUI(root, ts, "DevA")
    # Bring window to front (helps when running from some IDEs)
    root.lift()
    root.attributes("-topmost", True); root.after(200, lambda: root.attributes("-topmost", False))
    root.mainloop()

if __name__ == "__main__":
    _demo()
