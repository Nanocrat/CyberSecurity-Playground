# Cybersecurity Playground: Code Overview

Dec 5, 2026

## Overview

Cybersecurity Playground is a Python escape-room game with three rooms, each teaching one security skill. The player must solve a room to move on to the next, and the game records how long the whole run took. It runs in the terminal (`main.py`) or in a window (`gui.py`). Both use the same room logic, and it uses only Python's standard library.

| File | Purpose |
| --- | --- |
| `main.py` | Terminal version: asks for a name, runs the three rooms in order, prints the time |
| `gui.py` | Window version built with tkinter |
| `room1_cipher.py` | Room 1: decrypt a Caesar cipher message |
| `room2_phishing.py` | Room 2: spot phishing emails |
| `room3_logs.py` | Room 3: find the attacker in a server log |
| `server.log` | Sample log file used by Room 3 and the tests |
| `tests/test_rooms.py` | 19 automated tests for the room logic |

Each room file follows the same pattern. The **data** (challenges, brands, log events) is at the top. Next come small **logic functions** that do one job each and never print, so the GUI and the tests can reuse them. A single **room function** (`room1()`, `room2()`, `room3()`) at the bottom runs the terminal version of the room.

## main.py: the terminal game

`main.py` is the starting point of the terminal version. It does nothing clever itself; it calls the three rooms in order.

1. It prints a banner and asks for the player's name. A blank name becomes `"Player"`.
2. It shows the mission and waits for Enter.
3. It saves the start time with `time.time()`.
4. It calls `room1()`, then `room2(player_name)`, then `room3()`. Each function only returns once its room is solved, so the rooms happen one after another. Room 2 gets the name so the safe emails can greet the player personally.
5. It subtracts the start time from the end time and prints the total as minutes (`elapsed // 60`) and seconds (`elapsed % 60`).

The line `if __name__ == "__main__": main()` means the game only starts when the file is run directly, not when another file imports it.

## Room 1: Caesar cipher (room1_cipher.py)

The player gets a message encrypted with a Caesar cipher and must decrypt it without being told the key. The room teaches that a 25-key cipher is weak because every key can be tried by brute force.

**Data.** `CHALLENGES` is a list of three dictionaries. Each holds the encrypted `message`, its `shift` (the key), the `answer` and a `hint`. For example, `"MJQQT BTWQI"` with shift 5 decrypts to `"HELLO WORLD"`.

**Functions.**

- `caesar_shift(text, shift)` moves every letter `shift` places along the alphabet. It turns the letter into a number from 0 to 25, adds the shift, uses `% 26` to wrap past Z back to A, then turns it back into a letter. Spaces and punctuation are left unchanged, and capital and small letters keep their case.
- `caesar_decrypt(text, shift)` calls `caesar_shift(text, -shift)`. Moving backward by the key undoes the encryption, so one formula does both jobs.
- `brute_force(message)` tries all 25 keys and returns a list of `(shift, text)` pairs. The player looks for the one that reads as English.
- `normalise(text)` turns an answer into capitals with single spaces, so `"hello   world"` counts as `"HELLO WORLD"`.
- `check_answer(challenge, answer)` compares the normalised answer with the correct one.
- `get_random_challenge()` picks one challenge with `random.choice`.

**Room flow.** `room1()` picks a challenge and shows a menu in a loop: try a shift, brute-force all shifts, submit an answer, or show a hint. The key is never displayed. The loop ends only when `check_answer` returns `True`.

## Room 2: Phishing detector (room2_phishing.py)

The player reads 5 emails and decides whether each is safe or phishing; 4 correct unlocks the room. A randomizer decides which emails are phishing, so every playthrough is different.

**Settings.** `PHISHING_CHANCE = 0.5` (each email has a 50% chance of being phishing), `EMAILS_PER_ROUND = 5` and `PASS_MARK = 4`.

**Data.** `BRANDS` lists four made-up companies (Streamora, Westmere Bank, ParcelHop, Driftbox), so the game never copies a real brand. Each brand has its real `domain`, a list of lookalike `fakes` (such as `parce1hop.com`, with the number 1 in place of the letter l) and one or more email `templates`.

**How an email is made.** Every email is stored as a dictionary, with keys such as `sender_address`, `subject`, `body`, `link_text`, `link_url` and `is_phishing`.

1. `build_safe_email` creates a fully safe email. The sender and the link use the real domain, it greets the player by name, and it ends with the note that the company never asks for passwords.
2. `generate_email` picks a random brand and template, builds the safe email, then flips a coin: `rng.random() < PHISHING_CHANCE`.
3. If the coin says phishing, `trick_fake_link` always runs. It changes `link_url` (where the link really goes) while `link_text` (what the player sees) stays the same, just like a real disguised link.
4. Then 1 or 2 extra tricks are picked at random from `EXTRA_TRICKS` with `rng.sample`, so the same trick never runs twice.

**The tricks.** Each trick changes one part of the email and adds a sentence to the email's `red_flags` list explaining what it did.

| Trick | What it changes |
| --- | --- |
| `trick_fake_link` | The link goes to a lookalike site (always used) |
| `trick_lookalike_sender` | The sender address uses a fake domain |
| `trick_urgency` | Adds a 24-hour threat to close the account |
| `trick_generic_greeting` | Replaces the name with "Dear Valued Customer" |
| `trick_asks_for_password` | Replaces the safety note with a password request |
| `trick_dangerous_attachment` | Adds a file such as `parcelhop_details.pdf.exe` |

**Showing and checking.** `format_email` turns the dictionary into readable text and shows only `link_text`. `inspect_link` reveals the real `link_url`, like hovering over a link. `check_guess` compares the player's answer with `is_phishing`. `explain` returns the red flags for a phishing email, or the reasons a safe email was trustworthy. `room2()` runs rounds of 5 emails and repeats until the score reaches the pass mark.

**Testing randomness.** `generate_email` takes an `rng` parameter. The game passes the normal `random` module, while the tests pass `random.Random(seed)`, which always produces the same sequence, so test results are repeatable.

## Room 3: Log analysis (room3_logs.py)

An account was broken into, and the player must find the attacker's IP address in a server log. The room teaches the classic brute-force pattern: many failed logins from one IP, followed by a success.

**Data.** `CHALLENGES` holds three attack scenarios, each with an attacker IP, the target username and how many attempts failed (for example `203.0.113.45` against `admin` with 5 failures). The IPs come from ranges reserved for documentation, so they belong to no one. `BACKGROUND_EVENTS` adds normal activity and red herrings, such as a user who mistypes once and a guest account that fails twice.

**Log format.** Each line has four fields: `timestamp IP username STATUS`, for example `2026-11-30T08:10:00 203.0.113.45 admin FAILED`.

**Functions.**

- `generate_log(challenge)` copies the background events, adds the attacker's failed attempts 2 seconds apart and then one SUCCESS, sorts everything by time, and formats the times with `strftime`.
- `parse_log_lines(lines)` reads each line with `split()`. It counts failures per IP using a `Counter`, collects successful logins, and counts any line that doesn't have four valid fields as `malformed_lines` instead of crashing.
- `analyse_log(path)` opens a log file (such as `server.log`) and passes its lines to `parse_log_lines`.
- `format_failures` sorts IPs from most to fewest failures and lines them up in a column. `format_successes` lists the successful logins.

**Room flow.** `room3()` generates a log and analyses it, then shows a menu: view the raw log, failed logins per IP, successful logins, submit the attacker's IP, or a hint. The room ends when the submitted IP matches the challenge's attacker.

## gui.py: the window version

`gui.py` shows the same game in a window using tkinter, Python's built-in GUI library. It imports the logic functions from the three room files, so no puzzle code is written twice.

**Structure.** One class, `CybersecurityPlayground`, holds the main window (`root`) and the game state: the player's name, the start time and the current challenge. Colours are stored as constants at the top (background, panel, text, accent green), so the whole look can be changed in one place.

**Helper methods.** Small methods build the widgets every screen needs: `heading`, `label`, `button`, `entry` and `output_box` (a scrollable text area). `set_output` and `append_output` write into that box. The box is kept read-only by switching it to `state="normal"` while writing and back to `"disabled"` afterwards.

**Screens.** Each screen is one method that clears the window and builds new widgets:

1. `show_welcome` asks for the player's name and starts the timer.
2. `show_room1` has a number box (Spinbox) to try a shift, DECRYPT and BRUTE-FORCE ALL buttons, and an answer box.
3. `show_room2` / `show_email` shows one email at a time with INSPECT LINK, IT'S SAFE and IT'S PHISHING buttons. After an answer, both answer buttons are disabled, the explanation appears, and a NEXT EMAIL button is added. After 5 emails, the round is passed or restarted.
4. `show_room3` has buttons for the raw log, failed logins and successful logins, plus an IP answer box.
5. `show_victory` shows the completion time.

**Event-driven.** Unlike the terminal version, the GUI never waits on `input()`. Buttons are linked to methods with `command=`, the Enter key is linked with `bind("<Return>", ...)`, and `mainloop()` waits for clicks. The live timer uses `root.after(1000, ...)`, which runs the update again every second without freezing the window.

## Tests and running the game

`tests/test_rooms.py` has 19 tests written with Python's `unittest`, and all of them pass. They check the logic functions directly, without playing the game.

- **Room 1:** encrypting then decrypting gives back the original text, a known message decrypts correctly, brute force finds the answer, every challenge is solvable, and answers are accepted regardless of case and extra spaces.
- **Room 2:** across many seeded emails, both safe and phishing emails appear; safe emails have no red flags; phishing emails always have a fake link; every trick gets used; the displayed text never reveals a phishing email's real link; and `check_guess` and `explain` behave correctly.
- **Room 3:** `server.log` gives the expected results (4 failures for `203.0.113.45`, 33 successful logins, 3 malformed lines); generated logs are in time order; the attacker always has the most failures and then logs in; a log with 40 attempts still has valid times; and failures are sorted highest first.

To run them, and to start either version of the game, from the project folder:

```bash
python -m unittest discover tests
python main.py
python gui.py
```
