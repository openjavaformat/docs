"""Generate and independently verify the version changes in tracker PRs."""

import base64
import json
import os
import re
import subprocess
import sys
from pathlib import Path

TRACKERS = ("open-java-format", "fmt-maven-plugin")
SITE = Path("zensical.toml")


def version(tag):
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+){2,3}", tag):
        raise ValueError("Unexpected release tag")
    return tuple(map(int, tag.split(".")))


def bump(site, project, latest, tags):
    def update(key, tag):
        nonlocal site
        pattern = rf'^{key} = "([^"]+)"$'
        current, = re.findall(pattern, site, re.MULTILINE)
        if tag and version(tag) > version(current):
            site = re.sub(pattern, f'{key} = "{tag}"', site, flags=re.MULTILINE)
            return tag
        return current

    def newest(prefix):
        return max((tag for tag in tags if tag.startswith(prefix)), key=version, default=None)

    if project == "fmt-maven-plugin":
        update("maven_plugin_version", latest)
    else:
        update("ojf_version", latest)
        java17 = update("ojf_17_version", newest("17."))
        # Java 17 uses the native binary from the corresponding 21.x line.
        update("ojf_17_native_version", newest(f"21.{version(java17)[1]}."))
    return site


def read(*args):
    return json.loads(subprocess.check_output(["gh", *args]))


def expected(project):
    repo = "openjavaformat/" + project
    latest = read("release", "view", "--repo", repo, "--json", "tagName")["tagName"]
    tags = []
    if project == "open-java-format":
        releases = read("release", "list", "--repo", repo, "--limit", "1000",
                        "--json", "tagName,isDraft,isPrerelease")
        tags = [r["tagName"] for r in releases if not r["isDraft"] and not r["isPrerelease"]]
    return bump(SITE.read_text(), project, latest, tags)


def version_only(project, original, proposed, latest):
    keys = "maven_plugin_version" if project == "fmt-maven-plugin" else "ojf_version|ojf_17_version|ojf_17_native_version"
    pattern = rf'^({keys}) = "([0-9.]+)"$'
    def values(text):
        return {key: version(tag) for key, tag in re.findall(pattern, text, re.MULTILINE)}

    before, after, target = map(values, (original, proposed, latest))
    return (re.sub(pattern, r"\1", original, flags=re.MULTILINE) ==
            re.sub(pattern, r"\1", proposed, flags=re.MULTILINE)
            and before.keys() == after.keys() == target.keys()
            and all(before[key] <= tag <= target[key] for key, tag in after.items()))


def prepare(project):
    prs = read("pr", "list", "--repo", "openjavaformat/docs", "--base", "main",
               "--limit", "1000", "--json", "headRefName,headRefOid,isCrossRepository,author")
    existing = [p for p in prs if not p["isCrossRepository"] and
                p["headRefName"].startswith(f"tracker/{project}/")]
    latest = expected(project)
    if existing:
        pr, = existing
        branch, sha = pr["headRefName"], pr["headRefOid"]
        if pr["author"]["login"] != "abashev" or not re.fullmatch(rf"tracker/{project}/\d+-\d+", branch):
            raise ValueError("Unexpected tracker branch or author")
        repo = "repos/openjavaformat/docs"
        diff = read("api", f"{repo}/compare/{os.environ['GITHUB_SHA']}...{sha}")
        if diff["behind_by"]:
            return  # Reconcile pull requests will merge main first.
        file, = diff["files"]
        if file["filename"] != SITE.name or file["status"] != "modified":
            raise ValueError("Unexpected tracker changes")
        blob = read("api", f"{repo}/git/blobs/{file['sha']}")
        proposed = base64.b64decode(blob["content"]).decode()
        if proposed == latest:
            return
        if not version_only(project, SITE.read_text(), proposed, latest):
            raise ValueError("Tracker contains edits outside the expected version range")
        with open(os.environ["GITHUB_OUTPUT"], "a") as output:
            print(f"branch={branch}\nhead={sha}", file=output)
    SITE.write_text(latest)


if __name__ == "__main__":
    prepare(sys.argv[1])
