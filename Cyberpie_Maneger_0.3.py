import tkinter as tk
import psutil
import platform

# --- GLOBAL SETTINGS ---
current_theme = "dark"

def get_colors():
    if current_theme == "dark":
        return {"bg": "#1e1e1e", "fg": "#00FF00", "text": "#00FFFF", "sidebar": "#2d2d2d", "btn": "#3e3e3e"}
    return {"bg": "#f0f0f0", "fg": "#000000", "text": "#0000FF", "sidebar": "#dddddd", "btn": "#cccccc"}

# --- APP MANAGEMENT ---

def kill_app(app_name):
    """Terminates process and refreshes the list."""
    for proc in psutil.process_iter():
        try:
            if proc.name().lower() == app_name.lower():
                proc.terminate()
                # Brief pause to let the OS register the close
                root.after(200, show_dashboard) 
                return
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

def format_name(raw_name):
    """Converts 'chrome.exe' to 'CHROME' for easier reading."""
    return raw_name.replace(".exe", "").replace(".EXE", "").upper()

# --- NAVIGATION & PAGES ---

def clear_main_area():
    for widget in main_area.winfo_children():
        widget.destroy()

def show_dashboard(search_query=""):
    clear_main_area()
    c = get_colors()

    # 1. Search Bar Section
    search_frame = tk.Frame(main_area, bg=c["bg"])
    search_frame.pack(fill="x", padx=20, pady=10)
    
    tk.Label(search_frame, text="SEARCH APP:", fg=c["fg"], bg=c["bg"], font=("Courier", 10, "bold")).pack(side="left")
    
    search_var = tk.StringVar()
    search_var.set(search_query)
    search_entry = tk.Entry(search_frame, textvariable=search_var, bg=c["sidebar"], fg="white", insertbackground="white", relief="flat")
    search_entry.pack(side="left", padx=10, fill="x", expand=True)
    search_entry.focus_set()
    
    # Trigger search on every key release
    search_entry.bind("<KeyRelease>", lambda e: show_dashboard(search_var.get()))

    # 2. App List Section
    list_canvas = tk.Canvas(main_area, bg=c["bg"], highlightthickness=0)
    list_canvas.pack(expand=True, fill="both", padx=20)

    count = 0
    search_query = search_query.lower()

    for process in psutil.process_iter(['name']):
        try:
            raw_name = process.info['name']
            friendly_name = format_name(raw_name)
            
            # Filter logic: if search is empty, show top 12. If typing, show matches.
            if search_query in friendly_name.lower():
                row = tk.Frame(list_canvas, bg=c["bg"])
                row.pack(fill="x", pady=2)
                
                tk.Label(row, text=f" ➤ {friendly_name}", fg=c["text"], bg=c["bg"], font=("Courier", 11)).pack(side="left")
                
                tk.Button(row, text="TERMINATE", command=lambda n=raw_name: kill_app(n), 
                          bg="#FF4444", fg="white", font=("Arial", 8, "bold"), relief="flat", padx=5).pack(side="right")
                
                count += 1
                if count >= 12 and not search_query: # Limit list if not searching
                    break
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

def show_cpu_usage():
    clear_main_area()
    c = get_colors()
    global stats_text
    stats_text = tk.Text(main_area, bg=c["bg"], fg=c["fg"], font=("Courier", 25, "bold"), relief="flat", pady=100)
    stats_text.tag_configure("center", justify='center')
    stats_text.pack(expand=True, fill="both")
    update_stats()

def update_stats():
    if 'stats_text' not in globals() or not stats_text.winfo_exists(): return 
    cpu, ram = psutil.cpu_percent(), psutil.virtual_memory().percent
    stats_text.config(state="normal")
    stats_text.delete("1.0", "end")
    stats_text.insert("1.0", f"CPU: {cpu}%\n\nRAM: {ram}%", "center")
    stats_text.config(state="disabled")
    root.after(1000, update_stats)

def show_settings():
    clear_main_area()
    c = get_colors()
    tk.Button(main_area, text="TOGGLE THEME", command=toggle_theme, bg=c["btn"], fg="white", font=("Arial", 12, "bold"), pady=10).pack(pady=50)

def toggle_theme():
    global current_theme
    current_theme = "light" if current_theme == "dark" else "dark"
    c = get_colors()
    root.configure(bg=c["bg"])
    sidebar.configure(bg=c["sidebar"])
    logo_label.configure(bg=c["sidebar"], fg=c["fg"])
    show_dashboard()

# --- MAIN WINDOW ---
root = tk.Tk()
root.title("CYBERPIE_OS")
root.geometry("850x550")
root.configure(bg="#1e1e1e")

sidebar = tk.Frame(root, bg="#2d2d2d", width=200)
sidebar.pack(side="left", fill="y")

logo_label = tk.Label(sidebar, text="CYBERPIE", fg="#00FF00", bg="#2d2d2d", font=("Courier", 18, "bold"))
logo_label.pack(pady=30)

btn_style = {"fg": "white", "bg": "#3e3e3e", "font": ("Arial", 10, "bold"), "width": 18, "relief": "flat", "pady": 10}
tk.Button(sidebar, text="DASHBOARD", command=lambda: show_dashboard(), **btn_style).pack(pady=5)
tk.Button(sidebar, text="PCU USAGE", command=show_cpu_usage, **btn_style).pack(pady=5)
tk.Button(sidebar, text="SETTINGS", command=show_settings, **btn_style).pack(pady=5)

main_area = tk.Frame(root, bg="#1e1e1e")
main_area.pack(side="right", expand=True, fill="both")

show_dashboard()
root.mainloop()