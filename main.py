import time

from room1_cipher import room1
from room2_phishing import room2
from room3_logs import room3


def main():
    print("=" * 45)
    print("       CYBERSECURITY PLAYGROUND")
    print("=" * 45)

    player_name = input("\nEnter your name: ").strip()

    if not player_name:
        player_name = "Player"

    print(f"\nWelcome, {player_name}!")
    print("\nYour mission:")
    print("Escape all three cybersecurity rooms.")
    print("Each room contains a random challenge.")
    print("Use each room's tools, then submit your answer.")
    print("Good luck!\n")

    input("Press Enter to start...")

    start_time = time.time()

    # Each room keeps looping until its puzzle is solved,
    # so finishing one room leads straight into the next.
    room1()
    room2(player_name)      # the phishing emails greet the player by name
    room3()

    end_time = time.time()
    elapsed = int(end_time - start_time)

    print("\n" + "=" * 45)
    print("          CONGRATULATIONS!")
    print("=" * 45)

    print(f"\nWell done, {player_name}!")
    print("You escaped all three cybersecurity rooms.")
    print(f"Completion time: {elapsed // 60} minute(s), {elapsed % 60} second(s)")

    print("\nThank you for playing!")


if __name__ == "__main__":
    main()