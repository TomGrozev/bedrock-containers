"""Run with: python3 -m unittest discover -s scripts"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GATE = Path(__file__).with_name("grype-gate.py")


def finding(vuln, severity="High"):
    return {
        "vulnerability": {"id": vuln, "severity": severity},
        "artifact": {"name": "pkg", "version": "1.0"},
    }


CRIT = finding("CVE-1", "Critical")
HIGH_A = finding("CVE-2")
HIGH_B = finding("CVE-3")


class GateTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.summary = self.dir / "summary.md"

    def report(self, name, content):
        path = self.dir / name
        if not isinstance(content, str):
            content = json.dumps({"matches": content})
        path.write_text(content)
        return path

    def gate(self, new, published=None, upstream=None):
        args = [self.report("new.json", new)]
        if published is not None:
            args.append(self.report("published.json", published))
        if upstream is not None:
            args += ["--upstream", self.report("upstream.json", upstream)]
        return subprocess.run(
            [sys.executable, GATE, *args],
            capture_output=True,
            text=True,
            env={**os.environ, "GITHUB_STEP_SUMMARY": str(self.summary)},
        )

    def assert_exit(self, code, new, published=None, upstream=None):
        result = self.gate(new, published, upstream)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout

    def test_clean_publishes_without_warning(self):
        out = self.assert_exit(0, [finding("CVE-9", "Medium")])
        self.assertNotIn("::warning::", out)

    def test_fewer_with_equal_criticals_publishes_and_lists_the_rest(self):
        out = self.assert_exit(0, [CRIT, HIGH_A], [CRIT, HIGH_A, HIGH_B])
        self.assertIn("::warning::", out)
        self.assertIn("CVE-2", self.summary.read_text())

    def test_fewer_but_more_criticals_blocks(self):
        self.assert_exit(1, [CRIT], [HIGH_A, HIGH_B])

    def test_same_as_published_publishes_with_warning(self):
        out = self.assert_exit(0, [CRIT, HIGH_A], [CRIT, HIGH_A])
        self.assertIn("::warning::", out)

    def test_same_total_but_more_criticals_blocks(self):
        self.assert_exit(1, [CRIT], [HIGH_A])

    def test_worse_blocks(self):
        out = self.assert_exit(1, [HIGH_A, HIGH_B], [HIGH_A])
        self.assertIn("worse than the published image", out)

    def test_findings_with_nothing_published_or_upstream_block(self):
        out = self.assert_exit(1, [HIGH_A])
        self.assertIn("no published or upstream image to compare with", out)

    def test_first_publish_better_than_upstream_publishes_naming_upstream(self):
        out = self.assert_exit(0, [CRIT, HIGH_A], upstream=[CRIT, HIGH_A, HIGH_B])
        self.assertIn("fewer high+critical findings than the upstream image", out)
        self.assertIn("- upstream image: 1 critical, 2 high", out)
        self.assertNotIn("published image", out)

    def test_first_publish_fewer_than_upstream_but_more_criticals_blocks(self):
        out = self.assert_exit(1, [CRIT], upstream=[HIGH_A, HIGH_B])
        self.assertIn("not better than the upstream image", out)

    def test_first_publish_equal_to_upstream_blocks(self):
        out = self.assert_exit(1, [HIGH_A], upstream=[HIGH_A])
        self.assertIn("not better than the upstream image", out)

    def test_published_and_upstream_are_mutually_exclusive(self):
        result = self.gate([HIGH_A], published=[HIGH_A], upstream=[HIGH_A])
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)

    def test_unreadable_upstream_report_is_an_error(self):
        for content in ("", "not json", "{}", '{"matches": {}}', '{"matches": [{}]}'):
            with self.subTest(content=content):
                self.assert_exit(2, [HIGH_A], upstream=content)
        result = subprocess.run(
            [sys.executable, GATE, self.report("new.json", [HIGH_A]), "--upstream", self.dir / "absent.json"],
            capture_output=True,
        )
        self.assertEqual(result.returncode, 2)

    def test_duplicates_count_once(self):
        # Counted per match, the new image would look worse than the published one.
        self.assert_exit(0, [HIGH_A, HIGH_A, HIGH_A], [HIGH_A, HIGH_B])

    def test_unreadable_published_report_is_an_error(self):
        for content in ("", "not json", "{}", '{"matches": {}}', '{"matches": [{}]}'):
            with self.subTest(content=content):
                self.assert_exit(2, [HIGH_A], content)
        result = subprocess.run(
            [sys.executable, GATE, self.report("new.json", [HIGH_A]), self.dir / "absent.json"],
            capture_output=True,
        )
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
