import tkinter as tk
import pystray
from PIL import Image, ImageDraw
import threading
import json
import os
import uuid
import random
import ctypes

# Configuration
DATA_FILE = "sticky_notes_data.json"
FONT_FILE = "TheSimpleLife.otf"
FONT_NAME = "The Simple Life"
FONT_SIZE = 14
DEFAULT_SIZE = 500
COLORS = ["#FFF475", "#CBF0F8", "#CCFF90", "#FDCFE8", "#D7AEFB", "#FBBC04", "#E8EAED"]

def set_dpi_awareness():
    """Attempts to set DPI awareness for Windows."""
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

def load_custom_font(font_path):
    """Loads a custom font into the private font collection."""
    if not os.path.exists(font_path):
        return False
    try:
        # 0x10 is FR_PRIVATE
        ctypes.windll.gdi32.AddFontResourceExW(font_path, 0x10, 0)
        return True
    except Exception:
        return False

class StickyNote:
    def __init__(self, app_manager, note_id, note_data):
        self.manager = app_manager
        self.id = note_id
        
        self.bg_color = note_data.get('color', random.choice(COLORS))
        self.text_content = note_data.get('text', "")
        geometry = note_data.get('geometry', f"{DEFAULT_SIZE}x{DEFAULT_SIZE}+100+100")

        # Window Setup
        self.window = tk.Toplevel()
        self.window.geometry(geometry)
        self.window.overrideredirect(True)
        self.window.attributes("-topmost", True)
        self.window.configure(bg=self.bg_color)

        self._offsetx = 0
        self._offsety = 0

        # Title Bar (Drag Area)
        self.title_bar = tk.Frame(self.window, bg=self.bg_color, cursor="hand2", height=30)
        self.title_bar.pack(side="top", fill="x")
        self.title_bar.pack_propagate(False)

        self.title_bar.bind("<Button-1>", self.start_move)
        self.title_bar.bind("<B1-Motion>", self.do_move)
        self.title_bar.bind("<ButtonRelease-1>", self.stop_move)

        # Close Button
        self.close_btn = tk.Label(
            self.title_bar, text="✕", bg=self.bg_color, fg="#555555",
            font=("Arial", 14, "bold"), cursor="arrow"
        )
        self.close_btn.pack(side="right", padx=10, pady=5)
        self.close_btn.bind("<Button-1>", lambda e: self.delete_note())
        self.close_btn.bind("<Enter>", lambda e: self.close_btn.config(fg="red"))
        self.close_btn.bind("<Leave>", lambda e: self.close_btn.config(fg="#555555"))

        # Text Area
        self.text_area = tk.Text(
            self.window, bg=self.bg_color, fg="#202124", font=(FONT_NAME, FONT_SIZE),
            relief="flat", highlightthickness=0, selectbackground="#000000",
            selectforeground="#ffffff", wrap="word", spacing1=5, spacing2=2
        )
        self.text_area.pack(expand=True, fill="both", padx=20, pady=(0, 20))
        self.text_area.insert("1.0", self.text_content)
        self.text_area.bind("<KeyRelease>", self.save_state)

    def start_move(self, event):
        self._offsetx = event.x
        self._offsety = event.y

    def do_move(self, event):
        x = self.window.winfo_x() + event.x - self._offsetx
        y = self.window.winfo_y() + event.y - self._offsety
        self.window.geometry(f"+{x}+{y}")

    def stop_move(self, event):
        self.save_state()

    def save_state(self, event=None):
        if not self.window.winfo_exists(): return
        data = {
            "text": self.text_area.get("1.0", "end-1c"),
            "color": self.bg_color,
            "geometry": self.window.geometry()
        }
        self.manager.update_note_data(self.id, data)

    def delete_note(self):
        self.manager.delete_note_data(self.id)
        self.window.destroy()

class AppManager:
    def __init__(self):
        self.notes_data = {}
        
        set_dpi_awareness()
        
        font_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), FONT_FILE)
        load_custom_font(font_path)
        
        self.load_data()
        
        self.root = tk.Tk()
        self.root.withdraw()

        self.spawn_existing_notes()

        # Run tray icon in a separate thread to avoid blocking Tkinter
        threading.Thread(target=self.setup_tray_icon, daemon=True).start()

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r') as f:
                    self.notes_data = json.load(f)
            except Exception:
                self.notes_data = {}

    def save_data(self):
        with open(DATA_FILE, 'w') as f:
            json.dump(self.notes_data, f, indent=4)

    def update_note_data(self, note_id, data):
        self.notes_data[note_id] = data
        self.save_data()

    def delete_note_data(self, note_id):
        if note_id in self.notes_data:
            del self.notes_data[note_id]
            self.save_data()

    def spawn_existing_notes(self):
        for note_id, data in self.notes_data.items():
            StickyNote(self, note_id, data)

    def create_new_note(self):
        note_id = str(uuid.uuid4())
        new_data = {
            "text": "",
            "color": random.choice(COLORS),
            "geometry": f"{DEFAULT_SIZE}x{DEFAULT_SIZE}+100+100"
        }
        self.notes_data[note_id] = new_data
        # Use root.after to ensure thread safety with Tkinter
        self.root.after(0, lambda: StickyNote(self, note_id, new_data))

    def create_tray_icon_image(self):
        image = Image.new('RGB', (64, 64), color=(255, 244, 117))
        d = ImageDraw.Draw(image)
        d.rectangle([10, 10, 54, 54], outline="#D1C447", width=2)
        return image

    def exit_app(self, icon, item):
        icon.stop()
        self.root.quit()

    def setup_tray_icon(self):
        menu = pystray.Menu(
            pystray.MenuItem('New Note', lambda icon, item: self.create_new_note()),
            pystray.MenuItem('Exit', self.exit_app)
        )
        icon = pystray.Icon("StickyNotes", self.create_tray_icon_image(), "Sticky Notes", menu)
        icon.run()

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    AppManager().run()