import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import releases as r

SITE = '''ojf_version = "21.2.0"
ojf_17_version = "17.1.0"
ojf_17_native_version = "21.1.4"
maven_plugin_version = "2.27.0.3"
'''


class Releases(unittest.TestCase):
    def test_release_list_only_for_formatter(self):
        releases = [dict(tagName="17.1.1", isDraft=False, isPrerelease=False),
                    dict(tagName="17.1.2", isDraft=True, isPrerelease=False),
                    dict(tagName="17.1.3", isDraft=False, isPrerelease=True)]
        with patch.object(r, "SITE") as site, patch.object(r, "read", side_effect=[
                dict(tagName="21.2.0"), releases, dict(tagName="2.27.0.3")]) as read:
            site.read_text.return_value = SITE
            self.assertEqual(r.expected("open-java-format"), SITE.replace("17.1.0", "17.1.1"))
            self.assertEqual(r.expected("fmt-maven-plugin"), SITE)
            self.assertEqual([c.args[1] for c in read.call_args_list], ["view", "list", "view"])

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

    def test_follow_up_release(self):
        project = "open-java-format"
        pr = dict(headRefName="tracker/open-java-format/123-1", headRefOid="abc",
                  isCrossRepository=False, author=dict(login="abashev"))
        file = dict(filename="zensical.toml", status="modified", sha="blob")
        diff = dict(behind_by=0, files=[file])
        a = SITE.replace("21.2.0", "21.2.1")
        b = SITE.replace("21.2.0", "21.2.2")
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        site, output = folder / "zensical.toml", folder / "output"
        self.enterContext(patch.object(r, "SITE", site))
        self.enterContext(patch.dict(r.os.environ, GITHUB_SHA="main", GITHUB_OUTPUT=str(output)))

        def run(latest, proposed=a):
            blob = dict(content=r.base64.b64encode(proposed.encode()))
            with patch.object(r, "read", side_effect=[[pr], diff, blob]), \
                    patch.object(r, "expected", return_value=latest):
                r.prepare(project)

        site.write_text(SITE)
        run(a)
        self.assertFalse(output.exists())
        with self.assertRaises(ValueError):
            run(b, a + "unrelated = true\n")
        with self.assertRaises(ValueError):
            run(b, a.replace("2.27.0.3", "2.27.0.4"))
        run(b)
        self.assertEqual(site.read_text(), b)
        self.assertEqual(output.read_text(), "branch=tracker/open-java-format/123-1\nhead=abc\n")
        pr["author"]["login"] = "other"
        with self.assertRaises(ValueError):
            run(b)
