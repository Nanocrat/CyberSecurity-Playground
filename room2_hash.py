import hashlib
import random
from pathlib import Path


WORDLIST_PATH = Path(__file__).parent / "wordlist.txt"

# Three different password challenges.
# Only the SHA-256 hash is stored, just like a real login database:
# the plain passwords never appear in the code.
CHALLENGES = [
    {
        "hash": "a941a4c4fd0c01cddef61b8be963bf4c1e2b0811c037ce3f1835fddf6ef6c223",
        "hint": "Something bright in the daytime."
    },
    {
        "hash": "6382deaf1f5dc6e792b76db4a4a7bf2ba468884e000b25e7928e621e27fb23cb",
        "hint": "A popular sport played with a ball."
    },
    {
        "hash": "1c8bfe8f801d79745c4631d09fff36c82aa37fc4cce4fc946683d7b336b63032",
        "hint": "A common phrase used to request entry."
    }
]


def sha256_of(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def get_random_challenge():
    return random.choice(CHALLENGES)


def check_password(challenge, guess):
    """Hash the guess and compare it with the stored hash, like a real login."""
    return sha256_of(guess.strip()) == challenge["hash"]


def dictionary_attack(target_hash, wordlist_path, log=print):
    """Hash every word in the wordlist and compare it with target_hash.

    `log` is the function used to report progress. The terminal version
    uses print; the GUI passes a function that writes into its window.
    """
    path = Path(wordlist_path)

    if not path.exists():
        log(f"Wordlist file not found: {path}")
        return None

    try:
        with path.open("r", encoding="utf-8") as file:
            for attempt, word in enumerate(file, start=1):
                password = word.strip()

                if not password:
                    continue

                log(f"Attempt {attempt}: Trying {password}")

                if sha256_of(password) == target_hash:
                    log(f"\nPassword found: {password}")
                    return password

    except OSError as error:
        log(f"Could not read wordlist: {error}")
        return None

    log("\nPassword not found in the wordlist.")
    return None


def room2():
    challenge = get_random_challenge()

    print("\n================================")
    print("      ROOM 2: PASSWORD LOCKER")
    print("================================")

    print("\nA leaked database entry was found:")
    print(f"    admin : {challenge['hash']}")

    print("\nHashes can't be reversed, but guesses can be hashed and compared.")
    print("Your mission: find the admin's password.")

    while True:
        print("\n1) Hash a word   2) Run dictionary attack   "
              "3) Enter password   4) Hint")

        choice = input("> ").strip()

        if choice == "1":
            word = input("Word to hash: ").strip()
            word_hash = sha256_of(word)
            print(word_hash)

            if word_hash == challenge["hash"]:
                print("MATCH! That's the same as the leaked hash.")
            else:
                print("No match.")

        elif choice == "2":
            dictionary_attack(challenge["hash"], WORDLIST_PATH)

        elif choice == "3":
            if check_password(challenge, input("Password: ")):
                print("\nCorrect! You unlocked Room 2.")
                return True

            print("\nIncorrect password. Try again.")

        elif choice == "4":
            print("\nHint:", challenge["hint"])

        else:
            print("Please choose 1, 2, 3 or 4.")
