from tkinter import *
from PIL import Image, ImageTk
from tkinter import ttk, messagebox
from pathlib import Path
import sqlite3
import qrcode
import os
import sys
import tempfile

DB_FILE = str(Path(__file__).resolve().parent / "wsp.db")


class paymentClass:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1100x500+220+130")
        self.root.config(bg="#F4F9FE")
        self.root.focus_force()
        self.root.title("Water Service Provider - Payment")
        #=========================
        #  All variables======
        self.var_cou_id=StringVar()
        self.var_name=StringVar()
        self.var_area=StringVar()
        self.var_date=StringVar()
        self.var_amount=StringVar()
        self.var_status=StringVar()

        #online payment variables
        self.var_card_name=StringVar()
        self.var_card_number=StringVar()
        self.var_card_expiry=StringVar()
        self.var_card_cvv=StringVar()
        self.var_upi_id=StringVar()

        #=====title===
        title=Label(self.root,text= "Water Service Provider  •  Payment",font=("Segoe UI",15,"bold"),bg="#041630",fg="white").place(x=50,y=20,width=1000,height=38)

        #=====conetent======
        #====row1=====
        lbl_couid=Label(self.root,text=" Cou ID",font=("Segoe UI",13,"bold"),bg="#F4F9FE",fg="#071E3D").place(x=50,y=75)
        lbl_name=Label(self.root,text=" Name ",font=("Segoe UI",13,"bold"),bg="#F4F9FE",fg="#071E3D").place(x=350,y=75)
        lbl_area=Label(self.root,text=" Area ",font=("Segoe UI",13,"bold"),bg="#F4F9FE",fg="#071E3D").place(x=750,y=75)

        txt_couid=Entry(self.root,textvariable=self.var_cou_id,font=("Segoe UI",13),bg="#FFFFFF").place(x=150,y=75,width=180)
        txt_name=Entry(self.root,textvariable=self.var_name,font=("Segoe UI",13),bg="#FFFFFF").place(x=500,y=75,width=180)
        txt_area=Entry(self.root,textvariable=self.var_area,font=("Segoe UI",13),bg="#FFFFFF").place(x=850,y=75,width=180)

        #=======row 2=======
        lbl_date=Label(self.root,text=" Date",font=("Segoe UI",13,"bold"),bg="#F4F9FE",fg="#071E3D").place(x=50,y=125)
        lbl_amount=Label(self.root,text=" Amount",font=("Segoe UI",13,"bold"),bg="#F4F9FE",fg="#071E3D").place(x=750,y=125)

        txt_date=Entry(self.root,textvariable=self.var_date,font=("Segoe UI",13),bg="#FFFFFF").place(x=150,y=125,width=180)
        txt_amount=Entry(self.root,textvariable=self.var_amount,font=("Segoe UI",13),bg="#FFFFFF").place(x=850,y=125,width=180)

        #=======row 3 =======
        lbl_status=Label(self.root,text=" Status ",font=("Segoe UI",13,"bold"),bg="#F4F9FE",fg="#071E3D").place(x=350,y=125)

        cmb_status=ttk.Combobox (self.root,textvariable=self.var_status,values=("Unpaid","Paid"),state='readonly',justify=CENTER,font=("Segoe UI",13))
        cmb_status.place(x=500,y=125,width=180)
        cmb_status.current(0)

        #===payment mode buttons===
        btn_qr=Button(self.root,text="QR Code Payment",command=self.qr_payment,font=("Segoe UI",12,"bold"),bg="#0077C8",fg="white",bd=0,cursor="hand2").place(x=100,y=190,width=210,height=38)
        btn_online=Button(self.root,text="Online Payment",command=self.online_payment,font=("Segoe UI",12,"bold"),bg="#16A34A",fg="white",bd=0,cursor="hand2").place(x=340,y=190,width=210,height=38)
        btn_clear=Button(self.root,text="Clear",command=self.clear,font=("Segoe UI",12,"bold"),bg="#64748B",fg="white",bd=0,cursor="hand2").place(x=600,y=190,width=210,height=38)
        btn_back=Button(self.root,text="Back",command=self.back,font=("Segoe UI",12,"bold"),bg="#041630",fg="white",bd=0,cursor="hand2").place(x=860,y=190,width=210,height=38)

        #===Payment Details===

        pay_frame=Frame(self.root,bd=3,relief=RIDGE)
        pay_frame.place(x=0,y=250,relwidth=1,height=250)

        scrolly=Scrollbar(pay_frame,orient=VERTICAL)
        scrollx=Scrollbar(pay_frame,orient=HORIZONTAL)

        self.PayTable=ttk.Treeview(pay_frame,columns=("cou_id","name","area","date","amount","status"),yscrollcommand=scrolly.set,xscrollcommand=scrollx.set)
        scrollx.pack(side=BOTTOM,fill=X)
        scrolly.pack(side=RIGHT,fill=Y)
        scrollx.config(command=self.PayTable.xview)
        scrolly.config(command=self.PayTable.yview)
        self.PayTable.heading("cou_id",text="Cou ID")
        self.PayTable.heading("name",text="Name")
        self.PayTable.heading("area",text="area")
        self.PayTable.heading("date",text="Date")
        self.PayTable.heading("amount",text=" Amount")
        self.PayTable.heading("status",text="Status")

        self.PayTable["show"]="headings"

        self.PayTable.column("cou_id",width=90)
        self.PayTable.column("name",width=100)
        self.PayTable.column("area",width=100)
        self.PayTable.column("date",width=100)
        self.PayTable.column("amount",width=100)
        self.PayTable.column("status",width=100)

        self.PayTable.pack(fill=BOTH,expand=1)
        self.PayTable.bind("<ButtonRelease-1>",self.get_data)

        self.show()

    #==========================================================================================================================

    def show(self):
      con=sqlite3.connect(database=DB_FILE)
      cur=con.cursor()
      try:
        cur.execute("select * from bill where status='Unpaid'")
        rows=cur.fetchall()
        self.PayTable.delete(*self.PayTable.get_children())
        for row in rows:
          self.PayTable.insert('',END,values=row)

      except Exception as ex:
        messagebox.showerror("Error",f"Error due to : {str(ex)}",parent=self.root)

    def get_data(self,ev):
        f=self.PayTable.focus()
        content=(self.PayTable.item(f))
        row=content['values']

        self.var_cou_id.set(row[0])
        self.var_name.set(row[1])
        self.var_area.set(row[2])
        self.var_date.set(row[3])
        self.var_amount.set(row[4])
        self.var_status.set(row[5])

    def validate_bill(self):
        if self.var_cou_id.get()=="":
            messagebox.showerror("Error","Please select a bill from the table",parent=self.root)
            return False
        if self.var_status.get()=="Paid":
            messagebox.showerror("Error","This bill is already Paid",parent=self.root)
            return False
        return True

    def mark_paid(self):
        con=sqlite3.connect(database=DB_FILE)
        cur=con.cursor()
        try:
            cur.execute("Update bill set status=? where cou_id=?",(
                "Paid",
                self.var_cou_id.get(),
            ))
            con.commit()
            messagebox.showinfo("Success","Bill Paid Successfully",parent=self.root)
            self.show()
            self.clear()
        except Exception as ex:
            messagebox.showerror("Error",f"Error due to : {str(ex)}",parent=self.root)

    #=================== QR CODE PAYMENT ===================
    def qr_payment(self):
        if not self.validate_bill():
            return
        #build payment data string
        pay_data=(f"WSP Water Bill Payment\n"
                  f"Cou ID: {self.var_cou_id.get()}\n"
                  f"Name: {self.var_name.get()}\n"
                  f"Area: {self.var_area.get()}\n"
                  f"Date: {self.var_date.get()}\n"
                  f"Amount: Rs.{self.var_amount.get()}\n"
                  f"UPI: wsp@upi")
        qr=qrcode.QRCode(version=1,box_size=10,border=4)
        qr.add_data(pay_data)
        qr.make(fit=True)
        img=qr.make_image(fill_color="black",back_color="white")

        #save to temp file and display
        tmp=os.path.join(tempfile.gettempdir(),"wsp_qr.png")
        img.save(tmp)

        self.qr_win=Toplevel(self.root)
        self.qr_win.title("QR Code Payment")
        self.qr_win.geometry("400x500+400+100")
        self.qr_win.config(bg="white")
        self.qr_win.focus_force()

        Label(self.qr_win,text="Scan QR Code to Pay",font=("Segoe UI",14,"bold"),bg="#041630",fg="white",pady=10).pack(side=TOP,fill=X)
        Label(self.qr_win,text=f"Amount: Rs.{self.var_amount.get()}",font=("goudy old style",15,"bold"),bg="white").pack(pady=10)

        qr_img=Image.open(tmp)
        qr_img=qr_img.resize((250,250))
        self.qr_photo=ImageTk.PhotoImage(qr_img)
        Label(self.qr_win,image=self.qr_photo,bg="white").pack(pady=10)

        btn_paid=Button(self.qr_win,text="Payment Done",command=self.qr_paid_done,font=("goudy old style",15),bg="#4caf50",fg="white",cursor="hand2").pack(pady=10)
        btn_cancel=Button(self.qr_win,text="Cancel",command=self.qr_win.destroy,font=("goudy old style",15),bg="#f44336",fg="white",cursor="hand2").pack(pady=5)

    def qr_paid_done(self):
        self.qr_win.destroy()
        self.mark_paid()

    #=================== ONLINE PAYMENT ===================
    def online_payment(self):
        if not self.validate_bill():
            return
        self.online_win=Toplevel(self.root)
        self.online_win.title("Online Payment")
        self.online_win.geometry("450x500+400+100")
        self.online_win.config(bg="white")
        self.online_win.focus_force()

        Label(self.online_win,text="Online Payment",font=("Segoe UI",14,"bold"),bg="#041630",fg="white",pady=10).pack(side=TOP,fill=X)
        Label(self.online_win,text=f"Amount: Rs.{self.var_amount.get()}",font=("goudy old style",15,"bold"),bg="white").pack(pady=10)

        #===Card Details===
        card_frame=LabelFrame(self.online_win,text="Card Details",font=("goudy old style",12,"bold"),bg="white")
        card_frame.place(x=20,y=80,width=410,height=180)

        Label(card_frame,text="Name on Card",font=("goudy old style",12),bg="white").place(x=10,y=10)
        Entry(card_frame,textvariable=self.var_card_name,font=("goudy old style",12),bg="lightyellow").place(x=150,y=10,width=240)

        Label(card_frame,text="Card Number",font=("goudy old style",12),bg="white").place(x=10,y=50)
        Entry(card_frame,textvariable=self.var_card_number,font=("goudy old style",12),bg="lightyellow").place(x=150,y=50,width=240)

        Label(card_frame,text="Expiry (MM/YY)",font=("goudy old style",12),bg="white").place(x=10,y=90)
        Entry(card_frame,textvariable=self.var_card_expiry,font=("goudy old style",12),bg="lightyellow").place(x=150,y=90,width=100)

        Label(card_frame,text="CVV",font=("goudy old style",12),bg="white").place(x=260,y=90)
        Entry(card_frame,textvariable=self.var_card_cvv,font=("goudy old style",12),bg="lightyellow",show="*").place(x=310,y=90,width=80)

        #===UPI===
        upi_frame=LabelFrame(self.online_win,text="UPI Payment",font=("goudy old style",12,"bold"),bg="white")
        upi_frame.place(x=20,y=280,width=410,height=80)

        Label(upi_frame,text="UPI ID",font=("goudy old style",12),bg="white").place(x=10,y=10)
        Entry(upi_frame,textvariable=self.var_upi_id,font=("goudy old style",12),bg="lightyellow").place(x=100,y=10,width=290)

        btn_pay=Button(self.online_win,text="Pay Now",command=self.online_pay_now,font=("goudy old style",15),bg="#4caf50",fg="white",cursor="hand2").place(x=80,y=390,width=140,height=40)
        btn_cancel=Button(self.online_win,text="Cancel",command=self.online_win.destroy,font=("goudy old style",15),bg="#f44336",fg="white",cursor="hand2").place(x=240,y=390,width=140,height=40)

    def online_pay_now(self):
        if self.var_card_name.get()=="" or self.var_card_number.get()=="" or self.var_card_expiry.get()=="" or self.var_card_cvv.get()=="":
            if self.var_upi_id.get()=="":
                messagebox.showerror("Error","Please fill Card details or UPI ID",parent=self.online_win)
                return
        if self.var_card_number.get()!="" and len(self.var_card_number.get().replace(" ",""))!=16:
            messagebox.showerror("Error","Card Number must be 16 digits",parent=self.online_win)
            return
        self.online_win.destroy()
        self.mark_paid()

    def back(self):
        self.root.destroy()

    def clear(self):
        self.var_cou_id.set("")
        self.var_name.set("")
        self.var_area.set("")
        self.var_date.set("")
        self.var_amount.set("")
        self.var_status.set("Unpaid")
        self.var_card_name.set("")
        self.var_card_number.set("")
        self.var_card_expiry.set("")
        self.var_card_cvv.set("")
        self.var_upi_id.set("")
        self.show()


if __name__=="__main__":
    if "--tk" in sys.argv:
        root=Tk()
        obj=paymentClass(root)
        root.mainloop()
    else:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from web_app import launch_web

        launch_web("/dashboard#payments")
