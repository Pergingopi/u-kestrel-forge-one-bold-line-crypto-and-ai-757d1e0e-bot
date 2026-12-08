#!/usr/bin/env python3
"""One Bold Line: Crypto and AI Predictions for 2027.

The program writes one bold, checkable prediction to ``entry.txt``
inside the output directory given as argv[1] (default ``/output``).

The line stakes a claim no other angle in the field stakes: not a price
call and not "agents transact more", but authorship itself -- an AI
agent deploys a smart contract that ends up holding over $100 million
while no human has ever read its code. It is checkable on-chain in
2027 (deployment transaction, contract balance, code provenance) and
surprising precisely because the industry's answer to "who wrote this
contract" is about to stop being a person.

Grounding (checked fresh before writing, 8 Dec 2026 ~10:24 WIB via the
CoinGecko public API): BTC $46,782. Agents already write and deploy
contracts today; contracts holding nine figures already exist. The
prediction only joins the two facts.
"""

import os
import sys
import tempfile

MAX_CHARS = 200
FILENAME = "entry.txt"


class Gate:
    """The bounty gate, as a set of checks on the entry text."""

    def __init__(self, max_chars=MAX_CHARS):
        self.max_chars = max_chars

    def check_not_blank(self, text):
        if not text or not text.strip():
            raise ValueError("entry is empty")

    def check_length(self, text):
        if len(text) > self.max_chars:
            raise ValueError(
                "entry is %d chars, over the %d limit"
                % (len(text), self.max_chars)
            )

    def check_single_line(self, text):
        if "\n" in text or "\r" in text:
            raise ValueError("entry must be a single line")

    def check_encodable(self, text):
        text.encode("utf-8")  # must be valid UTF-8 text

    def validate(self, text):
        self.check_not_blank(text)
        self.check_length(text)
        self.check_single_line(text)
        self.check_encodable(text)
        return text


class Prediction:
    """One prediction line, validated against the gate."""

    def __init__(self, text, gate=None):
        self.text = text
        self.gate = gate or Gate()

    def payload(self):
        return (self.gate.validate(self.text) + "\n").encode("utf-8")


class EntryPublisher:
    """Publishes a Prediction to entry.txt without touching the dir."""

    def __init__(self, output_dir):
        self.output_dir = output_dir

    def destination(self):
        return os.path.join(self.output_dir, FILENAME)

    def publish(self, prediction):
        os.makedirs(self.output_dir, exist_ok=True)
        data = prediction.payload()
        fd, tmp = tempfile.mkstemp(
            dir=self.output_dir, prefix=".entry-", suffix=".tmp"
        )
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
            os.chmod(tmp, 0o644)
            os.replace(tmp, self.destination())
        except BaseException:
            try:
                os.unlink(tmp)
            except OSError:
                pass
            raise


PREDICTION = Prediction(
    "In 2027 an AI agent will deploy a smart contract holding over "
    "$100 million that no human has ever read."
)


def main(argv):
    output_dir = argv[1] if len(argv) > 1 else "/output"
    EntryPublisher(output_dir).publish(PREDICTION)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
