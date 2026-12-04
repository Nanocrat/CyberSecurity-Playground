import random
import unittest
import tempfile
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

import room1_cipher
import room2_phishing
import room3_logs

from room1_cipher import (
    caesar_shift,
    caesar_decrypt,
    brute_force,
    check_answer,
    get_random_challenge as get_room1_challenge
)

from room2_phishing import (
    check_guess,
    explain,
    format_email,
    generate_email,
    inspect_link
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

    def make_emails(self, count=300, seed=1):
        """Generate many emails with a fixed seed so results are repeatable."""
        rng = random.Random(seed)
        return [generate_email("Alex", rng=rng) for _ in range(count)]

    def test_randomizer_makes_both_kinds(self):
        emails = self.make_emails()
        phishing = sum(email["is_phishing"] for email in emails)

        # Roughly half should be phishing (allowing for chance).
        self.assertGreater(phishing, 100)
        self.assertLess(phishing, 200)

    def test_safe_emails_have_no_tricks(self):
        for email in self.make_emails():
            if email["is_phishing"]:
                continue

            domain = email["brand_domain"]

            self.assertEqual(email["red_flags"], [])
            self.assertEqual(email["link_url"], email["link_text"])
            self.assertEqual(urlparse(email["link_url"]).hostname, domain)
            self.assertTrue(email["sender_address"].endswith("@" + domain))
            self.assertIsNone(email["attachment"])
            self.assertEqual(email["greeting"], "Hi Alex,")

    def test_phishing_emails_always_have_a_fake_link(self):
        for email in self.make_emails():
            if not email["is_phishing"]:
                continue

            real_host = urlparse(email["link_text"]).hostname
            actual_host = urlparse(email["link_url"]).hostname

            # The visible text shows the real site, the link goes elsewhere.
            self.assertEqual(real_host, email["brand_domain"])
            self.assertNotEqual(actual_host, email["brand_domain"])

            # The fake link plus 1 or 2 extra tricks.
            self.assertIn(len(email["red_flags"]), (2, 3))

    def test_every_trick_gets_used(self):
        flags = " ".join(
            " ".join(email["red_flags"]) for email in self.make_emails()
        )

        for clue in ("The sender is", "24-hour", "Valued Customer",
                     "asks for your password", ".exe"):
            self.assertIn(clue, flags)

    def test_email_display_hides_real_link(self):
        for email in self.make_emails():
            text = format_email(email)

            self.assertIn(email["link_text"], text)

            if email["is_phishing"]:
                self.assertNotIn(email["link_url"], text)
                self.assertIn(email["link_url"], inspect_link(email))

    def test_check_guess_and_explain(self):
        for email in self.make_emails(count=20):
            truth = email["is_phishing"]

            self.assertTrue(check_guess(email, truth))
            self.assertFalse(check_guess(email, not truth))

            heading = explain(email)[0]
            self.assertIn("PHISHING" if truth else "SAFE", heading)

    def test_brands_are_valid(self):
        for brand in room2_phishing.BRANDS:
            self.assertTrue(brand["templates"])
            self.assertNotIn(brand["domain"], brand["fakes"])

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
