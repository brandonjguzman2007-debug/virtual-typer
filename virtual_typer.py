"""
Virtual Typer
-------------
Types out any block of text one keystroke at a time, like a person typing.
Useful for fields and remote sessions where pasting doesn't work.

Python rewrite of my original AutoHotkey script.

How it works:
  1. Paste text into the box and pick a typing speed.
  2. Click "Start Typing", then click into the field you want to type into.
  3. After a countdown, the script presses each key for you.
  4. Press Esc at any time to stop.
"""

import random
import threading
import time
import tkinter as tk
from tkinter import messagebox

from pynput import keyboard

# ---------- Settings ----------
COUNTDOWN_SECONDS = 5          # time to click into the target window
DEFAULT_SPEED_MS = 50          # delay between keystrokes
BG = "#20232a"                 # dark background (same as the AHK version)
FG = "white"
FONT = ("Segoe UI", 10)


class VirtualTyper:
    def __init__(self, root):
        self.root = root
        self.kb = keyboard.Controller()          # sends fake key presses
        self.stop_event = threading.Event()      # set this to stop typing
        self.typing = False

        self.build_gui()

        # Listen for Esc in the background so the user can stop typing
        # even while another window has focus.
        self.listener = keyboard.Listener(on_press=self.on_key_press)
        self.listener.daemon = True
        self.listener.start()

    # ---------- GUI ----------
    def build_gui(self):
        self.root.title("Virtual Typer")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)
        pad = {"padx": 12, "pady": 4, "anchor": "w"}

        tk.Label(self.root, text="Paste your text below:", bg=BG, fg=FG, font=FONT).pack(**pad)

        self.text_box = tk.Text(self.root, width=60, height=12, wrap="word", font=FONT)
        self.text_box.pack(padx=12, pady=4)

        tk.Label(self.root, text="Typing speed (delay in ms per character):", bg=BG, fg=FG, font=FONT).pack(**pad)

        # Slider row: "Slow" on the left, "Fast" on the right.
        # The range runs 200 -> 1 so dragging right means a shorter delay = faster typing.
        speed_row = tk.Frame(self.root, bg=BG)
        speed_row.pack(**pad)
        tk.Label(speed_row, text="Slow", bg=BG, fg=FG, font=FONT).pack(side="left", padx=(0, 6))
        self.speed = tk.Scale(speed_row, from_=200, to=1, orient="horizontal", length=300,
                              bg=BG, fg=FG, highlightthickness=0, font=FONT)
        self.speed.set(DEFAULT_SPEED_MS)
        self.speed.pack(side="left")
        tk.Label(speed_row, text="Fast", bg=BG, fg=FG, font=FONT).pack(side="left", padx=(6, 0))

        # Random variation makes the rhythm look more like real typing
        self.humanize = tk.BooleanVar(value=True)
        tk.Checkbutton(self.root, text="Human-like rhythm (vary speed slightly)", variable=self.humanize,
                       bg=BG, fg=FG, selectcolor=BG, activebackground=BG, activeforeground=FG,
                       font=FONT).pack(**pad)

        buttons = tk.Frame(self.root, bg=BG)
        buttons.pack(padx=12, pady=8, anchor="w")
        self.start_btn = tk.Button(buttons, text="Start Typing", width=12, command=self.start)
        self.start_btn.pack(side="left", padx=(0, 8))
        tk.Button(buttons, text="Stop (Esc)", width=12, command=self.stop).pack(side="left", padx=(0, 8))
        tk.Button(buttons, text="Exit", width=12, command=self.root.destroy).pack(side="left")

        self.status = tk.Label(self.root, text="Ready", bg=BG, fg="#9aa5b1", font=FONT)
        self.status.pack(padx=12, pady=(0, 10), anchor="w")

    def set_status(self, msg):
        # Tkinter isn't thread-safe, so the typing thread asks the main thread to update the label
        self.root.after(0, lambda: self.status.config(text=msg))

    # ---------- Controls ----------
    def start(self):
        text = self.text_box.get("1.0", "end-1c")   # end-1c drops the trailing newline Tk adds
        if not text:
            messagebox.showwarning("Error", "Please paste some text first!")
            return
        if self.typing:
            return

        self.stop_event.clear()
        self.typing = True
        self.start_btn.config(state="disabled")
        # Run typing on a separate thread so the window doesn't freeze
        threading.Thread(target=self.type_text,
                         args=(text, self.speed.get(), self.humanize.get()),
                         daemon=True).start()

    def stop(self):
        self.stop_event.set()

    def on_key_press(self, key):
        if key == keyboard.Key.esc and self.typing:
            self.stop()

    # ---------- Typing ----------
    def type_text(self, text, speed_ms, humanize):
        try:
            # Countdown: gives you time to click into the target field
            for s in range(COUNTDOWN_SECONDS, 0, -1):
                if self.stop_event.is_set():
                    return
                self.set_status(f"Click into your target field... starting in {s}")
                time.sleep(1)

            total = len(text)
            for i, char in enumerate(text, start=1):
                if self.stop_event.is_set():
                    self.set_status(f"Stopped at {i - 1}/{total} characters")
                    return

                if char == "\n":
                    self.kb.tap(keyboard.Key.enter)
                elif char == "\t":
                    self.kb.tap(keyboard.Key.tab)
                else:
                    self.kb.type(char)   # handles symbols like ! + ^ # { } safely

                delay = speed_ms / 1000
                if humanize:
                    delay *= random.uniform(0.6, 1.4)   # +/- 40% variation
                time.sleep(delay)

                if i % 20 == 0:
                    self.set_status(f"Typing... {i}/{total}")

            self.set_status(f"Done! Typed {total} characters")
        finally:
            self.typing = False
            self.root.after(0, lambda: self.start_btn.config(state="normal"))


if __name__ == "__main__":
    root = tk.Tk()
    VirtualTyper(root)
    root.mainloop()
