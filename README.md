# openjavaformat.dev

Sources of <https://openjavaformat.dev>, the website of
[open-java-format](https://github.com/openjavaformat/open-java-format).

The site is built with [Zensical](https://zensical.org) and published on GitHub Pages. Pages live
in `docs/` as Markdown, and the whole configuration is `zensical.toml`.

## Editing a page

Every page has an **Edit this page** button. It opens the Markdown file of this repository in
GitHub's editor, and GitHub turns the change into a pull request, forking the repository first if
needed. The pull request is built in strict mode, so a broken link fails the check instead of
reaching the site.

The repository link in the site header deliberately points at the formatter, not here.

## Previewing locally

With [mise](https://mise.jdx.dev):

```bash
mise run serve
```

Without it:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
zensical serve
```

The preview runs on <http://localhost:8000> and reloads on save. `mise run build` runs the same
clean, strict build as CI.

## The playground

The Playground page formats code in the browser with the formatter compiled to WebAssembly. The module
is not in this repository: `scripts/fetch-playground.sh` downloads it from the GitHub release that
`ojf_version` names, checks it against that release's checksums, and unpacks it next to the page.
`docs.yml` runs it before every build, and `mise run serve` and `mise run build` run it through
`mise run playground`. A release without the module is a warning, not an error: the page then says
that the playground comes with the next release.

To try a module built locally, point `OJF_WASM_ZIP` at its zip:

```bash
OJF_WASM_ZIP=../open-java-format/open-java-format-wasm/build/distributions/open-java-format-wasm-<version>.zip mise run serve
```

## Publishing

A push to `main` runs `.github/workflows/docs.yml`, which builds the site and deploys it to GitHub
Pages. There is nothing to do by hand.

The custom domain is set in the repository's Pages settings. There is deliberately no `CNAME` file:
GitHub ignores it when a site is deployed by a workflow.

## Pull requests

Every ready PR to `main` gets squash auto-merge. The strict site build and
`approval` must both pass on an up-to-date branch. To approve a PR, including
your own, post a standalone `approve` comment as `abashev`. Approval persists
across **all** pushes, even later changes by a fork author. Edit or remove
every matching comment to withdraw it. Changes take effect when the main
workflow processes them. A merge already in progress may complete first.

Verified Dependabot patch and minor updates and exact release tracker edits
qualify automatically. Major and unknown updates wait for a comment. The
hourly trackers propose version changes to `zensical.toml` through PRs.
Resolve conflicts or update a read-only fork manually. Run **Reconcile pull
requests** from main to retry immediately. The workflow also runs hourly.

[Repository settings](https://github.com/openjavaformat/github-settings-as-code/blob/main/.github/repos/docs.yml)
define branch protection and the main-only `automation` environment. Apply
the environment first. Run `mise run gh:secrets` to load the existing
`BOT_PAT` from 1Password. It needs write access to Contents and Pull requests
in this repository and Workflows for workflow updates. Only trusted main
workflows use it to create or update branches and PRs and request merges.
The workflow token reads comments and posts commit statuses. PR builds
run with read-only permissions. Enable strict rules after rollout and check
the first automated merge and the subsequent Pages deployment.

Run the offline policy tests with
`PYTHONPATH=scripts python3 -m unittest discover -s tests`.

## License

[Apache License 2.0](LICENSE), the same as open-java-format.
