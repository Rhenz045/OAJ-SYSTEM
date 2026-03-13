import customtkinter as ctk
from PIL import Image
import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import os
import subprocess
import sys
import psycopg2

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

BG_MAIN = "#107c14"
BG_PANEL = "#03340f"
BG_CARD = "#0b5d0e"
GREEN_BORDER = "#1ea21e"
BTN_GREEN = "#16a34a"

DB_CONFIG = {
    "dbname": "postgres",
    "user": "postgres",
    "password": "Radiant0412",
    "host": "localhost",
    "port": "5432"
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

live_search_popup = None

app = ctk.CTk()
app.title("ID MONITORING SYSTEM")
app.geometry("1100x750")
app.minsize(1000, 750)
app.resizable(True, True)
app.configure(fg_color=BG_MAIN)

header = ctk.CTkFrame(app, fg_color=BG_PANEL, height=50)
header.pack(fill="x", padx=15, pady=(10, 5))
header.pack_propagate(False)

title = ctk.CTkLabel(header, text="ID MONITORING SYSTEM", font=("Arial", 20, "bold"))
title.pack(side="left", padx=15)

user_frame = ctk.CTkFrame(header, fg_color=BG_PANEL)
user_frame.pack(side="right", padx=15)

display_name = "Admin"
if len(sys.argv) > 1:
    display_name = sys.argv[1]

username_label = ctk.CTkLabel(user_frame, text=display_name, font=("Arial", 18))
username_label.pack(side="left", padx=(0, 5))

def logout(*args):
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
    subprocess.Popen([sys.executable, "main_menu.py", display_name])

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

def fetch_db_data(query_text=""):
    data = []
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        q = f"%{query_text}%"
        cur.execute("""SELECT TO_CHAR(date_received, 'MM/DD/YYYY'), rank_name_serial, id_type, status FROM military_records WHERE rank_name_serial ILIKE %s OR TO_CHAR(date_received, 'MM/DD/YYYY') ILIKE %s""", (q, q))
        for row in cur.fetchall():
            r = list(row)
            r[3] = r[3] if r[3] else "Pending"
            r.append(r[0] if r[3] == "Printed" else "Not Yet Printed")
            data.append(r)
        cur.execute("""SELECT TO_CHAR(date_received, 'MM/DD/YYYY'), dependent_first_name, id_type, status FROM dependent_records WHERE dependent_first_name ILIKE %s OR mil_rank_name_serial ILIKE %s OR TO_CHAR(date_received, 'MM/DD/YYYY') ILIKE %s""", (q, q, q))
        for row in cur.fetchall():
            r = list(row)
            r[3] = r[3] if r[3] else "Pending"
            r.append(r[0] if r[3] == "Printed" else "Not Yet Printed")
            data.append(r)
        cur.close()
        conn.close()
    except Exception:
        pass
    return data

def open_live_search(initial_text=""):
    global live_search_popup
    if live_search_popup and live_search_popup.winfo_exists():
        live_search_popup.destroy()

    live_search_popup = ctk.CTkToplevel(app)
    popup = live_search_popup
    popup.title("Live Search")
    popup_width, popup_height = 850, 500
    app_x, app_y = app.winfo_x(), app.winfo_y()
    app_w, app_h = app.winfo_width(), app.winfo_height()
    popup.geometry(f"{popup_width}x{popup_height}+{app_x + (app_w//2) - (popup_width//2)}+{app_y + (app_h//2) - (popup_height//2)}")
    popup.minsize(600, 400)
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

    top_frame.grid_columnconfigure(0, weight=1)
    top_frame.grid_columnconfigure(1, weight=1)
    top_frame.grid_columnconfigure(2, weight=1)

    search_box_container = ctk.CTkFrame(top_frame, fg_color=BG_PANEL, corner_radius=8)
    search_box_container.grid(row=0, column=0, sticky="w")

    label_serial = ctk.CTkLabel(search_box_container, text="Serial Number", font=("Arial", 14, "bold"), text_color="white")
    label_serial.pack(anchor="center", padx=15, pady=(5, 0))

    search_entry_popup = ctk.CTkEntry(search_box_container, fg_color="white", text_color="black", width=220, height=32, border_width=0, font=("Arial", 14), justify="center")
    search_entry_popup.pack(anchor="center", padx=15, pady=(2, 10))
    search_entry_popup.insert(0, initial_text)
    search_entry_popup.focus()

    table_container = ctk.CTkFrame(live_search_popup, fg_color=BG_PANEL, corner_radius=10)
    table_container.pack(fill="both", expand=True, padx=20, pady=(10, 20))

    header_frame = ctk.CTkFrame(table_container, fg_color="transparent")
    header_frame.pack(fill="x", padx=10, pady=(10, 5))

    headers = ["Date Received", "Name", "ID Type", "Status", "Date Printed"]
    col_weights = [1, 2, 1, 1, 1]
    
    for i, h in enumerate(headers):
        header_frame.grid_columnconfigure(i, weight=col_weights[i], uniform="col")
        ctk.CTkLabel(header_frame, text=h, font=("Arial", 14, "bold"), text_color="white", anchor="w").grid(row=0, column=i, padx=15, sticky="ew")

    table_body = ctk.CTkScrollableFrame(table_container, fg_color="white", corner_radius=5)
    table_body.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def update_table(event=None):
        query = search_entry_popup.get().lower()
        
        for widget in table_body.winfo_children():
            widget.destroy()
            
        for i in range(len(headers)):
            table_body.grid_columnconfigure(i, weight=col_weights[i], uniform="col")

        filtered_data = fetch_db_data(query)

        for r, row in enumerate(filtered_data):
            for c, value in enumerate(row):
                ctk.CTkLabel(
                    table_body, text=value, text_color=BG_PANEL, font=("Arial", 13), anchor="w"
                ).grid(row=r, column=c, padx=15, pady=12, sticky="ew")

    search_entry_popup.bind("<KeyRelease>", update_table)
    update_table()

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

def toggle_dep_fields(checked):
    for c in dep_req_cbs: 
        if c != checked: c.deselect()
        
    if checked.get() == 1 and "With Request" in checked.cget("text") and "Without" not in checked.cget("text"):
        dep_unit_entry.configure(state="normal")
        dep_unit_entry.delete(0, tk.END)
        dep_unit_entry.insert(0, "N/A (Auto)")
        dep_unit_entry.configure(state="disabled", fg_color="#e5e5e5")
        
        dep_contact_entry.configure(state="normal")
        dep_contact_entry.delete(0, tk.END)
        dep_contact_entry.insert(0, "N/A (Auto)")
        dep_contact_entry.configure(state="disabled", fg_color="#e5e5e5")
    else:
        dep_unit_entry.configure(state="normal", fg_color="white")
        if dep_unit_entry.get() == "N/A (Auto)":
            dep_unit_entry.delete(0, tk.END)
            
        dep_contact_entry.configure(state="normal", fg_color="white")
        if dep_contact_entry.get() == "N/A (Auto)":
            dep_contact_entry.delete(0, tk.END)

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