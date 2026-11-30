"""Room 1 - Caesar Cipher Challenges."""

import random


# The shift is the secret key. It is never shown to the player:
# they must find it with the "try a shift" or "brute-force" tools.
CHALLENGES = [

    {
        "message": "WKH NHB LV MXOLXV",
        "shift": 3,
        "answer": "THE KEY IS JULIUS",
        "hint": "The Roman emperor who used this cipher always counted to three."
    },

    {
        "message": "MJQQT BTWQI",
        "shift": 5,
        "answer": "HELLO WORLD",
        "hint": "Count the fingers on one hand."
    },

    {
        "message": "ZLJBYPAF",
        "shift": 7,
        "answer": "SECURITY",
        "hint": "Count the days in a week."
    }

]


def caesar_shift(text, shift):

    result = ""

    for char in text:

        if char.isalpha() and char.isascii():

            base = ord('A') if char.isupper() else ord('a')

            shifted = chr(
                (ord(char) - base + shift) % 26 + base
            )

            result += shifted

        else:

            result += char

    return result


def caesar_decrypt(text, shift):

    return caesar_shift(text, -shift)


def brute_force(message):
    """Return every possible decryption as a list of (shift, text) pairs."""

    return [
        (shift, caesar_decrypt(message, shift))
        for shift in range(1, 26)
    ]


def normalise(text):
    """Upper-case the text and collapse repeated spaces into one."""

    return " ".join(text.upper().split())


def check_answer(challenge, answer):

    return normalise(answer) == normalise(challenge["answer"])


def get_random_challenge():

    return random.choice(CHALLENGES)


def room1():

    print("\n===== ROOM 1: THE CIPHER VAULT =====")

    challenge = get_random_challenge()

    print("\nYou find an encrypted note pinned to the vault door:")
    print(f"    {challenge['message']}")

    print("\nThe key is missing. Find it, decrypt the note,")
    print("and enter the original text.")

    while True:

        print("\n1) Try a shift   2) Brute-force all shifts   "
              "3) Submit answer   4) Hint")

        choice = input("> ").strip()

        if choice == "1":

            try:
                shift = int(input("Shift (1-25): "))
            except ValueError:
                print("Please enter a number.")
                continue

            print(caesar_decrypt(challenge["message"], shift))

        elif choice == "2":

            for shift, text in brute_force(challenge["message"]):
                print(f"{shift:2}: {text}")

        elif choice == "3":

            if check_answer(challenge, input("Your answer: ")):
                print("\nCorrect! Room 1 completed.")
                return True

            print("\nIncorrect answer. Try again.")

        elif choice == "4":

            print("\nHint:", challenge["hint"])

        else:

            print("Please choose 1, 2, 3 or 4.")
