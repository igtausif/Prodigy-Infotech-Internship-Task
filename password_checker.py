import argparse
import re
import sys

# Core password-strength logic (shared by both GUI and CLI)


def check_password(password: str) -> dict:
    """
    Evaluate a password against 5 criteria and return a report dict:
        {
            "length_ok": bool,
            "has_upper": bool,
            "has_lower": bool,
            "has_digit": bool,
            "has_special": bool,
            "score": int (0-5),
            "rating": str,
            "feedback": list[str]
        }
    """
    length_ok = len(password) >= 8
    has_upper = bool(re.search(r"[A-Z]", password))
    has_lower = bool(re.search(r"[a-z]", password))
    has_digit = bool(re.search(r"[0-9]", password))
    has_special = bool(re.search(r"[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>/?`~]", password))

    score = sum([length_ok, has_upper, has_lower, has_digit, has_special])

    ratings = {
        0: "Very Weak",
        1: "Very Weak",
        2: "Weak",
        3: "Moderate",
        4: "Strong",
        5: "Very Strong",
    }
    rating = ratings[score]

    feedback = []
    if not length_ok:
        feedback.append("Use at least 8 characters.")
    if not has_upper:
        feedback.append("Add at least one uppercase letter (A-Z).")
    if not has_lower:
        feedback.append("Add at least one lowercase letter (a-z).")
    if not has_digit:
        feedback.append("Add at least one number (0-9).")
    if not has_special:
        feedback.append("Add at least one special character (e.g. !@#$%).")
    if not feedback:
        feedback.append("Great! This password meets all recommended criteria.")

    return {
        "length_ok": length_ok,
        "has_upper": has_upper,
        "has_lower": has_lower,
        "has_digit": has_digit,
        "has_special": has_special,
        "score": score,
        "rating": rating,
        "feedback": feedback,
    }



#Command-line interface


def run_cli(password: str):
    report = check_password(password)

    print(f"\nPassword: {'*' * len(password)}")
    print(f"Strength: {report['rating']}  ({report['score']}/5 criteria met)\n")

    checklist = [
        ("Length >= 8 characters", report["length_ok"]),
        ("Contains uppercase letter", report["has_upper"]),
        ("Contains lowercase letter", report["has_lower"]),
        ("Contains number", report["has_digit"]),
        ("Contains special character", report["has_special"]),
    ]
    for label, passed in checklist:
        mark = "[x]" if passed else "[ ]"
        print(f"  {mark} {label}")

    print("\nFeedback:")
    for line in report["feedback"]:
        print(f"  - {line}")
    print()


#GUI (Tkinter)


def run_gui():
    import tkinter as tk
    from tkinter import ttk

    class PasswordCheckerApp:
        def _init_(self, root):
            self.root = root
            self.root.title("Password Complexity Checker")
            self.root.geometry("560x560")
            self.root.configure(bg="#1b2340")
            self.root.resizable(False, False)

            self.show_password = tk.BooleanVar(value=False)

            self._build_ui()

        def _build_ui(self):
            title = tk.Label(
                self.root, text="Password Complexity Checker",
                font=("Segoe UI", 18, "bold"), fg="white", bg="#1b2340"
            )
            title.pack(pady=(25, 5))

            subtitle = tk.Label(
                self.root, text="Type a password below to see live strength feedback.",
                font=("Segoe UI", 10), fg="#9fb3ff", bg="#1b2340"
            )
            subtitle.pack(pady=(0, 20))

            # --- Password entry ---
            entry_frame = tk.Frame(self.root, bg="#1b2340")
            entry_frame.pack()

            self.entry = tk.Entry(
                entry_frame, width=30, font=("Segoe UI", 13), show="\u2022",
                relief="flat", justify="center"
            )
            self.entry.pack(side="left", ipady=6, padx=(0, 8))
            self.entry.bind("<KeyRelease>", lambda e: self.update_check())

            show_chk = tk.Checkbutton(
                entry_frame, text="Show", variable=self.show_password,
                command=self.toggle_visibility, bg="#1b2340", fg="white",
                selectcolor="#2a3466", font=("Segoe UI", 9)
            )
            show_chk.pack(side="left")

            # --- Strength meter ---
            self.meter_canvas = tk.Canvas(
                self.root, width=440, height=18, bg="#2a3466",
                highlightthickness=0
            )
            self.meter_canvas.pack(pady=(20, 5))
            self.meter_bar = self.meter_canvas.create_rectangle(
                0, 0, 0, 18, fill="#e74c3c", width=0
            )

            self.rating_label = tk.Label(
                self.root, text="Strength: -", font=("Segoe UI", 13, "bold"),
                fg="white", bg="#1b2340"
            )
            self.rating_label.pack(pady=(5, 15))

            # --- Checklist ---
            checklist_frame = tk.Frame(self.root, bg="#1b2340")
            checklist_frame.pack(pady=5)

            self.check_labels = {}
            criteria = [
                ("length_ok", "At least 8 characters"),
                ("has_upper", "Contains an uppercase letter (A-Z)"),
                ("has_lower", "Contains a lowercase letter (a-z)"),
                ("has_digit", "Contains a number (0-9)"),
                ("has_special", "Contains a special character (!@#$...)"),
            ]
            for key, label in criteria:
                row = tk.Label(
                    checklist_frame, text=f"\u2717  {label}", anchor="w",
                    font=("Segoe UI", 10), fg="#ff6b6b", bg="#1b2340", width=42
                )
                row.pack(anchor="w", pady=2)
                self.check_labels[key] = row

            # --- Feedback ---
            self.feedback_label = tk.Label(
                self.root, text="", wraplength=460, justify="left",
                font=("Segoe UI", 9, "italic"), fg="#9fb3ff", bg="#1b2340"
            )
            self.feedback_label.pack(pady=(20, 0), padx=20)

        def toggle_visibility(self):
            self.entry.config(show="" if self.show_password.get() else "\u2022")

        def update_check(self):
            password = self.entry.get()
            report = check_password(password)

            # Update checklist marks
            for key, row in self.check_labels.items():
                passed = report[key]
                text = row.cget("text").split("  ", 1)[1]
                if passed:
                    row.config(text=f"\u2713  {text}", fg="#2ecc71")
                else:
                    row.config(text=f"\u2717  {text}", fg="#ff6b6b")

            #Update strength meter bar

            colors = {
                "Very Weak": "#e74c3c",
                "Weak": "#e67e22",
                "Moderate": "#f1c40f",
                "Strong": "#2ecc71",
                "Very Strong": "#27ae60",
            }
            width_per_point = 440 / 5
            bar_width = report["score"] * width_per_point if password else 0
            self.meter_canvas.coords(self.meter_bar, 0, 0, bar_width, 18)
            self.meter_canvas.itemconfig(self.meter_bar, fill=colors[report["rating"]])

            self.rating_label.config(
                text=f"Strength: {report['rating']}" if password else "Strength: -"
            )

            self.feedback_label.config(
                text="\n".join(f"\u2022 {line}" for line in report["feedback"]) if password else ""
            )

    root = tk.Tk()
    PasswordCheckerApp(root)
    root.mainloop()

# Entry point


def main():
    parser = argparse.ArgumentParser(description="Password Complexity Checker")
    parser.add_argument("--cli", metavar="PASSWORD", help="Check a password from the command line")
    args = parser.parse_args()

    if args.cli is not None:
        run_cli(args.cli)
    else:
        run_gui()


if __name__ == "_main_":
    main()