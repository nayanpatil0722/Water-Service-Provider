from tkinter import*
from tkinter import ttk,messagebox
from pathlib import Path
import sqlite3
import sys

DB_FILE = str(Path(__file__).resolve().parent / "wsp.db")

class Productclass:
    def __init__(self,root):
        self.root=root
        self.root.title("Water Service Provider - Products")
        self.root.geometry("1100x500+220+130")
        self.root.config(bg="#F4F9FE")
        self.root.focus_force()
        #=================================
        self.var_searchby=StringVar()
        self.var_searchtxt=StringVar()
        
        
        self.var_pid=StringVar()
        self.var_cat=StringVar()
        self.var_cust=StringVar()
        self.cat_list=[]
        self.cust_list=[]
        self.fetch_cat_cust()
        self.var_name=StringVar()
        self.var_price=StringVar()
        self.var_qty=StringVar()
        self.var_status=StringVar()
       
        product_Frame=Frame(self.root,bd=1,relief=SOLID,bg="#FFFFFF")
        product_Frame.place(x=10,y=10,width=450,height=480)
        #=====title=====
        
        title=Label(product_Frame,text="Water Service Provider  •  Products",font=("Segoe UI",14,"bold"),bg="#041630",fg="white",pady=8).pack(side=TOP,fill=X)
    
      #======column1
        lbl_Category=Label(product_Frame,text="Category",font=("Segoe UI",12,"bold"),bg="#FFFFFF",fg="#071E3D").place(x=30,y=65)
        lbl_product_name=Label(product_Frame,text="Name",font=("Segoe UI",12,"bold"),bg="#FFFFFF",fg="#071E3D").place(x=30,y=115)
        lbl_Price=Label(product_Frame,text="Price",font=("Segoe UI",12,"bold"),bg="#FFFFFF",fg="#071E3D").place(x=30,y=165)
        lbl_qty=Label(product_Frame,text="Quantity",font=("Segoe UI",12,"bold"),bg="#FFFFFF",fg="#071E3D").place(x=30,y=215)
        lbl_Status=Label(product_Frame,text="Status",font=("Segoe UI",12,"bold"),bg="#FFFFFF",fg="#071E3D").place(x=30,y=265)
         #======column2
        cmb_cat=ttk.Combobox(product_Frame,textvariable=self.var_cat,values=self.cat_list,state='readonly',justify=CENTER,font=("Segoe UI",12))
        cmb_cat.place(x=150,y=65,width=230)
        cmb_cat.current(0)
        
        txt_name=Entry(product_Frame,textvariable=self.var_name,font=("Segoe UI",12),bg='#F4F9FE').place(x=150,y=115,width=230)
        txt_price=Entry(product_Frame,textvariable=self.var_price,font=("Segoe UI",12),bg='#F4F9FE').place(x=150,y=165,width=230)
        txt_qty=Entry(product_Frame,textvariable=self.var_qty,font=("Segoe UI",12),bg='#F4F9FE').place(x=150,y=215,width=230)
        
        cmb_status=ttk.Combobox(product_Frame,textvariable=self.var_status,values=("Active","Inactive"),state='readonly',justify=CENTER,font=("Segoe UI",12))
        cmb_status.place(x=150,y=265,width=230)
        cmb_status.current(0)
        
       
        #===buttons===
        btn_add=Button(product_Frame,text="Save",command=self.add,font=("Segoe UI",11,"bold"),bg="#0077C8",fg="white",bd=0,cursor="hand2").place(x=15,y=350,width=100,height=38)
        btn_update=Button(product_Frame,text="Update",command=self.update,font=("Segoe UI",11,"bold"),bg="#16A34A",fg="white",bd=0,cursor="hand2").place(x=125,y=400,width=100,height=38)
        btn_delete=Button(product_Frame,text="Delete",command=self.delete,font=("Segoe UI",11,"bold"),bg="#DC2626",fg="white",bd=0,cursor="hand2").place(x=235,y=400,width=100,height=38)
        btn_clear=Button(product_Frame,text="Clear",command=self.clear,font=("Segoe UI",11,"bold"),bg="#64748B",fg="white",bd=0,cursor="hand2").place(x=335,y=350,width=100,height=38)
        btn_back=Button(product_Frame,text="Back",command=self.back,font=("Segoe UI",11,"bold"),bg="#041630",fg="white",bd=0,cursor="hand2").place(x=235,y=350,width=90,height=38)
     #====searchfram====
        SearchFrame=LabelFrame(self.root,text="Search Product",font=("Segoe UI",11,"bold"),bd=1,relief=SOLID,bg="#FFFFFF",fg="#071E3D")
        SearchFrame.place(x=480,y=10,width=600,height=78)
      #====options===
        cmb_search=ttk.Combobox (SearchFrame,textvariable=self.var_searchby,values=("select","Category","Name"),state='readonly',justify=CENTER,font=("Segoe UI",12))
        cmb_search.place(x=10,y=12,width=180)
        cmb_search.current(0)
        
        txt_Search=Entry(SearchFrame,textvariable=self.var_searchtxt,font=("Segoe UI",12),bg="#F4F9FE").place(x=200,y=12,width=195)
        btn_Search=Button(SearchFrame,text="Search",command=self.search,font=("Segoe UI",11,"bold"),bg="#0077C8",fg="white",bd=0,cursor="hand2").place(x=410,y=10,width=150,height=32)
        
     #=========product detels
        
        p_frame=Frame(self.root,bd=3,relief=RIDGE)
        p_frame.place(x=480,y=100,width=600,height=390)
        
        scrolly=Scrollbar(p_frame,orient=VERTICAL)
        scrollx=Scrollbar(p_frame,orient=HORIZONTAL)
        
        self.productTable=ttk.Treeview(p_frame,columns=("pid","cat","name","price","qty","status"),yscrollcommand=scrolly.set,xscrollcommand=scrollx.set)
        scrollx.pack(side=BOTTOM,fill=X)
        scrolly.pack(side=RIGHT,fill=Y)
        scrollx.config(command=self.productTable.xview)
        scrolly.config(command=self.productTable.yview)
        self.productTable.heading("pid",text="Product ID")
        self.productTable.heading("cat",text="Category")
        self.productTable.heading("name",text="Name")
        self.productTable.heading("price",text="Price")
        self.productTable.heading("qty",text="Qty")
        self.productTable.heading("status",text="Status")
        
        self.productTable["show"]="headings"
        
        self.productTable.column("pid",width=90)
        self.productTable.column("cat",width=100)
        self.productTable.column("name",width=100)
        self.productTable.column("price",width=100)
        self.productTable.column("qty",width=100)
        self.productTable.column("status",width=100)
       
        
        self.productTable.pack(fill=BOTH,expand=1)
        self.productTable.bind("<ButtonRelease-1>",self.get_data)
        
        self.show()
        
    #============================================================================================================
    
    def fetch_cat_cust(self):
      self.cat_list.append("Empty")
      self.cust_list.append("Empty")
      con=sqlite3.connect(database=DB_FILE)
      cur=con.cursor()
      try: 
        cur.execute("Select name from Category")
        cat=cur.fetchall()
       
        if len(cat)>0:
           del self.cat_list[:]
           self.cat_list.append("Select")
           for i in cat:
               self.cat_list.append(i[0])
               
               cur.execute("Select name from customer")
        cust=cur.fetchall()
        if len(cust)>0:

           del self.cust_list[:]
           self.cust_list.append("Select")
           for i in cust:
               self.cust_list.append(i[0])
        
        
       
      except Exception as ex:
        messagebox.showerror("Error",f"Error due to : {str(ex)}",parent=self.root)
        
    
    
    def add(self): 
      con=sqlite3.connect(database=DB_FILE)
      cur=con.cursor()    
      try:
          if self.var_cat.get()=="Select" or self.var_cat.get()=="Empty" or self.var_cust.get()=="Select"or self.var_name.get()=="":
            messagebox.showerror("Error","All fields are be required",parent=self.root)
          else:
            cur.execute("Select * from product where name=?",(self.var_name.get(),))
            row=cur.fetchone()
            if row!=None:
              messagebox.showerror("Error","Product already present,try different",parent=self.root)
            else:
                cur.execute("Insert into product (cat,name,price,qty,status) values(?,?,?,?,?)",(
                                    self.var_cat.get(),
                                    self.var_name.get(),
                                    self.var_price.get(),
                                    self.var_qty.get(),
                                    self.var_status.get(),
                                    ))
                con.commit()
                messagebox.showinfo("Success","Product Addedd Successfully",parent=self.root)
                self.show()
      except Exception as ex:
        messagebox.showerror("Error",f"Error due to : {str(ex)}",parent=self.root)  
        
    def show(self):
      con=sqlite3.connect(database=DB_FILE)
      cur=con.cursor()
      try:
        cur.execute("select * from product")
        rows=cur.fetchall()
        self.productTable.delete(*self.productTable.get_children())
        for row in rows:
          self.productTable.insert('',END,values=row)
        
      except Exception as ex:
        messagebox.showerror("Error",f"Error due to : {str(ex)}",parent=self.root)
    
    
    def get_data(self,ev):
        f=self.productTable.focus()
        content=(self.productTable.item(f))
        row=content['values'] 
        self.var_pid.set(row[0]),
        self.var_cat.set(row[1]),
        self.var_name.set(row[2]),
        self.var_price.set(row[3]),
        self.var_qty.set(row[4]),
        self.var_status.set(row[5]),
        
    def update(self): 
      con=sqlite3.connect(database=DB_FILE)
      cur=con.cursor()
      try:
          if self.var_pid.get()=="":
            messagebox.showerror("Error","Please select product from list",parent=self.root)
          else:
            cur.execute("Select * from product where pid=?",(self.var_pid.get(),))
            row=cur.fetchone()
            if row==None:
              messagebox.showerror("Error","Invalide Product",parent=self.root)
            else:
                cur.execute("Update product set cat=?,name=?,price=?,qty=?,status=? where pid=?",(
                                    
                                    self.var_cat.get(),
                                    self.var_name.get(),
                                    self.var_price.get(),
                                    self.var_qty.get(),
                                    self.var_status.get(),
                                    self.var_pid.get(),
                ))
                con.commit()
                messagebox.showinfo("Success","product updated Successfully",parent=self.root)
                self.show()
      except Exception as ex:
        messagebox.showerror("Error",f"Error due to : {str(ex)}",parent=self.root)  
         
    
    def delete(self):
      con=sqlite3.connect(database=DB_FILE)
      cur=con.cursor()
      try:
          if self.var_pid.get()=="":
            messagebox.showerror("Error","Select Product from the list",parent=self.root)
          else:
            cur.execute("Select * from product where pid=?",(self.var_pid.get(),))
            row=cur.fetchone()
            if row==None:
              messagebox.showerror("Error","Invalide product",parent=self.root)
            else:
                op=messagebox.askyesno("Confirm","Do you really want to delete?",parent=self.root)
                if op==True:
                   cur.execute("delete from product where pid=?",(self.var_pid.get(),))
                   con.commit()
                   messagebox.showinfo("Delete","Product Delete successfully",parent=self.root)
                   self.clear()
        
      except Exception as ex:
        messagebox.showerror("Error",f"Error due to : {str(ex)}",parent=self.root)  
    
    def back(self):
        self.root.destroy()

    def clear(self):
        self.var_cat.set("Select"),
        self.var_name.set(""),
        self.var_price.set(""),
        self.var_qty.set(""),
        self.var_status.set("Active"),
        self.var_pid.set(""),
        self.var_searchtxt.set(""),
        self.var_searchby.set("Select"),
        self.show()
        
        
                                     
    
    def search(self):
        con=sqlite3.connect(database=DB_FILE)
        cur=con.cursor()
        try:
          if self.var_searchby.get()=="Select":
            messagebox.showerror("Error","Select Search By option",parent=self.root)
          elif self.var_searchtxt.get()=="":  
           messagebox.showerror("Error","Search input should be required",parent=self.root)
          else:
              cur.execute("select * from product Where "+self.var_searchby.get()+" LIKE '%"+self.var_searchtxt.get()+"%'")
              rows=cur.fetchall()
              if len(rows)!=0:
                 self.productTable.delete(*self.productTable.get_children())
                 for row in rows:
                    self.productTable.insert('',END,values=row)
              else:
                messagebox.showerror("Error","No record found!!!",parent=self.root)
        except Exception as ex:
          messagebox.showerror("Error",f"Error due to : {str(ex)}",parent=self.root)
          
    
         
if __name__ =="__main__":
    if "--tk" in sys.argv:
        root=Tk()
        obj=Productclass(root)
        root.mainloop()
    else:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from web_app import launch_web

        launch_web("/dashboard#products")
