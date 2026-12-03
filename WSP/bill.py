from tkinter import *
from PIL import Image, ImageTk
from tkinter import ttk, messagebox
import sqlite3

class billClass:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1100x500+220+130")
        self.root.config(bg="white")
        self.root.focus_force()
        #=========================
        self.var_searchby = StringVar()
        self.var_searchtxt = StringVar()

        #  All variables======
        self.var_cou_id = StringVar()
        self.var_name = StringVar()
        self.var_area = StringVar()
        self.var_date = StringVar()
        self.var_amount = StringVar()
        self.var_status = StringVar()

        #=====title===
        title = Label(self.root, text=" Bills Details", font=("goudy old style", 15), bg="#0f4d7d", fg="white").place(x=50, y=20, width=1000)

        #=====conetent======
        #====row1=====
        lbl_couid = Label(self.root, text=" Cou ID", font=("goudy old style", 15), bg="white").place(x=50, y=70)
        lbl_name = Label(self.root, text=" Name ", font=("goudy old style", 15), bg="white").place(x=350, y=70)
        lbl_area = Label(self.root, text=" Area ", font=("goudy old style", 15), bg="white").place(x=750, y=70)

        txt_couid = Entry(self.root, textvariable=self.var_cou_id, font=("goudy old style", 15), bg="lightyellow").place(x=150, y=70, width=180)
        txt_name = Entry(self.root, textvariable=self.var_name, font=("goudy old style", 15), bg="lightyellow").place(x=500, y=70, width=180)
        txt_area = Entry(self.root, textvariable=self.var_area, font=("goudy old style", 15), bg="lightyellow").place(x=850, y=70, width=180)

        #=======row 2=======
        lbl_date = Label(self.root, text=" Date", font=("goudy old style", 15), bg="white").place(x=50, y=120)
        lbl_amount = Label(self.root, text=" Amount", font=("goudy old style", 15), bg="white").place(x=750, y=120)

        txt_date = Entry(self.root, textvariable=self.var_date, font=("goudy old style", 15), bg="lightyellow").place(x=150, y=120, width=180)
        txt_amount = Entry(self.root, textvariable=self.var_amount, font=("goudy old style", 15), bg="lightyellow").place(x=850, y=120, width=180)

        #=======row 3 =======
        lbl_status = Label(self.root, text=" Status ", font=("goudy old style", 15), bg="white").place(x=350, y=120)

        cmb_status = ttk.Combobox(self.root, textvariable=self.var_status, values=("Unpaid", "Paid"), state='readonly', justify=CENTER, font=("goudy old style", 15))
        cmb_status.place(x=500, y=120, width=180)
        cmb_status.current(0)

        #===button===
        btn_add = Button(self.root, text="Save", command=self.add, font=("goudy old style", 15), bg="#2196f3", fg="white", cursor="hand2").place(x=100, y=255, width=210, height=40)
        btn_update = Button(self.root, text="Update", command=self.update, font=("goudy old style", 15), bg="#4caf50", fg="white", cursor="hand2").place(x=340, y=255, width=210, height=40)
        btn_delete = Button(self.root, text="Delete", command=self.delete, font=("goudy old style", 15), bg="#f44336", fg="white", cursor="hand2").place(x=600, y=255, width=210, height=40)
        btn_clear = Button(self.root, text="Clear", command=self.clear, font=("goudy old style", 15), bg="#607d8b", fg="white", cursor="hand2").place(x=860, y=255, width=210, height=40)
        btn_pay = Button(self.root, text="Pay", command=self.payment, font=("goudy old style", 15), bg="#ff9800", fg="white", cursor="hand2").place(x=450, y=310, width=210, height=40)
        btn_back = Button(self.root, text="Back", command=self.back, font=("goudy old style", 15), bg="#ff9800", fg="white", cursor="hand2").place(x=700, y=310, width=210, height=40)

        #===Bill Details===
        bill_frame = Frame(self.root, bd=3, relief=RIDGE)
        bill_frame.place(x=0, y=350, relwidth=1, height=150)

        scrolly = Scrollbar(bill_frame, orient=VERTICAL)
        scrollx = Scrollbar(bill_frame, orient=HORIZONTAL)

        self.BillTable = ttk.Treeview(bill_frame, columns=("cou_id", "name", "area", "date", "amount", "status"), yscrollcommand=scrolly.set, xscrollcommand=scrollx.set)
        scrollx.pack(side=BOTTOM, fill=X)
        scrolly.pack(side=RIGHT, fill=Y)
        scrollx.config(command=self.BillTable.xview)
        scrolly.config(command=self.BillTable.yview)
        self.BillTable.heading("cou_id", text="Cou ID")
        self.BillTable.heading("name", text="Name")
        self.BillTable.heading("area", text="area")
        self.BillTable.heading("date", text="Date")
        self.BillTable.heading("amount", text=" Amount")
        self.BillTable.heading("status", text="Status")

        self.BillTable["show"] = "headings"

        self.BillTable.column("cou_id", width=90)
        self.BillTable.column("name", width=100)
        self.BillTable.column("area", width=100)
        self.BillTable.column("date", width=100)
        self.BillTable.column("amount", width=100)
        self.BillTable.column("status", width=100)

        self.BillTable.pack(fill=BOTH, expand=1)
        self.BillTable.bind("<ButtonRelease-1>", self.get_data)

        self.show()

    #==========================================================================================================================

    def add(self):
        con = sqlite3.connect(database=r'wsp.db')
        cur = con.cursor()
        try:
            if self.var_cou_id.get() == "":
                messagebox.showerror("Error", " Bill ID Must be required", parent=self.root)
            else:
                cur.execute("Select * from bill where cou_id=?", (self.var_cou_id.get(),))
                row = cur.fetchone()
                if row != None:
                    messagebox.showerror("Error", "This  Bill ID already assigned,try different", parent=self.root)
                else:
                    cur.execute("Insert into bill (cou_id,name,area,date,amount,status) values(?,?,?,?,?,?)", (
                        self.var_cou_id.get(),
                        self.var_name.get(),
                        self.var_area.get(),
                        self.var_date.get(),
                        self.var_amount.get(),
                        self.var_status.get(),
                    ))
                    con.commit()
                    messagebox.showinfo("Success", "Bill Addedd Successfully", parent=self.root)
                    self.show()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to : {str(ex)}", parent=self.root)

    def show(self):
        con = sqlite3.connect(database=r'wsp.db')
        cur = con.cursor()
        try:
            cur.execute("select * from bill")
            rows = cur.fetchall()
            self.BillTable.delete(*self.BillTable.get_children())
            for row in rows:
                self.BillTable.insert('', END, values=row)

        except Exception as ex:
            messagebox.showerror("Error", f"Error due to : {str(ex)}", parent=self.root)

    def get_data(self, ev):
        f = self.BillTable.focus()
        content = (self.BillTable.item(f))
        row = content['values']

        self.var_cou_id.set(row[0])
        self.var_name.set(row[1])
        self.var_area.set(row[2])
        self.var_date.set(row[3])
        self.var_amount.set(row[4])
        self.var_status.set(row[5])

    def update(self):
        con = sqlite3.connect(database=r'wsp.db')
        cur = con.cursor()
        try:
            if self.var_cou_id.get() == "":
                messagebox.showerror("Error", "Bill ID Must be required", parent=self.root)
            else:
                cur.execute("Select * from bill where cou_id=?", (self.var_cou_id.get(),))
                row = cur.fetchone()
                if row == None:
                    messagebox.showerror("Error", "Invalide Bill ID", parent=self.root)
                else:
                    cur.execute("Update bill set name=?,area=?,date=?,amount=?,status=? where cou_id=?", (
                        self.var_name.get(),
                        self.var_area.get(),
                        self.var_date.get(),
                        self.var_amount.get(),
                        self.var_status.get(),
                        self.var_cou_id.get(),
                    ))
                    con.commit()
                    messagebox.showinfo("Success", "Bill updated Successfully", parent=self.root)
                    self.show()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to : {str(ex)}", parent=self.root)

    def delete(self):
        con = sqlite3.connect(database=r'wsp.db')
        cur = con.cursor()
        try:
            if self.var_cou_id.get() == "":
                messagebox.showerror("Error", "Bill ID Must be required", parent=self.root)
            else:
                cur.execute("Select * from bill where cou_id=?", (self.var_cou_id.get(),))
                row = cur.fetchone()
                if row == None:
                    messagebox.showerror("Error", "Invalide Bill ID", parent=self.root)
                else:
                    op = messagebox.askyesno("Confirim", "Do you really want to delete?", parent=self.root)
                    if op == True:
                        cur.execute("delete from bill where cou_id=?", (self.var_cou_id.get(),))
                        con.commit()
                        messagebox.showinfo("Delete", "Bill Delete successfully", parent=self.root)
                        self.clear()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to : {str(ex)}", parent=self.root)

    def payment(self):
        from payment import paymentClass
        self.new_win = Toplevel(self.root)
        self.new_obj = paymentClass(self.new_win)

    def back(self):
        self.root.destroy()

    def clear(self):
        self.var_cou_id.set("")
        self.var_name.set("")
        self.var_area.set("")
        self.var_date.set("Select")
        self.var_amount.set("")
        self.var_status.set("")
        self.show()

    def search(self):
        con = sqlite3.connect(database=r'wsp.db')
        cur = con.cursor()
        try:
            if self.var_searchby.get() == "Select":
                messagebox.showerror("Error", "Select Search By option", parent=self.root)
            elif self.var_searchtxt.get() == "":
                messagebox.showerror("Error", "Search input should be required", parent=self.root)
            else:
                cur.execute("select * from bill Where " + self.var_searchby.get() + " LIKE '%" + self.var_searchtxt.get() + "%'")
                rows = cur.fetchall()
                if len(rows) != 0:
                    self.BillTable.delete(*self.BillTable.get_children())
                    for row in rows:
                        self.BillTable.insert('', END, values=row)
                else:
                    messagebox.showerror("Error", "No record found!!!", parent=self.root)
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to : {str(ex)}", parent=self.root)


if __name__ == "__main__":
    root = Tk()
    obj = billClass(root)
    root.mainloop()
