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

## Merging pull requests

Every pull request into `main` gets auto-merge when it is opened, but the required check `approve` is red
until abashev comments `approve` on it. Then forget it: `update-pr-branch.yml` keeps bringing its branch up
to date with `main`, and GitHub merges it once the build passes. The approval also covers later pushes. A
draft gets auto-merge with the comment: mark it ready for review first.

Dependabot's patch and minor updates and the version bumps of the `follow-*` workflows join the same queue
without a comment. Zensical, pinned in `requirements.txt`, is still pre-1.0, so that covers nearly every
release of it: if one changes the site, see the [changelog](https://zensical.org/docs/changelog/).

A pull request from a fork gets auto-merge with the comment. An approved one that falls behind `main` holds
up the queue: the bot cannot push to it. Its author has to update the branch, which can turn auto-merge
off; comment `approve` again then. To let the others pass, turn off its auto-merge.

All of this runs as the GitHub App `openjavaformat-bot`. The secrets `BOT_CLIENT_ID` and `BOT_PRIVATE_KEY`
must be in the Actions store and in the Dependabot store, the only one that runs started by Dependabot can
read. Set the App and the secrets up from
[github-settings-as-code](https://github.com/openjavaformat/github-settings-as-code#set-up-openjavaformat-bot).

## License

[Apache License 2.0](LICENSE), the same as open-java-format.
