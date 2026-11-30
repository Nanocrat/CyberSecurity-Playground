import random
from collections import Counter
from datetime import datetime, timedelta


# Three different log-forensics challenges
CHALLENGES = [
    {
        "attacker_ip": "203.0.113.45",
        "username": "admin",
        "hint": "Look for the IP address with repeated failed login attempts.",
        "failed_attempts": 5
    },
    {
        "attacker_ip": "198.51.100.27",
        "username": "root",
        "hint": "The attacker repeatedly tried to access the root account.",
        "failed_attempts": 6
    },
    {
        "attacker_ip": "192.0.2.88",
        "username": "administrator",
        "hint": "Find the address responsible for the most failed attempts.",
        "failed_attempts": 7
    }
]

LOG_START = datetime(2026, 11, 30, 8, 0, 0)
ATTACK_START = 600          # seconds after LOG_START, i.e. 08:10:00

# Normal activity that appears in every generated log:
# (seconds after LOG_START, ip, username, status).
# The FAILED lines are red herrings: ordinary users mistyping a password.
BACKGROUND_EVENTS = [
    (0, "192.0.2.10", "alice", "SUCCESS"),
    (95, "192.0.2.11", "bob", "SUCCESS"),
    (240, "192.0.2.12", "carol", "FAILED"),
    (252, "192.0.2.12", "carol", "SUCCESS"),
    (900, "198.51.100.7", "guest", "FAILED"),
    (930, "198.51.100.7", "guest", "FAILED"),
    (1500, "192.0.2.10", "alice", "SUCCESS"),
    (1820, "192.0.2.11", "bob", "SUCCESS"),
]


def get_random_challenge():
    return random.choice(CHALLENGES)


def parse_log_lines(lines):
    """Count failed logins per IP and collect successful logins.

    Expected format of each line:
        timestamp IP username STATUS
    """
    failed_counts = Counter()
    successful_logins = []
    malformed_lines = 0

    for line in lines:
        parts = line.strip().split()

        if len(parts) != 4:
            malformed_lines += 1
            continue

        timestamp, ip, username, status = parts

        if status == "FAILED":
            failed_counts[ip] += 1

        elif status == "SUCCESS":
            successful_logins.append((username, ip))

        else:
            malformed_lines += 1

    return {
        "failed_counts": dict(failed_counts),
        "successful_logins": successful_logins,
        "malformed_lines": malformed_lines
    }


def analyse_log(path):
    """Read a log file from disk and analyse it with parse_log_lines."""
    try:
        with open(path, "r", encoding="utf-8") as file:
            return parse_log_lines(file)

    except FileNotFoundError:
        print(f"Log file not found: {path}")
        return None

    except OSError as error:
        print(f"Could not read log file: {error}")
        return None


def format_failures(failed_counts):
    """Return one line per IP, most failed attempts first."""
    ranked = sorted(failed_counts.items(), key=lambda item: item[1], reverse=True)

    return [f"{ip:<16} {count} failed login(s)" for ip, count in ranked]


def format_successes(successful_logins):
    return [f"{username:<14} from {ip}" for username, ip in successful_logins]


def generate_log(challenge):
    """Generate a time-ordered log for the selected challenge."""
    events = list(BACKGROUND_EVENTS)

    attacker_ip = challenge["attacker_ip"]
    username = challenge["username"]
    attempts = challenge["failed_attempts"]

    # A burst of failures two seconds apart...
    for attempt in range(attempts):
        events.append(
            (ATTACK_START + attempt * 2, attacker_ip, username, "FAILED")
        )

    # ...followed by the login that finally worked.
    events.append(
        (ATTACK_START + attempts * 2, attacker_ip, username, "SUCCESS")
    )

    # Real logs are in time order, and that order is evidence.
    events.sort()

    lines = []

    for seconds, ip, user, status in events:
        moment = LOG_START + timedelta(seconds=seconds)
        timestamp = moment.strftime("%Y-%m-%dT%H:%M:%S")
        lines.append(f"{timestamp} {ip} {user} {status}")

    return "\n".join(lines)


def room3():
    challenge = get_random_challenge()

    print("\n================================")
    print("        ROOM 3: SERVER ROOM")
    print("================================")

    print(f"\nALERT: the {challenge['username']} account was accessed this morning.")
    print("Your mission: identify the attacker's IP address.")

    log_content = generate_log(challenge)
    results = parse_log_lines(log_content.splitlines())

    while True:
        print("\n1) View raw log   2) Failed logins per IP   "
              "3) Successful logins   4) Submit attacker IP   5) Hint")

        choice = input("> ").strip()

        if choice == "1":
            print("\n--- SERVER LOG ---")
            print(log_content)
            print("------------------")

        elif choice == "2":
            for line in format_failures(results["failed_counts"]):
                print(line)

        elif choice == "3":
            for line in format_successes(results["successful_logins"]):
                print(line)

        elif choice == "4":
            answer = input("Attacker's IP address: ").strip()

            if answer == challenge["attacker_ip"]:
                print("\nCorrect! You unlocked Room 3.")
                return True

            print("Incorrect IP address. Analyse the logs and try again!")

        elif choice == "5":
            print("\nHint:", challenge["hint"])

        else:
            print("Please choose 1, 2, 3, 4 or 5.")
