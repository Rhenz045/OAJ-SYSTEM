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

# COLORS
BG_MAIN = "#107c14"
BG_PANEL = "#03340f"
BG_CARD = "#0b5d0e"
GREEN_BORDER = "#1ea21e"
BTN_GREEN = "#16a34a"

# WINDOW
app = ctk.CTk()
app.title("RECORDS MONITORING SYSTEM | LOBBY")
app.geometry("1000x750")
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

# --- Logout function ---


def logout():
    # Close the current window
    app.destroy()

    # Build the path to login.py
    login_path = os.path.join(os.getcwd(), "login.py")

    # Run login.py using the same Python executable
    subprocess.Popen([sys.executable, login_path])


logout_btn = ctk.CTkButton(user_frame, text="Logout", width=70, command=logout)
logout_btn.pack(side="left")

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
top_section.pack(fill="x", padx=10, pady=10)

# LEFT (LOGOS + TEXT) - simplified, no container
logo_frame = ctk.CTkFrame(top_section, fg_color="transparent")
logo_frame.pack(side="left", padx=10, pady=(10, 2))

# load logos from asset folder
try:
    hkp_image = ctk.CTkImage(Image.open(r"assets\hkp_logo.png"), size=(50, 50))
except Exception:
    hkp_image = None
try:
    ooa_image = ctk.CTkImage(Image.open(r"assets\ooa_logo.png"), size=(50, 50))
except Exception:
    ooa_image = None

if hkp_image:
    ctk.CTkLabel(logo_frame, image=hkp_image,
                 text="").pack(side="left", padx=5)
else:
    ctk.CTkLabel(logo_frame, text="HKP").pack(side="left", padx=5)

if ooa_image:
    ctk.CTkLabel(logo_frame, image=ooa_image,
                 text="").pack(side="left", padx=5)
else:
    ctk.CTkLabel(logo_frame, text="OOA").pack(side="left", padx=5)

office_text = ctk.CTkLabel(
    top_section,
    text="OFFICE OF THE ADJUTANT, PHILIPPINE ARMY\nFort Andres Bonifacio, Taguig City",
    font=("Arial", 17, "bold"),
    justify="left"
)
office_text.pack(side="left", padx=10, pady=(10, 2), expand=True, fill="x")

# ===========================
# RIGHT (LIVE SEARCH PANEL)
# ===========================
search_panel = ctk.CTkFrame(
    top_section, fg_color=BG_CARD, width=450, height=70)
search_panel.pack(side="right", padx=(30, 0), pady=(5, 2))
search_panel.pack_propagate(False)

ctk.CTkLabel(search_panel, text="Live Search", font=("Arial", 13, "bold")).pack(
    anchor="w", padx=10, pady=(5, 0))

search_entry = ctk.CTkEntry(
    search_panel,
    placeholder_text="Serial Number",
    fg_color="white",
    text_color="black",
    border_color=GREEN_BORDER
)
search_entry.pack(fill="x", padx=10, pady=5)

# ----------------------------
# LIVE SEARCH POPUP CLASS
# ----------------------------


class LiveSearchPopup(ctk.CTkToplevel):
    STATUS_COLORS = ["#28a745", "#ffc107", "#dc3545"]  # green, yellow, red

    def __init__(self, master, search_keyword=""):
        super().__init__(master)
        self.title("Live Search Results")
        self.geometry("700x300")
        self.resizable(False, False)
        self.configure(fg_color=BG_CARD)

        # Columns
        columns = ("date", "serial", "name", "purpose", "status")
        self.tree = ttk.Treeview(
            self, columns=columns, show="headings", height=12)
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        # Headings
        self.tree.heading("date", text="Date Received")
        self.tree.heading("serial", text="Serial Number")
        self.tree.heading("name", text="Name")
        self.tree.heading("purpose", text="Purpose")
        self.tree.heading("status", text="Status")

        # Column widths
        self.tree.column("date", width=120, anchor="center")
        self.tree.column("serial", width=120, anchor="center")
        self.tree.column("name", width=150, anchor="w")
        self.tree.column("purpose", width=150, anchor="w")
        self.tree.column("status", width=80, anchor="center")

        # Sample data (replace with your DB query)
        sample_data = [
            ("2026-03-07", "SN001", "John Doe", "Request", 0),
            ("2026-03-06", "SN002", "Jane Smith", "Inquiry", 1),
            ("2026-03-05", "SN003", "Alice Cruz", "Maintenance", 2),
            ("2026-03-04", "SN004", "Bob Santos", "Request", 0),
        ]

        # Filter by Serial Number
        keyword = search_keyword.lower().strip()
        filtered_data = [
            row for row in sample_data if keyword in row[1].lower() or keyword == ""]

        for row in filtered_data:
            self.tree.insert("", "end", values=row)

        # Style
        self.style = ttk.Style(self)
        self.style.configure("Treeview", rowheight=25)

        # Draw colored squares in Status column
        self.tree.bind("<Expose>", self.paint_status)

    def paint_status(self, event=None):
        for item in self.tree.get_children():
            row_values = self.tree.item(item, "values")
            status_index = int(row_values[4])
            color = self.STATUS_COLORS[status_index % len(self.STATUS_COLORS)]
            bbox = self.tree.bbox(item, column=4)
            if bbox:
                x, y, width, height = bbox
                canvas = tk.Canvas(self.tree, width=width,
                                   height=height, highlightthickness=0, bg="")
                canvas.place(x=x, y=y)
                canvas.create_rectangle(
                    5, 5, width-5, height-5, fill=color, outline="black")


# ----------------------------
# EVENT HANDLERS TO OPEN POPUP
# ----------------------------
def open_live_search(event=None):
    LiveSearchPopup(app, search_entry.get())


# Bind ENTER key to search_entry
search_entry.bind("<Return>", open_live_search)

# Bind LEFT CLICK on the whole search panel
search_panel.bind("<Button-1>", open_live_search)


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
# STATUS ROW
# =====================================================
status_row = ctk.CTkFrame(bg_container, fg_color="transparent")
# reduce vertical padding to bring request form closer
status_row.pack(fill="x", padx=10, pady=(10, 5))


def status_box(name):
    box = ctk.CTkFrame(status_row, fg_color=BG_PANEL, width=80, height=70)
    box.pack(side="left", padx=4)
    box.pack_propagate(False)
    ctk.CTkLabel(box, text=name, font=("Arial", 13, "bold")).pack()
    ctk.CTkEntry(box, width=60, fg_color="white",
                 text_color="black").pack(pady=3)


status_box("SoS")
status_box("MLR")
status_box("CCR")
status_box("Auth")

# Applicant Status
status_applicant = ctk.CTkFrame(
    status_row, fg_color=BG_PANEL, width=345, height=70)
status_applicant.pack(side="left", padx=3)
status_applicant.pack_propagate(False)

ctk.CTkLabel(
    status_applicant,
    text="Applicant Status",
    font=("Arial", 13, "bold")
).pack(anchor="w", padx=10, pady=2)

applicant_status_var = tk.StringVar(value="Active")

for c in ["Active", "Ex", "Late", "Late-Ex"]:
    rb = ctk.CTkRadioButton(
        status_applicant,
        text=c,
        variable=applicant_status_var,
        value=c,
        radiobutton_width=14,
        radiobutton_height=14,
        width=4
    )
    rb.pack(side="left", padx=15, pady=0)

# TIME
time_box = ctk.CTkFrame(status_row, fg_color=BG_PANEL, width=240, height=70)
time_box.pack(side="right", padx=2)
time_box.pack_propagate(False)

# single label for date and time
datetime_label = ctk.CTkLabel(time_box, font=("Arial", 13, "bold"))
datetime_label.pack(expand=True)


def update_time():
    now = datetime.now()
    datetime_text = now.strftime(
        "%b-%d-%Y  %I:%M:%S %p")  # Mar-09-2026 09:41:12 PM
    datetime_label.configure(text=datetime_text)
    app.after(1000, update_time)


update_time()

# =====================================================
# BODY
# =====================================================
body = ctk.CTkFrame(bg_container, fg_color="transparent")
body.pack(fill="both", expand=True, padx=15, pady=(5, 15))

# LEFT SIDE (REQUEST FORM)
left = ctk.CTkFrame(body, fg_color=BG_PANEL, width=550)
left.pack(side="left", fill="y", expand=False, padx=(0, 10))
left.pack_propagate(False)

# =====================================================
# REQUEST FORM
# =====================================================
header_left = ctk.CTkFrame(left, fg_color="transparent")
header_left.pack(fill="x", padx=(13.2, 13.2), pady=(25, 15))

ctk.CTkLabel(
    header_left,
    text="REQUEST FORM",
    font=("Arial", 25, "bold")
).pack(side="left", padx=15)

# load icons for buttons
try:
    trash_icon = ctk.CTkImage(Image.open(
        r"assets\trash_icon.png"), size=(15, 15))
except Exception:
    trash_icon = None

reset_btn = ctk.CTkButton(
    header_left,
    text="Reset",
    image=trash_icon,
    compound="left",
    fg_color="#ae0000",
    width=80
)
reset_btn.pack(side="right", padx=15)


# --- FORM ---
form = ctk.CTkFrame(left, fg_color=BG_PANEL)
form.pack(fill="both", expand=True, padx=30)

# --- FIELDS FRAME (expands to take vertical space above the button) ---
fields_frame = ctk.CTkFrame(form, fg_color=BG_PANEL)
fields_frame.pack(fill="both", expand=True, pady=(0, 0))

ctk.CTkLabel(fields_frame, text="Rank").pack(anchor="w", pady=(5, 2))
rank = ctk.CTkComboBox(fields_frame, values=["PFC", "CPL", "SGT", "SSG", "MSG"],
                       fg_color="white", text_color="black", button_color="white")
rank.pack(fill="x", pady=(0, 5))

ctk.CTkLabel(fields_frame, text="Last Name").pack(anchor="w", pady=(5, 2))
lname = ctk.CTkEntry(fields_frame, fg_color="white", text_color="black")
lname.pack(fill="x", pady=(0, 5))

ctk.CTkLabel(fields_frame, text="Serial Number").pack(anchor="w", pady=(5, 2))
serial = ctk.CTkEntry(fields_frame, fg_color="white", text_color="black")
serial.pack(fill="x", pady=(0, 5))

ctk.CTkLabel(fields_frame, text="Unit").pack(anchor="w", pady=(5, 2))
unit = ctk.CTkEntry(fields_frame, fg_color="white", text_color="black")
unit.pack(fill="x", pady=(0, 5))

# --- BUTTON FRAME (sticks to bottom, does NOT expand vertically) ---
button_frame = ctk.CTkFrame(form, fg_color="transparent")
button_frame.pack(side="bottom", fill="x", pady=(10, 0))

try:
    send_icon = ctk.CTkImage(Image.open(
        r"assets\send_icon.png"), size=(20, 20))
except Exception:
    send_icon = None

send_btn = ctk.CTkButton(
    button_frame,
    text="SEND REQUEST",
    image=send_icon,
    compound="left",
    fg_color=BTN_GREEN,
    height=40,
    width=180   # smaller width
)

send_btn.pack(pady=(0, 40))

# =====================================================
# RIGHT PANEL
# =====================================================
# make right panel wider so footer and checkboxes aren't clipped
right = ctk.CTkFrame(body, fg_color="transparent", width=360)
right.pack(side="right", fill="y")
right.pack_propagate(False)

# REQUEST TYPE
req_type = ctk.CTkFrame(right, fg_color=BG_PANEL)
req_type.pack(fill="x", pady=1)

ctk.CTkLabel(req_type, text="Request Type", font=("Arial", 13, "bold")).pack(
    anchor="w", padx=10, pady=5)

request_type_var = tk.StringVar(value="With Request")

ctk.CTkRadioButton(req_type, text="With Request", variable=request_type_var, value="With Request", radiobutton_width=20,
                   radiobutton_height=20).pack(side="left", padx=10)
ctk.CTkRadioButton(req_type, text="Without Request", variable=request_type_var, value="Without Request", radiobutton_width=20,
                   radiobutton_height=20).pack(side="left", padx=10)

# PURPOSE
purpose = ctk.CTkScrollableFrame(right, fg_color=BG_PANEL)
purpose.pack(fill="both", expand=True, pady=5)

ctk.CTkLabel(
    purpose,
    text="PURPOSE",
    font=("Arial", 14, "bold")
).pack(pady=5)

purpose_search_entry = ctk.CTkEntry(
    purpose,
    placeholder_text="Search",
    fg_color="white",
    text_color="black"
)
purpose_search_entry.pack(fill="x", padx=10, pady=5)

# search handler for purpose checkboxes


def purpose_search(event=None):
    keyword = purpose_search_entry.get().strip().lower()
    if not keyword:
        return
    # iterate through checkboxes in the scrollable frame
    for child in purpose.winfo_children():
        if isinstance(child, ctk.CTkCheckBox):
            text = child.cget("text").lower()
            if keyword in text:
                # scroll canvas so that the widget is visible near top
                canvas = purpose._parent_canvas
                try:
                    all_bbox = canvas.bbox("all")
                    if all_bbox:
                        total_height = all_bbox[3]
                        y = child.winfo_y()
                        if total_height > 0:
                            canvas.yview_moveto(y / total_height)
                except Exception:
                    pass
                child.focus_set()
                break


purpose_search_entry.bind("<Return>", purpose_search)

items = [
    "Promotion",
    "ETAD/SOT",
    "Re-enlist/Re-instate",
    "Schooling (Local and Abroad)",
    "Confirmation of Rank",
    "Longevity Pay",
    "Local/Abroad Leave",
    "TOR to PVAO",
    "UN Deployment",
    "LSA",
    "GHQ",
    "Claims",
    "Clearance",
    "Military Personnel with /n Pending Case",
    "Reference",
    "RSBS Claims for /n Discharged MP",
    "PVAO Old Age Pension",
    "CUL",
    "Financial Institution Claims",
    "Tracing Discharged Personnel"

]

for i in items:
    ctk.CTkCheckBox(purpose, text=i, checkbox_width=20,
                    checkbox_height=20).pack(anchor="w", padx=10)

# FOOTER
footer = ctk.CTkFrame(right, fg_color=BG_PANEL)
footer.pack(fill="x", pady=2)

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
    text="  ©2026 All Rights Reserved.\n"
         "  This system was developed in cooperation with the students of \n"
         "  the Institute of Computer Studies, Rizal \n"
         "  Technological University (RTU).",
    justify="left",
    font=("Arial", 6),
    wraplength=250
).pack(pady=15)

app.mainloop()