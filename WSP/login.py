from tkinter import *
from tkinter import messagebox
from pathlib import Path
import os
import sqlite3
import sys

DB_FILE = str(Path(__file__).resolve().parent / "wsp.db")


class loginclass:
    def __init__(self, root):
        self.root = root
        self.root.title("Water Service Provider - Portal Login")
        self.root.geometry("1350x700+0+0")
        self.root.config(bg="#F4F9FE")

        # Top Navy Utility Bar
        topbar = Frame(self.root, bg="#041630", height=42)
        topbar.pack(side=TOP, fill=X)
        Label(
            topbar,
            text="water.service.provider.com   |   9637381221",
            font=("Segoe UI", 10),
            bg="#041630",
            fg="#DBEAFE",
        ).pack(side=LEFT, padx=28, pady=8)
        Label(
            topbar,
            text="Welcome to Water Service Provider Office",
            font=("Segoe UI", 10, "bold"),
            bg="#041630",
            fg="#FFFFFF",
        ).pack(side=RIGHT, padx=28, pady=8)

        # Ocean-Blue Hero Header
        hero = Frame(self.root, bg="#0077C8", height=130)
        hero.pack(side=TOP, fill=X)
        Label(
            hero,
            text="WATER SERVICE PROVIDER",
            font=("Segoe UI", 26, "bold"),
            bg="#0077C8",
            fg="#FFFFFF",
        ).place(x=60, y=26)
        Label(
            hero,
            text="Transforming Water Into Pure Living  •  WSP Portal Login",
            font=("Segoe UI", 12),
            bg="#0077C8",
            fg="#E0F2FE",
        ).place(x=62, y=78)

        # Clean White Glass-Style Login Card
        login_frame = Frame(
            self.root,
            bg="#FFFFFF",
            bd=1,
            relief=SOLID,
            highlightbackground="#CBE3F7",
            highlightthickness=2,
        )
        login_frame.place(x=425, y=215, height=410, width=500)

        Label(
            login_frame,
            text="Sign In to Dashboard",
            font=("Segoe UI", 18, "bold"),
            bg="#041630",
            fg="#FFFFFF",
        ).pack(side=TOP, fill=X, ipady=14)

        Label(
            login_frame,
            text="Username or Employee Email",
            font=("Segoe UI", 11, "bold"),
            bg="#FFFFFF",
            fg="#071E3D",
        ).place(x=48, y=88)
        self.txt_email = Entry(
            login_frame,
            font=("Segoe UI", 13),
            bg="#F4F9FE",
            fg="#071E3D",
            relief=SOLID,
            bd=1,
        )
        self.txt_email.place(x=48, y=118, width=404, height=40)

        Label(
            login_frame,
            text="Password",
            font=("Segoe UI", 11, "bold"),
            bg="#FFFFFF",
            fg="#071E3D",
        ).place(x=48, y=178)
        self.txt_password = Entry(
            login_frame,
            font=("Segoe UI", 13),
            bg="#F4F9FE",
            fg="#071E3D",
            relief=SOLID,
            bd=1,
            show="*",
        )
        self.txt_password.place(x=48, y=208, width=404, height=40)

        Button(
            login_frame,
            text="Login to Dashboard  ->",
            command=self.login,
            font=("Segoe UI", 13, "bold"),
            fg="#FFFFFF",
            bg="#0077C8",
            activebackground="#005FA3",
            activeforeground="#FFFFFF",
            bd=0,
            cursor="hand2",
        ).place(x=48, y=278, width=404, height=46)

        Label(
            login_frame,
            text="Default Admin: nayan / nayan",
            font=("Segoe UI", 10),
            bg="#FFFFFF",
            fg="#526377",
        ).place(x=155, y=346)

    def login(self):
        user = self.txt_email.get().strip()
        pwd = self.txt_password.get().strip()
        if user == "" or pwd == "":
            messagebox.showerror("Error", "All fields are required", parent=self.root)
            return

        authorized = (user == "nayan" and pwd == "nayan")
        if not authorized:
            try:
                con = sqlite3.connect(database=DB_FILE)
                row = con.execute(
                    "SELECT 1 FROM employee WHERE (email=? OR name=?) AND pass=?",
                    (user, user, pwd),
                ).fetchone()
                con.close()
                authorized = row is not None
            except Exception:
                authorized = False

        if authorized:
            self.root.destroy()
            dash_path = Path(__file__).resolve().parent / "dashboard.py"
            os.system(f'"{sys.executable}" "{dash_path}" --tk')
        else:
            messagebox.showerror("Error", "Username or Password Incorrect", parent=self.root)


if __name__ == "__main__":
    if "--tk" in sys.argv:
        root = Tk()
        obj = loginclass(root)
        root.mainloop()
    else:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from web_app import launch_web

        launch_web("/login")
