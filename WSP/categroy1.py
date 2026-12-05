from tkinter import*
from tkinter import ttk,messagebox
from pathlib import Path
import sqlite3
import sys

DB_FILE = str(Path(__file__).resolve().parent / "wsp.db")

class categoryClass:
    def __init__(self,root):
        self.root=root
        self.root.title("Water Service Provider - Categories")
        self.root.geometry("1100x500+220+130")
        self.root.config(bg="#F4F9FE")
        self.root.focus_force()
        
        #============================vareables
        self.var_cat_id=StringVar()
        self.var_name=StringVar()
        
     #===================title====================   
        lbl_title=Label(self.root,text="Water Service Provider  •  Manage Product Brand",font=("Segoe UI",16,"bold"),bg="#041630",fg="white").place(x=50,y=15,width=1000,height=42)   
        
        lbl_name=Label(self.root,text="Enter Brand Name ",font=("Segoe UI",22,"bold"),bg="#F4F9FE",fg="#071E3D").place(x=360,y=95)   
        txt_name=Entry(self.root,textvariable=self.var_name,font=("Segoe UI",16),bg="#FFFFFF").place(x=360,y=160,width=360,height=38)

           
        btn_add=Button(self.root,text="Add",command=self.add,font=("Segoe UI",13,"bold"),bg="#0077C8",fg="white",bd=0,cursor="hand2").place(x=360,y=230,width=130,height=36)   
        btn_delete=Button(self.root,text="Delete",command=self.delete,font=("Segoe UI",13,"bold"),bg="#DC2626",fg="white",bd=0,cursor="hand2").place(x=505,y=230,width=130,height=36)
        btn_back=Button(self.root,text="Back",command=self.back,font=("Segoe UI",13,"bold"),bg="#041630",fg="white",bd=0,cursor="hand2").place(x=650,y=230,width=130,height=36)

#== categroy Details===
        
        cat_frame=Frame(self.root,bd=3,relief=RIDGE)
        cat_frame.place(x=50,y=300,width=1000,height=150)
        
        scrolly=Scrollbar(cat_frame,orient=VERTICAL)
        scrollx=Scrollbar(cat_frame,orient=HORIZONTAL)
        
        self.category_table=ttk.Treeview(cat_frame,columns=("cid","name"),yscrollcommand=scrolly.set,xscrollcommand=scrollx.set)
        scrollx.pack(side=BOTTOM,fill=X)
        scrolly.pack(side=RIGHT,fill=Y)
        scrollx.config(command=self.category_table.xview)
        scrolly.config(command=self.category_table.yview)
        self.category_table.heading("cid",text="C ID")
        self.category_table.heading("name",text="Name")
       
        self.category_table["show"]="headings"
        
        self.category_table.column("cid",width=90)
        self.category_table.column("name",width=100)
        
        self.category_table.pack(fill=BOTH,expand=1)
        self.category_table.bind("<ButtonRelease-1>",self.get_data)
        
        self.show()
     #==============================================================================================
     
    def add(self): 
      con=sqlite3.connect(database=DB_FILE)
      cur=con.cursor()
      try:
          if self.var_name.get()=="":
            messagebox.showerror("Error","Category Name sholud be required",parent=self.root)
          else:
            cur.execute("Select * from category where name=?",(self.var_name.get(),))
            row=cur.fetchone()
            if row!=None:
              messagebox.showerror("Error","Category already present,try different",parent=self.root)
            else:
                cur.execute("Insert into category (name) values(?)",(self.var_name.get(),))
                con.commit()
                messagebox.showinfo("Success","Category Addedd Successfully",parent=self.root)
                self.show()
      except Exception as ex:
        messagebox.showerror("Error",f"Error due to : {str(ex)}",parent=self.root)  
    
    def show(self):
      con=sqlite3.connect(database=DB_FILE)
      cur=con.cursor()
      try:
        cur.execute("select * from category")
        rows=cur.fetchall()
        self.category_table.delete(*self.category_table.get_children())
        for row in rows:
          self.category_table.insert('',END,values=row)
        
      except Exception as ex:
        messagebox.showerror("Error",f"Error due to : {str(ex)}",parent=self.root)
          
    
    def get_data(self,ev):
        f=self.category_table.focus()
        content=(self.category_table.item(f))
        row=content['values'] 
          
        self.var_cat_id.set(row[0])
        self.var_name.set(row[1])
    
    def back(self):
        self.root.destroy()

    def delete(self):
      con=sqlite3.connect(database=DB_FILE)
      cur=con.cursor()
      try:
          if self.var_cat_id.get()=="":
            messagebox.showerror("Error","please select or  ctegory from the list",parent=self.root)
          else:
            cur.execute("Select * from category where cid=?",(self.var_cat_id.get(),))
            row=cur.fetchone()
            if row==None:
              messagebox.showerror("Error","Error,please try again",parent=self.root)
            else:
                op=messagebox.askyesno("Confirim","Do you really want to delete?",parent=self.root)
                if op==True:
                   cur.execute("delete from category where cid=?",(self.var_cat_id.get(),))
                   con.commit()
                   messagebox.showinfo("Delete","Category Delete successfully",parent=self.root)
                  
                   self.show()
                   self.var_cat_id.set("")
                   self.var_name.set("")
      except Exception as ex:
        messagebox.showerror("Error",f"Error due to : {str(ex)}",parent=self.root)  
       
    
        
if __name__=="__main__":
   if "--tk" in sys.argv:
      root=Tk()
      obj=categoryClass(root)
      root.mainloop()
   else:
      sys.path.insert(0, str(Path(__file__).resolve().parent))
      from web_app import launch_web

      launch_web("/dashboard#categories")    