# main.py
import tkinter as tk
from tuple_space import TupleSpace, IdGenerator
from product_owner_ui import ProductOwnerUI
from developer_ui import DeveloperUI

def main():
    ts = TupleSpace()
    ids = IdGenerator()

    root = tk.Tk()                          # Product Owner window
    po_ui = ProductOwnerUI(root, ts, ids)

    dev_win = tk.Toplevel(root)             # Developer window
    dev_ui = DeveloperUI(dev_win, ts, "DevA")

    # Position windows (adjust if needed)
    root.geometry("900x500+50+50")
    dev_win.geometry("900x500+1000+50")

    # Only refresh PO automatically; Dev stays manual to preserve selection
    def tick():
        po_ui.refresh_list()
        root.after(1000, tick)

    root.after(1000, tick)
    root.mainloop()

if __name__ == "__main__":
    main()
