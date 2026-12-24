import unittest
from unittest.mock import patch

import releases as r

SITE = '''ojf_version = "21.2.0"
ojf_17_version = "17.1.0"
ojf_17_native_version = "21.1.4"
maven_plugin_version = "2.27.0.3"
'''


class Releases(unittest.TestCase):
    def test_select_lines(self):
        tags = ["17.1.0", "17.2.0", "17.2.2", "21.2.3", "21.2.10", "21.3.0"]
        self.assertEqual(r.bump(SITE, "open-java-format", "21.3.0", tags),
                         SITE.replace("21.2.0", "21.3.0").replace("17.1.0", "17.2.2")
                         .replace("21.1.4", "21.2.10"))

    def test_maven(self):
        self.assertEqual(r.bump(SITE, "fmt-maven-plugin", "2.27.0.10", []),
                         SITE.replace("2.27.0.3", "2.27.0.10"))

    def test_no_downgrades(self):
        self.assertEqual(r.bump(SITE, "open-java-format", "21.1.4", ["17.0.2", "21.1.3"]), SITE)
        self.assertEqual(r.bump(SITE, "fmt-maven-plugin", "2.27.0.3", []), SITE)
        with self.assertRaises(ValueError):
            r.bump(SITE, "fmt-maven-plugin", '2.27.0.4"\nother = "1', [])

    def test_no_duplicate(self):
        with patch.object(r, "read", return_value=[{"headRefName": "tracker/open-java-format/123",
                                                   "isCrossRepository": False}]), \
                patch.object(r, "expected") as expected:
            r.prepare("open-java-format")
            expected.assert_not_called()
