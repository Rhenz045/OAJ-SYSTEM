import customtkinter as ctk
from PIL import Image
import tkinter as tk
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

live_search_popup = None
selected_main_row = []

app = ctk.CTk()
app.title("ID MONITORING SYSTEM")
app.geometry("1200x950")
app.resizable(True, True)
app.configure(fg_color=BG_MAIN)

display_name = "Admin"
if len(sys.argv) > 1:
    display_name = sys.argv[1]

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
    subprocess.Popen([sys.executable, "main_menu.py", display_name])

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

    table_container_popup = ctk.CTkFrame(live_search_popup, fg_color=BG_PANEL, corner_radius=10)
    table_container_popup.pack(fill="both", expand=True, padx=20, pady=(10, 20))

    header_frame = ctk.CTkFrame(table_container_popup, fg_color="transparent")
    header_frame.pack(fill="x", padx=10, pady=(10, 5))

    headers = ["Date Received", "Name", "ID Type", "Status", "Date Printed"]
    col_weights = [1, 2, 1, 1, 1]
    
    for i, h in enumerate(headers):
        header_frame.grid_columnconfigure(i, weight=col_weights[i], uniform="col")
        ctk.CTkLabel(header_frame, text=h, font=("Arial", 14, "bold"), text_color="white", anchor="w").grid(row=0, column=i, padx=15, sticky="ew")

    table_body = ctk.CTkScrollableFrame(table_container_popup, fg_color="white", corner_radius=5)
    table_body.pack(fill="both", expand=True, padx=10, pady=(0, 10))
    
    selected_row = {"frame": None, "labels": []}
    current_rows = []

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

    def on_row_click(r_frame, r_labels):
        if selected_row["frame"]:
            selected_row["frame"].configure(fg_color="transparent")
            for w in selected_row["labels"]: w.configure(text_color=BG_PANEL)
        r_frame.configure(fg_color=BG_CARD)
        for w in r_labels: w.configure(text_color="white")
        selected_row["frame"], selected_row["labels"] = r_frame, r_labels

    def update_table(event=None):
        query = search_entry_popup.get().lower()
        for row_widget in current_rows: 
            row_widget.destroy()
        current_rows.clear()
        selected_row["frame"] = None
        selected_row["labels"] = []
        
        filtered_data = fetch_db_data(query)
        for row in filtered_data:
            row_frame = ctk.CTkFrame(table_body, fg_color="transparent", corner_radius=5)
            row_frame.pack(fill="x", padx=5, pady=2)
            current_rows.append(row_frame)
            
            for i in range(len(headers)): 
                row_frame.grid_columnconfigure(i, weight=col_weights[i], uniform="col")
                
            row_labels = []
            for c, value in enumerate(row):
                lbl = ctk.CTkLabel(row_frame, text=str(value), text_color=BG_PANEL, font=("Arial", 13), anchor="w", cursor="hand2")
                lbl.grid(row=0, column=c, padx=10, pady=8, sticky="ew")
                lbl.bind("<Button-1>", lambda e, f=row_frame, lbls=row_labels: on_row_click(f, lbls))
                row_labels.append(lbl)
                
            row_frame.bind("<Button-1>", lambda e, f=row_frame, lbls=row_labels: on_row_click(f, lbls))

    search_entry_popup.bind("<KeyRelease>", update_table)
    update_table() 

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
    subprocess.Popen([sys.executable, "military_dependent_id.py", display_name])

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

table_outer = ctk.CTkFrame(body, fg_color="#556b55", corner_radius=0)
table_outer.pack(fill="both", expand=True)

table_scroll = ctk.CTkScrollableFrame(table_outer, fg_color="transparent", corner_radius=0)
table_scroll.pack(fill="both", expand=True, padx=(0, 1), pady=(0, 1))

grid_frame = ctk.CTkFrame(table_scroll, fg_color="#556b55", corner_radius=0)
grid_frame.pack(fill="both", expand=True)

columns = [
    "Date Received", "Name", "Applicant ID Type", "Unit", 
    "Applicant Request Type", "ID Type", "Request Type", "Status", "Date Printed"
]
weights = [2, 5, 2, 1, 2, 2, 4, 2, 2]

for i, w in enumerate(weights):
    grid_frame.grid_columnconfigure(i, weight=w, uniform="col")

for i, col in enumerate(columns):
    cell = ctk.CTkFrame(grid_frame, fg_color="#107c14", corner_radius=0, height=45)
    cell.grid(row=0, column=i, sticky="nsew", padx=(1, 0), pady=(1, 0))
    cell.grid_propagate(False)
    lbl = ctk.CTkLabel(cell, text=col, font=("Arial", 11, "bold"), text_color="white")
    lbl.pack(expand=True, fill="both", padx=2, pady=2)

def get_monitoring_data():
    db_data = []
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        cur.execute("""
            SELECT TO_CHAR(date_received, 'MM/DD/YYYY'), 
                   rank_name_serial, 
                   'Military ID', 
                   unit, 
                   applicant_type, 
                   id_type, 
                   request_type, 
                   status 
            FROM military_records
            ORDER BY id DESC
        """)
        for row in cur.fetchall():
            r = list(row)
            r[7] = r[7] if r[7] else "Pending"
            r.append(r[0] if r[7] == "Printed" else "Not Yet Printed")
            db_data.append(r)
            
        cur.execute("""
            SELECT TO_CHAR(date_received, 'MM/DD/YYYY'), 
                   dependent_first_name || ' (' || mil_rank_name_serial || ')', 
                   'Dependent ID', 
                   unit, 
                   'N/A', 
                   id_type, 
                   request_type, 
                   status 
            FROM dependent_records
            ORDER BY id DESC
        """)
        for row in cur.fetchall():
            r = list(row)
            r[7] = r[7] if r[7] else "Pending"
            r.append(r[0] if r[7] == "Printed" else "Not Yet Printed")
            db_data.append(r)
            
        cur.close()
        conn.close()
    except Exception:
        pass
    return db_data

table_data = get_monitoring_data()
total_display_rows = max(12, len(table_data))

def on_main_row_click(frames):
    global selected_main_row
    for f in selected_main_row:
        f.configure(fg_color=BG_PANEL)
    for f in frames:
        f.configure(fg_color=BG_CARD)
    selected_main_row = frames

for r in range(1, total_display_rows + 1):
    if r <= len(table_data):
        row_data = table_data[r-1]
    else:
        row_data = [""] * len(columns)
        
    row_frames = []
    for c, val in enumerate(row_data):
        cell = ctk.CTkFrame(grid_frame, fg_color=BG_PANEL, corner_radius=0, height=55)
        cell.grid(row=r, column=c, sticky="nsew", padx=(1, 0), pady=(1, 0))
        cell.grid_propagate(False)
        row_frames.append(cell)
        
        if not val:
            continue
        
        if c == 0:
            pill = ctk.CTkLabel(cell, text=val, fg_color="#374151", text_color="white", corner_radius=15, width=90, height=28, font=("Arial", 11, "bold"))
            pill.place(relx=0.5, rely=0.5, anchor="center")
            
        elif c == 7:
            if val == "Printed":
                pill_color = "#16a34a"
                text_color = "white"
            elif val == "Printing":
                pill_color = "#facc15"
                text_color = "black"
            else:
                pill_color = "#4b5563"
                text_color = "white"
            
            pill = ctk.CTkLabel(cell, text=val, fg_color=pill_color, text_color=text_color, corner_radius=8, width=90, height=28, font=("Arial", 11, "bold"))
            pill.place(relx=0.5, rely=0.5, anchor="center")
            
        elif c == 8 and val != "Not Yet Printed":
            pill = ctk.CTkLabel(cell, text=val, fg_color="#374151", text_color="white", corner_radius=15, width=90, height=28, font=("Arial", 11, "bold"))
            pill.place(relx=0.5, rely=0.5, anchor="center")
            
        elif c == 8 and val == "Not Yet Printed":
            lbl = ctk.CTkLabel(cell, text=val, font=("Arial", 11), text_color="white")
            lbl.place(relx=0.5, rely=0.5, anchor="center")
            
        elif c == 1:
            lbl = ctk.CTkLabel(cell, text=val, font=("Arial", 11), text_color="white", anchor="w")
            lbl.pack(expand=True, fill="both", padx=15)
            
        else:
            lbl = ctk.CTkLabel(cell, text=val, font=("Arial", 11), text_color="white")
            lbl.place(relx=0.5, rely=0.5, anchor="center")

    for f in row_frames:
        f.bind("<Button-1>", lambda e, fr=row_frames: on_main_row_click(fr))
        for child in f.winfo_children():
            child.bind("<Button-1>", lambda e, fr=row_frames: on_main_row_click(fr))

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