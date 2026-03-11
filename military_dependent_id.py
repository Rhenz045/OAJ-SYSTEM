import customtkinter as ctk
from tkinter import ttk
from PIL import Image
import tkinter as tk
from datetime import datetime
import os
import subprocess
import sys


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

BG_MAIN = "#107c14"
BG_PANEL = "#03340f"
BG_CARD = "#0b5d0e"
GREEN_BORDER = "#1ea21e"
BTN_GREEN = "#16a34a"
TAB_ACTIVE = "#03340f"   
TAB_INACTIVE = "#16a34a" 


app = ctk.CTk()
app.title("ID MONITORING SYSTEM")
app.geometry("1000x750")
app.minsize(1000, 750)
app.resizable(True, True)
app.configure(fg_color=BG_MAIN)


header = ctk.CTkFrame(app, fg_color=BG_PANEL, height=50)
header.pack(fill="x", padx=10, pady=10)
header.pack_propagate(False)

title = ctk.CTkLabel(header, text="ID MONITORING SYSTEM", font=("Arial", 20, "bold"))
title.pack(side="left", padx=15)

user_frame = ctk.CTkFrame(header, fg_color=BG_PANEL)
user_frame.pack(side="right", padx=15)

username_label = ctk.CTkLabel(user_frame, text="Anonymous na Baka", font=("Arial", 18))
username_label.pack(side="left", padx=(0, 15))


try:
    profile_image = ctk.CTkImage(Image.open(os.path.join("assets", "profile_icon.png")), size=(30, 30))
    profile_icon = ctk.CTkLabel(user_frame, image=profile_image, text="")
    profile_icon.pack(side="left", padx=(0, 5)) 
except FileNotFoundError:
    pass


def logout():
    app.destroy()
    login_path = os.path.join(os.getcwd(), "login.py")
    subprocess.Popen([sys.executable, login_path])


try:
    home_icon_img = ctk.CTkImage(Image.open(os.path.join("assets", "home icon.png")), size=(28, 28))
except FileNotFoundError:
    home_icon_img = None

home_btn = ctk.CTkButton(
    user_frame, text="", image=home_icon_img, width=34, height=34, corner_radius=17, 
    fg_color=BG_PANEL, hover_color=BG_PANEL
)
home_btn.pack(side="left")


container = ctk.CTkFrame(app, fg_color=BG_PANEL, corner_radius=10)
container.pack(fill="both", expand=True, padx=10, pady=(0, 10))

top_section = ctk.CTkFrame(container, fg_color=BG_PANEL)
top_section.pack(fill="x", padx=10, pady=10)

logo_frame = ctk.CTkFrame(top_section, fg_color=BG_PANEL)
logo_frame.pack(side="left", padx=10, pady=(10, 2))

try: hkp_image = ctk.CTkImage(Image.open(r"assets\hkp_logo.png"), size=(50, 50))
except Exception: hkp_image = None

try: ooa_image = ctk.CTkImage(Image.open(r"assets\ooa_logo.png"), size=(50, 50))
except Exception: ooa_image = None

try: rtu_logo = ctk.CTkImage(Image.open(r"assets\rtu_logo.png"), size=(35, 35))
except Exception: rtu_logo = None

try: ics_logo = ctk.CTkImage(Image.open(r"assets\ics_logo.png"), size=(35, 35))
except Exception: ics_logo = None

try: search_icon = ctk.CTkImage(Image.open(r"assets\search_icon.png"), size=(20, 20))
except Exception: search_icon = None

if hkp_image: ctk.CTkLabel(logo_frame, image=hkp_image, text="").pack(side="left", padx=5)
if ooa_image: ctk.CTkLabel(logo_frame, image=ooa_image, text="").pack(side="left", padx=5)

office_text = ctk.CTkLabel(
    top_section, text="OFFICE OF THE ADJUTANT, PHILIPPINE ARMY\nFort Andres Bonifacio, Taguig City",
    font=("Arial", 17, "bold"), justify="left"
)
office_text.pack(side="left", padx=10, pady=(10, 2), expand=True, fill="x")

search_panel = ctk.CTkFrame(top_section, fg_color=BG_CARD, width=450, height=80)
search_panel.pack(side="right", padx=(30, 0), pady=(5, 2))
search_panel.pack_propagate(False)

ctk.CTkLabel(search_panel, text="Live Search", font=("Arial", 15)).pack(anchor="w", padx=10, pady=(5, 3))

search_bg = ctk.CTkFrame(search_panel, fg_color="white", corner_radius=6, height=36)
search_bg.pack(fill="x", padx=10, pady=(0, 5))
search_bg.pack_propagate(False)

search_entry = ctk.CTkEntry(search_bg, placeholder_text="Serial Number", fg_color="white", text_color="black", border_width=0, height=36, font=("Arial", 14))
search_entry.pack(side="left", fill="x", expand=True, padx=(5, 0))

if search_icon:
    ctk.CTkLabel(search_bg, text="", image=search_icon).pack(side="right", padx=10)


bg_container = ctk.CTkFrame(container, fg_color=BG_CARD, corner_radius=15)
bg_container.pack(fill="both", expand=True, padx=10, pady=(5, 10))


def switch_tab(tab_name):
    if tab_name == "military":
        tab_military.configure(fg_color=TAB_ACTIVE, text_color="white")
        tab_dependent.configure(fg_color=BG_CARD, text_color="white")
        dependent_body.pack_forget()
        military_body.pack(fill="both", expand=True, padx=15, pady=(0, 10))
    else:
        tab_dependent.configure(fg_color=TAB_ACTIVE, text_color="white")
        tab_military.configure(fg_color=BG_CARD, text_color="white")
        military_body.pack_forget()
        dependent_body.pack(fill="both", expand=True, padx=15, pady=(0, 10))


tabs_row = ctk.CTkFrame(bg_container, fg_color=BG_CARD, height=45)
tabs_row.pack(fill="x", padx=15, pady=(15, 10)) 
tabs_row.pack_propagate(False)

tabs_left = ctk.CTkFrame(tabs_row, fg_color=BG_CARD)
tabs_left.pack(side="left", fill="y")

tab_military = ctk.CTkButton(
    tabs_left, text="MILITARY PERSONNEL ID", fg_color="white", text_color="black", hover_color="#a3d9a5",
    font=("Arial", 14, "bold"), corner_radius=5, width=300, command=lambda: switch_tab("military")
)
tab_military.pack(side="left", fill="y", padx=(0, 10))

tab_dependent = ctk.CTkButton(
    tabs_left, text="DEPENDENT ID", fg_color=BG_CARD, text_color="#a3d9a5", hover_color=BG_PANEL,
    font=("Arial", 14, "bold"), corner_radius=5, width=300, command=lambda: switch_tab("dependent")
)
tab_dependent.pack(side="left", fill="y")

time_box = ctk.CTkFrame(tabs_row, fg_color=BG_PANEL, corner_radius=5, width=300)
time_box.pack(side="right", fill="y")
time_box.pack_propagate(False)

datetime_label = ctk.CTkLabel(time_box, font=("Arial", 15, "bold"), text_color="white")
datetime_label.pack(expand=True)


def update_time():
    now = datetime.now()
    datetime_label.configure(text=now.strftime("%b-%d-%Y : %I:%M:%S %p"))
    app.after(1000, update_time)

update_time()


try: trash_icon = ctk.CTkImage(Image.open(r"assets\trash_icon.png"), size=(15, 15))
except Exception: trash_icon = None

try: send_icon = ctk.CTkImage(Image.open(r"assets\send_icon.png"), size=(18, 18))
except Exception: send_icon = None


def create_checkbox_box(parent, title, options, single_select=False):
    box = ctk.CTkFrame(parent, fg_color=BG_PANEL, corner_radius=8)
    box.pack(fill="x", pady=(0, 8))
    
    ctk.CTkLabel(box, text=title, font=("Arial", 14, "bold"), text_color="white").pack(anchor="w", padx=15, pady=(8, 4))
    
    checkboxes = []
    
    def on_check(checked_cb):
        if single_select and checked_cb.get() == 1:
            for cb in checkboxes:
                if cb != checked_cb:
                    cb.deselect()
                    
    for i, opt in enumerate(options):
        cb = ctk.CTkCheckBox(
            box, text=opt, font=("Arial", 12), text_color="white", 
            checkbox_width=18, checkbox_height=18, corner_radius=0, 
            border_width=2, fg_color="white", border_color="white", 
            checkmark_color="black"
        )
        cb.configure(command=lambda current_cb=cb: on_check(current_cb))
        
        bottom_pad = 12 if i == len(options) - 1 else 4
        cb.pack(anchor="w", padx=15, pady=(4, bottom_pad))
        checkboxes.append(cb)

def create_reset_btn(parent):
    btn = ctk.CTkButton(
        parent, 
        text=" Reset", 
        image=trash_icon, 
        compound="left", 
        fg_color="#b91c1c", 
        hover_color="#991b1b", 
        width=100, 
        height=32, 
        font=("Arial", 13, "bold"),
        corner_radius=5
    )
    btn.pack(side="right")
    return btn


def add_shared_footer(parent_panel):
    footer_frame = ctk.CTkFrame(parent_panel, fg_color=BG_PANEL, corner_radius=10, height=60)
    footer_frame.pack(side="bottom", fill="x")
    footer_frame.pack_propagate(False)

    center_container = ctk.CTkFrame(footer_frame, fg_color=BG_PANEL)
    center_container.place(relx=0.5, rely=0.5, anchor="center")

    if rtu_logo: ctk.CTkLabel(center_container, image=rtu_logo, text="").pack(side="left", padx=4)
    if ics_logo: ctk.CTkLabel(center_container, image=ics_logo, text="").pack(side="left", padx=4)

    footer_text = (
        "@2026 All Rights Reserved.\n"
        "This system was developed in cooperation\n"
        "with the students of the Institute of Computer\n"
        "Studies, Rizal Technological University (RTU)."
    )
    
    ctk.CTkLabel(
        center_container, text=footer_text, font=("Arial", 8), 
        text_color="#cccccc", justify="left"
    ).pack(side="left", padx=(8, 0))


military_body = ctk.CTkFrame(bg_container, fg_color=BG_CARD)
military_body.pack(fill="both", expand=True, padx=15, pady=(0, 10))

left_panel_mil = ctk.CTkFrame(military_body, fg_color=BG_PANEL, corner_radius=10)
left_panel_mil.pack(side="left", fill="both", expand=True, padx=(0, 10))

form_header_mil = ctk.CTkFrame(left_panel_mil, fg_color=BG_PANEL)
form_header_mil.pack(fill="x", padx=25, pady=(20, 15))
ctk.CTkLabel(form_header_mil, text="Query Form", font=("Arial", 26, "bold"), text_color="white").pack(side="left")

create_reset_btn(form_header_mil)

fields_frame_mil = ctk.CTkFrame(left_panel_mil, fg_color=BG_PANEL)
fields_frame_mil.pack(fill="both", expand=True, padx=25)

ctk.CTkLabel(fields_frame_mil, text="Rank, Name and Serial Number", font=("Arial", 14), text_color="white").pack(anchor="w", pady=(10, 5))
ctk.CTkComboBox(
    fields_frame_mil, 
    values=["CPT MARIANETA Z EMIA O-151219 (AGS) PA"], 
    fg_color="white", 
    text_color="black", 
    button_color="white",             
    button_hover_color="white",       
    border_width=0,                   
    dropdown_fg_color="white",        
    dropdown_text_color="black",      
    dropdown_hover_color="#e5e5e5",   
    height=35
).pack(fill="x", pady=(0, 15))

ctk.CTkLabel(fields_frame_mil, text="Unit", font=("Arial", 14), text_color="white").pack(anchor="w", pady=(5, 5))
ctk.CTkEntry(fields_frame_mil, fg_color="white", text_color="black", height=35, border_width=0).pack(fill="x", pady=(0, 15))

ctk.CTkLabel(fields_frame_mil, text="Contact Number (if Applicable)", font=("Arial", 14), text_color="white").pack(anchor="w", pady=(5, 5))
ctk.CTkEntry(fields_frame_mil, fg_color="white", text_color="black", height=35, border_width=0).pack(fill="x", pady=(0, 15))

ctk.CTkButton(left_panel_mil, text="Add Data", image=send_icon, compound="left", fg_color=BTN_GREEN, hover_color="#15803d", width=140, height=38, font=("Arial", 14, "bold")).pack(pady=(0, 30))

right_panel_mil = ctk.CTkFrame(military_body, fg_color=BG_CARD, width=340)
right_panel_mil.pack(side="right", fill="y")
right_panel_mil.pack_propagate(False)

add_shared_footer(right_panel_mil)

mil_checkbox_container = ctk.CTkFrame(right_panel_mil, fg_color=BG_CARD)
mil_checkbox_container.pack(side="top", fill="both", expand=True)

create_checkbox_box(mil_checkbox_container, "Applicant Type", ["Appearance", "Non-Appearance"], single_select=True)
create_checkbox_box(mil_checkbox_container, "ID Type", ["New ID", "Renewal of ID"], single_select=True)
create_checkbox_box(mil_checkbox_container, "Request Type", ["With Request of Dependent ID", "Without Request of Dependent ID"], single_select=True)


dependent_body = ctk.CTkFrame(bg_container, fg_color=BG_CARD)

left_panel_dep = ctk.CTkFrame(dependent_body, fg_color=BG_PANEL, corner_radius=10)
left_panel_dep.pack(side="left", fill="both", expand=True, padx=(0, 10))

form_header_dep = ctk.CTkFrame(left_panel_dep, fg_color=BG_PANEL)
form_header_dep.pack(fill="x", padx=25, pady=(20, 15))
ctk.CTkLabel(form_header_dep, text="Query Form", font=("Arial", 26, "bold"), text_color="white").pack(side="left")

create_reset_btn(form_header_dep)

fields_frame_dep = ctk.CTkFrame(left_panel_dep, fg_color=BG_PANEL)
fields_frame_dep.pack(fill="both", expand=True, padx=25)

ctk.CTkLabel(fields_frame_dep, text="Military Personnel Rank, Name and Serial Number", font=("Arial", 14), text_color="white").pack(anchor="w", pady=(0, 5))
ctk.CTkComboBox(
    fields_frame_dep, 
    values=["CPT MARIANETA Z EMIA O-151219 (AGS) PA"], 
    fg_color="white", 
    text_color="black", 
    button_color="white",             
    button_hover_color="white",       
    border_width=0,                   
    dropdown_fg_color="white",        
    dropdown_text_color="black",      
    dropdown_hover_color="#e5e5e5",   
    height=35
).pack(fill="x", pady=(0, 8))

ctk.CTkLabel(fields_frame_dep, text="Unit", font=("Arial", 14), text_color="white").pack(anchor="w", pady=(5, 5))
ctk.CTkEntry(fields_frame_dep, fg_color="white", text_color="black", height=35, border_width=0).pack(fill="x", pady=(0, 8))

ctk.CTkLabel(fields_frame_dep, text="Dependent First Name", font=("Arial", 14), text_color="white").pack(anchor="w", pady=(5, 5))
ctk.CTkEntry(fields_frame_dep, fg_color="white", text_color="black", height=35, border_width=0).pack(fill="x", pady=(0, 8))

ctk.CTkLabel(fields_frame_dep, text="Contact Number of Military Personnel (if applicable)", font=("Arial", 14), text_color="white").pack(anchor="w", pady=(5, 5))
ctk.CTkEntry(fields_frame_dep, fg_color="white", text_color="black", height=35, border_width=0).pack(fill="x", pady=(0, 8))

ctk.CTkButton(left_panel_dep, text="Add Data", image=send_icon, compound="left", fg_color=BTN_GREEN, hover_color="#15803d", width=140, height=38, font=("Arial", 14, "bold")).pack(pady=(0, 20))


right_panel_dep = ctk.CTkFrame(dependent_body, fg_color=BG_CARD, width=340)
right_panel_dep.pack(side="right", fill="y")
right_panel_dep.pack_propagate(False)

add_shared_footer(right_panel_dep)

dep_checkbox_container = ctk.CTkFrame(right_panel_dep, fg_color=BG_CARD)
dep_checkbox_container.pack(side="top", fill="both", expand=True)

create_checkbox_box(dep_checkbox_container, "ID Type", ["New ID", "Renewal of ID"], single_select=True)
create_checkbox_box(dep_checkbox_container, "Request Type", ["With Request of Military ID", "Without Request of Military ID"], single_select=True)


app.mainloop()