import customtkinter as ctk
from PIL import Image
import tkinter as tk
from datetime import datetime
import os
import sys
import subprocess
import psycopg2
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

BG_MAIN = "#107c14"
BG_PANEL = "#03340f"
BG_CARD = "#0b5d0e"
GREEN_BTN = "#0b5d0e"
GREEN_BORDER = "#107c14"
HEADER_GREEN = "#064e3b"

DB_CONFIG = {
    "dbname": os.environ.get("DB_NAME", "postgres"),
    "user": os.environ.get("DB_USER", "postgres"),
    "password": os.environ.get("DB_PASSWORD", "Radiant0412"),
    "host": os.environ.get("DB_HOST", "localhost"),
    "port": os.environ.get("DB_PORT", "5432")
}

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

live_search_popup = None

def show_main_menu(session_token=None):
    if not session_token:
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Unauthorized Access", "You must log in to access the system.")
        root.destroy()
        subprocess.Popen([sys.executable, "login.py"])
        sys.exit()

    global live_search_popup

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
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Session Expired", "Your session has expired or is invalid. Please log in again.")
        root.destroy()
        subprocess.Popen([sys.executable, "login.py"])
        sys.exit()

    app = ctk.CTk()
    app.title("ID MONITORING SYSTEM")
    app.geometry("1000x750")
    app.resizable(True, True)
    try:
        app.state("zoomed")
    except Exception:
        pass
    app.configure(fg_color=BG_MAIN)
    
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

    header = ctk.CTkFrame(app, fg_color=BG_PANEL, height=50)
    header.pack(fill="x", padx=10, pady=(10, 5))
    header.pack_propagate(False)

    title = ctk.CTkLabel(header, text="ID MONITORING SYSTEM", font=("Arial", 20, "bold"))
    title.pack(side="left", padx=15)

    profile_frame = ctk.CTkFrame(header, fg_color=BG_PANEL)
    profile_frame.pack(side="right", padx=15)

    username_label = ctk.CTkLabel(profile_frame, text=display_name, font=("Arial", 16))
    username_label.pack(side="left", padx=(0, 5))

    profile_path = os.path.join("assets", "profile_icon.png")
    try:
        profile_image = ctk.CTkImage(light_image=Image.open(profile_path), dark_image=Image.open(profile_path), size=(30, 30))
        profile_icon = ctk.CTkButton(profile_frame, image=profile_image, text="", width=30, height=30, fg_color="transparent", hover_color="#b91c1c", command=logout)
        profile_icon.pack(side="left", padx=(0, 2))
        
        def on_enter(e):
            username_label.configure(text="Logout", text_color="#ff4c4c")
        def on_leave(e):
            username_label.configure(text=display_name, text_color="white")
            
        profile_icon.bind("<Enter>", on_enter)
        profile_icon.bind("<Leave>", on_leave)
    except Exception:
        profile_icon = ctk.CTkButton(profile_frame, text="Logout", width=60, height=30, fg_color="transparent", hover_color="#b91c1c", command=logout)
        profile_icon.pack(side="left", padx=(0, 2))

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
        ctk.CTkLabel(logo_frame, text="HKP", text_color="#ffd700", font=("Arial", 16, "bold")).pack(side="left", padx=5)

    try:
        ooa_image = ctk.CTkImage(Image.open(r"assets\ooa_logo.png"), size=(70, 70))
        ctk.CTkLabel(logo_frame, image=ooa_image, text="").pack(side="left", padx=5)
    except Exception:
        ctk.CTkLabel(logo_frame, text="OOA", text_color="#1ea21e", font=("Arial", 16, "bold")).pack(side="left", padx=5)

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
        app.focus_set()
        if live_search_popup is None or not live_search_popup.winfo_exists():
            open_live_search(search_input.get())
            search_input.delete(0, "end")

    search_input.bind("<Return>", on_search_trigger)
    search_icon.bind("<Button-1>", on_search_trigger)

    bg_container = ctk.CTkFrame(container, fg_color=BG_CARD, corner_radius=15)
    bg_container.pack(fill="both", expand=True, padx=10, pady=(5, 10))

    main_menu_row = ctk.CTkFrame(bg_container, fg_color="transparent")
    main_menu_row.pack(fill="x", padx=15, pady=(10, 5)) 

    status_applicant = ctk.CTkFrame(main_menu_row, fg_color=BG_PANEL, height=60)
    status_applicant.pack(side="left", padx=(0, 2), expand=True, fill="x")
    status_applicant.pack_propagate(False)

    ctk.CTkLabel(status_applicant, text="MAIN MENU", font=("Arial", 25, "bold")).pack(anchor="w", padx=10, pady=15)

    time_box = ctk.CTkFrame(main_menu_row, fg_color=BG_PANEL, width=290, height=60)
    time_box.pack(side="right", padx=(2, 0))
    time_box.pack_propagate(False)

    time_label_combined = ctk.CTkLabel(time_box, text="", font=("Arial", 14, "bold"))
    time_label_combined.pack(fill="both", expand=True, padx=10)

    def update_time_and_date():
        now = datetime.now()
        date_time_string = now.strftime("%b-%d-%Y : %I:%M:%S %p")
        time_label_combined.configure(text=date_time_string)
        app.after(1000, update_time_and_date)

    update_time_and_date()

    body = ctk.CTkFrame(bg_container, fg_color="transparent")
    body.pack(fill="both", expand=True, padx=15, pady=(10, 15))

    form_frame = ctk.CTkFrame(body, fg_color=BG_PANEL)
    form_frame.pack(fill="both", expand=True)
    form_frame.pack_propagate(False)

    button_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
    button_frame.pack(expand=True) 

    def goto_military_dependent():
        app.destroy()
        subprocess.Popen([sys.executable, "military_dependent_id.py", session_token])

    def goto_monitoring():
        app.destroy()
        subprocess.Popen([sys.executable, "monitoring.py", session_token])
        
    def goto_system_logs():
        app.destroy()
        subprocess.Popen([sys.executable, "system_logs.py", session_token])

    btn1 = ctk.CTkButton(button_frame, text="ADD MILITARY/DEPENDENT ID", command=goto_military_dependent, fg_color=GREEN_BTN, width=300, height=45, cursor="hand2", font=("Arial", 16, "bold"), text_color="white")
    btn1.pack(pady=10)

    btn2 = ctk.CTkButton(button_frame, text="MONITORING", command=goto_monitoring, fg_color=GREEN_BTN, width=300, height=45, cursor="hand2", font=("Arial", 16, "bold"), text_color="white")
    btn2.pack(pady=10)
    
    btn3 = ctk.CTkButton(button_frame, text="SYSTEM LOGS", command=goto_system_logs, fg_color=GREEN_BTN, width=300, height=45, cursor="hand2", font=("Arial", 16, "bold"), text_color="white")
    btn3.pack(pady=10)

    btn4 = ctk.CTkButton(button_frame, text="LOGOUT", fg_color=GREEN_BTN, width=300, height=45, cursor="hand2", font=("Arial", 16, "bold"), text_color="white", command=logout)
    btn4.pack(pady=10)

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

if __name__ == "__main__":
    if len(sys.argv) > 1:
        show_main_menu(sys.argv[1])
    else:
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Unauthorized Access", "You must log in to access the system.")
        root.destroy()
        subprocess.Popen([sys.executable, "login.py"])
        sys.exit()