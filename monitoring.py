import customtkinter as ctk
from PIL import Image
import tkinter as tk
from datetime import datetime
import tkinter.font as tkFont
import os
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

# COLORS
BG_MAIN = "#107c14"
BG_PANEL = "#03340f"
BG_CARD = "#0b5d0e"
GREEN_BORDER = "#1ea21e"
BTN_GREEN = "#16a34a"

# WINDOW
app = ctk.CTk()
app.title("RECORDS MONITORING SYSTEM")
app.geometry("1200x950")
app.resizable(False, False)
app.configure(fg_color=BG_MAIN)

# =====================================================
# HEADER BAR
# =====================================================
header = ctk.CTkFrame(app, fg_color=BG_PANEL, height=50)
header.pack(fill="x", padx=10, pady=10)
header.pack_propagate(False)

# --- Title ---
title = ctk.CTkLabel(
    header,
    text="RECORDS MONITORING SYSTEM",
    font=("Arial", 20, "bold")
)
title.pack(side="left", padx=15)

# --- User Section Frame ---
user_frame = ctk.CTkFrame(header, fg_color=BG_PANEL)
user_frame.pack(side="right", padx=15)

# Username label
username_label = ctk.CTkLabel(
    user_frame, text="Anonymous na Baka", font=("Arial", 16))
username_label.pack(side="left", padx=(0, 10))

# Profile icon
profile_path = os.path.join("assets", "profile_icon.png")
profile_image = ctk.CTkImage(
    light_image=Image.open(profile_path),
    dark_image=Image.open(profile_path),
    size=(30, 30)
)
profile_icon = ctk.CTkLabel(user_frame, image=profile_image, text="")
profile_icon.pack(side="left", padx=(0, 10))

# =====================================================
# MAIN PANEL (BG_PANEL)
# =====================================================
container = ctk.CTkFrame(
    app,
    fg_color=BG_PANEL,
    corner_radius=10
)
container.pack(fill="both", expand=True, padx=10, pady=(0, 10))

# =====================================================
# OFFICE + SEARCH ROW
# =====================================================
top_section = ctk.CTkFrame(container, fg_color=BG_PANEL)
top_section.pack(fill="x", padx=(5, 10), pady=10)

# LEFT (LOGOS + TEXT) - simplified, no container
logo_frame = ctk.CTkFrame(top_section, fg_color="transparent")
logo_frame.pack(side="left", padx=0, pady=(10, 2))

# load logos from asset folder
try:
    hkp_image = ctk.CTkImage(Image.open(r"assets\hkp_logo.png"), size=(70, 70))
except Exception:
    hkp_image = None
try:
    ooa_image = ctk.CTkImage(Image.open(r"assets\ooa_logo.png"), size=(70, 70))
except Exception:
    ooa_image = None

if hkp_image:
    ctk.CTkLabel(logo_frame, image=hkp_image, text="").pack(side="left", padx=5)
else:
    ctk.CTkLabel(logo_frame, text="HKP").pack(side="left", padx=5)

if ooa_image:
    ctk.CTkLabel(logo_frame, image=ooa_image, text="").pack(side="left", padx=5)
else:
    ctk.CTkLabel(logo_frame, text="OOA").pack(side="left", padx=5)

# TEXT FRAME (next to logos) to hold two labels
office_frame = ctk.CTkFrame(top_section, fg_color="transparent")
office_frame.pack(side="left", padx=5, pady=(10, 2), expand=True, fill="x")

# Office title (big, bold)
office_title = ctk.CTkLabel(
    office_frame,
    text="OFFICE OF THE ADJUTANT, PHILIPPINE ARMY\nFort Andres Bonifacio, Taguig City",
    font=("Arial", 20, "bold"),
    justify="left"
)
office_title.pack(anchor="w", pady=0)


# RIGHT (LIVE SEARCH)
search_panel = ctk.CTkFrame(
    top_section, fg_color=BG_CARD, width=450, height=80)
search_panel.pack(side="right", padx=(30, 0), pady=(5, 2))

search_panel.pack_propagate(False)

ctk.CTkLabel(search_panel, text="Live Search", font=("Arial", 20, "bold")).pack(
    anchor="w", padx=10, pady=(7, 0))

search_entry = ctk.CTkEntry(
    search_panel,
    placeholder_text="Serial Number",
    fg_color="white",
    text_color="black",
    border_color=GREEN_BORDER
)
search_entry.pack(fill="x", padx=10, pady=5)

# =====================================================
# BACKGROUND CONTAINER (Single Card)
# =====================================================
bg_container = ctk.CTkFrame(
    container,
    fg_color=BG_CARD,       # single container color
    corner_radius=15
)
bg_container.pack(fill="both", expand=True, padx=10, pady=(5, 10))

# =====================================================
# MAIN MENU ROW
# =====================================================
main_menu = ctk.CTkFrame(bg_container, fg_color="transparent")
main_menu.pack(fill="x", padx=10, pady=(15, 5))

# Main menu Frame
status_applicant = ctk.CTkFrame(
    main_menu, fg_color=BG_PANEL, width=755, height=60)
status_applicant.pack(side="left", padx=3)
status_applicant.pack_propagate(False)

ctk.CTkLabel(
    status_applicant,
    text="MAIN MENU",
    font=("Arial", 25, "bold")
).pack(anchor="w", padx=10, pady=20)

# ======================================================
# Add Request Button
# ======================================================
add_request_btn = ctk.CTkButton(
    main_menu,
    text="+ Add Request",
    fg_color="#90EE90",   # light green similar to your screenshot
    text_color="black",
    width=180,
    height=59.5,
    corner_radius=8,
    cursor="hand2",
    font=("Arial", 15, "bold")
)
add_request_btn.pack(side="left", padx=(3, 5))

# TIME 
time_box = ctk.CTkFrame(main_menu, fg_color=BG_PANEL, width=290, height=60)
time_box.pack(side="right", padx=2)
time_box.pack_propagate(False)

# separate labels for date and time
date_label = ctk.CTkLabel(time_box, font=("Arial", 13, "bold"))
date_label.pack(side="left", padx=(16, 0), pady=5)
separator = ctk.CTkLabel(time_box, text="|")
separator.pack(side="left", padx=5)
time_label = ctk.CTkLabel(time_box, font=("Arial", 13))
time_label.pack(side="left", padx=(0, 5), pady=5)


def update_time():
    now = datetime.now()
    date_text = now.strftime("%b-%d-%Y")        # e.g., Mar-07-2026
    time_text = now.strftime("%H:%M:%S")  # 24-hour format, e.g., 21:41:12

    # Append "H" instead of AM/PM
    time_text += " H"
    
    date_label.configure(text=date_text)
    time_label.configure(text=time_text)
    app.after(1000, update_time)

update_time()
import customtkinter as ctk
from tkinter import ttk

# =====================================================
# BODY
# =====================================================
body = ctk.CTkFrame(bg_container, fg_color="transparent")
body.pack(fill="both", expand=True, padx=15, pady=(10, 15))

# MAIN FORM FRAME
form_frame = ctk.CTkFrame(body, fg_color=BG_PANEL)
form_frame.pack(fill="both", expand=True)
form_frame.pack_propagate(False)

# ================================
# Scrollable Table Container
# ================================
table_container = ctk.CTkFrame(form_frame, fg_color=BG_PANEL)
table_container.pack(fill="both", expand=True, padx=10, pady=10)

# =====================================================
# TREEVIEW STYLE
# =====================================================
style = ttk.Style()
style.theme_use("default")

style.configure(
    "Custom.Treeview.Heading",
    background="#FFD966",
    foreground="black",
    relief="raised",
    font=("Arial", 12, "bold"),
    padding=(10, 10)   # (horizontal, vertical)
)

style.configure(
    "Custom.Treeview.Heading",
    background="#FFD966",
    foreground="black",
    relief="raised",
    font=("Arial", 12, "bold")
)

style.map(
    "Custom.Treeview",
    background=[('selected', '#3399FF')],
    foreground=[('selected', 'white')]
)

# =====================================================
# TABLE COLUMNS
# =====================================================
columns = [
    "SOS", "MLR", "CCR", "AUTHENTICATION", "DATE RECEIVED",
    "LAST NAME", "SERIAL NUMBER", "UNIT", "PREPARED BY", "PURPOSE",
    "DRAFTER", "CHECKER", "B.NCO", "PROOF READER", "C.RECORDS IN", "C.RECORDS OUT", "APA IN", "APA OUT",
    "CONTROL NUMBER", "CLAIMED BY", "DATE CLAIMED"
]

# =====================================================
# CREATE TREEVIEW
# =====================================================
tree = ttk.Treeview(
    table_container,
    columns=columns,
    show="headings",
    style="Custom.Treeview"
)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, anchor="center", width=120)

# =====================================================
# SCROLLBARS
# =====================================================
vsb = ctk.CTkScrollbar(
    table_container,
    orientation="vertical",
    fg_color="transparent",
    button_color="#3A3A3A",
    width=8,
    corner_radius=5
)

hsb = ctk.CTkScrollbar(
    table_container,
    orientation="horizontal",
    fg_color="transparent",
    button_color="#3A3A3A",
    width=8,
    corner_radius=5
)

tree.configure(
    yscrollcommand=vsb.set,
    xscrollcommand=hsb.set
)

vsb.configure(command=tree.yview)
hsb.configure(command=tree.xview)

# GRID LAYOUT
tree.grid(row=0, column=0, sticky="nsew")
vsb.grid(row=0, column=1, sticky="ns", padx=(2, 0))
hsb.grid(row=1, column=0, sticky="ew", pady=(0, 2))

table_container.grid_rowconfigure(0, weight=1)
table_container.grid_columnconfigure(0, weight=1)

# =====================================================
# AUTO COLUMN SIZE BASED ON CONTENT
# =====================================================
def auto_size_columns():
    font = tkFont.Font()

    for col in columns:
        max_width = font.measure(col)

        for item in tree.get_children():
            value = tree.set(item, col)
            width = font.measure(str(value))
            if width > max_width:
                max_width = width

        tree.column(col, width=max_width + 40)


# =====================================================
# SAMPLE DATA
# =====================================================
sample_data = [
    ("1","1","0","0","2026-01-01","O3 EMIA","O-151912","ARMOR","PVT MIQUE","GHQ LOAN/ETAD",
     "3/9/2026","3/9/2026","3/9/2025","3/9/2026","3/9/2026","3/10/2026","3/9/2026","3/9/2026","2603-10-34510",
     "CPT EMIA","3/10/2026"),
]

for row in sample_data:
    tree.insert("", "end", values=row)

    style.configure(
    "Custom.Treeview",
    background="white",
    foreground="black",
    rowheight=50,
    fieldbackground="white",
    bordercolor="black",
    borderwidth=1,
    font=("Arial", 10)  # <-- change font size here
)

# Auto size columns after inserting data
auto_size_columns()

# =====================================================
# AUTO HIDE SCROLLBARS
# =====================================================
def update_scrollbars():
    if tree.get_children():
        last_item = tree.get_children()[-1]
        bbox = tree.bbox(last_item)
        if bbox and bbox[3] > tree.winfo_height():
            vsb.grid()
        else:
            vsb.grid_remove()

    total_width = sum(tree.column(col, width=None) for col in columns)

    if total_width > tree.winfo_width():
        hsb.grid()
    else:
        hsb.grid_remove()

def on_update(event=None):
    update_scrollbars()

table_container.bind("<Configure>", on_update)
tree.bind("<Configure>", on_update)

# =====================================================
# FOOTER
# =====================================================
footer = ctk.CTkFrame(bg_container, fg_color=BG_PANEL, height=60)




footer.pack(fill="x", padx=15, pady=(0, 15))
# logos on left side of footer
logo_frame_footer = ctk.CTkFrame(footer, fg_color=BG_PANEL)
logo_frame_footer.pack(side="left", padx=5)
try:
    rtu_img = ctk.CTkImage(Image.open(r"assets\rtu_logo.png"), size=(30, 30))
except Exception:
    rtu_img = None
try:
    ics_img = ctk.CTkImage(Image.open(r"assets\ics_logo.png"), size=(30, 30))
except Exception:
    ics_img = None

if rtu_img:
    ctk.CTkLabel(logo_frame_footer, image=rtu_img,
                 text="").pack(side="left", padx=2)
else:
    ctk.CTkLabel(logo_frame_footer, text="RTU").pack(side="left", padx=2)
if ics_img:
    ctk.CTkLabel(logo_frame_footer, image=ics_img,
                 text="").pack(side="left", padx=2)
else:
    ctk.CTkLabel(logo_frame_footer, text="ICS").pack(
        side="left", padx=2, pady=1)

ctk.CTkLabel(
    footer,
text = (
    "© 2026 Records Monitoring System Developed by the students of the Institute of Computer Studies, Rizal Technological University: Frinz Euan Esguerra, Jayvette Cater, Danlie Dox Finez, Kurt Brian Garrovillas, \n"
    "Marvin Luis Alfonso Guevarra, and Rhenz Stephen Respondo | For the Office of the Adjutant, Philippine Army."
),
    justify="left",
    font=("Arial", 10),
    wraplength=1000
).pack(side="left", pady=15)

app.mainloop()
