import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk, ImageEnhance
import psycopg2
import bcrypt
import re
import os
from main_menu import show_main_menu

BG_DEEP_GREEN = "#03340f"
BTN_VIBRANT_GREEN = "#147a16"
BTN_HOVER_GREEN = "#1a961c"
TEXT_GREY = "#808080"

DB_CONFIG = {
    "dbname": "postgres",
    "user": "postgres",
    "password": "Radiant0412",
    "host": "localhost",
    "port": "5432"
}

class RecordsApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Office of the Adjutant - Philippine Army")
        self.root.geometry("800x600")
        self.root.configure(bg=BG_DEEP_GREEN)
        self.root.minsize(600, 500)

        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TCombobox', fieldbackground='white', background='white', borderwidth=0, relief='flat', padding=0)

        self.current_screen = "login"
        self.inputs = {
            "login_user": "Username",
            "login_pass": "Password",
            "signup_user": "Username",
            "signup_pass": "Password",
            "signup_confirm": "Confirm Password",
        }
        
        self.entries = {}

        self.canvas = tk.Canvas(self.root, bg=BG_DEEP_GREEN, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self.draw_ui)
        self.root.bind("<Return>", self.on_enter_pressed)

    def on_enter_pressed(self, event):
        if self.current_screen == "login":
            self.handle_login()
        elif self.current_screen == "signup":
            self.handle_signup()

    def setup_background(self, width, height):
        try:
            img = Image.open(r"assets\ooa_logo.png").convert("RGBA")
            size = int(height * 0.85)
            img = img.resize((size, size), Image.LANCZOS)
            alpha = img.split()[3]
            alpha = ImageEnhance.Brightness(alpha).enhance(0.10)
            img.putalpha(alpha)
            self.bg_photo = ImageTk.PhotoImage(img)
            self.canvas.create_image(width//2, height//2, image=self.bg_photo, anchor="center")
        except Exception:
            pass 

    def draw_rounded_rect(self, x1, y1, x2, y2, radius, color):
        points = [x1+radius, y1, x1+radius, y1, x2-radius, y1, x2-radius, y1, x2, y1, x2, y1+radius, x2, y1+radius, x2, y2-radius, x2, y2-radius, x2,
                  y2, x2-radius, y2, x2-radius, y2, x1+radius, y2, x1+radius, y2, x1, y2, x1, y2-radius, x1, y2-radius, x1, y1+radius, x1, y1+radius, x1, y1]
        return self.canvas.create_polygon(points, fill=color, smooth=True)

    def manage_placeholder(self, entry, event_type, key, is_password=False):
        current = entry.get()
        if "confirm" in key:
            default_text = "Confirm Password"
        elif "pass" in key:
            default_text = "Password"
        else:
            default_text = "Username"

        if event_type == "in":
            if current == default_text:
                entry.delete(0, tk.END)
                entry.config(fg="black")
                if is_password:
                    entry.config(show="●")
        elif event_type == "out":
            if not current:
                entry.insert(0, default_text)
                entry.config(fg=TEXT_GREY)
                if is_password:
                    entry.config(show="")

    def switch_screen(self, screen_name):
        self.current_screen = screen_name
        self.draw_ui()

    def handle_login(self):
        user = self.entries["login_user"].get()
        pwd = self.entries["login_pass"].get()

        if user == "Username" or pwd == "Password" or not user or not pwd:
            messagebox.showerror("Error", "Please enter both username and password.")
            return

        conn = None
        cur = None
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            cur = conn.cursor()
            cur.execute("SELECT password FROM users WHERE username = %s", (user,))
            result = cur.fetchone()
            
            if result and bcrypt.checkpw(pwd.encode('utf-8'), result[0].encode('utf-8')):
                self.root.destroy() 
                show_main_menu(user) 
            else:
                messagebox.showerror("Error", "Invalid username or password.")
                self.entries["login_pass"].delete(0, tk.END)
                self.entries["login_pass"].focus_set()
                
        except psycopg2.Error as e:
            messagebox.showerror("Database Error", f"Could not connect to database: {e}")
        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()

    def handle_signup(self):
        user = self.entries["signup_user"].get()
        pwd = self.entries["signup_pass"].get()
        confirm = self.entries["signup_confirm"].get()

        if user == "Username" or pwd == "Password" or not user or not pwd:
            messagebox.showerror("Error", "Please fill out all fields.")
            return
            
        if not re.match("^[a-zA-Z0-9_.-]+$", user):
            messagebox.showerror("Error", "Username can only contain letters, numbers, underscores, and dashes.")
            return

        if len(pwd) < 8:
            messagebox.showerror("Error", "Password must be at least 8 characters long.")
            return

        if pwd != confirm:
            messagebox.showerror("Error", "Passwords do not match!")
            self.entries["signup_pass"].delete(0, tk.END)
            self.entries["signup_confirm"].delete(0, tk.END)
            self.entries["signup_pass"].focus_set()
            return

        hashed_pwd = bcrypt.hashpw(pwd.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        conn = None
        cur = None
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            cur = conn.cursor()
            
            cur.execute("SELECT id FROM users WHERE username = %s", (user,))
            if cur.fetchone():
                messagebox.showerror("Error", "Username already exists!")
                return
                
            cur.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (user, hashed_pwd))
            conn.commit()
            
            messagebox.showinfo("Success", "Account created successfully! You can now log in.")
            self.switch_screen("login")
            
        except psycopg2.Error as e:
            messagebox.showerror("Database Error", f"Could not save to database: {e}")
        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()

    def draw_ui(self, event=None):
        self.canvas.delete("all")
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        cx, cy = w // 2, h // 2

        self.setup_background(w, h)

        if self.current_screen == "login":
            self.canvas.create_text(cx, cy - 180, text="ID MONITORING SYSTEM", fill="white", font=("Arial", 28, "bold"))
            self.render_login(cx, cy)
        else:
            self.canvas.create_text(cx, cy - 180, text="Create New Account", fill="white", font=("Arial", 28, "bold"))
            self.render_signup(cx, cy)

    def render_login(self, cx, cy):
        y_offsets = [(-120, -75, -97, "login_user", False), (-55, -10, -32, "login_pass", True)]
        
        for y1, y2, wy, key, is_p in y_offsets:
            self.draw_rounded_rect(cx-130, cy+y1, cx+130, cy+y2, 10, "white")
            ent = tk.Entry(self.root, font=("Arial", 14), width=18, justify='center', bd=0, highlightthickness=0)
            ent.insert(0, self.inputs[key])
            ent.config(fg=TEXT_GREY if self.inputs[key] in ["Username", "Password"] else "black")
            if is_p and self.inputs[key] != "Password":
                ent.config(show="●")
            ent.bind("<FocusIn>", lambda e, en=ent, k=key, ip=is_p: self.manage_placeholder(en, "in", k, ip))
            ent.bind("<FocusOut>", lambda e, en=ent, k=key, ip=is_p: self.manage_placeholder(en, "out", k, ip))
            self.canvas.create_window(cx, cy+wy, window=ent)
            self.entries[key] = ent 

        self.draw_rounded_rect(cx-130, cy+10, cx+130, cy+55, 10, BTN_VIBRANT_GREEN)
        login_btn = tk.Button(self.root, text="Login", font=("Arial", 14, "bold"), bg=BTN_VIBRANT_GREEN,
                              fg="white", bd=0, activebackground=BTN_HOVER_GREEN, cursor="hand2", command=self.handle_login)
        self.canvas.create_window(cx, cy+33, window=login_btn, width=260, height=45)

        lbl = self.canvas.create_text(cx, cy+85, text="Create New Account", fill="white", font=("Arial", 15, "bold"))
        self.canvas.tag_bind(lbl, "<Button-1>", lambda e: self.switch_screen("signup"))
        self.canvas.tag_bind(lbl, "<Enter>", lambda e: self.canvas.itemconfig(lbl, fill=BTN_HOVER_GREEN))
        self.canvas.tag_bind(lbl, "<Leave>", lambda e: self.canvas.itemconfig(lbl, fill="white"))

    def render_signup(self, cx, cy):
        y_pos = [(-120, -75, -97, "signup_user", False), (-55, -10, -32, "signup_pass", True), (10, 55, 33, "signup_confirm", True)]
        
        for y1, y2, wy, key, is_p in y_pos:
            self.draw_rounded_rect(cx-130, cy+y1, cx+130, cy+y2, 10, "white")
            ent = tk.Entry(self.root, font=("Arial", 14), width=18, justify='center', bd=0, highlightthickness=0)
            ent.insert(0, self.inputs[key])
            is_def = self.inputs[key] in ["Username", "Password", "Confirm Password"]
            ent.config(fg=TEXT_GREY if is_def else "black")
            if is_p and not is_def:
                ent.config(show="●")
            ent.bind("<FocusIn>", lambda e, en=ent, k=key, ip=is_p: self.manage_placeholder(en, "in", k, ip))
            ent.bind("<FocusOut>", lambda e, en=ent, k=key, ip=is_p: self.manage_placeholder(en, "out", k, ip))
            self.canvas.create_window(cx, cy+wy, window=ent)
            self.entries[key] = ent 

        self.draw_rounded_rect(cx-130, cy+75, cx+130, cy+120, 10, BTN_VIBRANT_GREEN)
        reg_btn = tk.Button(self.root, text="Register", font=("Arial", 14, "bold"), bg=BTN_VIBRANT_GREEN,
                            fg="white", bd=0, activebackground=BTN_HOVER_GREEN, cursor="hand2", command=self.handle_signup)
        self.canvas.create_window(cx, cy+98, window=reg_btn, width=260, height=45)

        lbl = self.canvas.create_text(cx, cy+150, text="Sign In", fill="white", font=("Arial", 15, "bold"))
        self.canvas.tag_bind(lbl, "<Button-1>", lambda e: self.switch_screen("login"))
        self.canvas.tag_bind(lbl, "<Enter>", lambda e: self.canvas.itemconfig(lbl, fill=BTN_HOVER_GREEN))
        self.canvas.tag_bind(lbl, "<Leave>", lambda e: self.canvas.itemconfig(lbl, fill="white"))

if __name__ == "__main__":
    window = tk.Tk()
    app = RecordsApp(window)
    window.mainloop()