from tkinter import*
from tkinter import ttk,messagebox
from PIL import Image,ImageTk
#from dashboard import RPAH
import os
class loginclass:
    def __init__(self,root):
        self.root=root
        self.root.title("login Window")
        self.root.geometry("1350x700+0+0")
        self.root.config(bg="#00FFFF")
        
        
         #=====login from=======
        login_frame=Frame(self.root,bg="lightyellow",bd=40)
        login_frame.place(x=380,y=100,height=500,width=700)
    
         
    
        title=Label(login_frame,text=" Login Here",font=("time new roman",20,"bold"),bg="skyblue",fg="#E6E6FA",bd=3,relief=RIDGE).place(x=8,y=0,width=600,height=60)
        
        
        email=Label(login_frame,text="Username :",font=("time new roman",25,"bold"),bg="lightyellow",fg="#B00857").place(x=20,y=100)
        self.txt_email=Entry(login_frame,font=("time new roman",15),bg="lightgray")
        self.txt_email.place(x=220,y=100,width=250,height=40)
        
        password=Label(login_frame,text="Password :",font=("time new roman",25,"bold"),bg="lightyellow",fg="#B00857").place(x=20,y=200)
        self.txt_password=Entry(login_frame,font=("time new roman",15),bg="lightgray")
        self.txt_password.place(x=220,y=200,width=250,height=40)
        
        btn_login=Button(login_frame,text="Login",command=self.login,font=("time new roman",15,"bold"),fg="white",bg="skyblue").place(x=220,y=300,width=200,height=50)
        
    def login(self):
        if self.txt_email.get()=='nayan' and self.txt_password.get()=='nayan':
            self.root.destroy()
            os.system(f'python "{os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard.py")}"')
            #self.dashboard()
        elif self.txt_email.get()=='' and self.txt_password.get()=='':
            messagebox.showerror('Error',"All fields are required",parent=self.root)
        else:
            messagebox.showerror('Error',"Username or Password Incorrect",parent=self.root)

            
    #def dashboard(self):
    #    self.new_win=Toplevel(self.root)
    #    self.new_obj=RPAH(self.new_win)
        
root=Tk()
obj=loginclass(root)
root.mainloop()