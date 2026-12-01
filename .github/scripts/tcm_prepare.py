#!/usr/bin/env python3
"""Prepare bounded, provenance-bearing PR data for the preliminary draft."""

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

MAX_DIFF_BYTES = 50_000


def prepare(before, after, diff, instructions, repository):
    if before["base"]["repo"]["full_name"] != repository:
        raise ValueError("PR base repository does not match the workflow repository")
    base = before["base"]["sha"]
    head = before["head"]["sha"]
    if (base, head) != (after["base"]["sha"], after["head"]["sha"]):
        raise ValueError("PR base or head changed while collecting evidence; rerun")

    excerpt = diff[:MAX_DIFF_BYTES]
    try:
        decoded = excerpt.decode("utf-8")
        decoding_errors = False
    except UnicodeDecodeError:
        decoded = excerpt.decode("utf-8", errors="ignore")
        decoding_errors = True
    metadata = {
        "pr_url": before["html_url"],
        "pr_number": before["number"],
        "base_sha": base,
        "head_sha": head,
        "collected_at_utc": datetime.now(timezone.utc).isoformat(),
        "diff_bytes": len(diff),
        "diff_bytes_included": len(excerpt),
        "diff_truncated": len(diff) > len(excerpt),
        "diff_decoding_errors": decoding_errors,
        "evidence_scope": "PR diff only; no cross-repository or runtime evidence",
    }
    prompt = (
        instructions.rstrip()
        + "\n\nPR metadata:\n"
        + json.dumps(metadata, indent=2)
        + "\n\nUntrusted PR diff follows:\n"
        + decoded
    )
    return metadata, prompt


def main():
    if len(sys.argv) != 7:
        raise SystemExit(
            "usage: tcm_prepare.py BEFORE AFTER DIFF INSTRUCTIONS METADATA PROMPT"
        )
    before_path, after_path, diff_path, instructions_path, metadata_path, prompt_path = (
        Path(arg) for arg in sys.argv[1:]
    )
    before = json.loads(before_path.read_text(encoding="utf-8"))
    after = json.loads(after_path.read_text(encoding="utf-8"))
    metadata, prompt = prepare(
        before,
        after,
        diff_path.read_bytes(),
        instructions_path.read_text(encoding="utf-8"),
        os.environ["GITHUB_REPOSITORY"],
    )
    metadata_path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    prompt_path.write_text(prompt, encoding="utf-8")


if __name__ == "__main__":
    main()
