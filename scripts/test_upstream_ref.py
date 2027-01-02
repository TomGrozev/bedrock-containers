"""Run with: python3 -m unittest discover -s scripts"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("upstream-ref.py")

DOCKER_ANNOTATED = """target "docker-metadata-action" {}

variable "APP" {
  default = "example"
}

# renovate: datasource=docker depName=ghcr.io/example/example
variable "VERSION" {
  default = "1.2.3"
}

variable "SOURCE" {
  default = "https://github.com/example/example"
}
"""

GITHUB_RELEASE = """variable "APP" {
  default = "r3"
}

# renovate: datasource=github-releases depName=example/r3
variable "VERSION" {
  default = "2.11.1"
}
"""

GIT_REF = """variable "APP" {
  default = "fork"
}

# renovate: datasource=docker depName=ghcr.io/example/other
variable "REF" {
  default = "dab84453f4385e42c064aebac6bd120de36fe57c"
}
"""


class UpstreamRefTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def ref(self, text):
        path = self.dir / "docker-bake.hcl"
        path.write_text(text)
        return subprocess.run(
            [sys.executable, SCRIPT, path], capture_output=True, text=True
        )

    def test_docker_annotated_version_is_the_upstream_ref(self):
        result = self.ref(DOCKER_ANNOTATED)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "ghcr.io/example/example:1.2.3\n")

    def test_no_docker_annotated_version_prints_nothing(self):
        for text in (GITHUB_RELEASE, GIT_REF):
            with self.subTest(text=text.splitlines()[0]):
                result = self.ref(text)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, "")

    def test_unreadable_bake_file_is_an_error(self):
        result = subprocess.run(
            [sys.executable, SCRIPT, self.dir / "absent.hcl"], capture_output=True
        )
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b"")
        self.assertIn(b"::error::", result.stderr)


if __name__ == "__main__":
    unittest.main()
