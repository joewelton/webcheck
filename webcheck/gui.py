"""Simple window for webcheck.py: type a URL/email, press Check, read the results."""

import contextlib
import io
import threading
import tkinter as tk
from tkinter import scrolledtext

from webcheck import breakdown, certificatecheck, checkwebsite, uppercase


def run_checks(url):  # runs every check and returns everything they print as one string
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        print("Uppercase:", uppercase(url))
        breakdown(url)
        print(checkwebsite(url))
        print()
        certificatecheck(url)
    return output.getvalue()


def on_check(event=None):
    url = entry.get().strip()
    if not url:
        return
    check_button.config(state="disabled")
    show(f"Checking {url} ...")

    def worker():  # runs in the background so the window doesn't freeze
        try:
            text = run_checks(url)
        except Exception as e:
            text = f"Something went wrong: {e}"
        window.after(0, lambda: (show(text), check_button.config(state="normal")))

    threading.Thread(target=worker, daemon=True).start()


def show(text):
    results.config(state="normal")
    results.delete("1.0", tk.END)
    results.insert(tk.END, text)
    results.config(state="disabled")


# Colour scheme: 
ORANGE = "#E8711A"
ORANGE_DARK = "#C85A0C"   # button when hovered/pressed
GRAY_BG = "#ECECEC"       # window background
GRAY_PANEL = "#F7F7F7"    # input and results boxes
TEXT = "#333333"          # soft charcoal instead of pure black

# Fonts: Segoe UI for the interface; Cascadia Mono keeps the results columns lined up
UI_FONT = ("Segoe UI", 11)
BUTTON_FONT = ("Segoe UI Semibold", 11)
RESULTS_FONT = ("Cascadia Mono", 10)

window = tk.Tk()
window.title("Web Check")
window.geometry("700x450")
window.configure(bg=GRAY_BG)

top = tk.Frame(window, padx=12, pady=12, bg=GRAY_BG)
top.pack(fill="x")
tk.Label(top, text="URL or email:", font=UI_FONT, bg=GRAY_BG, fg=TEXT).pack(side="left")
entry = tk.Entry(top, font=UI_FONT, bg=GRAY_PANEL, fg=TEXT, relief="flat",
                 highlightthickness=1, highlightbackground="#CFCFCF", highlightcolor=ORANGE,
                 insertbackground=ORANGE)
entry.pack(side="left", fill="x", expand=True, padx=8, ipady=4)
entry.bind("<Return>", on_check)
check_button = tk.Button(top, text="Check", width=10, command=on_check, font=BUTTON_FONT,
                         bg=ORANGE, fg="white", activebackground=ORANGE_DARK, activeforeground="white",
                         disabledforeground="#F6C9A6", relief="flat", bd=0, cursor="hand2")
check_button.pack(side="left", ipady=2)
check_button.bind("<Enter>", lambda _: check_button["state"] == "normal" and check_button.config(bg=ORANGE_DARK))
check_button.bind("<Leave>", lambda _: check_button.config(bg=ORANGE))

results = scrolledtext.ScrolledText(window, font=RESULTS_FONT, state="disabled", padx=10, pady=10,
                                    bg=GRAY_PANEL, fg=TEXT, relief="flat", highlightthickness=1,
                                    highlightbackground="#CFCFCF", selectbackground=ORANGE,
                                    selectforeground="white")
results.pack(fill="both", expand=True, padx=12, pady=(0, 12))

entry.focus()
window.mainloop()
