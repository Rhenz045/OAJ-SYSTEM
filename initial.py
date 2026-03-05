import tkinter as tk
from PIL import Image, ImageTk, ImageEnhance

BG_DEEP_GREEN = "#002204"  
BTN_VIBRANT_GREEN = "#147a16"  
BTN_HOVER_GREEN = "#1a961c"    
TEXT_GREY = "#808080"          

class LoginApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Office of the Adjutant - Philippine Army")
        self.root.geometry("800x600")
        self.root.configure(bg=BG_DEEP_GREEN)
        self.root.minsize(600, 500)

        self.user_text = "Username"
        self.pass_text = "Password"

        self.canvas = tk.Canvas(self.root, bg=BG_DEEP_GREEN, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<Configure>", self.draw_ui)

    def setup_background(self, width, height):
        try:
            img = Image.open("OAJ LOGO.png").convert("RGBA")
            size = int(height * 0.7)
            img = img.resize((size, size), Image.LANCZOS)
            
            alpha = img.split()[3]
            alpha = ImageEnhance.Brightness(alpha).enhance(0.15) 
            img.putalpha(alpha)

            self.bg_photo = ImageTk.PhotoImage(img)
            self.canvas.create_image(width//2, height//2, image=self.bg_photo, anchor="center")
        except Exception as e:
            print(f"Error loading logo: {e}")

    def draw_rounded_rect(self, x1, y1, x2, y2, radius, color):
        points = [x1+radius, y1, x1+radius, y1, x2-radius, y1, x2-radius, y1, x2, y1, x2, y1+radius, x2, y1+radius, x2, y2-radius, x2, y2-radius, x2, y2, x2-radius, y2, x2-radius, y2, x1+radius, y2, x1+radius, y2, x1, y2, x1, y2-radius, x1, y2-radius, x1, y1+radius, x1, y1+radius, x1, y1]
        return self.canvas.create_polygon(points, fill=color, smooth=True)

    def manage_placeholder(self, entry, event_type, default_text, is_password=False):
        current = entry.get()
        if event_type == "in":
            if current == default_text:
                entry.delete(0, tk.END)
                entry.config(fg="black")
                if is_password: entry.config(show="●")
        elif event_type == "out":
            if not current:
                entry.insert(0, default_text)
                entry.config(fg=TEXT_GREY)
                if is_password: entry.config(show="")
        
        if default_text == "Username": self.user_text = entry.get()
        else: self.pass_text = entry.get()

    def draw_ui(self, event=None):
        self.canvas.delete("all")
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        cx, cy = w // 2, h // 2

        self.setup_background(w, h)

        self.draw_rounded_rect(cx-130, cy-60, cx+130, cy-15, 25, "white")
        self.user_entry = tk.Entry(self.root, font=("Arial", 12), width=20, justify='center', fg=TEXT_GREY if self.user_text == "Username" else "black", bd=0, highlightthickness=0)
        self.user_entry.insert(0, self.user_text)
        self.user_entry.bind("<FocusIn>", lambda e: self.manage_placeholder(self.user_entry, "in", "Username"))
        self.user_entry.bind("<FocusOut>", lambda e: self.manage_placeholder(self.user_entry, "out", "Username"))
        self.canvas.create_window(cx, cy-37, window=self.user_entry)

        self.draw_rounded_rect(cx-130, cy+5, cx+130, cy+50, 25, "white")
        is_p_default = self.pass_text == "Password"
        self.pass_entry = tk.Entry(self.root, font=("Arial", 12), width=20, justify='center', 
                                   fg=TEXT_GREY if is_p_default else "black", 
                                   bd=0, highlightthickness=0,
                                   show="" if is_p_default else "●")
        self.pass_entry.insert(0, self.pass_text)
        self.pass_entry.bind("<FocusIn>", lambda e: self.manage_placeholder(self.pass_entry, "in", "Password", True))
        self.pass_entry.bind("<FocusOut>", lambda e: self.manage_placeholder(self.pass_entry, "out", "Password", True))
        self.canvas.create_window(cx, cy+28, window=self.pass_entry)

        self.draw_rounded_rect(cx-130, cy+75, cx+130, cy+125, 25, BTN_VIBRANT_GREEN)
        self.login_btn = tk.Button(
            self.root, text="Login", font=("Arial", 12, "bold"),
            bg=BTN_VIBRANT_GREEN, fg="white", bd=0, activebackground=BTN_HOVER_GREEN,
            activeforeground="white", cursor="hand2"
        )
        self.canvas.create_window(cx, cy+100, window=self.login_btn, width=240, height=40)

if __name__ == "__main__":
    window = tk.Tk()
    app = LoginApp(window)
    window.mainloop()