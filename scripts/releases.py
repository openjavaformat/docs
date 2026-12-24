"""Generate and independently verify the version changes in tracker PRs."""

import json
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


def prepare(project):
    prs = read("pr", "list", "--repo", "openjavaformat/docs", "--base", "main",
               "--limit", "1000", "--json", "headRefName,isCrossRepository")
    if any(not pr["isCrossRepository"] and pr["headRefName"].startswith(f"tracker/{project}/")
           for pr in prs):
        print(f"A {project} release PR is already open.")
        return
    SITE.write_text(expected(project))


if __name__ == "__main__":
    prepare(sys.argv[1])
