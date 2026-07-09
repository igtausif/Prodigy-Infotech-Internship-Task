import argparse
import datetime
import os


LOG_FILE = "keystroke_log.txt"


#Core logging logic (shared by GUI and CLI)


def log_key(key_repr: str, log_path: str = LOG_FILE):
    """Append a single key event to the log file with a timestamp."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {key_repr}\n")


# Command-line mode (reads whole lines from stdin, logs each character)

def run_cli():
    print("Typing Logger (CLI mode)")
    print(f"Logging to: {os.path.abspath(LOG_FILE)}")
    print("Type text and press Enter. Type 'exit' to quit.\n")

    while True:
        line = input("> ")
        if line.strip().lower() == "exit":
            log_key("[SESSION ENDED]")
            print(f"Session ended. Log saved to {LOG_FILE}")
            break
        for ch in line:
            log_key(repr(ch))
        log_key("[ENTER]")


#GUI (Tkinter) — logs only keys typed into this app's own text box

def run_gui():
    import tkinter as tk

    class TypingLoggerApp:
        def _init_(self, root):
            self.root = root
            self.root.title("Simple Typing Logger (Own-Window Only)")
            self.root.geometry("560x480")
            self.root.configure(bg="#1b2340")
            self.root.resizable(False, False)

            self.logging_enabled = False
            self.log_path = os.path.abspath(LOG_FILE)

            self._build_ui()

        def _build_ui(self):
            title = tk.Label(
                self.root, text="Simple Typing Logger",
                font=("Segoe UI", 18, "bold"), fg="white", bg="#1b2340"
            )
            title.pack(pady=(20, 5))

            notice = tk.Label(
                self.root,
                text="Only keys typed in the box below are logged \u2014\n"
                     "this app cannot see keystrokes in other windows.",
                font=("Segoe UI", 9), fg="#9fb3ff", bg="#1b2340", justify="center"
            )
            notice.pack(pady=(0, 15))

            self.status_label = tk.Label(
                self.root, text="\u25cf Logging: OFF", font=("Segoe UI", 11, "bold"),
                fg="#ff6b6b", bg="#1b2340"
            )
            self.status_label.pack(pady=(0, 10))

            self.text_box = tk.Text(
                self.root, width=55, height=10, font=("Segoe UI", 11),
                bg="#2a3466", fg="white", insertbackground="white", relief="flat"
            )
            self.text_box.pack(padx=20, pady=5)
            self.text_box.bind("<Key>", self._on_key)

            btn_frame = tk.Frame(self.root, bg="#1b2340")
            btn_frame.pack(pady=15)

            self.toggle_btn = tk.Button(
                btn_frame, text="Start Logging", width=16, command=self.toggle_logging,
                bg="#2ecc71", fg="#1b2340", relief="flat", font=("Segoe UI", 10, "bold")
            )
            self.toggle_btn.grid(row=0, column=0, padx=6)

            open_log_btn = tk.Button(
                btn_frame, text="Open Log Folder", width=16, command=self.open_log_folder,
                bg="#3d59ff", fg="white", relief="flat", font=("Segoe UI", 10)
            )
            open_log_btn.grid(row=0, column=1, padx=6)

            clear_btn = tk.Button(
                btn_frame, text="Clear Log File", width=14, command=self.clear_log,
                bg="#3a4680", fg="white", relief="flat", font=("Segoe UI", 10)
            )
            clear_btn.grid(row=0, column=2, padx=6)

            self.path_label = tk.Label(
                self.root, text=f"Log file: {self.log_path}",
                font=("Segoe UI", 8), fg="#6b7bb3", bg="#1b2340", wraplength=500
            )
            self.path_label.pack(pady=(10, 0))

        def toggle_logging(self):
            self.logging_enabled = not self.logging_enabled
            if self.logging_enabled:
                self.status_label.config(text="\u25cf Logging: ON", fg="#2ecc71")
                self.toggle_btn.config(text="Stop Logging", bg="#e74c3c", fg="white")
                log_key("[LOGGING STARTED]", self.log_path)
            else:
                self.status_label.config(text="\u25cf Logging: OFF", fg="#ff6b6b")
                self.toggle_btn.config(text="Start Logging", bg="#2ecc71", fg="#1b2340")
                log_key("[LOGGING STOPPED]", self.log_path)

        def _on_key(self, event):
            if not self.logging_enabled:
                return
            # Represent special keys (Enter, Backspace, etc.) by name,
            # printable characters by the character itself.
            key_repr = event.char if event.char and event.char.isprintable() else f"[{event.keysym}]"
            log_key(key_repr, self.log_path)

        def open_log_folder(self):
            folder = os.path.dirname(self.log_path)
            try:
                os.startfile(folder)  # Windows
            except AttributeError:
                import subprocess
                subprocess.Popen(["xdg-open", folder])

        def clear_log(self):
            open(self.log_path, "w").close()
            self.status_label.config(text="\u25cf Log file cleared", fg="#f1c40f")
            self.root.after(1500, lambda: self.status_label.config(
                text="\u25cf Logging: ON" if self.logging_enabled else "\u25cf Logging: OFF",
                fg="#2ecc71" if self.logging_enabled else "#ff6b6b"
            ))

    root = tk.Tk()
    TypingLoggerApp(root)
    root.mainloop()


def main():
    parser = argparse.ArgumentParser(description="Simple Typing Logger (own-window only)")
    parser.add_argument("--cli", action="store_true", help="Run in command-line mode")
    args = parser.parse_args()

    if args.cli:
        run_cli()
    else:
        run_gui()


if __name__ == "_main_":
    main()