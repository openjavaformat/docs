"""Reconcile docs pull requests using only trusted main code and GitHub API data."""

import json
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter

import releases

REPO = "openjavaformat/docs"
MAINTAINER = 214171  # abashev
DEPENDABOT = 49699333
BOT_PAT = os.environ.pop("BOT_PAT", None)


def manual(comments):
    return any(c["user"]["id"] == MAINTAINER and c["body"].strip() == "approve" for c in comments)


def routine(message):
    # Only the dependency list in the signed commit counts. An incomplete
    # list or a new metadata format falls back to maintainer approval.
    marker = "\n---\nupdated-dependencies:\n"
    if message.count(marker) != 1:
        return False
    metadata, end, _ = message.partition(marker)[2].partition("\n...\n")
    entry = (r"- dependency-name: \S+\n"
             r"  dependency-version: \S+\n"
             r"(?:  dependency-type: \S+\n)?"
             r"  update-type: version-update:semver-(?:patch|minor)\n")
    return bool(end and re.fullmatch(f"(?:{entry})+", metadata + "\n"))


def tracker(pr, diff):
    head = pr["head"]
    project = next((name for name in releases.TRACKERS if head["ref"].startswith(f"tracker/{name}/")), None)
    if not project or pr["user"]["id"] != MAINTAINER or diff["behind_by"]:
        return False
    if pr["base"]["sha"] != os.environ["GITHUB_SHA"]:
        return False
    files = diff["files"]
    if len(files) != 1 or files[0]["filename"] != "zensical.toml" or files[0]["status"] != "modified":
        return False
    text = releases.expected(project)
    if text == releases.SITE.read_text():
        return False
    expected = subprocess.check_output(["git", "hash-object", "--stdin"], input=text, text=True).strip()
    tree = api(f"git/trees/{head['sha']}")
    return any(item["path"] == "zensical.toml" and item["mode"] == "100644" and item["sha"] == expected
               for item in tree["tree"])


def matches_update(base, first, final):
    # A GitHub-signed merge may contain manual conflict resolutions. Reapply
    # only the signed bot patch to trusted main and compare the entire tree.
    patch = gh("api", f"repos/{REPO}/commits/{first}", "-H", "Accept: application/vnd.github.diff")
    with tempfile.TemporaryDirectory() as directory:
        env = dict(os.environ, GIT_INDEX_FILE=directory + "/index")
        subprocess.run(["git", "read-tree", base], env=env, check=True)
        applied = subprocess.run(["git", "apply", "--cached"], input=patch, text=True, env=env)
        return applied.returncode == 0 and subprocess.check_output(
            ["git", "write-tree"], text=True, env=env).strip() == final


def automatic(pr, diff):
    head = pr["head"]
    if (head["repo"] or {}).get("full_name") != REPO:
        return False

    commits = diff["commits"]
    if not commits or len(commits) != diff["ahead_by"] or commits[-1]["sha"] != head["sha"]:
        return False
    if pr["user"]["id"] != DEPENDABOT:
        return tracker(pr, diff)

    paths = [file["filename"] for file in diff["files"]]
    if not paths or not all(path == "requirements.txt" or path.startswith(".github/workflows/")
                            for path in paths):
        return False

    # Compare returns only commits absent from main. Accept a signed bot
    # update followed solely by GitHub merges from the base branch.
    if not all(c["commit"]["verification"]["verified"] and
               (c["committer"] or {}).get("login") == "web-flow" for c in commits):
        return False
    first = commits[0]
    if (first["author"] or {}).get("id") != DEPENDABOT or len(first["parents"]) != 1:
        return False
    unique = {c["sha"] for c in commits}
    for previous, merge in zip(commits, commits[1:]):
        parents = merge["parents"]
        if len(parents) != 2 or parents[0]["sha"] != previous["sha"] or parents[1]["sha"] in unique:
            return False
    return routine(first["commit"]["message"]) and (
        len(commits) == 1 or (
            not diff["behind_by"] and pr["base"]["sha"] == os.environ["GITHUB_SHA"]
            and matches_update(pr["base"]["sha"], first["sha"], commits[-1]["commit"]["tree"]["sha"])
        )
    )


def protected(rules):
    return any(rule["type"] == "pull_request" for rule in rules) and any(
        p["strict_required_status_checks_policy"]
        and {"build", "approval"} <= {
            item["context"] for item in p["required_status_checks"] if item.get("integration_id") == 15368
        }
        for rule in rules if rule["type"] == "required_status_checks"
        for p in [rule["parameters"]]
    )


def gh(*args, bot=False):
    env = os.environ.copy()
    if bot:
        env["GH_TOKEN"] = BOT_PAT
    return subprocess.check_output(["gh", *args], env=env, text=True)


def api(path, method="GET", bot=False, **fields):
    args = ["api", f"repos/{REPO}/{path}", "--method", method]
    for key, value in fields.items():
        args.extend(["-f", f"{key}={value}"])
    if path.endswith("/comments") or path.startswith("pulls?"):
        return [item for page in json.loads(gh(*args, "--paginate", "--slurp")) for item in page]
    return json.loads(gh(*args, bot=bot) or "null")


def request_merge(pr, approved):
    sha = pr["head"]["sha"]
    if approved:
        # gh may merge immediately if all required checks have passed.
        gh("pr", "merge", str(pr["number"]), "--repo", REPO, "--auto", "--squash",
           "--match-head-commit", sha, bot=True)
    else:
        # Only request auto-merge while waiting. Never fall back to a direct merge.
        gh("api", "graphql", "-f", "query=mutation($id:ID!, $sha:GitObjectID!) { "
           "enablePullRequestAutoMerge(input:{pullRequestId:$id,expectedHeadOid:$sha,"
           "mergeMethod:SQUASH}) { clientMutationId } }",
           "-f", "id=" + pr["node_id"], "-f", "sha=" + sha, bot=True)


def reconcile(pr, shared=False):
    number = pr["number"]
    path = f"pulls/{number}"
    current = api(path)
    if (current["state"] != "open" or current["base"]["ref"] != "main"
            or current["head"]["sha"] != pr["head"]["sha"]):
        return

    head = current["head"]
    sha = head["sha"]
    diff = api(f"compare/{current['base']['sha']}...{sha}")
    approved = not current["draft"] and not shared and (
        manual(api(f"issues/{number}/comments")) or automatic(current, diff)
    )
    state = "success" if approved else "pending"
    auto = current["auto_merge"]
    if auto and auto["merge_method"].lower() != "squash" and not current["draft"]:
        # Do this before releasing the required status. Re-enable below with
        # the same expected head SHA as for a newly opened PR.
        gh("pr", "merge", str(number), "--repo", REPO, "--disable-auto", bot=True)
        auto = None
    last = next((s for s in api(f"commits/{sha}/statuses") if s["context"] == "approval"), None)
    if not last or last["state"] != state or last["creator"]["login"] != "github-actions[bot]":
        api(f"statuses/{sha}", method="POST", context="approval", state=state,
            description="Approved" if approved else "Waiting for abashev to comment approve")
    print(f"#{number}: {state}")
    if current["draft"]:
        return
    if shared:
        print(f"::warning::#{number} shares a head with another PR. Use a distinct commit.")
        return
    if current["mergeable_state"] == "dirty":
        print(f"::warning::#{number} has conflicts.")
        return
    if diff["behind_by"]:
        if (head["repo"] or {}).get("full_name") != REPO and not current.get("maintainer_can_modify"):
            print(f"::warning::#{number} cannot be updated. Ask the fork owner to merge main.")
            return
        api(path + "/update-branch", method="PUT", bot=True, expected_head_sha=sha)
        return
    if not auto:
        request_merge(current, approved)


def main():
    if not BOT_PAT:
        sys.exit("Missing automation environment secret BOT_PAT")
    if not protected(api("rules/branches/main")):
        print("Waiting for the main ruleset with strict build and approval checks.")
        return
    prs = api("pulls?base=main&state=open")
    heads = Counter(pr["head"]["sha"] for pr in prs)
    failed = False
    for pr in prs:
        try:
            reconcile(pr, shared=heads[pr["head"]["sha"]] > 1)
        except subprocess.CalledProcessError:
            print(f"::error::Failed to reconcile #{pr['number']}. Check permissions and branch state.")
            failed = True
    sys.exit(int(failed))


if __name__ == "__main__":
    main()
