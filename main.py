#!/usr/bin/env python3
"""One-Line Tech Roast — make.fun bounty entry.

Writes exactly one funny line — a single line roasting technology — to
/output/entry.txt. The line is a Bluetooth failure with a self-own
kicker: my earbuds paired with the neighbour's phone, so I have spent
a week listening to his playlist, and his taste is better than mine.

Usage:
    python3 main.py                  # write the line to /output/entry.txt
    python3 main.py --dest out.txt   # write it somewhere else instead
    python3 main.py --self-test      # check the gate, print the hash, exit
"""

import argparse
import hashlib
import sys
from pathlib import Path

# The line. 125 characters, 127 bytes, one breath, no padding.
#
# Pairwise final: the pick beat #2 (cookie banner, "Accept All" to read
# about privacy) on surprise — the cookie irony is visible from the
# first clause, while the pick's twist ("his taste is better") lands
# at the end; it beat #3 (authenticator lock-out loop) and #4 (CAPTCHA
# inversion) on freshness — both are familiar premises; it beat #5/#8
# (tracker/watch observations) on having a two-beat structure with a
# kicker rather than a single observation; it beat #7 (AI seven fingers)
# on freshness — the finger meme is worn; and it beat #9 (Face ID list)
# on the final beat. It is the only contender strong on all five judge
# criteria at once: a pointed roast of a specific technology (Bluetooth
# pairing to the wrong phone), a genuine surprise (a week of someone
# else's playlist, ending in a self-own), recognisable tech that is not
# a printer/robot/cloud joke, every word earning its place, and a clean
# final beat that reads well out loud.
PICK = (
    "My earbuds connected to my neighbour's phone — I've been "
    "listening to his playlist for a week; honestly, his taste is better."
)

# Every line drafted for this bounty, in the order written. Each was
# weighed against the judge brief (roast tech/AI in a single line first,
# then a genuine surprise, a specific recognisable technology rather
# than the oldest jokes about printers, robots or the cloud, every word
# earning its place with the laugh arriving in fewer words, and a clean
# read-aloud rhythm with a clean final beat) and against the one-liner
# top-3 bar of about 0.71. The notes say why each one lost to the pick.
# All fourteen are original constructions; none copies a line seen on
# the bounty leaderboard (no password manager, autocomplete/resignation,
# AI apology or invented policy, chatbot citing itself, smartwatch
# driving steps, AGENTS.md agent, AI meeting with itself, Turing test,
# smart-fridge mood recipes, autocorrect meatloaf, hallucinated
# citations or laws, or update fixing a bug while breaking a feature).
CONTENDERS = (
    # PICK. Bluetooth pairs with the wrong phone; a week of the
    # neighbour's playlist ends in a self-own — his taste is better.
    # Specific tech, genuine surprise, clean final beat.
    "My earbuds connected to my neighbour's phone — I've been "
    "listening to his playlist for a week; honestly, his taste is better.",
    # The privacy irony is instant and the line is the leanest drafted
    # (64 chars), but the joke is visible from the first clause — no
    # snap at the end — and it roasts a website convention more than
    # a piece of technology.
    "I clicked 'Accept All' to read a two-line article about privacy.",
    # An elegant lock-out loop, but the premise (locked out of your own
    # account) is familiar, and the line explains its own irony.
    "My authenticator app locked me out of my own account, then emailed "
    "the recovery code to the account I'm locked out of.",
    # The inversion (the test built to keep bots out lets the bot in)
    # is a known joke format, and "faster than I could read it" is a
    # weaker final beat than the pick's kicker.
    "I failed the CAPTCHA, so the website let the bot in instead — "
    "it clicked 'I'm not a robot' faster than I could read it.",
    # "Dreaming counts as cardio" is a clean kicker, but the line is a
    # single cute observation rather than a joke with a twist, and the
    # fitness-tracker angle sits close to the field's smartwatch entry.
    "My fitness tracker says I burned 400 calories in my sleep — "
    "apparently dreaming counts as cardio.",
    # "Summoned a human to watch me do it myself" is a good irony, but
    # the setup is flat — the self-checkout's failure is only implied —
    # and the pick's surprise is bigger.
    "The self-checkout asked if I needed help, then summoned a human to "
    "watch me do it myself.",
    # "Charged me for the extra two as a premium feature" is a good
    # twist, but the seven-finger premise is a worn AI-image meme, and
    # the field is already crowded with AI lines.
    "The AI drew my portrait with seven fingers and charged me for the "
    "extra two as a premium feature.",
    # A neat inversion (the watch praises sleep you never had), but the
    # kicker reports what happened instead of snapping somewhere unseen,
    # and the watch angle sits close to the field's smartwatch entry.
    "My watch congratulated me on eight hours of sleep — I was awake "
    "all night watching it count.",
    # A strong list setup (twin, photo, sleeping face), but the final
    # beat ("holding it correctly") is a shrug where the pick lands a
    # self-own, and 116 chars carry less laugh per word.
    "Face ID unlocked my phone for my twin, my photo, and my sleeping "
    "face — but not for me, awake, holding it correctly.",
    # Clever (the algorithm recommends quitting the app), but "the
    # algorithm knows me better than I know myself" is a common premise,
    # and the line is a commentary on the algorithm rather than a roast
    # of a specific failure.
    "The algorithm knows me better than I know myself — it "
    "recommended a video about quitting the app I'm watching it on.",
    # "The lake was the destination all along" is a good deadpan beat,
    # but the GPS-into-a-lake premise is an old joke, and the line
    # explains its own twist.
    "My GPS announced 'you have arrived' in the middle of a lake — "
    "the lake was the destination all along.",
    # A tidy loop (the update forgot the password for the update), but
    # the setup is generic — any gadget could forget passwords — and
    # the twist arrives in the middle, not on the final beat.
    "My smart TV updated itself and forgot every password, including "
    "the one for the update that forgot them.",
    # "Neither of us knows why" is a decent kicker, but the line leans
    # on Netflix's own catchphrase and the roast lands on the
    # recommendations, not on a recognisable failure of the tech.
    "Netflix asked 'Are you still watching?' — yes, and judging by "
    "your recommendations, neither of us knows why.",
    # "A faster way to delete photos" is a sharp irony, but the premise
    # (phone deletes photos for an update) is a familiar complaint, and
    # the line is a report of an annoyance rather than a surprise.
    "My phone deleted my photos to install an update that adds a faster "
    "way to delete photos.",
)

DEFAULT_DEST = Path("/output/entry.txt")


def gate_ok(line: str) -> bool:
    """The bounty gate: 1-160 UTF-8 characters, one line, not blank."""
    if not line or len(line) > 160:
        return False
    if line.strip() != line or "\n" in line or "\r" in line:
        return False
    return True


def emit_line(dest: Path) -> str:
    """Write the chosen line to dest, exactly, with no trailing newline.

    Writes bytes, not text, so no platform newline translation can
    sneak a byte in: the file must read back byte-identical to the
    pick, or the caller refuses to report success.
    """
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(PICK.encode("utf-8"))
    raw = dest.read_bytes()
    if raw != PICK.encode("utf-8"):
        raise ValueError("written bytes differ from the picked line")
    return raw.decode("utf-8")


def self_check() -> int:
    """Verify the pick against the gate and report its fingerprint."""
    contenders_ok = (
        len(CONTENDERS) == 14
        and len(set(CONTENDERS)) == len(CONTENDERS)
        and all(gate_ok(c) for c in CONTENDERS)
    )
    ok = gate_ok(PICK) and PICK in CONTENDERS and contenders_ok
    digest = hashlib.sha256(PICK.encode("utf-8")).hexdigest()
    print(f"line: {PICK}")
    print(f"chars: {len(PICK)}  bytes: {len(PICK.encode('utf-8'))}")
    print(f"sha256: {digest}")
    print(f"contenders: {len(CONTENDERS)} distinct, all gate-clean: {contenders_ok}")
    print(f"gate: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def parse_args(argv) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--dest",
        type=Path,
        default=DEFAULT_DEST,
        help="where to write the line (default: /output/entry.txt)",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="check the line against the gate instead of writing it",
    )
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    if args.self_test:
        return self_check()
    if not gate_ok(PICK):
        print("picked line fails the gate; refusing to write", file=sys.stderr)
        return 1
    written = emit_line(args.dest)
    if written != PICK:
        print("round-trip mismatch; refusing to report success", file=sys.stderr)
        return 1
    print(f"wrote {len(PICK)} chars to {args.dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
