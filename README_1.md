# Virtual Typer

A desktop tool that types out any block of text one keystroke at a time, the way a person would. It's built for forms, remote desktop sessions, and virtual machine consoles where pasting doesn't work.

I first built it in AutoHotkey, then rewrote it in Python with a stop key, a countdown, and a more natural typing rhythm.

![Virtual Typer window](screenshot.png)

## Features

- Paste any text into the window and type it out into another app
- Slow-to-fast speed slider (200 ms down to 1 ms per character)
- Optional human-like rhythm that varies each keystroke by up to 40%
- 5-second countdown to click into the target field
- Press **Esc** at any time to stop
- Handles new lines, tabs, and special characters (`! + ^ # { }`)
- Typing runs on a background thread, so the window never freezes

## Setup

Requires Python 3.9 or newer.

```bash
pip install -r requirements.txt
python virtual_typer.py
```

On macOS, give your terminal Accessibility permission (System Settings > Privacy & Security > Accessibility) so it can send key presses.

## How to use

1. Paste your text into the box.
2. Set the typing speed.
3. Click **Start Typing**, then click into the field you want to type into.
4. Wait for the countdown. Press **Esc** to stop early.

## How it works

- **GUI:** built with Tkinter, Python's standard GUI library
- **Keystrokes:** `pynput` sends real key events to whichever window has focus
- **Threading:** the typing loop runs on its own thread, and status updates go back to the GUI through `root.after()`, because Tkinter isn't thread-safe
- **Stopping:** a global keyboard listener watches for Esc and sets a `threading.Event` that the typing loop checks before every key

## What changed from the AutoHotkey version

| AutoHotkey version | Python version |
| --- | --- |
| No way to stop once typing starts | Esc key or Stop button |
| Symbols like `!` and `+` were sent as hotkeys (Alt, Shift) | Every character is typed exactly as written |
| Fixed delay between keys | Optional human-like timing variation |
| Window froze while typing | Typing runs in the background with a progress counter |
| Windows only | Windows, macOS, and Linux |

The original script is in [`original/virtual_typer.ahk`](original/virtual_typer.ahk).
