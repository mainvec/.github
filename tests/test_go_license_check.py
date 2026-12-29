"""Regression tests for the Go license checker embedded in license-and-vuln-check.yml.

Run with: python3 -m unittest discover -s tests -v
"""

import os
import pathlib
import re
import subprocess
import sys
import tempfile
import textwrap
import unittest

WORKFLOW = pathlib.Path(__file__).parent.parent / ".github/workflows/license-and-vuln-check.yml"


def checker_source():
    """Return the checker exactly as the workflow writes it to disk."""
    m = re.search(
        r"^ *cat <<'PY' > /tmp/check_go_licenses\.py\n(.*?)^ *PY$",
        WORKFLOW.read_text(),
        re.S | re.M,
    )
    if not m:
        raise AssertionError("Go license checker not found in the workflow")
    return textwrap.dedent(m.group(1))


class GoLicenseCheckTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = pathlib.Path(tmp.name) / "repo"
        self.repo.mkdir()
        self.script = pathlib.Path(tmp.name) / "check.py"
        self.script.write_text(checker_source())
        subprocess.run(["git", "init", "-q"], cwd=self.repo, check=True)
        self.add_module("core", "example.com/acme/app/core")
        self.add_module("cli", '"example.com/acme/app/cli" // quoted')

    def add_module(self, directory, module, track=True):
        path = self.repo / directory
        path.mkdir(parents=True)
        (path / "go.mod").write_text(f"module {module}\n\ngo 1.26\n")
        if track:
            subprocess.run(["git", "add", f"{directory}/go.mod"], cwd=self.repo, check=True)

    def check(self, *rows):
        env = dict(
            os.environ,
            ALLOWED="MIT,Apache-2.0",
            EXCEPTIONS_PATH=str(self.repo / ".license-exceptions.yaml"),
            REPO_ROOT=str(self.repo),
        )
        return subprocess.run(
            [sys.executable, str(self.script)],
            input="".join(f"{pkg},Unknown,{lic}\n" for pkg, lic in rows),
            env=env, cwd=self.repo / "core", capture_output=True, text=True,
        )

    def assert_passes(self, *rows):
        r = self.check(*rows)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def assert_rejects(self, pkg, lic):
        r = self.check((pkg, lic))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(f"{pkg}: {lic}", r.stdout)

    def test_own_module_with_unrecognized_license_passes(self):
        self.assert_passes(
            ("example.com/acme/app/core", "Unknown"),
            ("example.com/acme/app/core/internal/db", "Unknown"),
            ("example.com/dep", "MIT"),
        )

    def test_sibling_module_passes(self):
        self.assert_passes(("example.com/acme/app/cli/cmd", "Unknown"))

    def test_third_party_unknown_or_disallowed_fails(self):
        self.assert_rejects("example.com/dep", "Unknown")
        self.assert_rejects("example.com/dep", "GPL-3.0")

    def test_path_sharing_only_a_text_prefix_fails(self):
        self.assert_rejects("example.com/acme/app/core-extras", "Unknown")

    def test_disallowed_code_copied_into_own_module_fails(self):
        self.assert_rejects("example.com/acme/app/core/copied", "GPL-3.0")

    def test_untracked_and_third_party_go_mod_files_are_not_own_modules(self):
        self.add_module("node_modules/x", "example.com/untracked", track=False)
        self.add_module("third_party/y", "example.com/forked")
        self.assert_rejects("example.com/untracked", "Unknown")
        self.assert_rejects("example.com/forked", "Unknown")

    def test_reviewed_exception_passes(self):
        (self.repo / ".license-exceptions.yaml").write_text("exceptions:\n  - package: example.com/dep\n")
        self.assert_passes(("example.com/dep/sub", "LGPL-3.0"))


if __name__ == "__main__":
    unittest.main()
