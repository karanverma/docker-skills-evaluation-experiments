from __future__ import annotations

import unittest
from pathlib import Path

import yaml


class PublicationCheckTests(unittest.TestCase):
    def test_fixture_detected_as_name_mismatch(self):
        fixture = Path(__file__).parent / "fixtures" / "broken"
        catalog = yaml.safe_load((fixture / "catalog.yaml").read_text())
        sid = catalog["skills"][0]["id"]
        metadata = yaml.safe_load((fixture / "skills" / "example-skill" / "skill.yaml").read_text())
        self.assertEqual(metadata["name"], "wrong-name")
        self.assertNotEqual(metadata["name"], sid)


if __name__ == "__main__":
    unittest.main()
