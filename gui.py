"""Tkinter GUI for Cybersecurity Playground."""

import tkinter as tk
from tkinter import messagebox, scrolledtext
import time

from room1_cipher import (
    caesar_decrypt,
    brute_force,
    check_answer,
    get_random_challenge as get_room1_challenge
)

from room2_phishing import (
    EMAILS_PER_ROUND,
    PASS_MARK,
    check_guess,
    explain,
    format_email,
    generate_email,
    inspect_link
)

from room3_logs import (
    format_failures,
    format_successes,
    generate_log,
    parse_log_lines,
    get_random_challenge as get_room3_challenge
)


# Colours used throughout the window
BG = "#101827"
PANEL = "#1e293b"
INPUT_BG = "#0f172a"
TEXT = "#f8fafc"
MUTED = "#cbd5e1"
ACCENT = "#67e8f9"
GREEN = "#a7f3d0"
BUTTON = "#0891b2"
BUTTON_ACTIVE = "#0e7490"


class CybersecurityPlayground:

    def __init__(self, root):

        self.root = root
        self.root.title("Cybersecurity Playground")
        self.root.geometry("860x720")
        self.root.minsize(760, 660)
        self.root.configure(bg=BG)

        self.player_name = "Player"
        self.start_time = time.time()
        self.timer_running = False

        self.title_label = tk.Label(
            root,
            text="CYBERSECURITY PLAYGROUND",
            font=("Segoe UI", 22, "bold"),
            bg=BG,
            fg=ACCENT
        )
        self.title_label.pack(pady=(18, 4))

        self.timer_label = tk.Label(
            root,
            text="Time: 00:00",
            font=("Segoe UI", 10),
            bg=BG,
            fg=MUTED
        )
        self.timer_label.pack()

        self.content = tk.Frame(
            root,
            bg=PANEL,
            padx=28,
            pady=18
        )

        self.content.pack(
            fill="both",
            expand=True,
            padx=28,
            pady=16
        )

        self.show_welcome()
        self.update_timer()

    # --------------------------------
    # GENERAL GUI FUNCTIONS
    # --------------------------------

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

    def heading(self, title, description):

        tk.Label(
            self.content,
            text=title,
            font=("Segoe UI", 19, "bold"),
            bg=PANEL,
            fg=TEXT
        ).pack(pady=(0, 6))

        tk.Label(
            self.content,
            text=description,
            font=("Segoe UI", 11),
            bg=PANEL,
            fg=MUTED,
            wraplength=680,
            justify="center"
        ).pack(pady=(0, 12))

    def label(self, text, font=("Segoe UI", 11), fg=TEXT, pady=(6, 2)):

        tk.Label(
            self.content,
            text=text,
            font=font,
            bg=PANEL,
            fg=fg,
            wraplength=720
        ).pack(pady=pady)

    def row(self):
        """A frame for placing several widgets side by side."""

        frame = tk.Frame(self.content, bg=PANEL)
        frame.pack(pady=4)

        return frame

    def button(self, text, command, parent=None):
        """Make a button. Inside a row() it goes left to right."""

        widget = tk.Button(
            parent or self.content,
            text=text,
            command=command,
            font=("Segoe UI", 11, "bold"),
            bg=BUTTON,
            fg="white",
            activebackground=BUTTON_ACTIVE,
            activeforeground="white",
            relief="flat",
            padx=16,
            pady=7,
            cursor="hand2"
        )

        if parent:
            widget.pack(side="left", padx=5)
        else:
            widget.pack(pady=6)

        return widget

    def entry(self, width=42):

        field = tk.Entry(
            self.content,
            width=width,
            font=("Consolas", 12),
            bg=INPUT_BG,
            fg=TEXT,
            insertbackground="white",
            relief="flat"
        )

        field.pack(pady=6, ipady=6)

        return field

    def output_box(self, text="", height=7):
        """Create ONE read-only output box. Update it with set_output()."""

        box = scrolledtext.ScrolledText(
            self.content,
            height=height,
            width=76,
            wrap="word",
            font=("Consolas", 10),
            bg=INPUT_BG,
            fg=GREEN,
            relief="flat",
            padx=10,
            pady=8
        )

        box.pack(fill="both", expand=True, pady=8)

        self.set_output(box, text)

        return box

    def set_output(self, box, text):
        """Replace everything in an output box."""

        box.config(state="normal")      # unlock so we can edit
        box.delete("1.0", "end")        # remove the old text
        box.insert("1.0", text)
        box.config(state="disabled")    # lock again so the player can't type

    def append_output(self, box, text):
        """Add a line to the end of an output box."""

        box.config(state="normal")
        box.insert("end", text + "\n")
        box.see("end")                  # scroll to the newest line
        box.config(state="disabled")

    def show_hint(self, hint):

        messagebox.showinfo("Hint", hint)

    def update_timer(self):

        if self.timer_running:

            elapsed = int(time.time() - self.start_time)

            self.timer_label.config(
                text=f"Time: {elapsed // 60:02}:{elapsed % 60:02}"
            )

        self.root.after(1000, self.update_timer)

    # --------------------------------
    # WELCOME SCREEN
    # --------------------------------

    def show_welcome(self):

        self.timer_running = False
        self.timer_label.config(text="Time: 00:00")

        self.clear_content()

        self.heading(
            "Welcome, Cyber Investigator!",
            "Complete three cybersecurity rooms. "
            "Each room randomly selects one of three challenges."
        )

        self.label("Enter your name:", pady=(12, 2))

        name_entry = self.entry()

        def start():

            self.player_name = name_entry.get().strip() or "Player"

            self.start_time = time.time()
            self.timer_running = True

            self.show_room1()

        self.button("START GAME", start)
        self.button("QUIT", self.root.destroy)

        name_entry.bind("<Return>", lambda event: start())

    # --------------------------------
    # ROOM 1 - CAESAR CIPHER
    # --------------------------------

    def show_room1(self):

        challenge = get_room1_challenge()

        self.clear_content()

        self.heading(
            "ROOM 1 — THE CIPHER VAULT",
            "The decryption key is missing. Find it, decrypt the "
            "message, and enter the original text."
        )

        self.label(
            "ENCRYPTED MESSAGE",
            font=("Segoe UI", 12, "bold"),
            fg=ACCENT,
            pady=(2, 2)
        )

        tk.Label(
            self.content,
            text=challenge["message"],
            font=("Consolas", 17, "bold"),
            bg=INPUT_BG,
            fg=GREEN,
            padx=15,
            pady=10
        ).pack(pady=4)

        tools = self.row()

        tk.Label(
            tools,
            text="Shift:",
            font=("Segoe UI", 11),
            bg=PANEL,
            fg=TEXT
        ).pack(side="left")

        shift_box = tk.Spinbox(
            tools,
            from_=1,
            to=25,
            width=4,
            font=("Consolas", 12)
        )
        shift_box.pack(side="left", padx=(5, 10))

        box = self.output_box(
            "Try a shift, or brute-force all 25 possible keys."
        )

        def try_shift():

            try:
                shift = int(shift_box.get())
            except ValueError:
                self.append_output(box, "Please enter a number from 1 to 25.")
                return

            self.append_output(
                box,
                f"Shift {shift:2}: {caesar_decrypt(challenge['message'], shift)}"
            )

        def run_brute_force():

            lines = [
                f"{shift:2}: {text}"
                for shift, text in brute_force(challenge["message"])
            ]

            self.set_output(box, "\n".join(lines))

        self.button("DECRYPT", try_shift, parent=tools)
        self.button("BRUTE-FORCE ALL", run_brute_force, parent=tools)

        self.label("Enter the original decrypted message:")

        answer_entry = self.entry()

        def check():

            if check_answer(challenge, answer_entry.get()):

                messagebox.showinfo(
                    "Unlocked",
                    "Correct! You decrypted the message.\n"
                    "Room 1 is complete!"
                )

                self.show_room2()

            else:

                messagebox.showwarning(
                    "Incorrect Answer",
                    "That's not the correct decrypted message.\n"
                    "Try again!"
                )

        actions = self.row()
        self.button("SUBMIT ANSWER", check, parent=actions)
        self.button("HINT", lambda: self.show_hint(challenge["hint"]), parent=actions)

        answer_entry.bind("<Return>", lambda event: check())

    # --------------------------------
    # ROOM 2 - PHISHING DETECTOR
    # --------------------------------

    def show_room2(self):
        """Start a fresh round of emails."""

        self.room2_score = 0        # how many emails the player got right so far
        self.room2_number = 1       # which email (1 to EMAILS_PER_ROUND) is on screen

        self.show_email()           # draw the first email

    def show_email(self):
        """Show one random email with INSPECT LINK, SAFE and PHISHING buttons."""

        # The randomizer decides here whether this email is phishing.
        email = generate_email(self.player_name)

        self.clear_content()        # remove the previous screen's widgets

        # The second line doubles as the progress line, e.g.
        # "Email 2 of 5  ·  Score: 1  ·  Get 4 right to unlock the room."
        self.heading(
            "ROOM 2 — THE PHISHING DETECTOR",
            f"Email {self.room2_number} of {EMAILS_PER_ROUND}  ·  "
            f"Score: {self.room2_score}  ·  "
            f"Get {PASS_MARK} right to unlock the room."
        )

        # The email itself, dark text on a light "card" so it looks like a mail app.
        # ScrolledText = a Text box with a scrollbar, so nothing can be hidden
        # off the bottom (an attachment line is an important clue).
        card = scrolledtext.ScrolledText(
            self.content,
            height=15,              # 15 lines tall
            width=76,               # 76 characters wide
            wrap="word",            # wrap long lines at spaces, not mid-word
            font=("Segoe UI", 10),
            bg="#f8fafc",
            fg="#0f172a",
            relief="flat",
            padx=14,
            pady=8
        )
        card.pack(fill="both", expand=True, pady=4)

        # format_email shows the link TEXT only, never where it really goes.
        self.set_output(card, format_email(email))

        # A row for the three action buttons (filled in further down).
        buttons = self.row()

        # The box where link inspections and the explanation appear.
        feedback = self.output_box("Inspect the link, then decide.", height=5)

        def answer(guessed_phishing):
            """Runs when SAFE (False) or PHISHING (True) is clicked."""

            # Grey out both buttons so the same email can't be answered twice.
            safe_button.config(state="disabled")
            phishing_button.config(state="disabled")

            # Compare the guess with the truth and update the score.
            if check_guess(email, guessed_phishing):
                self.room2_score += 1
                verdict = "Correct!"
            else:
                verdict = "Not quite."

            # Show the verdict plus the reasons (the red flags, or why it was safe).
            self.set_output(feedback, verdict + "\n" + "\n".join(explain(email)))

            # Add the next button to the same row, so the screen doesn't grow.
            # After the last email, it leads to the result instead.
            is_last = self.room2_number == EMAILS_PER_ROUND
            self.button("SEE RESULT" if is_last else "NEXT EMAIL", next_email, parent=buttons)

        def next_email():
            """Move to the next email, or finish the round."""

            # More emails left in this round: count up and draw the next one.
            if self.room2_number < EMAILS_PER_ROUND:
                self.room2_number += 1
                self.show_email()
                return

            # The round is over: did they reach the pass mark?
            if self.room2_score >= PASS_MARK:
                messagebox.showinfo(
                    "Unlocked",
                    f"You scored {self.room2_score}/{EMAILS_PER_ROUND}. "
                    "Room 2 is complete!"
                )
                self.show_room3()
            else:
                messagebox.showwarning(
                    "Not enough",
                    f"You scored {self.room2_score}/{EMAILS_PER_ROUND}. "
                    f"You need {PASS_MARK}. Try a new batch of emails."
                )
                self.show_room2()   # start a brand-new round

        # INSPECT LINK reveals the real address, like hovering over a link.
        self.button(
            "INSPECT LINK",
            lambda: self.append_output(feedback, inspect_link(email)),
            parent=buttons
        )

        # The lambdas pass False/True into answer() when clicked.
        safe_button = self.button("IT'S SAFE", lambda: answer(False), parent=buttons)
        phishing_button = self.button("IT'S PHISHING", lambda: answer(True), parent=buttons)

    # --------------------------------
    # ROOM 3 - LOG ANALYSIS
    # --------------------------------

    def show_room3(self):

        challenge = get_room3_challenge()

        log_content = generate_log(challenge)
        results = parse_log_lines(log_content.splitlines())

        self.clear_content()

        self.heading(
            "ROOM 3 — THE SERVER ROOM",
            f"ALERT: the {challenge['username']} account was accessed "
            "this morning. Inspect the login activity and identify "
            "the attacker's IP address."
        )

        tools = self.row()

        box = self.output_box(
            "Use the buttons above to investigate the server log.",
            height=10
        )

        def view_failures():

            lines = format_failures(results["failed_counts"])

            self.set_output(
                box,
                "\n".join(lines) if lines else "No failed logins found."
            )

        def view_successes():

            lines = format_successes(results["successful_logins"])

            self.set_output(
                box,
                "\n".join(lines) if lines else "No successful logins found."
            )

        self.button("RAW SERVER LOG", lambda: self.set_output(box, log_content), parent=tools)
        self.button("FAILED LOGINS BY IP", view_failures, parent=tools)
        self.button("SUCCESSFUL LOGINS", view_successes, parent=tools)

        self.label("Enter the attacker's IP address:")

        ip_entry = self.entry()

        def check():

            answer = ip_entry.get().strip()

            if answer == challenge["attacker_ip"]:

                messagebox.showinfo(
                    "Server Secured",
                    "Correct! You identified the attacker."
                )

                self.show_victory()

            else:

                messagebox.showwarning(
                    "Try again",
                    "Incorrect IP address. Analyse the logs again."
                )

        actions = self.row()
        self.button("SUBMIT ATTACKER IP", check, parent=actions)
        self.button("HINT", lambda: self.show_hint(challenge["hint"]), parent=actions)

        ip_entry.bind("<Return>", lambda event: check())

    # --------------------------------
    # VICTORY SCREEN
    # --------------------------------

    def show_victory(self):

        self.timer_running = False

        self.clear_content()

        elapsed = int(time.time() - self.start_time)

        self.heading(
            f"YOU ESCAPED, {self.player_name.upper()}!",
            "Congratulations! You completed all three "
            "cybersecurity challenges."
        )

        self.label(
            f"Completion time: "
            f"{elapsed // 60} minute(s), "
            f"{elapsed % 60} second(s)",
            font=("Segoe UI", 13),
            fg=ACCENT,
            pady=20
        )

        self.button(
            "PLAY AGAIN",
            self.show_welcome
        )

        self.button(
            "QUIT",
            self.root.destroy
        )


# --------------------------------
# START APPLICATION
# --------------------------------

if __name__ == "__main__":

    window = tk.Tk()

    app = CybersecurityPlayground(window)

    window.mainloop()
