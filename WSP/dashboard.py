from tkinter import *
from tkinter import messagebox
from pathlib import Path
import os
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from employee import employeeClass
from customer import customerClass
from categroy1 import categoryClass
from product1 import Productclass
from vehicls import vehicleClass
from bill import billClass
from payment import paymentClass

DB_FILE = str(HERE / "wsp.db")


class WSPS:
    def __init__(self, root):
        self.root = root
        self.root.title("Water Service Provider - Management Dashboard")
        self.root.geometry("1350x700+0+0")
        self.root.config(bg="#F4F9FE")

        # Top Navy Utility Bar
        topbar = Frame(self.root, bg="#041630", height=34)
        topbar.pack(side=TOP, fill=X)
        Label(
            topbar,
            text="water.service.provider.com   |   9637381221",
            font=("Segoe UI", 10),
            bg="#041630",
            fg="#DBEAFE",
        ).pack(side=LEFT, padx=24, pady=5)
        Label(
            topbar,
            text="Welcome to Water Service Provider Office",
            font=("Segoe UI", 10, "bold"),
            bg="#041630",
            fg="#FFFFFF",
        ).pack(side=RIGHT, padx=24, pady=5)

        # Ocean-Blue Title Banner
        header = Frame(self.root, bg="#0077C8", height=72)
        header.pack(side=TOP, fill=X)
        Label(
            header,
            text="WATER SERVICE PROVIDER  •  Admin Dashboard",
            font=("Segoe UI", 22, "bold"),
            bg="#0077C8",
            fg="#FFFFFF",
        ).place(x=24, y=15)

        Button(
            header,
            text="Logout",
            command=self.logout,
            font=("Segoe UI", 11, "bold"),
            bg="#FFFFFF",
            fg="#0077C8",
            bd=0,
            cursor="hand2",
        ).place(x=1180, y=16, height=40, width=130)

        # Left Navy Sidebar Menu
        LeftMenu = Frame(self.root, bd=0, bg="#041630")
        LeftMenu.place(x=18, y=126, width=225, height=520)

        Label(
            LeftMenu,
            text="MENU",
            font=("Segoe UI", 13, "bold"),
            bg="#0077C8",
            fg="#FFFFFF",
            pady=12,
        ).pack(side=TOP, fill=X)

        menu_items = [
            ("Employee", self.employee),
            ("Customer", self.coustomer),
            ("Category", self.category1),
            ("Product", self.product1),
            ("Vehicles", self.vehicls),
            ("Bills", self.bill),
            ("Payment", self.payment),
            ("Exit", self.root.destroy),
        ]
        for label, cmd in menu_items:
            Button(
                LeftMenu,
                text=f"  {label}",
                command=cmd,
                anchor="w",
                padx=14,
                font=("Segoe UI", 13, "bold"),
                bg="#071E3D",
                fg="#DBEAFE",
                activebackground="#0077C8",
                activeforeground="#FFFFFF",
                bd=0,
                pady=9,
                cursor="hand2",
            ).pack(side=TOP, fill=X, pady=2)

        # KPI Cards (Clean White + Ocean-Blue Accent)
        card_cfg = dict(
            bd=1,
            relief=SOLID,
            bg="#FFFFFF",
            fg="#071E3D",
            font=("Segoe UI", 17, "bold"),
            highlightbackground="#CBE3F7",
            highlightthickness=1,
        )
        self.lbl_employee = Label(self.root, text="Total Employees\n[ 0 ]", **card_cfg)
        self.lbl_employee.place(x=280, y=145, height=155, width=315)

        self.lbl_customerr = Label(self.root, text="Total Customers\n[ 0 ]", **card_cfg)
        self.lbl_customerr.place(x=630, y=145, height=155, width=315)

        self.lbl_category = Label(self.root, text="Total Categories\n[ 0 ]", **card_cfg)
        self.lbl_category.place(x=980, y=145, height=155, width=315)

        self.lbl_product = Label(self.root, text="Total Products\n[ 0 ]", **card_cfg)
        self.lbl_product.place(x=280, y=335, height=155, width=315)

        self.lbl_vehicle = Label(self.root, text="Total Vehicles\n[ 0 ]", **card_cfg)
        self.lbl_vehicle.place(x=630, y=335, height=155, width=315)

        self.lbl_bill = Label(self.root, text="Total Bills\n[ 0 ]", **card_cfg)
        self.lbl_bill.place(x=980, y=335, height=155, width=315)

        # Footer
        Label(
            self.root,
            text="Water Service Provider (WSP)  |  Pure Living  |  9637381221",
            font=("Segoe UI", 11),
            bg="#041630",
            fg="#CBD5E1",
            pady=6,
        ).pack(side=BOTTOM, fill=X)

        self.update_content()

    def employee(self):
        self.new_win = Toplevel(self.root)
        self.new_obj = employeeClass(self.new_win)

    def coustomer(self):
        self.new_win = Toplevel(self.root)
        self.new_obj = customerClass(self.new_win)

    def category1(self):
        self.new_win = Toplevel(self.root)
        self.new_obj = categoryClass(self.new_win)

    def product1(self):
        self.new_win = Toplevel(self.root)
        self.new_obj = Productclass(self.new_win)

    def vehicls(self):
        self.new_win = Toplevel(self.root)
        self.new_obj = vehicleClass(self.new_win)

    def bill(self):
        self.new_win = Toplevel(self.root)
        self.new_obj = billClass(self.new_win)

    def payment(self):
        self.new_win = Toplevel(self.root)
        self.new_obj = paymentClass(self.new_win)

    def update_content(self):
        con = sqlite3.connect(database=DB_FILE)
        cur = con.cursor()
        try:
            cur.execute("select * from product")
            self.lbl_product.config(text=f"Total Products\n[ {len(cur.fetchall())} ]")

            cur.execute("select * from customer")
            self.lbl_customerr.config(text=f"Total Customers\n[ {len(cur.fetchall())} ]")

            cur.execute("select * from category")
            self.lbl_category.config(text=f"Total Categories\n[ {len(cur.fetchall())} ]")

            cur.execute("select * from employee")
            self.lbl_employee.config(text=f"Total Employees\n[ {len(cur.fetchall())} ]")

            cur.execute("select * from vehicl")
            self.lbl_vehicle.config(text=f"Total Vehicles\n[ {len(cur.fetchall())} ]")

            cur.execute("select * from bill")
            self.lbl_bill.config(text=f"Total Bills\n[ {len(cur.fetchall())} ]")
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to : {str(ex)}", parent=self.root)
        finally:
            con.close()

    def logout(self):
        self.root.destroy()
        login_path = HERE / "login.py"
        os.system(f'"{sys.executable}" "{login_path}" --tk')


if __name__ == "__main__":
    if "--tk" in sys.argv:
        root = Tk()
        obj = WSPS(root)
        root.mainloop()
    else:
        from web_app import launch_web

        launch_web("/dashboard")
