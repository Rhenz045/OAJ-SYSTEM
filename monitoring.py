import customtkinter as ctk
from PIL import Image
import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import os
import subprocess
import sys
import psycopg2
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

BG_MAIN = "#107c14"
BG_PANEL = "#03340f"
BG_CARD = "#0b5d0e"
GREEN_BORDER = "#1ea21e"
BTN_GREEN = "#16a34a"
HEADER_GREEN = "#064e3b"

DB_CONFIG = {
    "dbname": os.environ.get("DB_NAME", "postgres"),
    "user": os.environ.get("DB_USER", "postgres"),
    "password": os.environ.get("DB_PASSWORD", "Radiant0412"),
    "host": os.environ.get("DB_HOST", "localhost"),
    "port": os.environ.get("DB_PORT", "5432")
}

def init_db():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS military_records (
                id SERIAL PRIMARY KEY,
                date_received TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                rank_name_serial VARCHAR(255),
                unit VARCHAR(255),
                contact_number VARCHAR(100),
                applicant_type VARCHAR(100),
                id_type VARCHAR(100),
                request_type VARCHAR(100),
                status VARCHAR(50) DEFAULT 'Pending'
            );
            CREATE TABLE IF NOT EXISTS dependent_records (
                id SERIAL PRIMARY KEY,
                date_received TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                mil_rank_name_serial VARCHAR(255),
                unit VARCHAR(255),
                dependent_first_name VARCHAR(255),
                contact_number VARCHAR(100),
                applicant_type VARCHAR(100),
                id_type VARCHAR(100),
                request_type VARCHAR(100),
                status VARCHAR(50) DEFAULT 'Pending'
            );
        """)
        conn.commit()
        cur.close()
        conn.close()
    except Exception:
        pass

init_db()

def ensure_db_columns():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        conn.autocommit = True
        cur = conn.cursor()
        for t in ['military_records', 'dependent_records']:
            try: cur.execute(f"ALTER TABLE {t} ADD COLUMN claim_status VARCHAR(50) DEFAULT 'Not Yet Claimed';")
            except Exception: pass
            try: cur.execute(f"ALTER TABLE {t} ADD COLUMN claimed_by VARCHAR(255);")
            except Exception: pass
            try: cur.execute(f"ALTER TABLE {t} ADD COLUMN claimed_date DATE;")
            except Exception: pass
            try: cur.execute(f"ALTER TABLE {t} ADD COLUMN is_deleted BOOLEAN DEFAULT FALSE;")
            except Exception: pass 
        cur.close()
        conn.close()
    except Exception:
        pass

ensure_db_columns()

session_token = sys.argv[1] if len(sys.argv) > 1 else None

if not session_token:
    root = tk.Tk()
    root.withdraw()
    messagebox.showerror("Unauthorized Access", "You must log in to access the system.")
    root.destroy()
    subprocess.Popen([sys.executable, "login.py"])
    sys.exit()

valid_session = False
display_name = ""
username = ""

try:
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute("SELECT username, session_expires_at FROM users WHERE session_token = %s", (session_token,))
    res = cur.fetchone()
    if res:
        username = res[0]
        expires_at = res[1]
        if expires_at and expires_at > datetime.now():
            valid_session = True
            display_name = username
            try:
                cur.execute("SELECT first_name FROM users WHERE username = %s", (username,))
                name_res = cur.fetchone()
                if name_res and name_res[0]:
                    display_name = name_res[0]
            except Exception:
                conn.rollback()
    cur.close()
    conn.close()
except Exception:
    pass

if not valid_session:
    root = tk.Tk()
    root.withdraw()
    messagebox.showerror("Session Expired", "Your session has expired or is invalid. Please log in again.")
    root.destroy()
    subprocess.Popen([sys.executable, "login.py"])
    sys.exit()

live_search_popup = None
selected_main_row = []
current_main_rows = []

def on_main_row_click(frames):
    global selected_main_row
    for f in selected_main_row:
        if f.winfo_exists():
            f.configure(fg_color="white")
    for f in frames:
        if f.winfo_exists():
            f.configure(fg_color="#e5e7eb")
    selected_main_row = frames

class CustomConfirmDialog(ctk.CTkToplevel):
    def __init__(self, master=None, title="Confirm", text="Are you sure?", **kwargs):
        super().__init__(master, **kwargs)
        self.title(title)
        self.geometry("450x200")
        self.resizable(False, False)
        self.result = False
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self.label = ctk.CTkLabel(self, text=text, font=("Arial", 18, "bold"))
        self.label.grid(row=0, column=0, pady=(30, 10))
        
        self.btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.btn_frame.grid(row=1, column=0, pady=(0, 20))
        
        self.yes_btn = ctk.CTkButton(self.btn_frame, text="Delete", fg_color="#dc2626", hover_color="#991b1b", command=self.on_yes, width=120, height=40, font=("Arial", 16, "bold"))
        self.yes_btn.pack(side="left", padx=15)
        
        self.no_btn = ctk.CTkButton(self.btn_frame, text="Cancel", fg_color="#4b5563", hover_color="#374151", command=self.on_no, width=120, height=40, font=("Arial", 16, "bold"))
        self.no_btn.pack(side="right", padx=15)
        
    def on_yes(self):
        self.result = True
        self.destroy()
        
    def on_no(self):
        self.result = False
        self.destroy()
        
    def get_result(self):
        self.grab_set()
        self.wait_window()
        return self.result

class CustomEditDialog(ctk.CTkToplevel):
    def __init__(self, master, current_data, is_military, **kwargs):
        super().__init__(master, **kwargs)
        self.title("Edit Record")
        self.geometry("850x650")
        self.resizable(True, True)
            
        self.result = None
        self.is_military = is_military
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        for i in range(6):
            self.grid_rowconfigure(i, weight=1)
        
        ctk.CTkLabel(self, text="Name:", font=("Arial", 18, "bold")).grid(row=0, column=0, padx=20, pady=20, sticky="e")
        self.name_entry = ctk.CTkEntry(self, width=400, height=45, font=("Arial", 18))
        self.name_entry.insert(0, current_data['name'])
        self.name_entry.grid(row=0, column=1, padx=20, pady=20, sticky="w")
        
        ctk.CTkLabel(self, text="Unit:", font=("Arial", 18, "bold")).grid(row=1, column=0, padx=20, pady=20, sticky="e")
        self.unit_entry = ctk.CTkEntry(self, width=400, height=45, font=("Arial", 18))
        self.unit_entry.insert(0, current_data['unit'])
        self.unit_entry.grid(row=1, column=1, padx=20, pady=20, sticky="w")
        
        ctk.CTkLabel(self, text="Applicant Req Type:", font=("Arial", 18, "bold")).grid(row=2, column=0, padx=20, pady=20, sticky="e")
        self.app_req_entry = ctk.CTkEntry(self, width=400, height=45, font=("Arial", 18))
        self.app_req_entry.insert(0, current_data['app_req_type'])
        if not is_military:
            self.app_req_entry.configure(state="disabled", fg_color="#e5e7eb")
        self.app_req_entry.grid(row=2, column=1, padx=20, pady=20, sticky="w")
        
        ctk.CTkLabel(self, text="ID Type:", font=("Arial", 18, "bold")).grid(row=3, column=0, padx=20, pady=20, sticky="e")
        self.id_type_entry = ctk.CTkEntry(self, width=400, height=45, font=("Arial", 18))
        self.id_type_entry.insert(0, current_data['id_type'])
        self.id_type_entry.grid(row=3, column=1, padx=20, pady=20, sticky="w")
        
        ctk.CTkLabel(self, text="Request Type:", font=("Arial", 18, "bold")).grid(row=4, column=0, padx=20, pady=20, sticky="e")
        self.req_type_entry = ctk.CTkEntry(self, width=400, height=45, font=("Arial", 18))
        self.req_type_entry.insert(0, current_data['req_type'])
        self.req_type_entry.grid(row=4, column=1, padx=20, pady=20, sticky="w")
        
        self.btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.btn_frame.grid(row=5, column=0, columnspan=2, pady=30)
        
        self.save_btn = ctk.CTkButton(self.btn_frame, text="Save Changes", fg_color="#16a34a", hover_color="#15803d", command=self.on_save, width=180, height=50, font=("Arial", 16, "bold"))
        self.save_btn.pack(side="left", padx=20)
        
        self.cancel_btn = ctk.CTkButton(self.btn_frame, text="Cancel", fg_color="#4b5563", hover_color="#374151", command=self.on_cancel, width=180, height=50, font=("Arial", 16, "bold"))
        self.cancel_btn.pack(side="right", padx=20)
        
    def on_save(self):
        self.result = {
            "name": self.name_entry.get(),
            "unit": self.unit_entry.get(),
            "app_req_type": self.app_req_entry.get(),
            "id_type": self.id_type_entry.get(),
            "req_type": self.req_type_entry.get()
        }
        self.destroy()
        
    def on_cancel(self):
        self.result = None
        self.destroy()
        
    def get_result(self):
        self.grab_set()
        self.wait_window()
        return self.result

class CustomClaimDialog(ctk.CTkToplevel):
    def __init__(self, master=None, title="Claim ID", text="Enter name of person claiming:", **kwargs):
        super().__init__(master, **kwargs)
        self.title(title)
        self.geometry("450x220")
        self.resizable(True, True)
        self.user_input = None
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        self.label = ctk.CTkLabel(self, text=text, font=("Arial", 18, "bold"))
        self.label.grid(row=0, column=0, pady=(30, 10))
        
        self.entry = ctk.CTkEntry(self, width=350, height=45, font=("Arial", 18))
        self.entry.grid(row=1, column=0, pady=(0, 20))
        self.entry.focus_force()
        
        self.btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.btn_frame.grid(row=2, column=0, pady=(0, 20))
        
        self.ok_btn = ctk.CTkButton(self.btn_frame, text="Ok", command=self.on_ok, width=120, height=40, font=("Arial", 16, "bold"))
        self.ok_btn.pack(side="left", padx=15)
        
        self.cancel_btn = ctk.CTkButton(self.btn_frame, text="Cancel", command=self.on_cancel, width=120, height=40, fg_color="#107c14", hover_color="#0b5d0e", font=("Arial", 16, "bold"))
        self.cancel_btn.pack(side="right", padx=15)
        
        self.entry.bind("<Return>", lambda e: self.on_ok())
        self.bind("<Escape>", lambda e: self.on_cancel())
        
    def on_ok(self):
        self.user_input = self.entry.get()
        self.destroy()
        
    def on_cancel(self):
        self.user_input = None
        self.destroy()
        
    def get_input(self):
        self.grab_set()
        self.wait_window()
        return self.user_input

app = ctk.CTk()
app.title("ID MONITORING SYSTEM")
app.geometry("1400x950")
app.resizable(True, True)
try:
    app.state("zoomed")
except Exception:
    pass
app.configure(fg_color=BG_MAIN)

header = ctk.CTkFrame(app, fg_color=BG_PANEL, height=50)
header.pack(fill="x", padx=10, pady=(10, 5))
header.pack_propagate(False)

title = ctk.CTkLabel(header, text="ID MONITORING SYSTEM", font=("Arial", 20, "bold"))
title.pack(side="left", padx=15)

user_frame = ctk.CTkFrame(header, fg_color=BG_PANEL)
user_frame.pack(side="right", padx=15)

username_label = ctk.CTkLabel(user_frame, text=display_name, font=("Arial", 16))
username_label.pack(side="left", padx=(0, 5))

def logout(*args):
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        cur.execute("UPDATE users SET session_token = NULL, session_expires_at = NULL WHERE session_token = %s", (session_token,))
        conn.commit()
        cur.close()
        conn.close()
    except Exception:
        pass
    app.destroy()
    subprocess.Popen([sys.executable, "login.py"])

try:
    profile_image = ctk.CTkImage(Image.open(os.path.join("assets", "profile_icon.png")), size=(25, 25))
    profile_btn = ctk.CTkButton(user_frame, image=profile_image, text="", width=30, height=30, 
                                fg_color="transparent", hover_color="#b91c1c", command=logout)
    profile_btn.pack(side="left", padx=(0, 2))
    
    def on_enter(e):
        username_label.configure(text="Logout", text_color="#ff4c4c")
    def on_leave(e):
        username_label.configure(text=display_name, text_color="white")
        
    profile_btn.bind("<Enter>", on_enter)
    profile_btn.bind("<Leave>", on_leave)
    
except Exception:
    profile_btn = ctk.CTkButton(user_frame, text="Logout", width=60, height=30, 
                                fg_color="transparent", hover_color="#b91c1c", command=logout)
    profile_btn.pack(side="left", padx=(0, 2))

def go_home():
    app.destroy()
    subprocess.Popen([sys.executable, "main_menu.py", session_token])

try:
    home_icon_img = ctk.CTkImage(Image.open(os.path.join("assets", "home icon.png")), size=(25, 25))
    home_btn = ctk.CTkButton(user_frame, text="", image=home_icon_img, width=30, height=30, fg_color="transparent", hover_color=BG_CARD, command=go_home)
    home_btn.pack(side="left", padx=(0, 2))
except Exception:
    home_btn = ctk.CTkButton(user_frame, text="HOME", width=50, height=30, fg_color="transparent", hover_color=BG_CARD, command=go_home)
    home_btn.pack(side="left", padx=(0, 2))

container = ctk.CTkFrame(app, fg_color=BG_PANEL, corner_radius=10)
container.pack(fill="both", expand=True, padx=10, pady=(0, 10))

top_section = ctk.CTkFrame(container, fg_color=BG_PANEL)
top_section.pack(fill="x", padx=10, pady=10)

logo_frame = ctk.CTkFrame(top_section, fg_color="transparent")
logo_frame.pack(side="left", padx=0, pady=(10, 2))

try:
    hkp_image = ctk.CTkImage(Image.open(r"assets\hkp_logo.png"), size=(70, 70))
    ctk.CTkLabel(logo_frame, image=hkp_image, text="").pack(side="left", padx=5)
except Exception:
    ctk.CTkLabel(logo_frame, text="HKP", font=("Arial", 16, "bold"), text_color="#ffd700").pack(side="left", padx=5)

try:
    ooa_image = ctk.CTkImage(Image.open(r"assets\ooa_logo.png"), size=(70, 70))
    ctk.CTkLabel(logo_frame, image=ooa_image, text="").pack(side="left", padx=5)
except Exception:
    ctk.CTkLabel(logo_frame, text="OOA", font=("Arial", 16, "bold"), text_color="#1ea21e").pack(side="left", padx=5)

office_frame = ctk.CTkFrame(top_section, fg_color="transparent")
office_frame.pack(side="left", padx=5, pady=(10, 2), expand=True, fill="x")

office_title = ctk.CTkLabel(
    office_frame,
    text="OFFICE OF THE ADJUTANT, PHILIPPINE ARMY\nFort Andres Bonifacio, Taguig City",
    font=("Arial", 17, "bold"),
    justify="left"
)
office_title.pack(anchor="w", pady=0)

search_panel = ctk.CTkFrame(top_section, fg_color=BG_CARD, width=350, height=80, corner_radius=10)
search_panel.pack(side="right", padx=(10, 0), pady=(5, 2))
search_panel.pack_propagate(False)

ctk.CTkLabel(search_panel, text="Search", font=("Arial", 14)).pack(anchor="w", padx=15, pady=(8, 0))

search_field_container = ctk.CTkFrame(search_panel, fg_color="white", corner_radius=8, height=35)
search_field_container.pack(fill="x", padx=15, pady=(2, 8))
search_field_container.pack_propagate(False)

search_input = ctk.CTkEntry(search_field_container, placeholder_text="151219", fg_color="transparent", border_width=0, text_color="black")
search_input.pack(side="left", fill="both", expand=True, padx=(10, 0))

try:
    search_icon_img = ctk.CTkImage(Image.open(r"assets\search_icon.png"), size=(18, 18))
    search_icon = ctk.CTkLabel(search_field_container, text="", image=search_icon_img, fg_color="transparent")
except Exception:
    search_icon = ctk.CTkLabel(search_field_container, text="🔍", text_color="black", font=("Arial", 16), fg_color="transparent")

search_icon.pack(side="right", padx=(0, 12))

def open_live_search(initial_text=""):
    global live_search_popup
    if live_search_popup and live_search_popup.winfo_exists():
        live_search_popup.destroy()

    live_search_popup = ctk.CTkToplevel(app)
    popup = live_search_popup
    popup.title("Live Search (Read Only)")
    popup_width, popup_height = 1200, 700
    app_x, app_y = app.winfo_x(), app.winfo_y()
    app_w, app_h = app.winfo_width(), app.winfo_height()
    popup.geometry(f"{popup_width}x{popup_height}+{app_x + (app_w//2) - (popup_width//2)}+{app_y + (app_h//2) - (popup_height//2)}")
    popup.minsize(900, 500)
    popup.configure(fg_color=BG_MAIN)
    popup.after(200, lambda: popup.focus_force())

    def on_close():
        global live_search_popup
        if live_search_popup:
            live_search_popup.destroy()
            live_search_popup = None
            
    popup.protocol("WM_DELETE_WINDOW", on_close)

    top_frame = ctk.CTkFrame(live_search_popup, fg_color="transparent")
    top_frame.pack(fill="x", padx=20, pady=(20, 10))

    search_box_container = ctk.CTkFrame(top_frame, fg_color=BG_PANEL, corner_radius=8)
    search_box_container.pack(anchor="w")

    label_serial = ctk.CTkLabel(search_box_container, text="Serial Number", font=("Arial", 14, "bold"), text_color="white")
    label_serial.pack(anchor="center", padx=15, pady=(5, 0))

    search_entry_popup = ctk.CTkEntry(search_box_container, fg_color="white", text_color="black", width=250, height=35, border_width=0, font=("Arial", 14), justify="center")
    search_entry_popup.pack(anchor="center", padx=15, pady=(2, 10))
    search_entry_popup.insert(0, initial_text)
    search_entry_popup.focus()

    table_outer_popup = ctk.CTkFrame(live_search_popup, fg_color="white", corner_radius=10)
    table_outer_popup.pack(fill="both", expand=True, padx=10, pady=(10, 15))

    table_canvas_popup = tk.Canvas(table_outer_popup, bg="white", highlightthickness=0)
    table_v_scroll_popup = ctk.CTkScrollbar(table_outer_popup, orientation="vertical", command=table_canvas_popup.yview)
    table_h_scroll_popup = ctk.CTkScrollbar(table_outer_popup, orientation="horizontal", command=table_canvas_popup.xview)

    table_canvas_popup.configure(yscrollcommand=table_v_scroll_popup.set, xscrollcommand=table_h_scroll_popup.set)

    table_v_scroll_popup.pack(side="right", fill="y")
    table_h_scroll_popup.pack(side="bottom", fill="x")
    table_canvas_popup.pack(side="left", fill="both", expand=True)

    grid_frame_popup = ctk.CTkFrame(table_canvas_popup, fg_color="#d1d5db", corner_radius=0)
    canvas_window_popup = table_canvas_popup.create_window((0, 0), window=grid_frame_popup, anchor="nw")

    def on_frame_configure_popup(event):
        table_canvas_popup.configure(scrollregion=table_canvas_popup.bbox("all"))
        new_width = max(table_canvas_popup.winfo_width(), grid_frame_popup.winfo_reqwidth())
        table_canvas_popup.itemconfigure(canvas_window_popup, width=new_width)
        
    grid_frame_popup.bind("<Configure>", on_frame_configure_popup)

    def on_canvas_configure_popup(event):
        new_width = max(event.width, grid_frame_popup.winfo_reqwidth())
        table_canvas_popup.itemconfigure(canvas_window_popup, width=new_width)
        
    table_canvas_popup.bind("<Configure>", on_canvas_configure_popup)

    def _on_mousewheel_popup(event):
        table_canvas_popup.yview_scroll(int(-1 * (event.delta / 120) * 3), "units")
    def _on_shift_mousewheel_popup(event):
        table_canvas_popup.xview_scroll(int(-1 * (event.delta / 120) * 3), "units")

    def _bind_mouse_scroll_popup(event):
        table_canvas_popup.bind_all("<MouseWheel>", _on_mousewheel_popup)
        table_canvas_popup.bind_all("<Shift-MouseWheel>", _on_shift_mousewheel_popup)
    def _unbind_mouse_scroll_popup(event):
        table_canvas_popup.unbind_all("<MouseWheel>")
        table_canvas_popup.unbind_all("<Shift-MouseWheel>")

    table_canvas_popup.bind("<Enter>", _bind_mouse_scroll_popup)
    table_canvas_popup.bind("<Leave>", _unbind_mouse_scroll_popup)

    columns_popup = [
        ("Date Received", 150), ("Name", 450), ("Applicant ID Type", 200), ("Unit", 300), 
        ("Applicant Request Type", 300), ("ID Type", 200), ("Request Type", 350), ("Status", 150), 
        ("Date Printed", 150), ("Claim Status", 180), ("Claimed By", 250), ("Claimed Date", 160)
    ]

    for i, (col, min_w) in enumerate(columns_popup):
        grid_frame_popup.grid_columnconfigure(i, weight=1, minsize=min_w)

    for i, (col, min_w) in enumerate(columns_popup):
        cell = ctk.CTkFrame(grid_frame_popup, fg_color=HEADER_GREEN, corner_radius=0, height=60)
        cell.grid(row=0, column=i, sticky="nsew", padx=(1, 0), pady=(1, 0))
        cell.grid_propagate(False)
        lbl = ctk.CTkLabel(cell, text=col, font=("Arial", 15, "bold"), text_color="white")
        lbl.pack(expand=True, fill="both", padx=2, pady=2)

    selected_row_popup = {"frame_list": []}
    current_rows_popup = []

    def fetch_db_data_popup(query_text=""):
        data = []
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            cur = conn.cursor()
            q = f"%{query_text}%"
            
            try:
                cur.execute("""
                    SELECT id, TO_CHAR(date_received, 'MM/DD/YYYY'), 
                           rank_name_serial, 
                           'Military ID', 
                           unit, 
                           applicant_type, 
                           id_type, 
                           request_type, 
                           status,
                           claim_status,
                           claimed_by,
                           TO_CHAR(claimed_date, 'MM/DD/YYYY')
                    FROM military_records
                    WHERE (rank_name_serial ILIKE %s OR TO_CHAR(date_received, 'MM/DD/YYYY') ILIKE %s) AND (is_deleted = FALSE OR is_deleted IS NULL)
                    ORDER BY id DESC LIMIT 60
                """, (q, q))
            except Exception:
                conn.rollback()
                try:
                    cur.execute("""
                        SELECT id, TO_CHAR(date_received, 'MM/DD/YYYY'), 
                               rank_name_serial, 
                               'Military ID', 
                               unit, 
                               applicant_type, 
                               id_type, 
                               request_type, 
                               status,
                               claim_status,
                               claimed_by,
                               NULL
                        FROM military_records
                        WHERE (rank_name_serial ILIKE %s OR TO_CHAR(date_received, 'MM/DD/YYYY') ILIKE %s) AND (is_deleted = FALSE OR is_deleted IS NULL)
                        ORDER BY id DESC LIMIT 60
                    """, (q, q))
                except Exception:
                    conn.rollback()
                    cur.execute("""
                        SELECT id, TO_CHAR(date_received, 'MM/DD/YYYY'), 
                               rank_name_serial, 
                               'Military ID', 
                               unit, 
                               applicant_type, 
                               id_type, 
                               request_type, 
                               status,
                               'Not Yet Claimed',
                               '',
                               NULL
                        FROM military_records
                        WHERE (rank_name_serial ILIKE %s OR TO_CHAR(date_received, 'MM/DD/YYYY') ILIKE %s) AND (is_deleted = FALSE OR is_deleted IS NULL)
                        ORDER BY id DESC LIMIT 60
                    """, (q, q))
            for row in cur.fetchall():
                r = list(row)
                rec_id = r.pop(0)
                status = r[7] if r[7] else "Pending"
                r[7] = status
                date_printed = r[0] if status == "Printed" else "Not Yet Printed"
                r.insert(8, date_printed)
                c_status = r[9] if r[9] else "Not Yet Claimed"
                c_by = r[10] if r[10] else ""
                c_date = r[11] if r[11] else ""
                r[9] = c_status
                r[10] = c_by
                r[11] = c_date
                r.append(rec_id)
                r.append("military_records")
                data.append(r)
                
            try:
                cur.execute("""
                    SELECT id, TO_CHAR(date_received, 'MM/DD/YYYY'), 
                           dependent_first_name || ' (' || mil_rank_name_serial || ')', 
                           'Dependent ID', 
                           unit, 
                           'N/A', 
                           id_type, 
                           request_type, 
                           status,
                           claim_status,
                           claimed_by,
                           TO_CHAR(claimed_date, 'MM/DD/YYYY')
                    FROM dependent_records
                    WHERE (dependent_first_name ILIKE %s OR mil_rank_name_serial ILIKE %s OR TO_CHAR(date_received, 'MM/DD/YYYY') ILIKE %s) AND (is_deleted = FALSE OR is_deleted IS NULL)
                    ORDER BY id DESC LIMIT 60
                """, (q, q, q))
            except Exception:
                conn.rollback()
                try:
                    cur.execute("""
                        SELECT id, TO_CHAR(date_received, 'MM/DD/YYYY'), 
                               dependent_first_name || ' (' || mil_rank_name_serial || ')', 
                               'Dependent ID', 
                               unit, 
                               'N/A', 
                               id_type, 
                               request_type, 
                               status,
                               claim_status,
                               claimed_by,
                               NULL
                        FROM dependent_records
                        WHERE (dependent_first_name ILIKE %s OR mil_rank_name_serial ILIKE %s OR TO_CHAR(date_received, 'MM/DD/YYYY') ILIKE %s) AND (is_deleted = FALSE OR is_deleted IS NULL)
                        ORDER BY id DESC LIMIT 60
                    """, (q, q, q))
                except Exception:
                    conn.rollback()
                    cur.execute("""
                        SELECT id, TO_CHAR(date_received, 'MM/DD/YYYY'), 
                               dependent_first_name || ' (' || mil_rank_name_serial || ')', 
                               'Dependent ID', 
                               unit, 
                               'N/A', 
                               id_type, 
                               request_type, 
                               status,
                               'Not Yet Claimed',
                               '',
                               NULL
                        FROM dependent_records
                        WHERE (dependent_first_name ILIKE %s OR mil_rank_name_serial ILIKE %s OR TO_CHAR(date_received, 'MM/DD/YYYY') ILIKE %s) AND (is_deleted = FALSE OR is_deleted IS NULL)
                        ORDER BY id DESC LIMIT 60
                    """, (q, q, q))
            for row in cur.fetchall():
                r = list(row)
                rec_id = r.pop(0)
                status = r[7] if r[7] else "Pending"
                r[7] = status
                date_printed = r[0] if status == "Printed" else "Not Yet Printed"
                r.insert(8, date_printed)
                c_status = r[9] if r[9] else "Not Yet Claimed"
                c_by = r[10] if r[10] else ""
                c_date = r[11] if r[11] else ""
                r[9] = c_status
                r[10] = c_by
                r[11] = c_date
                r.append(rec_id)
                r.append("dependent_records")
                data.append(r)

            cur.close()
            conn.close()
        except Exception:
            pass
        return data[:60]

    def on_row_click_popup(frames):
        for f in selected_row_popup["frame_list"]:
            if f.winfo_exists():
                f.configure(fg_color="white")
        for f in frames:
            if f.winfo_exists():
                f.configure(fg_color="#e5e7eb")
        selected_row_popup["frame_list"] = frames

    def update_table_popup():
        query = search_entry_popup.get().lower()
        for r_frames in current_rows_popup:
            for f in r_frames:
                if f.winfo_exists():
                    f.destroy()
        current_rows_popup.clear()
        selected_row_popup["frame_list"] = []
        
        filtered_data = fetch_db_data_popup(query)
        total_display_popup = max(12, len(filtered_data))
        
        for r in range(1, total_display_popup + 1):
            if r <= len(filtered_data):
                row_data = filtered_data[r-1]
                rec_id = row_data[12]
            else:
                row_data = [""] * len(columns_popup)
                rec_id = None
            
            row_frames = []
            
            for c in range(len(columns_popup)):
                val = row_data[c] if c < len(row_data) else ""
                cell = ctk.CTkFrame(grid_frame_popup, fg_color="white", corner_radius=0, height=65)
                cell.grid(row=r, column=c, sticky="nsew", padx=(1, 0), pady=(1, 0))
                cell.grid_propagate(False)
                row_frames.append(cell)
                
                if not val and not rec_id:
                    continue
                
                if c == 0:
                    pill = ctk.CTkLabel(cell, text=val, fg_color="#374151", text_color="white", corner_radius=15, width=130, height=36, font=("Arial", 14, "bold"))
                    pill.place(relx=0.5, rely=0.5, anchor="center")
                    
                elif c == 7:
                    if val == "Printed":
                        pill_color = "#16a34a"
                        text_color = "white"
                    else:
                        val = "Pending"
                        pill_color = "#facc15"
                        text_color = "black"
                    status_btn_ref = ctk.CTkButton(cell, text=val, fg_color=pill_color, text_color=text_color, corner_radius=8, width=120, height=36, font=("Arial", 14, "bold"), hover=False)
                    status_btn_ref.place(relx=0.5, rely=0.5, anchor="center")
                    
                elif c == 8:
                    date_lbl_ref = ctk.CTkLabel(cell, text=val, font=("Arial", 15), text_color="black", corner_radius=0)
                    if val != "Not Yet Printed":
                        date_lbl_ref.configure(fg_color="#374151", text_color="white", corner_radius=15, width=130, height=36, font=("Arial", 14, "bold"))
                        date_lbl_ref.place(relx=0.5, rely=0.5, anchor="center")
                    else:
                        date_lbl_ref.pack(expand=True, fill="both")
                    
                elif c == 9:
                    if val == "Claimed":
                        c_color = "#1d4ed8"
                        t_color = "white"
                    else:
                        val = "Not Yet Claimed"
                        c_color = "#4b5563"
                        t_color = "white"
                    claim_btn_ref = ctk.CTkButton(cell, text=val, fg_color=c_color, text_color=t_color, corner_radius=8, width=150, height=36, font=("Arial", 14, "bold"), hover=False)
                    claim_btn_ref.place(relx=0.5, rely=0.5, anchor="center")
                    
                elif c == 10:
                    claimed_by_lbl_ref = ctk.CTkLabel(cell, text=val, font=("Arial", 15), text_color="black", corner_radius=0, wraplength=columns_popup[c][1]-20)
                    claimed_by_lbl_ref.pack(expand=True, fill="both", padx=10, pady=2)
                    
                elif c == 11:
                    claimed_date_lbl_ref = ctk.CTkLabel(cell, text=val, font=("Arial", 15), text_color="black", corner_radius=0)
                    if val and val != "Not Yet Claimed" and val != "":
                        claimed_date_lbl_ref.configure(fg_color="#374151", text_color="white", corner_radius=15, width=130, height=36, font=("Arial", 14, "bold"))
                        claimed_date_lbl_ref.place(relx=0.5, rely=0.5, anchor="center")
                    else:
                        claimed_date_lbl_ref.configure(text="", fg_color="transparent")
                        claimed_date_lbl_ref.pack(expand=True, fill="both")
                    
                elif c == 1:
                    lbl = ctk.CTkLabel(cell, text=val, font=("Arial", 15), text_color="black", anchor="w", corner_radius=0, wraplength=columns_popup[c][1]-20)
                    lbl.pack(expand=True, fill="both", padx=15)
                    
                else:
                    lbl = ctk.CTkLabel(cell, text=val, font=("Arial", 15), text_color="black", corner_radius=0, wraplength=columns_popup[c][1]-20)
                    lbl.pack(expand=True, fill="both", padx=10, pady=2)
                    
            current_rows_popup.append(row_frames)

            for f in row_frames:
                f.bind("<Button-1>", lambda e, fr=row_frames: on_row_click_popup(fr))
                for child in f.winfo_children():
                    if not isinstance(child, ctk.CTkButton) and not isinstance(child, ctk.CTkFrame):
                        child.bind("<Button-1>", lambda e, fr=row_frames: on_row_click_popup(fr))

        grid_frame_popup.update_idletasks()
        table_canvas_popup.configure(scrollregion=table_canvas_popup.bbox("all"))
        new_width = max(table_canvas_popup.winfo_width(), grid_frame_popup.winfo_reqwidth())
        table_canvas_popup.itemconfigure(canvas_window_popup, width=new_width)

    search_timer_id = [None]
    def handle_key_release(event):
        if search_timer_id[0] is not None:
            search_entry_popup.after_cancel(search_timer_id[0])
        search_timer_id[0] = search_entry_popup.after(300, update_table_popup)

    search_entry_popup.bind("<KeyRelease>", handle_key_release)
    update_table_popup()

def on_search_trigger(event=None):
    global live_search_popup
    app.focus_set()
    if live_search_popup is None or not live_search_popup.winfo_exists():
        open_live_search(search_input.get())
        search_input.delete(0, "end")

search_input.bind("<Return>", on_search_trigger)
search_icon.bind("<Button-1>", on_search_trigger)

bg_container = ctk.CTkFrame(container, fg_color=BG_CARD, corner_radius=15)
bg_container.pack(fill="both", expand=True, padx=10, pady=(5, 10))

main_menu = ctk.CTkFrame(bg_container, fg_color="transparent", height=60)
main_menu.pack(fill="x", padx=10, pady=(15, 5))

status_applicant = ctk.CTkFrame(main_menu, fg_color=BG_PANEL, height=50)
status_applicant.pack(side="left", padx=(0, 5), expand=True, fill="x")
status_applicant.pack_propagate(False)

ctk.CTkLabel(status_applicant, text="MONITORING", font=("Arial", 22, "bold"), text_color="white").pack(side="left", padx=20, pady=10)

def go_add_request():
    app.destroy()
    subprocess.Popen([sys.executable, "military_dependent_id.py", session_token])

add_request_btn = ctk.CTkButton(
    main_menu,
    text="+ Add Request",
    fg_color="#90EE90",
    hover_color="#7bcc7b",
    text_color="black",
    width=160,
    height=50,
    corner_radius=8,
    cursor="hand2",
    font=("Arial", 14, "bold"),
    command=go_add_request
)
add_request_btn.pack(side="left", padx=(10, 5))

time_box = ctk.CTkFrame(main_menu, fg_color=BG_PANEL, width=280, height=50)
time_box.pack(side="right", padx=(5, 0))
time_box.pack_propagate(False)

time_label_combined = ctk.CTkLabel(time_box, text="", font=("Arial", 14, "bold"), text_color="white")
time_label_combined.pack(fill="both", expand=True, padx=10)

def update_time_and_date():
    now = datetime.now()
    date_time_string = now.strftime("%b-%d-%Y : %I:%M:%S %p")
    time_label_combined.configure(text=date_time_string)
    app.after(1000, update_time_and_date)

update_time_and_date()

body = ctk.CTkFrame(bg_container, fg_color="transparent")
body.pack(fill="both", expand=True, padx=15, pady=(10, 15))

table_outer = ctk.CTkFrame(body, fg_color="white", corner_radius=0)
table_outer.pack(fill="both", expand=True)

table_canvas = tk.Canvas(table_outer, bg="white", highlightthickness=0)
table_v_scroll = ctk.CTkScrollbar(table_outer, orientation="vertical", command=table_canvas.yview)
table_h_scroll = ctk.CTkScrollbar(table_outer, orientation="horizontal", command=table_canvas.xview)

table_canvas.configure(yscrollcommand=table_v_scroll.set, xscrollcommand=table_h_scroll.set)

table_v_scroll.pack(side="right", fill="y")
table_h_scroll.pack(side="bottom", fill="x")
table_canvas.pack(side="left", fill="both", expand=True)

grid_frame = ctk.CTkFrame(table_canvas, fg_color="#d1d5db", corner_radius=0)
canvas_window = table_canvas.create_window((0, 0), window=grid_frame, anchor="nw")

def on_frame_configure(event):
    table_canvas.configure(scrollregion=table_canvas.bbox("all"))
    new_width = max(table_canvas.winfo_width(), grid_frame.winfo_reqwidth())
    table_canvas.itemconfigure(canvas_window, width=new_width)
    
grid_frame.bind("<Configure>", on_frame_configure)

def on_canvas_configure(event):
    new_width = max(event.width, grid_frame.winfo_reqwidth())
    table_canvas.itemconfigure(canvas_window, width=new_width)
    
table_canvas.bind("<Configure>", on_canvas_configure)

def _on_mousewheel(event):
    table_canvas.yview_scroll(int(-1 * (event.delta / 120) * 3), "units")

def _on_shift_mousewheel(event):
    table_canvas.xview_scroll(int(-1 * (event.delta / 120) * 3), "units")

def _bind_mouse_scroll(event):
    table_canvas.bind_all("<MouseWheel>", _on_mousewheel)
    table_canvas.bind_all("<Shift-MouseWheel>", _on_shift_mousewheel)

def _unbind_mouse_scroll(event):
    table_canvas.unbind_all("<MouseWheel>")
    table_canvas.unbind_all("<Shift-MouseWheel>")

table_canvas.bind("<Enter>", _bind_mouse_scroll)
table_canvas.bind("<Leave>", _unbind_mouse_scroll)

columns = [
    ("Date Received", 150), ("Name", 450), ("Applicant ID Type", 200), ("Unit", 300), 
    ("Applicant Request Type", 300), ("ID Type", 200), ("Request Type", 350), ("Status", 150), 
    ("Date Printed", 150), ("Claim Status", 180), ("Claimed By", 250), ("Claimed Date", 160),
    ("Actions", 200)
]

for i, (col, min_w) in enumerate(columns):
    grid_frame.grid_columnconfigure(i, weight=1, minsize=min_w)

for i, (col, min_w) in enumerate(columns):
    cell = ctk.CTkFrame(grid_frame, fg_color="#107c14", corner_radius=0, height=60)
    cell.grid(row=0, column=i, sticky="nsew", padx=(1, 0), pady=(1, 0))
    cell.grid_propagate(False)
    lbl = ctk.CTkLabel(cell, text=col, font=("Arial", 15, "bold"), text_color="white")
    lbl.pack(expand=True, fill="both", padx=2, pady=2)

def get_monitoring_data():
    db_data = []
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        
        try:
            cur.execute("""
                SELECT id, TO_CHAR(date_received, 'MM/DD/YYYY'), 
                       rank_name_serial, 
                       'Military ID', 
                       unit, 
                       applicant_type, 
                       id_type, 
                       request_type, 
                       status,
                       claim_status,
                       claimed_by,
                       TO_CHAR(claimed_date, 'MM/DD/YYYY')
                FROM military_records
                WHERE is_deleted = FALSE OR is_deleted IS NULL
                ORDER BY id DESC LIMIT 60
            """)
        except Exception:
            conn.rollback()
            try:
                cur.execute("""
                    SELECT id, TO_CHAR(date_received, 'MM/DD/YYYY'), 
                           rank_name_serial, 
                           'Military ID', 
                           unit, 
                           applicant_type, 
                           id_type, 
                           request_type, 
                           status,
                           claim_status,
                           claimed_by,
                           NULL
                    FROM military_records
                    WHERE is_deleted = FALSE OR is_deleted IS NULL
                    ORDER BY id DESC LIMIT 60
                """)
            except Exception:
                conn.rollback()
                cur.execute("""
                    SELECT id, TO_CHAR(date_received, 'MM/DD/YYYY'), 
                           rank_name_serial, 
                           'Military ID', 
                           unit, 
                           applicant_type, 
                           id_type, 
                           request_type, 
                           status,
                           'Not Yet Claimed',
                           '',
                           NULL
                    FROM military_records
                    WHERE is_deleted = FALSE OR is_deleted IS NULL
                    ORDER BY id DESC LIMIT 60
                """)
            
        for row in cur.fetchall():
            r = list(row)
            rec_id = r.pop(0)
            status = r[7] if r[7] else "Pending"
            r[7] = status
            date_printed = r[0] if status == "Printed" else "Not Yet Printed"
            r.insert(8, date_printed)
            
            c_status = r[9] if r[9] else "Not Yet Claimed"
            c_by = r[10] if r[10] else ""
            c_date = r[11] if r[11] else ""
            
            r[9] = c_status
            r[10] = c_by
            r[11] = c_date
            
            r.append(rec_id)
            r.append("military_records")
            db_data.append(r)
            
        try:
            cur.execute("""
                SELECT id, TO_CHAR(date_received, 'MM/DD/YYYY'), 
                       dependent_first_name || ' (' || mil_rank_name_serial || ')', 
                       'Dependent ID', 
                       unit, 
                       'N/A', 
                       id_type, 
                       request_type, 
                       status,
                       claim_status,
                       claimed_by,
                       TO_CHAR(claimed_date, 'MM/DD/YYYY')
                FROM dependent_records
                WHERE is_deleted = FALSE OR is_deleted IS NULL
                ORDER BY id DESC LIMIT 60
            """)
        except Exception:
            conn.rollback()
            try:
                cur.execute("""
                    SELECT id, TO_CHAR(date_received, 'MM/DD/YYYY'), 
                           dependent_first_name || ' (' || mil_rank_name_serial || ')', 
                           'Dependent ID', 
                           unit, 
                           'N/A', 
                           id_type, 
                           request_type, 
                           status,
                           claim_status,
                           claimed_by,
                           NULL
                    FROM dependent_records
                    WHERE is_deleted = FALSE OR is_deleted IS NULL
                    ORDER BY id DESC LIMIT 60
                """)
            except Exception:
                conn.rollback()
                cur.execute("""
                    SELECT id, TO_CHAR(date_received, 'MM/DD/YYYY'), 
                           dependent_first_name || ' (' || mil_rank_name_serial || ')', 
                           'Dependent ID', 
                           unit, 
                           'N/A', 
                           id_type, 
                           request_type, 
                           status,
                           'Not Yet Claimed',
                           '',
                           NULL
                    FROM dependent_records
                    WHERE is_deleted = FALSE OR is_deleted IS NULL
                    ORDER BY id DESC LIMIT 60
                """)
            
        for row in cur.fetchall():
            r = list(row)
            rec_id = r.pop(0)
            status = r[7] if r[7] else "Pending"
            r[7] = status
            date_printed = r[0] if status == "Printed" else "Not Yet Printed"
            r.insert(8, date_printed)
            
            c_status = r[9] if r[9] else "Not Yet Claimed"
            c_by = r[10] if r[10] else ""
            c_date = r[11] if r[11] else ""
            
            r[9] = c_status
            r[10] = c_by
            r[11] = c_date
            
            r.append(rec_id)
            r.append("dependent_records")
            db_data.append(r)
            
        cur.close()
        conn.close()
    except Exception:
        pass
    return db_data[:60]

def render_monitoring_table():
    global current_main_rows, selected_main_row
    
    for row_frames in current_main_rows:
        for f in row_frames:
            if f.winfo_exists():
                f.destroy()
    current_main_rows.clear()
    selected_main_row = []
    
    table_data = get_monitoring_data()
    total_display_rows = max(12, len(table_data))
    
    for r in range(1, total_display_rows + 1):
        if r <= len(table_data):
            row_data = table_data[r-1]
            rec_id = row_data[12]
            table_name = row_data[13]
        else:
            row_data = [""] * len(columns)
            rec_id = None
            table_name = None
            
        row_frames = []
        status_btn_ref = None
        date_lbl_ref = None
        claim_btn_ref = None
        claimed_by_lbl_ref = None
        claimed_date_lbl_ref = None
        
        edit_labels = {}
    
        for c in range(len(columns)):
            val = row_data[c] if c < len(row_data) else ""
            cell = ctk.CTkFrame(grid_frame, fg_color="white", corner_radius=0, height=65)
            cell.grid(row=r, column=c, sticky="nsew", padx=(1, 0), pady=(1, 0))
            cell.grid_propagate(False)
            row_frames.append(cell)
            
            if not val and not rec_id:
                continue
                
            if c == 0:
                pill = ctk.CTkLabel(cell, text=val, fg_color="#374151", text_color="white", corner_radius=15, width=130, height=36, font=("Arial", 14, "bold"))
                pill.place(relx=0.5, rely=0.5, anchor="center")
                
            elif c == 7:
                if val == "Printed":
                    pill_color = "#16a34a"
                    text_color = "white"
                else:
                    val = "Pending"
                    pill_color = "#facc15"
                    text_color = "black"
                
                status_btn_ref = ctk.CTkButton(cell, text=val, fg_color=pill_color, text_color=text_color, corner_radius=8, width=120, height=36, font=("Arial", 14, "bold"), hover_color="#0b5d0e")
                status_btn_ref.place(relx=0.5, rely=0.5, anchor="center")
                
            elif c == 8:
                date_lbl_ref = ctk.CTkLabel(cell, text=val, font=("Arial", 15), text_color="black", corner_radius=0)
                if val != "Not Yet Printed":
                    date_lbl_ref.configure(fg_color="#374151", text_color="white", corner_radius=15, width=130, height=36, font=("Arial", 14, "bold"))
                    date_lbl_ref.place(relx=0.5, rely=0.5, anchor="center")
                else:
                    date_lbl_ref.pack(expand=True, fill="both")
                
            elif c == 9:
                if val == "Claimed":
                    c_color = "#1d4ed8"
                    t_color = "white"
                else:
                    val = "Not Yet Claimed"
                    c_color = "#4b5563"
                    t_color = "white"
                    
                claim_btn_ref = ctk.CTkButton(cell, text=val, fg_color=c_color, text_color=t_color, corner_radius=8, width=150, height=36, font=("Arial", 14, "bold"))
                claim_btn_ref.place(relx=0.5, rely=0.5, anchor="center")
                
            elif c == 10:
                claimed_by_lbl_ref = ctk.CTkLabel(cell, text=val, font=("Arial", 15), text_color="black", corner_radius=0, wraplength=columns[c][1]-20)
                claimed_by_lbl_ref.pack(expand=True, fill="both", padx=10, pady=2)
                
            elif c == 11:
                claimed_date_lbl_ref = ctk.CTkLabel(cell, text=val, font=("Arial", 15), text_color="black", corner_radius=0)
                if val and val != "Not Yet Claimed" and val != "":
                    claimed_date_lbl_ref.configure(fg_color="#374151", text_color="white", corner_radius=15, width=130, height=36, font=("Arial", 14, "bold"))
                    claimed_date_lbl_ref.place(relx=0.5, rely=0.5, anchor="center")
                else:
                    claimed_date_lbl_ref.configure(text="", fg_color="transparent")
                    claimed_date_lbl_ref.pack(expand=True, fill="both")
                
            elif c == 12:
                action_frame = ctk.CTkFrame(cell, fg_color="transparent")
                action_frame.place(relx=0.5, rely=0.5, anchor="center")
                
                edit_btn = ctk.CTkButton(action_frame, text="Edit", fg_color="#2563eb", hover_color="#1d4ed8", width=70, height=36, font=("Arial", 14, "bold"))
                edit_btn.pack(side="left", padx=5)
                
                delete_btn = ctk.CTkButton(action_frame, text="Delete", fg_color="#dc2626", hover_color="#991b1b", width=70, height=36, font=("Arial", 14, "bold"))
                delete_btn.pack(side="left", padx=5)
                
                edit_labels['edit_btn'] = edit_btn
                edit_labels['del_btn'] = delete_btn
                
            elif c == 1:
                lbl = ctk.CTkLabel(cell, text=val, font=("Arial", 15), text_color="black", anchor="w", corner_radius=0, wraplength=columns[c][1]-20)
                lbl.pack(expand=True, fill="both", padx=15)
                edit_labels['name'] = lbl
                
            else:
                lbl = ctk.CTkLabel(cell, text=val, font=("Arial", 15), text_color="black", corner_radius=0, wraplength=columns[c][1]-20)
                lbl.pack(expand=True, fill="both", padx=10, pady=2)
                if c == 3: edit_labels['unit'] = lbl
                if c == 4: edit_labels['app_req_type'] = lbl
                if c == 5: edit_labels['id_type'] = lbl
                if c == 6: edit_labels['req_type'] = lbl
    
        if rec_id:
            def make_status_cmd(r_id, t_name, btn, lbl):
                def cmd():
                    current = btn.cget("text")
                    new_st = "Printed" if current != "Printed" else "Pending"
                    d_str = datetime.now().strftime("%m/%d/%Y") if new_st == "Printed" else "Not Yet Printed"
                    
                    try:
                        conn = psycopg2.connect(**DB_CONFIG)
                        cur = conn.cursor()
                        cur.execute(f"UPDATE {t_name} SET status = %s WHERE id = %s", (new_st, r_id))
                        conn.commit()
                        cur.close()
                        conn.close()
                    except Exception:
                        pass
                        
                    if new_st == "Printed":
                        btn.configure(text=new_st, fg_color="#16a34a", text_color="white")
                        lbl.configure(text=d_str, fg_color="#374151", text_color="white", corner_radius=15, width=130, height=36, font=("Arial", 14, "bold"))
                        lbl.pack_forget()
                        lbl.place(relx=0.5, rely=0.5, anchor="center")
                    else:
                        btn.configure(text=new_st, fg_color="#facc15", text_color="black")
                        lbl.configure(text=d_str, fg_color="transparent", text_color="black", corner_radius=0, width=0, height=0, font=("Arial", 15))
                        lbl.place_forget()
                        lbl.pack(expand=True, fill="both")
                return cmd
                
            def make_claim_cmd(r_id, t_name, btn, lbl_by, lbl_date):
                def cmd():
                    current = btn.cget("text")
                    if current != "Claimed":
                        dialog = CustomClaimDialog(app, title="Claim ID", text="Enter name of person claiming:")
                        claimer = dialog.get_input()
                        if claimer and claimer.strip():
                            new_st = "Claimed"
                            now_date = datetime.now().strftime("%m/%d/%Y")
                            try:
                                conn = psycopg2.connect(**DB_CONFIG)
                                cur = conn.cursor()
                                try:
                                    cur.execute(f"UPDATE {t_name} SET claim_status = %s, claimed_by = %s, claimed_date = CURRENT_DATE WHERE id = %s", (new_st, claimer.strip(), r_id))
                                except Exception:
                                    conn.rollback()
                                    cur.execute(f"UPDATE {t_name} SET claim_status = %s, claimed_by = %s WHERE id = %s", (new_st, claimer.strip(), r_id))
                                conn.commit()
                                cur.close()
                                conn.close()
                            except Exception:
                                pass
                            btn.configure(text=new_st, fg_color="#1d4ed8", text_color="white")
                            lbl_by.configure(text=claimer.strip())
                            lbl_date.configure(text=now_date, fg_color="#374151", text_color="white", corner_radius=15, width=130, height=36, font=("Arial", 14, "bold"))
                            lbl_date.pack_forget()
                            lbl_date.place(relx=0.5, rely=0.5, anchor="center")
                    else:
                        new_st = "Not Yet Claimed"
                        try:
                            conn = psycopg2.connect(**DB_CONFIG)
                            cur = conn.cursor()
                            try:
                                cur.execute(f"UPDATE {t_name} SET claim_status = %s, claimed_by = NULL, claimed_date = NULL WHERE id = %s", (new_st, r_id))
                            except Exception:
                                conn.rollback()
                                cur.execute(f"UPDATE {t_name} SET claim_status = %s, claimed_by = NULL WHERE id = %s", (new_st, r_id))
                            conn.commit()
                            cur.close()
                            conn.close()
                        except Exception:
                            pass
                        btn.configure(text=new_st, fg_color="#4b5563", text_color="white")
                        lbl_by.configure(text="")
                        lbl_date.configure(text="", fg_color="transparent")
                        lbl_date.place_forget()
                        lbl_date.pack(expand=True, fill="both")
                return cmd
    
            def make_edit_cmd(r_id, t_name, lbls):
                def cmd():
                    is_mil = (t_name == "military_records")
                    raw_name = lbls['name'].cget("text")
                    try:
                        conn = psycopg2.connect(**DB_CONFIG)
                        cur = conn.cursor()
                        if is_mil:
                            cur.execute(f"SELECT rank_name_serial FROM {t_name} WHERE id = %s", (r_id,))
                        else:
                            cur.execute(f"SELECT dependent_first_name FROM {t_name} WHERE id = %s", (r_id,))
                        res = cur.fetchone()
                        if res:
                            raw_name = res[0]
                        cur.close()
                        conn.close()
                    except Exception:
                        pass
                    
                    current_data = {
                        "name": raw_name,
                        "unit": lbls['unit'].cget("text"),
                        "app_req_type": lbls['app_req_type'].cget("text"),
                        "id_type": lbls['id_type'].cget("text"),
                        "req_type": lbls['req_type'].cget("text")
                    }
                    
                    dialog = CustomEditDialog(app, current_data=current_data, is_military=is_mil)
                    new_data = dialog.get_result()
                    
                    if new_data:
                        try:
                            conn = psycopg2.connect(**DB_CONFIG)
                            cur = conn.cursor()
                            if is_mil:
                                cur.execute(f"UPDATE {t_name} SET rank_name_serial = %s, unit = %s, applicant_type = %s, id_type = %s, request_type = %s WHERE id = %s", 
                                            (new_data['name'], new_data['unit'], new_data['app_req_type'], new_data['id_type'], new_data['req_type'], r_id))
                            else:
                                cur.execute(f"UPDATE {t_name} SET dependent_first_name = %s, unit = %s, id_type = %s, request_type = %s WHERE id = %s", 
                                            (new_data['name'], new_data['unit'], new_data['id_type'], new_data['req_type'], r_id))
                            conn.commit()
                            
                            if is_mil:
                                cur.execute(f"SELECT rank_name_serial FROM {t_name} WHERE id = %s", (r_id,))
                                updated_name = cur.fetchone()[0]
                            else:
                                cur.execute(f"SELECT dependent_first_name || ' (' || mil_rank_name_serial || ')' FROM {t_name} WHERE id = %s", (r_id,))
                                updated_name = cur.fetchone()[0]
                                
                            cur.close()
                            conn.close()
                            
                            lbls['name'].configure(text=updated_name)
                            lbls['unit'].configure(text=new_data['unit'])
                            if is_mil: 
                                lbls['app_req_type'].configure(text=new_data['app_req_type'])
                            lbls['id_type'].configure(text=new_data['id_type'])
                            lbls['req_type'].configure(text=new_data['req_type'])
                            
                        except Exception:
                            pass
                return cmd
                
            def make_del_cmd(r_id, t_name, frames):
                def cmd():
                    dialog = CustomConfirmDialog(app, title="Delete Record", text="Are you sure you want to delete this?")
                    if dialog.get_result():
                        try:
                            conn = psycopg2.connect(**DB_CONFIG)
                            cur = conn.cursor()
                            cur.execute(f"UPDATE {t_name} SET is_deleted = TRUE WHERE id = %s", (r_id,))
                            conn.commit()
                            cur.close()
                            conn.close()
                            
                            for f in frames:
                                f.grid_forget()
                        except Exception:
                            pass
                return cmd
                
            status_btn_ref.configure(command=make_status_cmd(rec_id, table_name, status_btn_ref, date_lbl_ref))
            claim_btn_ref.configure(command=make_claim_cmd(rec_id, table_name, claim_btn_ref, claimed_by_lbl_ref, claimed_date_lbl_ref))
            edit_labels['edit_btn'].configure(command=make_edit_cmd(rec_id, table_name, edit_labels))
            edit_labels['del_btn'].configure(command=make_del_cmd(rec_id, table_name, row_frames))
    
        for f in row_frames:
            f.bind("<Button-1>", lambda e, fr=row_frames: on_main_row_click(fr))
            for child in f.winfo_children():
                if not isinstance(child, ctk.CTkButton) and not isinstance(child, ctk.CTkFrame):
                    child.bind("<Button-1>", lambda e, fr=row_frames: on_main_row_click(fr))
                    
        current_main_rows.append(row_frames)

    grid_frame.update_idletasks()
    table_canvas.configure(scrollregion=table_canvas.bbox("all"))
    new_width = max(table_canvas.winfo_width(), grid_frame.winfo_reqwidth())
    table_canvas.itemconfigure(canvas_window, width=new_width)

refresh_btn = ctk.CTkButton(
    main_menu,
    text="Refresh Table",
    fg_color="#374151",
    hover_color="#4b5563",
    text_color="white",
    width=130,
    height=50,
    corner_radius=8,
    cursor="hand2",
    font=("Arial", 14, "bold"),
    command=render_monitoring_table
)
refresh_btn.pack(side="left", padx=(5, 5))

render_monitoring_table()

footer = ctk.CTkFrame(bg_container, fg_color=BG_PANEL)
footer.pack(fill="x", padx=15, pady=(0, 10))

footer.grid_columnconfigure(0, weight=0)
footer.grid_columnconfigure(1, weight=1)

logo_frame_footer = ctk.CTkFrame(footer, fg_color="transparent")
logo_frame_footer.grid(row=0, column=0, padx=(10, 5), pady=15, sticky="w")

try:
    rtu_img = ctk.CTkImage(Image.open(r"assets\rtu_logo.png"), size=(30, 30))
    ctk.CTkLabel(logo_frame_footer, image=rtu_img, text="").pack(side="left", padx=5)
except Exception:
    ctk.CTkLabel(logo_frame_footer, text="RTU LOGO", text_color="#003366", font=("Arial", 12, "bold")).pack(side="left", padx=5)

try:
    ics_img = ctk.CTkImage(Image.open(r"assets\ics_logo.png"), size=(30, 30))
    ctk.CTkLabel(logo_frame_footer, image=ics_img, text="").pack(side="left", padx=5)
except Exception:
    ctk.CTkLabel(logo_frame_footer, text="ICS LOGO", text_color="#330066", font=("Arial", 12, "bold")).pack(side="left", padx=5)

footer_text_str = "© 2026 Records Monitoring System | Developed by the students of Institute of Computer Studies of Rizal Technological University — Frinz Euan Esguerra, Jayvette Cater, Danlie Dox Finez, Kurt Brian Garrovillas, Marvin Luis Alfonso Guevarra, Rhenz Stephen Respondo | For the Office of the Adjutant, Philippine Army."

footer_text = ctk.CTkLabel(
    footer,
    text=footer_text_str,
    justify="left",
    anchor="w",
    font=("Arial", 9),
    width=10  
)
footer_text.grid(row=0, column=1, padx=(5, 20), pady=15, sticky="ew")

def update_wraplength(event):
    if str(event.widget) == str(app):
        safe_width = max(100, app.winfo_width() - 220)
        if footer_text.cget("wraplength") != safe_width:
            footer_text.configure(wraplength=safe_width)

app.bind("<Configure>", update_wraplength)

app.mainloop()