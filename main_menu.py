import customtkinter as ctk
from PIL import Image
import tkinter as tk
from datetime import datetime
import os
import sys
import subprocess
import psycopg2

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

DB_CONFIG = {
    "dbname": "postgres",
    "user": "postgres",
    "password": "Radiant0412",
    "host": "localhost",
    "port": "5432"
}

live_search_popup = None

def show_main_menu(username=None):
    if not username:
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Unauthorized Access", "You must log in to access the system.")
        root.destroy()
        subprocess.Popen([sys.executable, "login.py"])
        sys.exit()

    global live_search_popup

    display_name = username
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        
        cur.execute("SELECT first_name FROM users WHERE username = %s", (username,))
        res = cur.fetchone()
        if res and res[0]:
            display_name = res[0]
            
        cur.close()
        conn.close()
    except Exception:
        pass

    BG_MAIN = "#107c14"
    BG_PANEL = "#03340f"
    BG_CARD = "#0b5d0e"
    GREEN_BTN = "#0b5d0e"
    GREEN_BORDER = "#107c14"

    app = ctk.CTk()
    app.title("ID MONITORING SYSTEM")
    app.geometry("1000x750")
    app.resizable(True, True)
    app.configure(fg_color=BG_MAIN)
    
    def logout(*args):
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
        profile_icon = ctk.CTkLabel(profile_frame, image=profile_image, text="")
        profile_icon.pack(side="left", padx=(0, 2))
    except Exception:
        pass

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
        ctk.CTkLabel(logo_frame, text="HKP LOGO", text_color="#ffd700", font=("Arial", 16, "bold")).pack(side="left", padx=5)

    try:
        ooa_image = ctk.CTkImage(Image.open(r"assets\ooa_logo.png"), size=(70, 70))
        ctk.CTkLabel(logo_frame, image=ooa_image, text="").pack(side="left", padx=5)
    except Exception:
        ctk.CTkLabel(logo_frame, text="OOA LOGO", text_color="#1ea21e", font=("Arial", 16, "bold")).pack(side="left", padx=5)

    office_frame = ctk.CTkFrame(top_section, fg_color="transparent")
    office_frame.pack(side="left", padx=5, pady=(10, 2), expand=True, fill="x")

    office_title = ctk.CTkLabel(
        office_frame,
        text="OFFICE OF THE ADJUTANT, PHILIPPINE ARMY\nFort Andres Bonifacio, Taguig City",
        font=("Arial", 17, "bold"),
        justify="left"
    )
    office_title.pack(anchor="w", pady=0)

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
        subprocess.Popen([sys.executable, "military_dependent_id.py", display_name])

    def goto_monitoring():
        app.destroy()
        subprocess.Popen([sys.executable, "monitoring.py", display_name])

    btn1 = ctk.CTkButton(button_frame, text="ADD MILITARY/DEPENDENT ID", command=goto_military_dependent, fg_color=GREEN_BTN, width=300, height=45, cursor="hand2", font=("Arial", 16, "bold"), text_color="white")
    btn1.pack(pady=10)

    btn2 = ctk.CTkButton(button_frame, text="MONITORING", command=goto_monitoring, fg_color=GREEN_BTN, width=300, height=45, cursor="hand2", font=("Arial", 16, "bold"), text_color="white")
    btn2.pack(pady=10)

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
    import sys
    if len(sys.argv) > 1:
        show_main_menu(sys.argv[1])
    else:
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Unauthorized Access", "You must log in to access the system.")
        root.destroy()
        subprocess.Popen([sys.executable, "login.py"])
        sys.exit()