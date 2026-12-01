import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).resolve().parents[1] / ".github/scripts/tcm_prepare.py"
SPEC = importlib.util.spec_from_file_location("tcm_prepare", MODULE_PATH)
tcm_prepare = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tcm_prepare)


def pr(base="base-sha", head="head-sha", repository="org/repo"):
    return {
        "base": {"repo": {"full_name": repository}, "sha": base},
        "head": {"sha": head},
        "html_url": "https://github.com/org/repo/pull/42",
        "number": 42,
    }


class PrepareTests(unittest.TestCase):
    def test_records_pr_provenance_and_untruncated_diff(self):
        metadata, prompt = tcm_prepare.prepare(
            pr(), pr(), b"diff content", "Review safely", "org/repo"
        )
        self.assertEqual(metadata["base_sha"], "base-sha")
        self.assertEqual(metadata["head_sha"], "head-sha")
        self.assertFalse(metadata["diff_truncated"])
        self.assertFalse(metadata["diff_decoding_errors"])
        self.assertIn("Untrusted PR diff follows:\ndiff content", prompt)

    def test_bounds_and_reports_truncated_non_ascii_diff(self):
        diff = b"a" * (tcm_prepare.MAX_DIFF_BYTES - 1) + "é".encode()
        metadata, prompt = tcm_prepare.prepare(pr(), pr(), diff, "Review", "org/repo")
        self.assertTrue(metadata["diff_truncated"])
        self.assertTrue(metadata["diff_decoding_errors"])
        self.assertLessEqual(len(prompt.encode()), tcm_prepare.MAX_DIFF_BYTES + 1000)

    def test_rejects_other_repository_and_changed_shas(self):
        with self.assertRaisesRegex(ValueError, "base repository"):
            tcm_prepare.prepare(pr(repository="other/repo"), pr(), b"", "", "org/repo")
        for after in (pr(base="new-base"), pr(head="new-head")):
            with self.subTest(after=after):
                with self.assertRaisesRegex(ValueError, "changed"):
                    tcm_prepare.prepare(pr(), after, b"", "", "org/repo")

    def test_command_writes_metadata_and_prompt(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("before.json", "after.json"):
                (root / name).write_text(json.dumps(pr()), encoding="utf-8")
            (root / "diff").write_text("a change", encoding="utf-8")
            (root / "instructions").write_text("Review", encoding="utf-8")
            paths = [root / name for name in (
                "before.json", "after.json", "diff", "instructions", "metadata", "prompt"
            )]
            subprocess.run(
                [sys.executable, str(MODULE_PATH), *(str(path) for path in paths)],
                env={**os.environ, "GITHUB_REPOSITORY": "org/repo"},
                check=True,
            )
            self.assertEqual(json.loads((root / "metadata").read_text())["pr_number"], 42)
            self.assertIn("a change", (root / "prompt").read_text())


if __name__ == "__main__":
    unittest.main()
