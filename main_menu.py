import customtkinter as ctk
from PIL import Image
import tkinter as tk
from datetime import datetime
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

live_search_popup = None

def show_main_menu(username="Anonymous na Baka"):
    global live_search_popup

    BG_MAIN = "#107c14"
    BG_PANEL = "#03340f"
    BG_CARD = "#0b5d0e"
    GREEN_BTN = "#0b5d0e"
    GREEN_BORDER = "#107c14"

    app = ctk.CTk()
    app.title("ID MONITORING SYSTEM")
    app.geometry("1000x750")
    app.resizable(False, False)
    app.configure(fg_color=BG_MAIN)

    header = ctk.CTkFrame(app, fg_color=BG_PANEL, height=50)
    header.pack(fill="x", padx=10, pady=(10, 5))
    header.pack_propagate(False)

    title = ctk.CTkLabel(header, text="ID MONITORING SYSTEM", font=("Arial", 20, "bold"))
    title.pack(side="left", padx=15)

    profile_frame = ctk.CTkFrame(header, fg_color=BG_PANEL)
    profile_frame.pack(side="right", padx=15)

    username_label = ctk.CTkLabel(profile_frame, text=username, font=("Arial", 16))
    username_label.pack(side="left", padx=(0, 10))

    profile_path = os.path.join("assets", "profile_icon.png")
    try:
        profile_image = ctk.CTkImage(light_image=Image.open(profile_path), dark_image=Image.open(profile_path), size=(25, 25))
        profile_icon = ctk.CTkLabel(profile_frame, image=profile_image, text="")
        profile_icon.pack(side="left", padx=(0, 5))
    except Exception:
        pass

    container = ctk.CTkFrame(app, fg_color=BG_PANEL, corner_radius=10)
    container.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    top_section = ctk.CTkFrame(container, fg_color=BG_PANEL)
    top_section.pack(fill="x", padx=(5, 10), pady=10)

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

    search_panel = ctk.CTkFrame(top_section, fg_color=BG_CARD, width=450, height=80)
    search_panel.pack(side="right", padx=(30, 0), pady=(5, 2))
    search_panel.pack_propagate(False)

    ctk.CTkLabel(search_panel, text="Live Search", font=("Arial", 13, "bold")).pack(anchor="w", padx=10, pady=(5, 0))

    search_field_container = ctk.CTkFrame(search_panel, fg_color="white", corner_radius=5, border_color=GREEN_BORDER, border_width=2, height=35)
    search_field_container.pack(fill="x", padx=10, pady=(2,5))
    search_field_container.pack_propagate(False)

    search_input = ctk.CTkEntry(search_field_container, placeholder_text="Serial Number", fg_color="white", border_width=0, text_color="black")
    search_input.pack(side="left", fill="both", expand=True, padx=(5,0))

    search_icon = ctk.CTkLabel(search_field_container, text="🔍", text_color="gray", font=("Arial", 16))
    search_icon.pack(side="right", padx=(0,5))

    def open_live_search(initial_text=""):
        global live_search_popup
        if live_search_popup and live_search_popup.winfo_exists():
            live_search_popup.destroy()

        live_search_popup = ctk.CTkToplevel(app)
        popup = live_search_popup
        popup.title("Live Search")
        popup.geometry("750x500")
        popup.configure(fg_color=BG_CARD)
        popup.resizable(False, False)
        popup.attributes('-topmost', True)

        def on_close():
            global live_search_popup
            live_search_popup.destroy()
            live_search_popup = None

        popup.protocol("WM_DELETE_WINDOW", on_close)

        top_frame = ctk.CTkFrame(popup, fg_color="transparent")
        top_frame.pack(fill="x", padx=20, pady=15)

        label_serial = ctk.CTkLabel(top_frame, text="Serial Number", font=("Arial", 15, "bold"))
        label_serial.pack(anchor="w", padx=15, pady=(10, 0))

        search_entry_popup = ctk.CTkEntry(top_frame, fg_color="white", text_color="black", width=200)
        search_entry_popup.pack(anchor="w", padx=15, pady=8)
        search_entry_popup.insert(0, initial_text)
        search_entry_popup.focus()

        ctk.CTkLabel(top_frame, text="Live Search", font=("Arial", 32, "bold")).pack(side="right", padx=100)

        table_container = ctk.CTkFrame(popup, fg_color=BG_PANEL, corner_radius=10)
        table_container.pack(fill="both", expand=True, padx=20, pady=(5, 10))

        header_frame = ctk.CTkFrame(table_container, fg_color="transparent")
        header_frame.pack(fill="x", padx=5, pady=(5, 0))

        headers = ["Date Received", "Serial Number", "Name", "Purpose", "Status"]
        for i, h in enumerate(headers):
            header_frame.grid_columnconfigure(i, weight=1)
            ctk.CTkLabel(header_frame, text=h, font=("Arial", 14, "bold"), anchor="w").grid(row=0, column=i, padx=5, sticky="w")

        table_body = ctk.CTkFrame(table_container, fg_color="#d9d9d9", corner_radius=5)
        table_body.pack(fill="both", expand=True, padx=5, pady=(0, 5))
        for i in range(len(headers)):
            table_body.grid_columnconfigure(i, weight=1)

        data = [
            ("3-2-2026", "123456", "Pfc Alano", "SOT/ETAD", "processing"),
            ("3-4-2026", "123456", "Pfc Alano", "Optional Retirement", "complete")
        ]

        for r, row in enumerate(data):
            for c, value in enumerate(row[:-1]):
                ctk.CTkLabel(table_body, text=value, text_color="black", anchor="w").grid(row=r, column=c, padx=10, pady=10, sticky="w")
            
            status_text = row[-1]
            color = "#4f46e5" if status_text == "processing" else "#ff3131"
            
            status_frame = ctk.CTkFrame(table_body, fg_color=color, corner_radius=5)
            status_frame.grid(row=r, column=4, padx=10, pady=10, sticky="nsew")
            
            ctk.CTkLabel(status_frame, text=status_text, text_color="white", font=("Arial", 12, "bold")).pack(fill="both", expand=True)

    def on_search_focus(event):
        global live_search_popup
        if live_search_popup is None or not live_search_popup.winfo_exists():
            open_live_search(search_input.get())
            app.after(10, lambda: search_input.delete(0, "end"))

    search_input.bind("<FocusIn>", on_search_focus)

    bg_container = ctk.CTkFrame(container, fg_color=BG_CARD, corner_radius=15)
    bg_container.pack(fill="both", expand=True, padx=10, pady=(5, 10))

    main_menu_row = ctk.CTkFrame(bg_container, fg_color="transparent")
    main_menu_row.pack(fill="x", padx=10, pady=(10, 5))

    status_applicant = ctk.CTkFrame(main_menu_row, fg_color=BG_PANEL, height=60)
    status_applicant.pack(side="left", padx=(0, 2), expand=True, fill="x")
    status_applicant.pack_propagate(False)

    ctk.CTkLabel(status_applicant, text="MAIN MENU", font=("Arial", 25, "bold")).pack(anchor="w", padx=10, pady=20)

    time_box = ctk.CTkFrame(main_menu_row, fg_color=BG_PANEL, width=290, height=60)
    time_box.pack(side="right", padx=(2, 0))
    time_box.pack_propagate(False)

    time_label_combined = ctk.CTkLabel(time_box, text="", font=("Arial", 13, "bold"))
    time_label_combined.pack(fill="both", expand=True, padx=10)

    def update_time_and_date():
        now = datetime.now()
        date_time_string = now.strftime("%b-%d-%Y : %H:%M H")
        time_label_combined.configure(text=date_time_string)
        app.after(1000, update_time_and_date)

    update_time_and_date()

    body = ctk.CTkFrame(bg_container, fg_color="transparent")
    body.pack(fill="both", expand=True, padx=15, pady=(10, 15))

    form_frame = ctk.CTkFrame(body, fg_color=BG_PANEL)
    form_frame.pack(fill="both", expand=True)
    form_frame.pack_propagate(False)

    button_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
    button_frame.pack(pady=55)

    btn1 = ctk.CTkButton(button_frame, text="ADD MILITARY/DEPENDENT ID", fg_color=GREEN_BTN, width=300, height=40, cursor="hand2", font=("Arial", 16, "bold"), text_color="white")
    btn1.pack(pady=10)

    btn2 = ctk.CTkButton(button_frame, text="MONITORING", fg_color=GREEN_BTN, width=300, height=40, cursor="hand2", font=("Arial", 16, "bold"), text_color="white")
    btn2.pack(pady=10)

    btn3 = ctk.CTkButton(button_frame, text="SOI READER", fg_color=GREEN_BTN, width=300, height=40 , cursor="hand2", font=("Arial", 16, "bold"), text_color="white")
    btn3.pack(pady=10)

    def logout():
        app.destroy()
        import tkinter as tk
        from login import RecordsApp
        login_window = tk.Tk()
        RecordsApp(login_window)
        login_window.mainloop()

    btn4 = ctk.CTkButton(button_frame, text="LOGOUT", fg_color=GREEN_BTN, width=300, height=40, cursor="hand2", font=("Arial", 16, "bold"), text_color="white", command=logout)
    btn4.pack(pady=10)

    footer = ctk.CTkFrame(bg_container, fg_color=BG_PANEL, height=60)
    footer.pack(fill="x", padx=15, pady=(0, 10))
    footer.pack_propagate(False)

    logo_frame_footer = ctk.CTkFrame(footer, fg_color=BG_PANEL)
    logo_frame_footer.pack(side="left", padx=10)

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

    ctk.CTkLabel(
        footer,
        text="© 2026 Records Monitoring System | Developed by the students of Institute of Computer Studies of Rizal Technological University — Frinz Euan Esguerra, Jayvette Cater, Danlie Dox Finez, Kurt Brian Garrovillas, Marvin Luis Alfonso Guevarra, Rhenz Stephen Respondo | For the Office of the Adjutant, Philippine Army.",
        justify="left",
        font=("Arial", 10),
        wraplength=700
    ).pack(side="left", pady=15)

    app.mainloop()

if __name__ == "__main__":
    show_main_menu()