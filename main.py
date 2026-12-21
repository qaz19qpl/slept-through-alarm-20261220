"""Write one half-asleep excuse for sleeping through an alarm.

The deliverable is a single short line in ``/output/entry.txt``. This
module keeps that contract strict: the excuse is validated before it is
written, written atomically so a crash can never leave a truncated file
behind, and read back afterwards to prove the bytes on disk are exactly
the intended entry.
"""

import os
import tempfile

ENTRY = (
    "I swear I got up at 7:04 — sat down to put my socks on, "
    "blacked out, and woke up holding one sock like evidence."
)

OUTPUT_DIR = "/output"
ENTRY_NAME = "entry.txt"

# The gate wants one short line; these bounds mirror that requirement.
MIN_LENGTH = 1
MAX_LENGTH = 140


def validate(entry: str) -> str:
    """Return ``entry`` unchanged if it satisfies the one-line contract.

    Raises:
        ValueError: if the entry is empty, overlong, multi-line, or
            padded with leading/trailing whitespace that would make the
            written line differ from the intended excuse.
    """
    if not isinstance(entry, str):
        raise ValueError(f"entry must be str, got {type(entry).__name__}")
    if entry != entry.strip():
        raise ValueError("entry must not have leading/trailing whitespace")
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be a single line")
    if not MIN_LENGTH <= len(entry) <= MAX_LENGTH:
        raise ValueError(
            f"entry length {len(entry)} outside "
            f"[{MIN_LENGTH}, {MAX_LENGTH}] characters"
        )
    return entry


def write_entry(entry: str, output_dir: str = OUTPUT_DIR) -> str:
    """Atomically write ``entry`` plus a trailing newline; return the path.

    The text goes to a temporary file in the same directory, is flushed
    and fsynced, then renamed over the target with ``os.replace`` so
    readers only ever see the old file or the complete new one.
    """
    validate(entry)
    os.makedirs(output_dir, exist_ok=True)
    entry_path = os.path.join(output_dir, ENTRY_NAME)
    payload = entry + "\n"

    fd, tmp_path = tempfile.mkstemp(
        dir=output_dir, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, entry_path)
    except BaseException:
        # Never leave a stray temp file behind on failure.
        try:
            os.unlink(tmp_path)
        except FileNotFoundError:
            pass
        raise

    # Read back and verify: success means the exact bytes are on disk,
    # not merely that the write call returned.
    with open(entry_path, encoding="utf-8", newline="") as handle:
        on_disk = handle.read()
    if on_disk != payload:
        raise IOError(
            f"verification failed: {entry_path} contains {on_disk!r}, "
            f"expected {payload!r}"
        )
    return entry_path


def main() -> None:
    write_entry(ENTRY)


if __name__ == "__main__":
    main()
