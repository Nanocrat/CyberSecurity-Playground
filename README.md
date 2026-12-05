# 🔐 Cybersecurity Playground in Python

## Project Overview

Cybersecurity Playground is an interactive educational game developed using Python.

Players must escape three cybersecurity rooms by solving challenges related to cryptography, phishing awareness, and digital forensics.

Each room contains **3 possible challenges**, and one is randomly selected whenever a new game starts.

## 🎮 Game Rooms

### Room 1 – Cipher Vault

**Concept:** Caesar Cipher

Players receive an encrypted message without its key. They must find the key, decrypt the message, and enter the original text.

Features:
- 3 different cipher challenges.
- Random challenge selection.
- The key is hidden; players find it themselves.
- "Try a shift" tool for testing one key.
- Brute-force all 25 possible shifts, showing why Caesar is weak.
- Hints that point towards the key.

### Room 2 – Phishing Detector

**Concept:** Phishing and Social Engineering

Players are shown 5 emails and must decide whether each one is safe or phishing. They need 4 correct answers to unlock the room.

Features:
- A randomizer decides whether each email is phishing (50% chance).
- 4 fictional companies with 5 email templates, so no real brand is imitated.
- Every phishing email has a disguised link: the text shows the real site, but the link goes to a lookalike domain.
- 1–2 extra random red flags per phishing email: lookalike sender, urgency, generic greeting, a request for a password, or a `.exe` attachment.
- "Inspect link" reveals where a link really goes, like hovering over it.
- After each answer, an explanation lists the red flags, or why the email was safe.

### Room 3 – Server Room

**Concept:** Log Analysis and Digital Forensics

Players investigate server login activity to identify the suspicious IP address.

Features:
- 3 different log-analysis scenarios.
- Random attacker IP addresses.
- A time-ordered log with red herrings (normal users mistyping passwords).
- Raw log view, failed logins per IP, and successful logins as investigation tools.
- Attacker identification.

`server.log` is a sample log in the same format (`timestamp IP username STATUS`). It includes a few deliberately broken lines and is used by the automated tests.

## 📁 Project Structure

```text
Cybersecurity-Playground/
│
├── main.py
├── room1_cipher.py
├── room2_phishing.py
├── room3_logs.py
├── gui.py
│
├── server.log
│
├── tests/
│   ├── __init__.py
│   └── test_rooms.py
│
├── docs/
│   └── CODE_OVERVIEW.md   # short explanation of all the code
│
├── requirements.txt
├── README.md
└── .gitignore
```

## 🛠️ Technologies Used

- Python 3
- Tkinter for the graphical user interface.
- random for challenge selection.
- unittest for automated testing.

No external Python packages are required.

## ▶️ How to Run

### 1. Clone or download the project.

### 2. Open the project folder in VS Code.

### 3. Run the terminal version:

```bash
python main.py
```

### 4. Run the graphical version:

```bash
python gui.py
```

## 🧪 Running Automated Tests

From the main project directory, execute:

```bash
python -m unittest discover -s tests -v
```

The tests cover:
- Caesar cipher encryption, decryption and brute force.
- Every cipher challenge being solvable with its key.
- Answer checking (case and spacing are ignored).
- Random challenge selection.
- The phishing randomizer: both kinds of email appear, roughly half each.
- Safe emails contain no tricks; phishing emails always have a fake link plus 1–2 other red flags.
- Every red-flag trick appears, and the email display never reveals the real link.
- Guess checking and explanations.
- Server log analysis, including the sample `server.log`.
- Malformed log handling.
- Generated logs: the attacker has the most failures, red herrings exist, and timestamps are valid and in order.

The terminal rooms and the GUI use `input()` and windows, so they were tested by playing through them.

## 🛡️ Cybersecurity Concepts and Defenses

| Room | Attack or Technique | Security Defense |
|---|---|---|
| Room 1 | Caesar cipher | Modern encryption algorithms |
| Room 2 | Phishing email with a disguised link | Inspecting links before clicking, checking the sender's domain, spam filtering, user awareness training, MFA |
| Room 3 | Repeated failed login attempts | Account lockout, rate limiting, MFA, SIEM monitoring |

**Note:** all companies and domains in Room 2 are fictional, and the game only displays emails. It never sends them or opens any links.

## 👥 Team Responsibilities

The project is developed collaboratively by two students.

### Member 1
- Room 1 – Caesar Cipher.
- Room 3 – Log Analysis.
- Server log scenarios.
- Testing Room 1 and Room 3.

### Member 2
- Room 2 – Phishing Detector.
- Email templates and red flags.
- Main game progression.
- Testing Room 2.

### Shared Responsibilities
- GUI integration.
- Project testing.
- Documentation.
- Presentation and demonstration.

## ⚖️ Ethical Considerations

This project is designed strictly for educational purposes.

All cybersecurity demonstrations should be performed only in authorized environments and must not be used against systems without permission.

## 🎯 Project Objective

The objective is to introduce fundamental cybersecurity concepts through an interactive escape-room experience that combines programming, problem-solving, and security awareness.