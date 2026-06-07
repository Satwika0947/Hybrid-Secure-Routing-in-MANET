# -*- coding: utf-8 -*-
# desktop_app.py — Tkinter launcher for the Streamlit app

import tkinter as tk
from tkinter import ttk
import subprocess
import webbrowser
import threading
import time
import os
import sys

STREAMLIT_URL = "http://localhost:8501"

def launch_streamlit():
    """Start the Streamlit server in the background, then open the browser."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    app_path   = os.path.join(script_dir, "app.py")

    subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", app_path,
         "--server.headless", "true"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        cwd=script_dir,
    )
    time.sleep(3)                          # wait for server to start
    webbrowser.open(STREAMLIT_URL)
    status_var.set("✅ App running at " + STREAMLIT_URL)
    run_btn.config(state="disabled", text="Running…")


def on_run():
    status_var.set("⏳ Starting Streamlit server…")
    threading.Thread(target=launch_streamlit, daemon=True).start()


# ── Window ────────────────────────────────────────────────────────────────────
root = tk.Tk()
root.title("Hybrid Secure Routing in MANET")
root.geometry("460x280")
root.resizable(False, False)
root.configure(bg="#1a1a2e")

# Icon (optional — skip gracefully if missing)
icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo.ico")
if os.path.exists(icon_path):
    try:
        root.iconbitmap(icon_path)
    except Exception:
        pass

# ── Widgets ───────────────────────────────────────────────────────────────────
tk.Label(
    root,
    text="📡 Hybrid Secure Routing in MANET",
    font=("Segoe UI", 15, "bold"),
    bg="#1a1a2e", fg="#e0e0ff",
).pack(pady=(30, 5))

tk.Label(
    root,
    text="MANET Simulation · GSO Optimisation · Security",
    font=("Segoe UI", 9),
    bg="#1a1a2e", fg="#8888aa",
).pack(pady=(0, 20))

run_btn = tk.Button(
    root,
    text="🚀  Launch Application",
    command=on_run,
    font=("Segoe UI", 11, "bold"),
    bg="#1a73e8", fg="white",
    activebackground="#1558b0",
    activeforeground="white",
    relief="flat",
    padx=20, pady=8,
    cursor="hand2",
)
run_btn.pack()

status_var = tk.StringVar(value="")
tk.Label(
    root,
    textvariable=status_var,
    font=("Segoe UI", 9),
    bg="#1a1a2e", fg="#aaffaa",
    wraplength=400,
).pack(pady=15)

tk.Label(
    root,
    text="Requires: streamlit · matplotlib · pandas",
    font=("Segoe UI", 8),
    bg="#1a1a2e", fg="#555577",
).pack(side="bottom", pady=8)

root.mainloop()
