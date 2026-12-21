"""Write one half-asleep excuse for sleeping through an alarm."""

import os

ENTRY = (
    "I swear I got up at 7:04 — sat down to put my socks on, "
    "blacked out, and woke up holding one sock like evidence."
)


OUTPUT_DIR = "/output"
ENTRY_NAME = "entry.txt"


def main() -> None:
    # The gate wants one short line: keep the excuse in range before writing.
    assert 1 <= len(ENTRY) <= 140
    assert "\n" not in ENTRY
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    entry_path = os.path.join(OUTPUT_DIR, ENTRY_NAME)
    with open(entry_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(ENTRY + "\n")
    os.chmod(entry_path, 0o644)


if __name__ == "__main__":
    main()
