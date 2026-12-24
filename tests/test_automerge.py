import unittest
from copy import deepcopy
from unittest.mock import patch

import automerge as m

PR = dict(number=31, user=dict(id=49699333), draft=False, state="open", auto_merge=None,
          base=dict(ref="main", sha="base"),
          head=dict(sha="head", repo=dict(full_name="openjavaformat/docs"), ref="dependabot/pip"))
COMMENT = dict(user=dict(id=214171, login="abashev"), body=" approve\n")
MESSAGE = """Bump zensical

---
updated-dependencies:
- dependency-name: zensical
  dependency-version: 0.1.6
  update-type: version-update:semver-patch
...

Signed-off-by: dependabot[bot]"""
COMMIT = dict(sha="head", author=PR["user"], committer=dict(login="web-flow"),
              commit=dict(verification=dict(verified=True), message=MESSAGE), parents=[dict(sha="base")])
DIFF = dict(ahead_by=1, behind_by=0, commits=[COMMIT], files=[dict(filename="requirements.txt")])


class Approval(unittest.TestCase):
    def test_exact_comment(self):
        self.assertTrue(m.manual([COMMENT]))
        for comments in [[], [dict(COMMENT, user=dict(id=123, login="abashev"))],
                         [dict(COMMENT, body="> approve")], [dict(COMMENT, body="Approve")]]:
            self.assertFalse(m.manual(comments))

    def test_tracker(self):
        pr = dict(PR, user=COMMENT["user"], head=dict(PR["head"], ref="tracker/open-java-format/42"))
        file = dict(filename="zensical.toml", status="modified")
        diff = dict(DIFF, files=[file])
        blob = dict(path="zensical.toml", mode="100644", sha="expected")
        with patch.dict(m.os.environ, GITHUB_SHA="base"), patch.object(m.releases, "expected", return_value="bump"), \
                patch.object(m.subprocess, "check_output", return_value="expected"), \
                patch.object(m, "api", return_value=dict(tree=[blob])):
            self.assertTrue(m.automatic(pr, diff))
            self.assertFalse(m.automatic(PR, diff))
            self.assertFalse(m.automatic(dict(pr, user=dict(id=42)), diff))
            self.assertFalse(m.automatic(dict(pr, base=dict(sha="other")), diff))
            self.assertFalse(m.automatic(pr, dict(diff, files=[file, file])))
            self.assertFalse(m.automatic(pr, dict(diff, behind_by=1)))
            blob["sha"] = "unexpected"
            self.assertFalse(m.automatic(pr, diff))

    def test_metadata(self):
        major = ("- dependency-version: 2.0.0\n  dependency-name: other\n"
                 "  update-type: version-update:semver-major\n")
        self.assertFalse(m.routine(MESSAGE.replace("- dependency-name:", major + "- dependency-name:")))
        self.assertFalse(m.routine(MESSAGE + MESSAGE))
        self.assertFalse(m.routine(MESSAGE.replace("...", "  unknown: true\n...")))
        for kind in ("minor", "patch"):
            self.assertTrue(m.routine(MESSAGE.replace("patch", kind)))
        for text in ("", MESSAGE.split("...")[0], MESSAGE.replace("patch", "major"), MESSAGE.replace("patch", "unknown"),
                     MESSAGE.replace("...", "- dependency-name: other\n..."),
                     MESSAGE.replace("...", "- dependency-name: other\n  update-type: version-update:semver-major\n...")):
            self.assertFalse(m.routine(text))

    def test_bot_and_base_updates(self):
        self.assertTrue(m.automatic(PR, DIFF))
        merge = dict(COMMIT, sha="next", author=COMMENT["user"],
                     parents=[dict(sha="head"), dict(sha="base")])
        updated = dict(PR, head=dict(PR["head"], sha="next"))
        diff = dict(DIFF, commits=[COMMIT, merge], ahead_by=2)
        merge["commit"] = dict(merge["commit"], tree=dict(sha="clean"))
        with patch.dict(m.os.environ, GITHUB_SHA="base"), patch.object(m, "matches_update",
                side_effect=lambda base, first, tree: tree == "clean"):
            self.assertTrue(m.automatic(updated, diff))
            merge["commit"]["tree"]["sha"] = "manual-resolution"
            self.assertFalse(m.automatic(updated, diff))
        for change in (dict(merge, parents=[dict(sha="head")]),
                       dict(merge, committer=None), dict(merge, parents=list(reversed(merge["parents"])))):
            self.assertFalse(m.automatic(updated, dict(diff, commits=[COMMIT, change])))

    def test_impostors(self):
        for pr in (dict(PR, user=COMMENT["user"]), dict(PR, head=dict(PR["head"], repo=None)),
                   dict(PR, head=dict(PR["head"], repo=dict(full_name="fork/docs")))):
            self.assertFalse(m.automatic(pr, DIFF))
        for change in (dict(COMMIT, author=None), dict(COMMIT, sha="stale"),
                       dict(COMMIT, commit=dict(COMMIT["commit"], verification=dict(verified=False)))):
            self.assertFalse(m.automatic(PR, dict(DIFF, commits=[change])))
        self.assertFalse(m.automatic(PR, dict(DIFF, ahead_by=2)))

    def test_signed_patch_must_recreate_the_entire_tree(self):
        git = m.subprocess.check_output
        base = git(["git", "mktree"], input="", text=True).strip()
        blob = git(["git", "hash-object", "-w", "--stdin"], input="bump\n", text=True).strip()
        tree = git(["git", "mktree"], input=f"100644 blob {blob}\ttest.txt\n", text=True).strip()
        patch_text = "diff --git a/test.txt b/test.txt\nnew file mode 100644\n--- /dev/null\n+++ b/test.txt\n@@ -0,0 +1 @@\n+bump\n"
        with patch.object(m, "gh", return_value=patch_text):
            self.assertTrue(m.matches_update(base, "bot", tree))
            self.assertFalse(m.matches_update(base, "bot", "unrelated"))


RULES = [dict(type="pull_request"), dict(type="required_status_checks", parameters=dict(
    strict_required_status_checks_policy=True,
    required_status_checks=[dict(context=k, integration_id=15368) for k in ("approval", "build")]))]


class Reconcile(unittest.TestCase):
    def setUp(self):
        self.pr = deepcopy(PR)
        self.pr["user"] = COMMENT["user"]
        self.pr["mergeable_state"] = "clean"
        self.comments = []
        self.diff = DIFF
        self.writes = []
        self.previous = []
        self.current = self.pr
        self.enterContext(patch.object(m, "api", self.api))
        self.merge = self.enterContext(patch.object(m, "request_merge"))

    def api(self, path, **kwargs):
        if kwargs:
            self.writes.append((path, kwargs))
            return
        return {"pulls/31": self.current, "issues/31/comments": self.comments,
                "compare/base...head": self.diff, "compare/base...new": self.diff,
                "commits/head/statuses": self.previous, "commits/new/statuses": []}[path]

    def test_rules(self):
        self.assertTrue(m.protected(RULES))
        self.assertFalse(m.protected([]))
        self.assertFalse(m.protected(RULES[1:]))
        change = deepcopy(RULES)
        change[1]["parameters"]["required_status_checks"][0]["integration_id"] = 42
        self.assertFalse(m.protected(change))
        change = deepcopy(RULES)
        change[1]["parameters"]["strict_required_status_checks_policy"] = False
        self.assertFalse(m.protected(change))

    def test_comment_survives_push_and_can_be_withdrawn(self):
        self.comments.append(COMMENT)
        m.reconcile(self.pr)
        self.assertEqual(self.writes[0][1]["state"], "success")
        self.assertEqual(self.writes[0][1]["description"], "Approved")
        self.merge.assert_called_once_with(self.pr, True)
        self.pr["head"]["sha"] = "new"
        m.reconcile(self.pr)
        self.assertEqual(self.writes[-1][0], "statuses/new")
        self.assertEqual(self.writes[-1][1]["state"], "success")
        self.comments.clear()
        m.reconcile(self.pr)
        self.assertEqual(self.writes[-1][1]["state"], "pending")
        self.assertEqual(self.writes[-1][1]["description"], "Waiting for abashev to comment approve")
        self.merge.assert_called_with(self.pr, False)

    def test_draft_revokes_status_without_updating_or_merging(self):
        self.current = dict(self.pr, draft=True)
        self.previous = [dict(context="approval", state="success", creator=dict(login="github-actions[bot]"))]
        self.diff = dict(DIFF, behind_by=1)
        m.reconcile(self.pr)
        self.assertEqual(len(self.writes), 1)
        self.assertEqual(self.writes[0][1]["state"], "pending")
        self.merge.assert_not_called()

    def test_stale(self):
        for data in (dict(state="closed"), dict(base=dict(ref="other")),
                     dict(head=dict(sha="other"))):
            self.current = dict(self.pr, **data)
            m.reconcile(self.pr)
        self.assertFalse(self.writes)
        self.merge.assert_not_called()

    def test_shared_head(self):
        self.comments.append(COMMENT)
        m.reconcile(self.pr, shared=True)
        self.assertEqual(self.writes[-1][1]["state"], "pending")
        self.merge.assert_not_called()

    def test_update_without_review(self):
        self.diff = dict(DIFF, behind_by=1)
        m.reconcile(self.pr)
        self.assertEqual(self.writes[-1], ("pulls/31/update-branch",
                         dict(method="PUT", bot=True, expected_head_sha="head")))

    def test_fork_conflict(self):
        self.diff = dict(DIFF, behind_by=1)
        self.pr["head"]["repo"] = dict(full_name="fork/docs")
        for state in ("dirty", "clean"):
            self.pr["mergeable_state"] = state
            m.reconcile(self.pr)
        self.assertTrue(all(path == "statuses/head" for path, _ in self.writes))

    def test_idempotent(self):
        self.previous = [dict(context="approval", state="pending", creator=dict(login="github-actions[bot]"))]
        self.pr["auto_merge"] = dict(merge_method="squash")
        m.reconcile(self.pr)
        self.assertFalse(self.writes)
        self.merge.assert_not_called()

    def test_correct_method_before_success(self):
        self.comments.append(COMMENT)
        for method in ("merge", "rebase"):
            self.pr["auto_merge"] = dict(merge_method=method)
            self.writes.clear()
            with patch.object(m, "gh", side_effect=lambda *args, **kw: self.writes.append(args)):
                m.reconcile(self.pr)
            self.assertIn("--disable-auto", self.writes[0])
            self.assertEqual(self.writes[1][1]["state"], "success")
            self.merge.assert_called_with(self.pr, True)


class Commands(unittest.TestCase):
    def test_api_pagination_and_writes(self):
        with patch.object(m, "gh", return_value='[[1],[2]]') as gh:
            self.assertEqual(m.api("issues/31/comments"), [1, 2])
            self.assertIn("--paginate", gh.call_args.args)
            gh.return_value = "{}"
            m.api("statuses/head", method="POST", context="approval")
            self.assertIn("context=approval", gh.call_args.args)
            self.assertFalse(gh.call_args.kwargs["bot"])

    def test_gates(self):
        with patch.object(m, "BOT_PAT", None), self.assertRaises(SystemExit):
            m.main()
        with patch.object(m, "BOT_PAT", "fake"), patch.object(m, "api", return_value=[]) as api:
            m.main()
            api.assert_called_once_with("rules/branches/main")

    def test_merge_commands(self):
        with patch.object(m, "gh") as gh:
            m.request_merge(PR, True)
            self.assertIn("--match-head-commit", gh.call_args.args)
            self.assertTrue(gh.call_args.kwargs["bot"])
            m.request_merge(dict(PR, node_id="ID"), False)
            self.assertEqual(gh.call_args.args[:2], ("api", "graphql"))
            self.assertIn("sha=head", gh.call_args.args)

    def test_write_token(self):
        with patch.object(m, "BOT_PAT", "bot"), patch.dict(m.os.environ, GH_TOKEN="read"), \
                patch.object(m.subprocess, "check_output") as run:
            m.gh("api", "user", bot=True)
            self.assertEqual(run.call_args.kwargs["env"]["GH_TOKEN"], "bot")
            m.gh("api", "user")
            self.assertEqual(run.call_args.kwargs["env"]["GH_TOKEN"], "read")
