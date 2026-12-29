#!/usr/bin/env python3
"""Print and verify the pre-registered roster/stimuli hash (JSON is YAML 1.2)."""
import argparse
import hashlib
import json
import pathlib
import sys
import unicodedata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("protocol", nargs="?", type=pathlib.Path,
                        default=pathlib.Path(__file__).with_name("protocol.yml"))
    args = parser.parse_args()
    try:
        protocol = json.loads(args.protocol.read_text(encoding="utf-8"))
        lines = [arm["name"] for arm in protocol["arms"]] + protocol["stimuli"]
        if not lines or any(not isinstance(line, str) or not line or "\n" in line or "\r" in line for line in lines):
            raise ValueError("arm names and stimuli must be nonempty single-line strings")
        data = "\n".join(unicodedata.normalize("NFC", line) for line in lines).encode("utf-8")
        actual = "sha256:" + hashlib.sha256(data).hexdigest()
        print(actual)
        if actual != protocol["prompt_hash"]:
            print("protocol hash mismatch", file=sys.stderr)
            return 1
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"invalid protocol: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
