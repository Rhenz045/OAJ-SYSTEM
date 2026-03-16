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

app = ctk.CTk()
app.title("ID MONITORING SYSTEM")
app.geometry("1100x750")
app.minsize(1000, 750)
app.resizable(True, True)
try:
    app.state("zoomed")
except Exception:
    pass
app.configure(fg_color=BG_MAIN)

header = ctk.CTkFrame(app, fg_color=BG_PANEL, height=50)
header.pack(fill="x", padx=15, pady=(10, 5))
header.pack_propagate(False)

title = ctk.CTkLabel(header, text="ID MONITORING SYSTEM", font=("Arial", 20, "bold"))
title.pack(side="left", padx=15)

user_frame = ctk.CTkFrame(header, fg_color=BG_PANEL)
user_frame.pack(side="right", padx=15)

username_label = ctk.CTkLabel(user_frame, text=display_name, font=("Arial", 18))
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
    profile_image = ctk.CTkImage(Image.open(os.path.join("assets", "profile_icon.png")), size=(30, 30))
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
    home_icon_img = ctk.CTkImage(Image.open(os.path.join("assets", "home icon.png")), size=(28, 28))
    home_btn = ctk.CTkButton(user_frame, text="", image=home_icon_img, width=30, height=30, fg_color="transparent", hover_color=BG_CARD, command=go_home)
    home_btn.pack(side="left")
except Exception:
    home_btn = ctk.CTkButton(user_frame, text="HOME", width=50, height=30, fg_color="transparent", hover_color=BG_CARD, command=go_home)
    home_btn.pack(side="left")

container = ctk.CTkFrame(app, fg_color=BG_PANEL, corner_radius=10)
container.pack(fill="both", expand=True, padx=15, pady=(0, 10))

top_section = ctk.CTkFrame(container, fg_color=BG_PANEL)
top_section.pack(fill="x", padx=10, pady=10)

logo_frame = ctk.CTkFrame(top_section, fg_color="transparent")
logo_frame.pack(side="left", padx=10, pady=(10, 2))

try: hkp_image = ctk.CTkImage(Image.open(r"assets\hkp_logo.png"), size=(50, 50))
except Exception: hkp_image = None
try: ooa_image = ctk.CTkImage(Image.open(r"assets\ooa_logo.png"), size=(50, 50))
except Exception: ooa_image = None

if hkp_image: ctk.CTkLabel(logo_frame, image=hkp_image, text="").pack(side="left", padx=5)
if ooa_image: ctk.CTkLabel(logo_frame, image=ooa_image, text="").pack(side="left", padx=5)

office_text = ctk.CTkLabel(
    top_section, text="OFFICE OF THE ADJUTANT, PHILIPPINE ARMY\nFort Andres Bonifacio, Taguig City",
    font=("Arial", 17, "bold"), justify="left", anchor="w"
)
office_text.pack(side="left", padx=10, pady=(10, 2))

search_panel = ctk.CTkFrame(top_section, fg_color=BG_CARD, width=400, height=80, corner_radius=10)
search_panel.pack(side="right", padx=(10, 0), pady=(5, 2))
search_panel.pack_propagate(False)

ctk.CTkLabel(search_panel, text="Live Search", font=("Arial", 13, "bold")).pack(anchor="w", padx=15, pady=(8, 0))
search_field_container = ctk.CTkFrame(search_panel, fg_color="white", corner_radius=8, height=35)
search_field_container.pack(fill="x", padx=15, pady=(2, 8))
search_field_container.pack_propagate(False)

search_input = ctk.CTkEntry(search_field_container, placeholder_text="Sample Search: O-151219", fg_color="transparent", border_width=0, text_color="black")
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
    popup_width, popup_height = 1100, 650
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
    if live_search_popup is None or not live_search_popup.winfo_exists():
        open_live_search(search_input.get())
        search_input.delete(0, "end")

search_input.bind("<Return>", on_search_trigger)
search_icon.bind("<Button-1>", on_search_trigger)

bg_container = ctk.CTkFrame(container, fg_color=BG_CARD, corner_radius=15)
bg_container.pack(fill="both", expand=True, padx=10, pady=(5, 10))

tabs_row = ctk.CTkFrame(bg_container, fg_color="transparent", height=45)
tabs_row.pack(side="top", fill="x", padx=15, pady=(15, 10))
tabs_row.columnconfigure(0, weight=2, uniform="main")
tabs_row.columnconfigure(1, weight=1, uniform="main")

tabs_left = ctk.CTkFrame(tabs_row, fg_color="transparent")
tabs_left.grid(row=0, column=0, sticky="nsew", padx=(0, 15))
tabs_left.columnconfigure(0, weight=1, uniform="tab")
tabs_left.columnconfigure(1, weight=1, uniform="tab")

tab_military = ctk.CTkButton(tabs_left, text="MILITARY PERSONNEL ID", font=("Arial", 14, "bold"), corner_radius=8, height=45, command=lambda: switch_tab("military"))
tab_military.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

tab_dependent = ctk.CTkButton(tabs_left, text="Dependent ID", font=("Arial", 14, "bold"), corner_radius=8, height=45, command=lambda: switch_tab("dependent"))
tab_dependent.grid(row=0, column=1, sticky="nsew")

time_box = ctk.CTkFrame(tabs_row, fg_color=BG_PANEL, corner_radius=8, height=45)
time_box.grid(row=0, column=1, sticky="nsew")
time_box.pack_propagate(False)

datetime_label = ctk.CTkLabel(time_box, font=("Arial", 14, "bold"), text_color="white")
datetime_label.pack(expand=True)

def update_time():
    datetime_label.configure(text=datetime.now().strftime("%b-%d-%Y : %I:%M:%S %p"))
    app.after(1000, update_time)
update_time()

try: trash_icon = ctk.CTkImage(Image.open(r"assets\trash_icon.png"), size=(15, 15))
except Exception: trash_icon = None
try: send_icon = ctk.CTkImage(Image.open(r"assets\send_icon.png"), size=(18, 18))
except Exception: send_icon = None
try: rtu_img = ctk.CTkImage(Image.open(r"assets\rtu_logo.png"), size=(35, 35))
except Exception: rtu_img = None
try: ics_img = ctk.CTkImage(Image.open(r"assets\ics_logo.png"), size=(35, 35))
except Exception: ics_img = None

def create_footer(parent):
    footer = ctk.CTkFrame(parent, fg_color=BG_PANEL, corner_radius=10)
    footer.pack(side="bottom", fill="x")

    logo_frame_footer = ctk.CTkFrame(footer, fg_color="transparent")
    logo_frame_footer.pack(side="left", padx=(15, 5), pady=10)

    if rtu_img: ctk.CTkLabel(logo_frame_footer, image=rtu_img, text="").pack(side="left", padx=5)
    if ics_img: ctk.CTkLabel(logo_frame_footer, image=ics_img, text="").pack(side="left", padx=5)

    footer_text_str = "© 2026 All Rights Reserved.\nThis system was developed in cooperation with the students\nof the Institute of Computer Studies, Rizal Technological\nUniversity (RTU)."
    ctk.CTkLabel(footer, text=footer_text_str, justify="left", font=("Arial", 10), text_color="white").pack(side="left", padx=(5, 10), pady=15)
    return footer

def get_checkbox_vals(cb_list):
    for cb in cb_list:
        if cb.get() == 1: return cb.cget("text")
    return ""

def create_checkbox_box(parent, title, options, single_select=True):
    box = ctk.CTkFrame(parent, fg_color=BG_PANEL, corner_radius=8)
    box.pack(fill="x", pady=(0, 15))
    ctk.CTkLabel(box, text=title, font=("Arial", 16, "bold"), text_color="white").pack(anchor="w", padx=20, pady=(15, 10))
    checkboxes = []
    def on_check(checked_cb):
        if single_select and checked_cb.get() == 1:
            for cb in checkboxes:
                if cb != checked_cb: cb.deselect()
    for i, opt in enumerate(options):
        cb = ctk.CTkCheckBox(box, text=opt, font=("Arial", 13), text_color="white", checkbox_width=20, checkbox_height=20, corner_radius=2, border_width=2, fg_color="white", border_color="white", checkmark_color="black")
        cb.configure(command=lambda current_cb=cb: on_check(current_cb))
        cb.pack(anchor="w", padx=20, pady=(0, 15 if i == len(options) - 1 else 10))
        checkboxes.append(cb)
    return checkboxes

def reset_military():
    mil_name_entry.delete(0, tk.END)
    mil_unit_entry.delete(0, tk.END)
    mil_contact_entry.delete(0, tk.END)
    for cb in mil_app_cbs + mil_id_cbs + mil_req_cbs: cb.deselect()

def reset_dependent():
    dep_name_entry.delete(0, tk.END)
    
    dep_unit_entry.configure(state="normal", fg_color="white")
    dep_unit_entry.delete(0, tk.END)
    
    dep_contact_entry.configure(state="normal", fg_color="white")
    dep_contact_entry.delete(0, tk.END)
    
    dep_first_entry.delete(0, tk.END)
    
    for cb in dep_id_cbs + dep_req_cbs: cb.deselect()

def submit_military():
    name = mil_name_entry.get().strip()
    unit = mil_unit_entry.get().strip()
    contact = mil_contact_entry.get().strip()
    app_type = get_checkbox_vals(mil_app_cbs)
    id_type = get_checkbox_vals(mil_id_cbs)
    req_type = get_checkbox_vals(mil_req_cbs)
    
    if not all([name, unit, contact, app_type, id_type, req_type]): 
        messagebox.showerror("Error", "Please fill all required fields in the Military form.")
        return
        
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        cur.execute("INSERT INTO military_records (rank_name_serial, unit, contact_number, applicant_type, id_type, request_type) VALUES (%s, %s, %s, %s, %s, %s)", (name, unit, contact, app_type, id_type, req_type))
        conn.commit()
        cur.close()
        conn.close()
        messagebox.showinfo("Success", "Military record added successfully.")
        reset_military()
    except Exception as e: 
        messagebox.showerror("Database Error", str(e))

def submit_dependent():
    mil_n = dep_name_entry.get().strip()
    dep_n = dep_first_entry.get().strip()
    unit = dep_unit_entry.get().strip()
    contact = dep_contact_entry.get().strip()
    id_t = get_checkbox_vals(dep_id_cbs)
    req_t = get_checkbox_vals(dep_req_cbs)
    
    if not all([mil_n, dep_n, unit, contact, id_t, req_t]): 
        messagebox.showerror("Error", "Please fill all required fields in the Dependent form.")
        return
        
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        cur.execute("INSERT INTO dependent_records (mil_rank_name_serial, unit, dependent_first_name, contact_number, id_type, request_type) VALUES (%s, %s, %s, %s, %s, %s)", (mil_n, unit, dep_n, contact, id_t, req_t))
        conn.commit()
        cur.close()
        conn.close()
        messagebox.showinfo("Success", "Dependent record added successfully.")
        reset_dependent()
    except Exception as e: 
        messagebox.showerror("Database Error", str(e))

def create_reset_btn(parent, command):
    btn = ctk.CTkButton(parent, text=" Reset", image=trash_icon, compound="left", fg_color="#b91c1c", hover_color="#991b1b", width=80, height=30, font=("Arial", 13, "bold"), corner_radius=4, command=command)
    btn.pack(side="right")
    return btn

military_body = ctk.CTkFrame(bg_container, fg_color="transparent")
military_body.columnconfigure(0, weight=2, uniform="main")
military_body.columnconfigure(1, weight=1, uniform="main")
military_body.rowconfigure(0, weight=1)

left_p_mil = ctk.CTkFrame(military_body, fg_color=BG_PANEL, corner_radius=10)
left_p_mil.grid(row=0, column=0, sticky="nsew", padx=(0, 15))

form_h_mil = ctk.CTkFrame(left_p_mil, fg_color=BG_PANEL)
form_h_mil.pack(fill="x", padx=25, pady=(20, 15))
ctk.CTkLabel(form_h_mil, text="Query Form", font=("Arial", 26, "bold"), text_color="white").pack(side="left")
create_reset_btn(form_h_mil, reset_military)

fields_f_mil = ctk.CTkFrame(left_p_mil, fg_color=BG_PANEL)
fields_f_mil.pack(fill="both", expand=True, padx=25)

ctk.CTkLabel(fields_f_mil, text="Rank, Name and Serial Number", font=("Arial", 14), text_color="white").pack(anchor="w", pady=(10, 5))

mil_name_entry = ctk.CTkEntry(fields_f_mil, fg_color="white", text_color="black", border_width=0, height=35)
mil_name_entry.pack(fill="x", pady=(0, 15))
mil_name_entry.insert(0, "CPT MARIANETA Z EMIA O-151219 (AGS) PA") 

ctk.CTkLabel(fields_f_mil, text="Unit", font=("Arial", 14), text_color="white").pack(anchor="w", pady=(5, 5))
mil_unit_entry = ctk.CTkEntry(fields_f_mil, fg_color="white", text_color="black", height=35, border_width=0)
mil_unit_entry.pack(fill="x", pady=(0, 15))

ctk.CTkLabel(fields_f_mil, text="Contact Number", font=("Arial", 14), text_color="white").pack(anchor="w", pady=(5, 5))
mil_contact_entry = ctk.CTkEntry(fields_f_mil, fg_color="white", text_color="black", height=35, border_width=0)
mil_contact_entry.pack(fill="x", pady=(0, 15))

def check_mil_auto_fill(event=None):
    serial = mil_name_entry.get().strip()
    if serial:
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            cur = conn.cursor()
            cur.execute("SELECT rank_name_serial, unit, contact_number FROM military_records WHERE rank_name_serial ILIKE %s ORDER BY id DESC LIMIT 1", (f"%{serial}%",))
            res = cur.fetchone()
            cur.close()
            conn.close()
            
            if res:
                mil_name_entry.delete(0, tk.END)
                mil_name_entry.insert(0, res[0])
                
                mil_unit_entry.delete(0, tk.END)
                mil_unit_entry.insert(0, res[1])
                
                mil_contact_entry.delete(0, tk.END)
                mil_contact_entry.insert(0, res[2])
        except Exception:
            pass

mil_name_entry.bind("<FocusOut>", check_mil_auto_fill)
mil_name_entry.bind("<Return>", check_mil_auto_fill)

ctk.CTkButton(left_p_mil, text="Add Data", image=send_icon, compound="left", fg_color=BTN_GREEN, hover_color="#15803d", width=140, height=38, font=("Arial", 14, "bold"), command=submit_military).pack(pady=(0, 30))

right_p_mil = ctk.CTkFrame(military_body, fg_color="transparent")
right_p_mil.grid(row=0, column=1, sticky="nsew")

mil_app_cbs = create_checkbox_box(right_p_mil, "Applicant Type", ["Appearance", "Non-Appearance"])
mil_id_cbs = create_checkbox_box(right_p_mil, "ID Type", ["New ID", "Renewal of ID"])
mil_req_cbs = create_checkbox_box(right_p_mil, "Request Type", ["With Request of Dependent ID", "Without Request of Dependent ID"])

create_footer(right_p_mil)

dependent_body = ctk.CTkFrame(bg_container, fg_color="transparent")
dependent_body.columnconfigure(0, weight=2, uniform="main")
dependent_body.columnconfigure(1, weight=1, uniform="main")
dependent_body.rowconfigure(0, weight=1)

left_p_dep = ctk.CTkFrame(dependent_body, fg_color=BG_PANEL, corner_radius=10)
left_p_dep.grid(row=0, column=0, sticky="nsew", padx=(0, 15))

form_h_dep = ctk.CTkFrame(left_p_dep, fg_color=BG_PANEL)
form_h_dep.pack(fill="x", padx=25, pady=(20, 15))
ctk.CTkLabel(form_h_dep, text="Query Form", font=("Arial", 26, "bold"), text_color="white").pack(side="left")
create_reset_btn(form_h_dep, reset_dependent)

fields_f_dep = ctk.CTkFrame(left_p_dep, fg_color=BG_PANEL)
fields_f_dep.pack(fill="both", expand=True, padx=25)

ctk.CTkLabel(fields_f_dep, text="Military Rank, Name and Serial Number", font=("Arial", 14), text_color="white").pack(anchor="w", pady=(0, 5))

dep_name_entry = ctk.CTkEntry(fields_f_dep, fg_color="white", text_color="black", border_width=0, height=35)
dep_name_entry.pack(fill="x", pady=(0, 8))
dep_name_entry.insert(0, "CPT MARIANETA Z EMIA O-151219 (AGS) PA")

ctk.CTkLabel(fields_f_dep, text="Dependent First Name", font=("Arial", 14), text_color="white").pack(anchor="w", pady=(5, 5))
dep_first_entry = ctk.CTkEntry(fields_f_dep, fg_color="white", text_color="black", height=35, border_width=0)
dep_first_entry.pack(fill="x", pady=(0, 8))

ctk.CTkLabel(fields_f_dep, text="Unit", font=("Arial", 14), text_color="white").pack(anchor="w", pady=(5, 5))
dep_unit_entry = ctk.CTkEntry(fields_f_dep, fg_color="white", text_color="black", height=35, border_width=0)
dep_unit_entry.pack(fill="x", pady=(0, 8))

ctk.CTkLabel(fields_f_dep, text="Contact Number", font=("Arial", 14), text_color="white").pack(anchor="w", pady=(5, 5))
dep_contact_entry = ctk.CTkEntry(fields_f_dep, fg_color="white", text_color="black", height=35, border_width=0)
dep_contact_entry.pack(fill="x", pady=(0, 8))

ctk.CTkButton(left_p_dep, text="Add Data", image=send_icon, compound="left", fg_color=BTN_GREEN, hover_color="#15803d", width=140, height=38, font=("Arial", 14, "bold"), command=submit_dependent).pack(pady=(0, 20))

right_p_dep = ctk.CTkFrame(dependent_body, fg_color="transparent")
right_p_dep.grid(row=0, column=1, sticky="nsew")

dep_id_cbs = create_checkbox_box(right_p_dep, "ID Type", ["New ID", "Renewal of ID"])

def check_auto_fill(event=None):
    serial = dep_name_entry.get().strip()
    if serial:
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            cur = conn.cursor()
            cur.execute("SELECT rank_name_serial, unit, contact_number FROM military_records WHERE rank_name_serial ILIKE %s ORDER BY id DESC LIMIT 1", (f"%{serial}%",))
            res = cur.fetchone()
            cur.close()
            conn.close()
            
            if res:
                dep_name_entry.delete(0, tk.END)
                dep_name_entry.insert(0, res[0])
                
                if len(dep_req_cbs) > 0 and dep_req_cbs[0].get() == 1:
                    dep_unit_entry.delete(0, tk.END)
                    dep_unit_entry.insert(0, res[1])
                    
                    dep_contact_entry.delete(0, tk.END)
                    dep_contact_entry.insert(0, res[2])
        except Exception:
            pass

def toggle_dep_fields(checked):
    for c in dep_req_cbs: 
        if c != checked: c.deselect()
        
    if checked.get() == 1 and "With Request" in checked.cget("text") and "Without" not in checked.cget("text"):
        check_auto_fill()

dep_name_entry.bind("<FocusOut>", check_auto_fill)
dep_name_entry.bind("<Return>", check_auto_fill)

dep_req_box = ctk.CTkFrame(right_p_dep, fg_color=BG_PANEL, corner_radius=8)
dep_req_box.pack(fill="x", pady=(0, 15))
ctk.CTkLabel(dep_req_box, text="Request Type", font=("Arial", 16, "bold"), text_color="white").pack(anchor="w", padx=20, pady=(15, 10))

dep_req_cbs = []
for i, opt in enumerate(["With Request of Military ID", "Without Request of Military ID"]):
    cb = ctk.CTkCheckBox(dep_req_box, text=opt, font=("Arial", 13), text_color="white", checkbox_width=20, checkbox_height=20, corner_radius=2, border_width=2, fg_color="white", border_color="white", checkmark_color="black", command=lambda current=opt: toggle_dep_fields(dep_req_cbs[0] if "With Request" in current and "Without" not in current else dep_req_cbs[1]))
    cb.pack(anchor="w", padx=20, pady=(0, 15 if i == 1 else 10))
    dep_req_cbs.append(cb)

create_footer(right_p_dep)

def switch_tab(name):
    if name == "military":
        tab_military.configure(fg_color=BTN_GREEN, text_color="white")
        tab_dependent.configure(fg_color=BG_PANEL, text_color="white")
        dependent_body.pack_forget()
        military_body.pack(side="top", fill="both", expand=True, padx=15, pady=(0, 15))
    else:
        tab_dependent.configure(fg_color=BTN_GREEN, text_color="white")
        tab_military.configure(fg_color=BG_PANEL, text_color="white")
        military_body.pack_forget()
        dependent_body.pack(side="top", fill="both", expand=True, padx=15, pady=(0, 15))

switch_tab("military")
app.mainloop()