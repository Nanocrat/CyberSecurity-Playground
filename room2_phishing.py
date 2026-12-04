"""Room 2 - Phishing Detector.

The player is shown a series of emails. A randomizer decides whether each
email is safe or phishing. Phishing emails always contain a disguised link,
plus one or two extra warning signs picked at random.
"""

# `random` gives us coin flips (random.random) and random picks (random.choice).
import random


# ---------------------------------------------------------------------------
# SETTINGS
# ---------------------------------------------------------------------------

# Chance that any one email is phishing: 0.5 means 50%, like a coin flip.
PHISHING_CHANCE = 0.5

# How many emails the player sees in one round.
EMAILS_PER_ROUND = 5

# How many they must get right to unlock the room.
PASS_MARK = 4


# ---------------------------------------------------------------------------
# DATA: fictional companies and the emails they send
# ---------------------------------------------------------------------------

# Every company here is made up, so the game never imitates a real brand.
# Each brand is a dictionary with:
#   "name"      - the company name shown in the email
#   "domain"    - its REAL website; safe emails only ever use this
#   "fakes"     - lookalike domains an attacker might register
#   "templates" - the kinds of email this company sends
BRANDS = [
    {
        "name": "Streamora",
        "domain": "streamora.com",
        # An extra word, "rn" pretending to be "m", and the real name used as
        # a sub-domain of someone else's site (it really belongs to account-check.net).
        "fakes": ["streamora-billing.com", "strearnora.com", "streamora.com.account-check.net"],
        "templates": [
            {
                "subject": "Your Streamora payment details need updating",
                "body": "We couldn't take this month's payment for your subscription. "
                        "Please check that your card details are up to date.",
                "path": "/account/billing",
                "button": "Update payment details",
            },
        ],
    },
    {
        "name": "Westmere Bank",
        "domain": "westmerebank.com",
        "fakes": ["westmere-bank-secure.com", "vvestmerebank.com", "westmerebank.com.login-verify.net"],
        "templates": [
            {
                "subject": "New sign-in to your Westmere Bank account",
                "body": "We noticed a sign-in to your online banking from a new device. "
                        "If this was you, you don't need to do anything.",
                "path": "/security/activity",
                "button": "Review recent activity",
            },
            {
                "subject": "Your monthly statement is ready",
                "body": "Your statement for this month is now available to view in online banking.",
                "path": "/statements",
                "button": "View statement",
            },
        ],
    },
    {
        "name": "ParcelHop",
        "domain": "parcelhop.com",
        "fakes": ["parcelhop-delivery.net", "parce1hop.com", "parcelhop.com.redelivery.info"],
        "templates": [
            {
                "subject": "We missed you - your ParcelHop delivery",
                "body": "Our driver tried to deliver your parcel today but nobody was home. "
                        "You can choose a new delivery day online.",
                "path": "/track",
                "button": "Reschedule delivery",
            },
        ],
    },
    {
        "name": "Driftbox",
        "domain": "driftbox.io",
        "fakes": ["driftbox-share.co", "drlftbox.io", "driftbox.io.shared-files.org"],
        "templates": [
            {
                "subject": "A file has been shared with you on Driftbox",
                "body": "A colleague has shared the document 'Q4 report' with you.",
                "path": "/shared",
                "button": "Open document",
            },
        ],
    },
]

# The line a safe email ends with. Real companies say this; phishers don't.
SAFE_NOTE = "Remember: we will never ask for your password by email."


# ---------------------------------------------------------------------------
# BUILDING A SAFE EMAIL
# ---------------------------------------------------------------------------

def build_safe_email(brand, template, player_name):
    """Return an email (a dictionary) with no tricks in it at all."""

    # The link the player SEES. In a safe email it is also where it really goes.
    real_link = f"https://{brand['domain']}{template['path']}"

    # Return all the parts of the email as one dictionary.
    return {
        "sender_name": brand["name"],                       # e.g. "ParcelHop"
        "sender_address": f"no-reply@{brand['domain']}",    # same domain as the real site
        "subject": template["subject"],
        "greeting": f"Hi {player_name},",                   # real companies know your name
        "body": [template["body"], SAFE_NOTE],              # a list: one item per paragraph
        "button": template["button"],                       # the text on the clickable button
        "link_text": real_link,                             # what the email SHOWS
        "link_url": real_link,                              # where clicking REALLY goes
        "attachment": None,                                 # None means "no attachment"
        "brand_domain": brand["domain"],                    # kept for the explanation later
        "is_phishing": False,                               # the randomizer may change this
        "red_flags": [],                                    # tricks add explanations here
    }


# ---------------------------------------------------------------------------
# THE TRICKS: each one turns part of a safe email into a phishing one
# ---------------------------------------------------------------------------
# Every trick has the same shape: it takes the email, the brand and the random
# generator, changes the email, and appends a sentence to "red_flags" saying
# what it did. That sentence is shown to the player after they answer.

def trick_fake_link(email, brand, rng):
    """The core trick: the link LOOKS real but goes to a lookalike site."""

    # Pick one of the brand's lookalike domains.
    fake_domain = rng.choice(brand["fakes"])

    # Change only where the link really goes. "link_text" still shows the
    # real address, which is exactly how phishing links fool people.
    email["link_url"] = f"http://{fake_domain}/login"

    # Record the explanation for the player.
    email["red_flags"].append(
        f"The link shows {email['link_text']} but really goes to {fake_domain}."
    )


def trick_lookalike_sender(email, brand, rng):
    """The sender's address uses a lookalike domain instead of the real one."""

    fake_domain = rng.choice(brand["fakes"])
    email["sender_address"] = f"support@{fake_domain}"
    email["red_flags"].append(
        f"The sender is {email['sender_address']}, not an address at {brand['domain']}."
    )


def trick_urgency(email, brand, rng):
    """Pressure the reader into acting before they think."""

    # .insert(1, ...) puts the threat straight after the first paragraph.
    email["body"].insert(
        1,
        "URGENT: if you do not act within 24 hours, your account will be permanently closed.",
    )
    email["red_flags"].append(
        "It creates panic with a 24-hour deadline and a threat to close your account."
    )


def trick_generic_greeting(email, brand, rng):
    """A company you have an account with knows your name."""

    email["greeting"] = "Dear Valued Customer,"
    email["red_flags"].append(
        "It says 'Dear Valued Customer' instead of using your name."
    )


def trick_asks_for_password(email, brand, rng):
    """Replace the safety note with a request for secrets."""

    # body[-1] is the LAST paragraph, which in a safe email is SAFE_NOTE.
    email["body"][-1] = (
        "To confirm your identity, reply to this email with your password "
        "and date of birth."
    )
    email["red_flags"].append(
        "It asks for your password. Real companies never ask for it by email."
    )


def trick_dangerous_attachment(email, brand, rng):
    """Attach a program disguised as a document."""

    # .split()[0].lower() turns "Westmere Bank" into "westmere".
    name = brand["name"].split()[0].lower()
    email["attachment"] = f"{name}_details.pdf.exe"
    email["red_flags"].append(
        f"The attachment {email['attachment']} ends in .exe: it's a program, not a PDF."
    )


# The optional tricks, kept in a list so the randomizer can pick from them.
# (trick_fake_link is not in this list because phishing emails ALWAYS use it.)
EXTRA_TRICKS = [
    trick_lookalike_sender,
    trick_urgency,
    trick_generic_greeting,
    trick_asks_for_password,
    trick_dangerous_attachment,
]


# ---------------------------------------------------------------------------
# THE RANDOMIZER
# ---------------------------------------------------------------------------

def generate_email(player_name="Player", rng=random):
    """Make one random email, which may or may not be phishing.

    `rng` is the random-number generator. Normally it's the `random` module,
    but tests pass in random.Random(seed) so the results are repeatable.
    """

    # 1. Pick a company, then one of the emails that company sends.
    brand = rng.choice(BRANDS)
    template = rng.choice(brand["templates"])

    # 2. Start from a completely safe email.
    email = build_safe_email(brand, template, player_name)

    # 3. Flip the coin. rng.random() returns a number from 0 up to (not
    #    including) 1, so it is below 0.5 half of the time.
    email["is_phishing"] = rng.random() < PHISHING_CHANCE

    # 4. If the coin said phishing, poison the email.
    if email["is_phishing"]:

        # Every phishing email gets the disguised link.
        trick_fake_link(email, brand, rng)

        # rng.randint(1, 2) picks 1 or 2. rng.sample picks that many DIFFERENT
        # tricks from the list, so the same trick is never applied twice.
        extra_count = rng.randint(1, 2)
        for trick in rng.sample(EXTRA_TRICKS, k=extra_count):
            # A function stored in a list can be called like any other.
            trick(email, brand, rng)

    # 5. Hand back the finished email.
    return email


# ---------------------------------------------------------------------------
# SHOWING AND CHECKING EMAILS
# ---------------------------------------------------------------------------

def format_email(email):
    """Turn an email into text, the way an email app would display it.

    Note: it shows link_text, never link_url. The player must INSPECT the
    link to see where it really goes, just like hovering over a link.
    """

    lines = [
        f"From:    {email['sender_name']} <{email['sender_address']}>",
        f"Subject: {email['subject']}",
        "",                                     # an empty string = a blank line
        email["greeting"],
        "",
    ]

    # Add each paragraph followed by a blank line.
    for paragraph in email["body"]:
        lines.append(paragraph)
        lines.append("")

    # The button, with the address it CLAIMS to go to.
    lines.append(f"[ {email['button']} ]  {email['link_text']}")

    # Only show the attachment line if there is one.
    if email["attachment"]:
        lines.append("")
        lines.append(f"Attachment: {email['attachment']}")

    # "\n".join puts a newline between every line in the list.
    return "\n".join(lines)


def inspect_link(email):
    """What the player sees when they hover over / inspect the link."""

    return f"This link really goes to: {email['link_url']}"


def check_guess(email, guessed_phishing):
    """True if the player's guess matches the truth."""

    return guessed_phishing == email["is_phishing"]


def explain(email):
    """Return the lines explaining why the email was safe or phishing."""

    if email["is_phishing"]:
        # The red flags were written by the tricks as they were applied.
        return ["This email was PHISHING:"] + [f" - {flag}" for flag in email["red_flags"]]

    # For a safe email, point out what made it trustworthy.
    return [
        "This email was SAFE:",
        f" - The sender and the link both use the real domain, {email['brand_domain']}.",
        " - It greets you by name.",
        " - It doesn't rush you or ask for your password.",
    ]


# ---------------------------------------------------------------------------
# TERMINAL VERSION OF THE ROOM
# ---------------------------------------------------------------------------

def room2(player_name="Player"):

    print("\n================================")
    print("    ROOM 2: PHISHING DETECTOR")
    print("================================")

    print(f"\nYou'll see {EMAILS_PER_ROUND} emails. Decide whether each one is")
    print(f"SAFE or PHISHING. Get {PASS_MARK} right to unlock the room.")

    # Keep playing rounds until the player passes.
    while True:

        score = 0

        # range(1, 6) counts 1, 2, 3, 4, 5.
        for number in range(1, EMAILS_PER_ROUND + 1):

            email = generate_email(player_name)

            print(f"\n----- EMAIL {number} of {EMAILS_PER_ROUND} -----\n")
            print(format_email(email))

            # Ask until we get a guess (inspecting the link doesn't count).
            while True:
                print("\n1) Inspect link   2) It's SAFE   3) It's PHISHING")
                choice = input("> ").strip()

                if choice == "1":
                    print(inspect_link(email))
                elif choice in ("2", "3"):
                    # choice == "3" is True when they picked PHISHING.
                    guessed_phishing = choice == "3"
                    break
                else:
                    print("Please choose 1, 2 or 3.")

            if check_guess(email, guessed_phishing):
                score += 1
                print("\nCorrect!")
            else:
                print("\nNot quite.")

            # Always explain, whether they were right or wrong.
            for line in explain(email):
                print(line)

            input("\nPress Enter to continue...")

        print(f"\nYou scored {score} out of {EMAILS_PER_ROUND}.")

        if score >= PASS_MARK:
            print("Well done! You unlocked Room 2.")
            return True

        print(f"You need {PASS_MARK} to pass. Here's a new batch of emails...")
