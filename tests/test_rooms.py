import unittest
import tempfile
from datetime import datetime
from pathlib import Path

import room1_cipher
import room2_hash
import room3_logs

from room1_cipher import (
    caesar_shift,
    caesar_decrypt,
    brute_force,
    check_answer,
    get_random_challenge as get_room1_challenge
)

from room2_hash import (
    sha256_of,
    check_password,
    dictionary_attack,
    get_random_challenge as get_room2_challenge
)

from room3_logs import (
    analyse_log,
    parse_log_lines,
    format_failures,
    generate_log,
    get_random_challenge as get_room3_challenge
)


PROJECT_DIR = Path(__file__).resolve().parent.parent


class RoomTests(unittest.TestCase):

    # ROOM 1 TESTS

    def test_caesar_known_message(self):
        self.assertEqual(
            caesar_decrypt("WKH NHB LV MXOLXV", 3),
            "THE KEY IS JULIUS"
        )

    def test_caesar_round_trip(self):
        message = "HELLO WORLD"

        encrypted = caesar_shift(message, 3)
        decrypted = caesar_decrypt(encrypted, 3)

        self.assertEqual(decrypted, message)

    def test_room1_random_challenge(self):
        challenge = get_room1_challenge()

        self.assertIn(challenge, room1_cipher.CHALLENGES)

    def test_every_room1_challenge_is_solvable(self):
        for challenge in room1_cipher.CHALLENGES:
            self.assertEqual(
                caesar_decrypt(challenge["message"], challenge["shift"]),
                challenge["answer"]
            )

    def test_brute_force_finds_answer(self):
        challenge = room1_cipher.CHALLENGES[0]

        results = brute_force(challenge["message"])

        self.assertEqual(len(results), 25)
        self.assertIn((challenge["shift"], challenge["answer"]), results)

    def test_check_answer_ignores_case_and_spacing(self):
        challenge = room1_cipher.CHALLENGES[0]

        self.assertTrue(check_answer(challenge, "  the key   is julius "))
        self.assertFalse(check_answer(challenge, "JULIUS"))

    # ROOM 2 TESTS

    def test_sha256(self):
        self.assertEqual(
            sha256_of("sunshine"),
            "a941a4c4fd0c01cddef61b8be963bf4c1e2b0811c037ce3f1835fddf6ef6c223"
        )

    def test_dictionary_attack(self):
        with tempfile.TemporaryDirectory() as temp_dir:

            wordlist = Path(temp_dir) / "wordlist.txt"

            wordlist.write_text(
                "password\nsunshine\nfootball\n",
                encoding="utf-8"
            )

            result = dictionary_attack(
                sha256_of("sunshine"),
                wordlist,
                log=lambda message: None
            )

            self.assertEqual(result, "sunshine")

    def test_dictionary_attack_reports_progress(self):
        with tempfile.TemporaryDirectory() as temp_dir:

            wordlist = Path(temp_dir) / "wordlist.txt"
            wordlist.write_text("password\nsunshine\n", encoding="utf-8")

            messages = []

            dictionary_attack(sha256_of("sunshine"), wordlist, log=messages.append)

            self.assertIn("Attempt 1: Trying password", messages)
            self.assertIn("\nPassword found: sunshine", messages)

    def test_missing_wordlist(self):
        with tempfile.TemporaryDirectory() as temp_dir:

            missing_file = Path(temp_dir) / "missing.txt"

            result = dictionary_attack(
                sha256_of("sunshine"),
                missing_file,
                log=lambda message: None
            )

            self.assertIsNone(result)

    def test_room2_random_challenge(self):
        challenge = get_room2_challenge()

        self.assertIn(challenge, room2_hash.CHALLENGES)

    def test_every_room2_password_is_in_wordlist(self):
        for challenge in room2_hash.CHALLENGES:
            found = dictionary_attack(
                challenge["hash"],
                room2_hash.WORDLIST_PATH,
                log=lambda message: None
            )

            self.assertIsNotNone(found)
            self.assertTrue(check_password(challenge, found))

    def test_check_password(self):
        challenge = room2_hash.CHALLENGES[0]   # sunshine

        self.assertTrue(check_password(challenge, "sunshine "))
        self.assertFalse(check_password(challenge, "Sunshine"))

    # ROOM 3 TESTS

    def test_room3_random_challenge(self):
        challenge = get_room3_challenge()

        self.assertIn(
            challenge["attacker_ip"],
            ["203.0.113.45", "198.51.100.27", "192.0.2.88"]
        )

    def test_log_analysis(self):
        with tempfile.TemporaryDirectory() as temp_dir:

            log_file = Path(temp_dir) / "server.log"

            log_file.write_text(
                "2026-11-30T08:00:00 192.0.2.10 alice SUCCESS\n"
                "2026-11-30T08:01:00 203.0.113.45 admin FAILED\n"
                "2026-11-30T08:02:00 203.0.113.45 admin FAILED\n"
                "2026-11-30T08:03:00 192.0.2.11 bob SUCCESS\n"
                "malformed line\n",
                encoding="utf-8"
            )

            result = analyse_log(log_file)

            self.assertEqual(
                result["failed_counts"]["203.0.113.45"],
                2
            )

            self.assertEqual(
                len(result["successful_logins"]),
                2
            )

            self.assertEqual(
                result["malformed_lines"],
                1
            )

    def test_sample_server_log(self):
        result = analyse_log(PROJECT_DIR / "server.log")

        self.assertEqual(result["failed_counts"]["203.0.113.45"], 4)
        self.assertEqual(len(result["successful_logins"]), 33)
        self.assertEqual(result["malformed_lines"], 3)

    def test_generated_log(self):
        for challenge in room3_logs.CHALLENGES:

            log = generate_log(challenge)
            lines = log.splitlines()
            results = parse_log_lines(lines)

            # The attacker has the most failures, and red herrings exist.
            failures = results["failed_counts"]
            top_ip = max(failures, key=failures.get)
            self.assertEqual(top_ip, challenge["attacker_ip"])
            self.assertEqual(failures[top_ip], challenge["failed_attempts"])
            self.assertGreater(len(failures), 1)

            # The attacker eventually got in.
            self.assertIn(
                (challenge["username"], challenge["attacker_ip"]),
                results["successful_logins"]
            )

            # Every timestamp is valid and the log is in time order.
            times = [
                datetime.strptime(line.split()[0], "%Y-%m-%dT%H:%M:%S")
                for line in lines
            ]
            self.assertEqual(times, sorted(times))
            self.assertEqual(results["malformed_lines"], 0)

    def test_generated_log_handles_many_attempts(self):
        challenge = dict(room3_logs.CHALLENGES[0], failed_attempts=40)

        log = generate_log(challenge)

        for line in log.splitlines():
            datetime.strptime(line.split()[0], "%Y-%m-%dT%H:%M:%S")

    def test_format_failures_sorted(self):
        lines = format_failures({"1.1.1.1": 1, "2.2.2.2": 5})

        self.assertTrue(lines[0].startswith("2.2.2.2"))


if __name__ == "__main__":
    unittest.main()
