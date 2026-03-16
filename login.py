import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk, ImageEnhance
import psycopg2
import bcrypt
import re
import os
import pyotp
import qrcode
import secrets
from datetime import datetime, timedelta
from dotenv import load_dotenv
from main_menu import show_main_menu

load_dotenv()

BG_DEEP_GREEN = "#03340f"
BTN_VIBRANT_GREEN = "#147a16"
BTN_HOVER_GREEN = "#1a961c"
TEXT_GREY = "#808080"

DB_CONFIG = {
    "dbname": os.environ.get("DB_NAME", "postgres"),
    "user": os.environ.get("DB_USER", "postgres"),
    "password": os.environ.get("DB_PASSWORD", "Radiant0412"),
    "host": os.environ.get("DB_HOST", "localhost"),
    "port": os.environ.get("DB_PORT", "5432")
}

def ensure_user_security_columns():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        conn.autocommit = True
        cur = conn.cursor()
        try: cur.execute("ALTER TABLE users ADD COLUMN session_token VARCHAR(255);")
        except: pass
        try: cur.execute("ALTER TABLE users ADD COLUMN session_expires_at TIMESTAMP;")
        except: pass
        cur.close()
        conn.close()
    except: pass

ensure_user_security_columns()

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
        self.last_screen = ""
        self.last_w = 0
        self.last_h = 0
        
        self.inputs = {
            "login_user": "Username",
            "login_pass": "Password",
            "login_totp": "6-Digit Authenticator Code",
            "signup_user": "Username",
            "signup_pass": "Password",
            "signup_confirm": "Confirm Password",
            "forgot_user": "Username",
            "forgot_totp": "6-Digit Authenticator Code",
            "forgot_new_pass": "New Password"
        }
        
        self.entries = {}
        self.reset_username = None
        self.pending_2fa_user = None

        self.canvas = tk.Canvas(self.root, bg=BG_DEEP_GREEN, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self.draw_ui)
        self.root.bind("<Return>", self.on_enter_pressed)

    def on_enter_pressed(self, event):
        if self.current_screen == "login":
            self.handle_login()
        elif self.current_screen == "login_2fa":
            self.handle_login_2fa()
        elif self.current_screen == "signup":
            self.handle_signup()
        elif self.current_screen == "forgot_pass":
            self.handle_verify_username()
        elif self.current_screen == "reset_pass":
            self.handle_reset_pass()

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

    def get_default_text(self, key):
        if "confirm" in key: return "Confirm Password"
        elif "new_pass" in key: return "New Password"
        elif "pass" in key: return "Password"
        elif "totp" in key: return "6-Digit Authenticator Code"
        else: return "Username"

    def manage_placeholder(self, entry, event_type, key, is_password=False):
        current = entry.get()
        default_text = self.get_default_text(key)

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

    def display_qr_code(self, uri, secret):
        qr_win = tk.Toplevel(self.root)
        qr_win.title("Setup Authenticator")
        qr_win.geometry("400x480")
        qr_win.configure(bg=BG_DEEP_GREEN)
        qr_win.grab_set()

        lbl_title = tk.Label(qr_win, text="Scan with Google Authenticator", bg=BG_DEEP_GREEN, fg="white", font=("Arial", 14, "bold"))
        lbl_title.pack(pady=(20, 10))

        img = qrcode.make(uri)
        img = img.resize((250, 250), Image.LANCZOS)
        photo = ImageTk.PhotoImage(img)

        lbl_img = tk.Label(qr_win, image=photo, bg=BG_DEEP_GREEN)
        lbl_img.image = photo 
        lbl_img.pack()

        lbl_secret = tk.Label(qr_win, text=f"Or enter manually:\n{secret}", bg=BG_DEEP_GREEN, fg="white", font=("Arial", 12))
        lbl_secret.pack(pady=15)

        btn_done = tk.Button(qr_win, text="Done", font=("Arial", 12, "bold"), bg=BTN_VIBRANT_GREEN, fg="white", bd=0, activebackground=BTN_HOVER_GREEN, cursor="hand2", command=qr_win.destroy, width=15)
        btn_done.pack(pady=10)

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
                self.pending_2fa_user = user
                self.switch_screen("login_2fa") 
            else:
                messagebox.showerror("Error", "Invalid username or password.")
                self.entries["login_pass"].delete(0, tk.END)
                self.entries["login_pass"].focus_set()
                
        except psycopg2.Error as e:
            messagebox.showerror("Database Error", f"Could not connect to database: {e}")
        finally:
            if cur: cur.close()
            if conn: conn.close()

    def handle_login_2fa(self):
        entered_totp = self.entries["login_totp"].get()

        if entered_totp == "6-Digit Authenticator Code" or not entered_totp.isdigit() or len(entered_totp) != 6:
            messagebox.showerror("Error", "Please enter a valid 6-digit code.")
            return

        conn = None
        cur = None
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            cur = conn.cursor()
            cur.execute("SELECT totp_secret FROM users WHERE username = %s", (self.pending_2fa_user,))
            result = cur.fetchone()

            if result and result[0]:
                totp = pyotp.TOTP(result[0])
                if totp.verify(entered_totp):
                    session_token = secrets.token_urlsafe(32)
                    expires_at = datetime.now() + timedelta(hours=8)
                    cur.execute("UPDATE users SET session_token = %s, session_expires_at = %s WHERE username = %s", (session_token, expires_at, self.pending_2fa_user))
                    conn.commit()

                    self.root.destroy() 
                    show_main_menu(session_token) 
                else:
                    messagebox.showerror("Error", "Invalid Authenticator Code.")
                    self.entries["login_totp"].delete(0, tk.END)
            else:
                messagebox.showerror("Error", "No 2FA configuration found for this account.")
        except psycopg2.Error as e:
            messagebox.showerror("Database Error", f"Could not verify code: {e}")
        finally:
            if cur: cur.close()
            if conn: conn.close()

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
        totp_secret = pyotp.random_base32()

        conn = None
        cur = None
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            cur = conn.cursor()
            
            cur.execute("SELECT id FROM users WHERE username = %s", (user,))
            if cur.fetchone():
                messagebox.showerror("Error", "Username already exists!")
                return
                
            cur.execute("INSERT INTO users (username, password, totp_secret) VALUES (%s, %s, %s)", (user, hashed_pwd, totp_secret))
            conn.commit()
            
            totp = pyotp.TOTP(totp_secret)
            uri = totp.provisioning_uri(name=user, issuer_name="ID Monitoring System")
            
            messagebox.showinfo("Success", "Account created successfully! Please configure your Authenticator app next.")
            self.display_qr_code(uri, totp_secret)
            self.switch_screen("login")
            
        except psycopg2.Error as e:
            messagebox.showerror("Database Error", f"Could not save to database: {e}")
        finally:
            if cur: cur.close()
            if conn: conn.close()

    def handle_verify_username(self):
        user = self.entries["forgot_user"].get()
        if user == "Username" or not user:
            messagebox.showerror("Error", "Please enter your username.")
            return

        conn = None
        cur = None
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            cur = conn.cursor()
            cur.execute("SELECT id FROM users WHERE username = %s", (user,))
            if cur.fetchone():
                self.reset_username = user
                self.switch_screen("reset_pass")
            else:
                messagebox.showerror("Error", "Username not found in the system.")
        except psycopg2.Error as e:
            messagebox.showerror("Database Error", f"Could not connect to database: {e}")
        finally:
            if cur: cur.close()
            if conn: conn.close()

    def handle_reset_pass(self):
        entered_totp = self.entries["forgot_totp"].get()
        new_pass = self.entries["forgot_new_pass"].get()

        if entered_totp == "6-Digit Authenticator Code" or not entered_totp.isdigit() or len(entered_totp) != 6:
            messagebox.showerror("Error", "Please enter a valid 6-digit code.")
            return

        if len(new_pass) < 8 or new_pass == "New Password":
            messagebox.showerror("Error", "Password must be at least 8 characters long.")
            return

        conn = None
        cur = None
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            cur = conn.cursor()
            cur.execute("SELECT totp_secret FROM users WHERE username = %s", (self.reset_username,))
            result = cur.fetchone()

            if result and result[0]:
                totp = pyotp.TOTP(result[0])
                if not totp.verify(entered_totp):
                    messagebox.showerror("Error", "Invalid Authenticator Code. Please try again.")
                    return
                
                hashed_pwd = bcrypt.hashpw(new_pass.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                cur.execute("UPDATE users SET password = %s WHERE username = %s", (hashed_pwd, self.reset_username))
                conn.commit()
                messagebox.showinfo("Success", "Password reset successfully! You can now log in.")
                self.switch_screen("login")
            else:
                messagebox.showerror("Error", "No TOTP secret found for this account.")
        except psycopg2.Error as e:
            messagebox.showerror("Database Error", f"Could not update database: {e}")
        finally:
            if cur: cur.close()
            if conn: conn.close()

    def draw_ui(self, event=None):
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        if w <= 1 or h <= 1:
            return
            
        if self.last_w == w and self.last_h == h and self.last_screen == self.current_screen:
            return

        self.last_w = w
        self.last_h = h
        self.last_screen = self.current_screen

        focused_widget = self.root.focus_get()
        focused_key = None

        for key, ent in self.entries.items():
            try:
                if ent.winfo_exists():
                    self.inputs[key] = ent.get()
                    if ent == focused_widget:
                        focused_key = key
                ent.destroy()
            except tk.TclError:
                pass
        self.entries.clear()

        self.canvas.delete("all")
        cx, cy = w // 2, h // 2

        self.setup_background(w, h)

        if self.current_screen == "login":
            self.canvas.create_text(cx, cy - 180, text="ID MONITORING SYSTEM", fill="white", font=("Arial", 28, "bold"))
            self.render_login(cx, cy)
        elif self.current_screen == "login_2fa":
            self.render_login_2fa(cx, cy)
        elif self.current_screen == "signup":
            self.canvas.create_text(cx, cy - 180, text="Create New Account", fill="white", font=("Arial", 28, "bold"))
            self.render_signup(cx, cy)
        elif self.current_screen == "forgot_pass":
            self.canvas.create_text(cx, cy - 180, text="Forgot Password", fill="white", font=("Arial", 28, "bold"))
            self.render_forgot_pass(cx, cy)
        elif self.current_screen == "reset_pass":
            self.canvas.create_text(cx, cy - 180, text="Reset Password", fill="white", font=("Arial", 28, "bold"))
            self.render_reset_pass(cx, cy)

        if focused_key and focused_key in self.entries:
            self.entries[focused_key].focus_set()
            self.entries[focused_key].icursor(tk.END)

    def render_input_fields(self, cx, cy, y_offsets):
        for y1, y2, wy, key, is_p in y_offsets:
            self.draw_rounded_rect(cx-130, cy+y1, cx+130, cy+y2, 10, "white")
            ent = tk.Entry(self.root, font=("Arial", 14), width=18, justify='center', bd=0, highlightthickness=0)
            
            default_text = self.get_default_text(key)
            ent.insert(0, self.inputs.get(key, default_text))
            
            is_def = self.inputs.get(key) == default_text
            ent.config(fg=TEXT_GREY if is_def else "black")
            
            if is_p and not is_def:
                ent.config(show="●")
                
            ent.bind("<FocusIn>", lambda e, en=ent, k=key, ip=is_p: self.manage_placeholder(en, "in", k, ip))
            ent.bind("<FocusOut>", lambda e, en=ent, k=key, ip=is_p: self.manage_placeholder(en, "out", k, ip))
            self.canvas.create_window(cx, cy+wy, window=ent)
            self.entries[key] = ent

    def render_login(self, cx, cy):
        y_offsets = [(-120, -75, -97, "login_user", False), (-55, -10, -32, "login_pass", True)]
        self.render_input_fields(cx, cy, y_offsets)

        self.draw_rounded_rect(cx-130, cy+10, cx+130, cy+55, 10, BTN_VIBRANT_GREEN)
        login_btn = tk.Button(self.root, text="Login", font=("Arial", 14, "bold"), bg=BTN_VIBRANT_GREEN,
                              fg="white", bd=0, activebackground=BTN_HOVER_GREEN, cursor="hand2", command=self.handle_login)
        self.canvas.create_window(cx, cy+33, window=login_btn, width=260, height=45)

        lbl_create = self.canvas.create_text(cx, cy+85, text="Create New Account", fill="white", font=("Arial", 15, "bold"))
        self.canvas.tag_bind(lbl_create, "<Button-1>", lambda e: self.switch_screen("signup"))
        self.canvas.tag_bind(lbl_create, "<Enter>", lambda e: self.canvas.itemconfig(lbl_create, fill=BTN_HOVER_GREEN))
        self.canvas.tag_bind(lbl_create, "<Leave>", lambda e: self.canvas.itemconfig(lbl_create, fill="white"))

        lbl_forgot = self.canvas.create_text(cx, cy+115, text="Forgot Password?", fill="white", font=("Arial", 12, "underline"))
        self.canvas.tag_bind(lbl_forgot, "<Button-1>", lambda e: self.switch_screen("forgot_pass"))
        self.canvas.tag_bind(lbl_forgot, "<Enter>", lambda e: self.canvas.itemconfig(lbl_forgot, fill=BTN_HOVER_GREEN))
        self.canvas.tag_bind(lbl_forgot, "<Leave>", lambda e: self.canvas.itemconfig(lbl_forgot, fill="white"))

    def render_login_2fa(self, cx, cy):
        self.canvas.create_text(cx, cy - 180, text="2-Step Verification", fill="white", font=("Arial", 28, "bold"))
        self.canvas.create_text(cx, cy - 130, text=f"Enter the code from your Authenticator App\nfor {self.pending_2fa_user}", fill="white", font=("Arial", 12), justify="center")

        y_pos = [(-55, -10, -32, "login_totp", False)]
        self.render_input_fields(cx, cy, y_pos)

        self.draw_rounded_rect(cx-130, cy+10, cx+130, cy+55, 10, BTN_VIBRANT_GREEN)
        btn = tk.Button(self.root, text="Verify", font=("Arial", 14, "bold"), bg=BTN_VIBRANT_GREEN, fg="white", bd=0, activebackground=BTN_HOVER_GREEN, cursor="hand2", command=self.handle_login_2fa)
        self.canvas.create_window(cx, cy+33, window=btn, width=260, height=45)

        lbl = self.canvas.create_text(cx, cy+85, text="Back to Login", fill="white", font=("Arial", 15, "bold"))
        self.canvas.tag_bind(lbl, "<Button-1>", lambda e: self.switch_screen("login"))
        self.canvas.tag_bind(lbl, "<Enter>", lambda e: self.canvas.itemconfig(lbl, fill=BTN_HOVER_GREEN))
        self.canvas.tag_bind(lbl, "<Leave>", lambda e: self.canvas.itemconfig(lbl, fill="white"))

    def render_signup(self, cx, cy):
        y_pos = [(-120, -75, -97, "signup_user", False), (-55, -10, -32, "signup_pass", True), (10, 55, 33, "signup_confirm", True)]
        self.render_input_fields(cx, cy, y_pos)

        self.draw_rounded_rect(cx-130, cy+75, cx+130, cy+120, 10, BTN_VIBRANT_GREEN)
        reg_btn = tk.Button(self.root, text="Register", font=("Arial", 14, "bold"), bg=BTN_VIBRANT_GREEN,
                            fg="white", bd=0, activebackground=BTN_HOVER_GREEN, cursor="hand2", command=self.handle_signup)
        self.canvas.create_window(cx, cy+98, window=reg_btn, width=260, height=45)

        lbl = self.canvas.create_text(cx, cy+150, text="Sign In", fill="white", font=("Arial", 15, "bold"))
        self.canvas.tag_bind(lbl, "<Button-1>", lambda e: self.switch_screen("login"))
        self.canvas.tag_bind(lbl, "<Enter>", lambda e: self.canvas.itemconfig(lbl, fill=BTN_HOVER_GREEN))
        self.canvas.tag_bind(lbl, "<Leave>", lambda e: self.canvas.itemconfig(lbl, fill="white"))

    def render_forgot_pass(self, cx, cy):
        y_pos = [(-55, -10, -32, "forgot_user", False)]
        self.render_input_fields(cx, cy, y_pos)

        self.draw_rounded_rect(cx-130, cy+10, cx+130, cy+55, 10, BTN_VIBRANT_GREEN)
        btn = tk.Button(self.root, text="Verify Username", font=("Arial", 14, "bold"), bg=BTN_VIBRANT_GREEN, fg="white", bd=0, activebackground=BTN_HOVER_GREEN, cursor="hand2", command=self.handle_verify_username)
        self.canvas.create_window(cx, cy+33, window=btn, width=260, height=45)

        lbl = self.canvas.create_text(cx, cy+85, text="Back to Login", fill="white", font=("Arial", 15, "bold"))
        self.canvas.tag_bind(lbl, "<Button-1>", lambda e: self.switch_screen("login"))
        self.canvas.tag_bind(lbl, "<Enter>", lambda e: self.canvas.itemconfig(lbl, fill=BTN_HOVER_GREEN))
        self.canvas.tag_bind(lbl, "<Leave>", lambda e: self.canvas.itemconfig(lbl, fill="white"))

    def render_reset_pass(self, cx, cy):
        y_pos = [(-120, -75, -97, "forgot_totp", False), (-55, -10, -32, "forgot_new_pass", True)]
        self.render_input_fields(cx, cy, y_pos)

        self.draw_rounded_rect(cx-130, cy+10, cx+130, cy+55, 10, BTN_VIBRANT_GREEN)
        btn = tk.Button(self.root, text="Reset Password", font=("Arial", 14, "bold"), bg=BTN_VIBRANT_GREEN, fg="white", bd=0, activebackground=BTN_HOVER_GREEN, cursor="hand2", command=self.handle_reset_pass)
        self.canvas.create_window(cx, cy+33, window=btn, width=260, height=45)

        lbl = self.canvas.create_text(cx, cy+85, text="Cancel", fill="white", font=("Arial", 15, "bold"))
        self.canvas.tag_bind(lbl, "<Button-1>", lambda e: self.switch_screen("login"))
        self.canvas.tag_bind(lbl, "<Enter>", lambda e: self.canvas.itemconfig(lbl, fill=BTN_HOVER_GREEN))
        self.canvas.tag_bind(lbl, "<Leave>", lambda e: self.canvas.itemconfig(lbl, fill="white"))

if __name__ == "__main__":
    window = tk.Tk()
    app = RecordsApp(window)
    window.mainloop()