#!/usr/bin/env python3
"""Write one cold brew concentrate recipe (<=180 chars) to /output/entry.txt.

Formula: 100g coffee to 600g water (1:6) steeped cold for 16h gives a true
concentrate; diluting 1:1 lands near a normal drinking strength (~1:12).
The bitterness secret is mechanical, not an additive: squeezing the grounds
forces bitter fines through the paper, so the brew is left to drip.
"""

import os
import re
import stat
import sys
import tempfile

RECIPE = (
    "Stir 100g coffee, coarse as raw sugar, into 600g cold water (1:6) "
    "in jar till wet. Cover, fridge 16h. Paper-strain; secret: never "
    "squeeze grounds, bitter fines. Dilute 1:1 water."
)
OUTPUT = "/output/entry.txt"


def main() -> None:
    # Atomic write: mkstemp creates the file 0600, so chmod to 0644 must
    # happen before the rename or the entry lands unreadable (mode 0600).
    directory = os.path.dirname(OUTPUT)
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(RECIPE)
        os.chmod(tmp, 0o644)
        os.replace(tmp, OUTPUT)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def self_test() -> None:
    main()
    with open(OUTPUT, "rb") as f:
        first = f.read()
    main()
    with open(OUTPUT, "rb") as f:
        second = f.read()
    text = first.decode("utf-8")  # raises unless valid UTF-8
    assert first == second, "rerun not byte-identical"
    assert 1 <= len(text) <= 180, f"length {len(text)} outside 1..180"
    assert "\n" not in text and "\r" not in text, "not a single line"
    assert stat.S_IMODE(os.stat(OUTPUT).st_mode) == 0o644, "mode is not 0644"
    assert len(re.findall(r"\d+g\b", text)) >= 2, "need coffee and water grams"
    assert "coarse" in text, "missing grind cue"
    assert re.search(r"\d+h\b", text), "missing steep time"
    assert "1:1" in text, "missing dilution ratio"
    assert "secret" in text and "squeeze" in text, "missing bitterness secret"
    print(f"self-test OK: {len(text)} chars, single line, UTF-8, mode 0644, "
          "byte-identical reruns, all required elements present")


if __name__ == "__main__":
    if "--self-test" in sys.argv[1:]:
        self_test()
    else:
        main()
