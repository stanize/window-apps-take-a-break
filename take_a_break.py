import tkinter as tk
from tkinter import messagebox
import threading, time, json, os
from plyer import notification
import pystray
from PIL import Image, ImageDraw

CONFIG_FILE = "takeabreak.json"
running = False
tray_icon = None

# ---------------- Settings ----------------
def load_interval():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as f:
            return json.load(f).get("interval", 30)
    return 30

def save_interval(interval):
    with open(CONFIG_FILE, "w") as f:
        json.dump({"interval": interval}, f)

# ---------------- Reminder Logic ----------------
def remind(interval):
    global running
    while running:
        time.sleep(interval * 60)
        if running:
            notification.notify(
                title="Take a Break ☕",
                message="Stand up, stretch, and relax for a minute.",
                timeout=10
            )

def start_reminder():
    global running
    if not running:
        try:
            interval = int(entry.get())
            if interval < 1:
                raise ValueError
            save_interval(interval)
            running = True
            status.config(text=f"Running every {interval} min", fg="green")
            threading.Thread(target=remind, args=(interval,), daemon=True).start()
        except ValueError:
            messagebox.showerror("Error", "Enter a valid number of minutes.")
    else:
        messagebox.showinfo("Already running", "Reminder already active!")

def stop_reminder():
    global running
    running = False
    status.config(text="Stopped", fg="red")

# ---------------- Tray Icon ----------------
def create_image():
    image = Image.new('RGB', (64, 64), color='white')
    draw = ImageDraw.Draw(image)
    draw.rectangle((10, 10, 54, 54), fill='#3B82F6')  # nice blue square
    draw.text((20, 20), "☕", fill="white")
    return image

def on_quit(icon, item):
    icon.stop()
    os._exit(0)

def show_window(icon, item):
    root.deiconify()

def start_from_tray(icon, item):
    start_reminder()

def stop_from_tray(icon, item):
    stop_reminder()

def setup_tray():
    global tray_icon
    image = create_image()
    menu = pystray.Menu(
        pystray.MenuItem('Show', show_window),
        pystray.MenuItem('Start', start_from_tray),
        pystray.MenuItem('Stop', stop_from_tray),
        pystray.MenuItem('Quit', on_quit)
    )
    tray_icon = pystray.Icon("TakeABreak", image, "Take a Break", menu)
    threading.Thread(target=tray_icon.run, daemon=True).start()

def hide_window():
    root.withdraw()
    if not tray_icon:
        setup_tray()

# ---------------- UI ----------------
root = tk.Tk()
root.title("Take a Break")
root.geometry("280x170")
root.resizable(False, False)

tk.Label(root, text="Remind me every (minutes):").pack(pady=10)
entry = tk.Entry(root, justify="center", width=10)
entry.insert(0, str(load_interval()))
entry.pack()

tk.Button(root, text="Start", width=10, command=start_reminder).pack(pady=5)
tk.Button(root, text="Stop", width=10, command=stop_reminder).pack(pady=5)
status = tk.Label(root, text="Stopped", fg="red")
status.pack(pady=5)

root.protocol("WM_DELETE_WINDOW", hide_window)
setup_tray()
root.mainloop()
