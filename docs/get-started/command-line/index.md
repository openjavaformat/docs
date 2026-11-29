# Command line

The formatter comes as a native binary that needs no Java, and as a runnable jar for every platform
the binaries do not cover. A package manager installs the binary and keeps it current; the other way
is to download it from the release.

## Install

<div class="grid cards" markdown>

-   :lucide-wrench:{ .lg .middle } __[mise](mise.md)__

    ---

    macOS, Linux and Windows. Pins the version in the project's `mise.toml`, so everyone on the
    project formats with the same one.

-   :simple-homebrew:{ .lg .middle } __[Homebrew](homebrew.md)__

    ---

    macOS and Linux, from our tap. `brew upgrade` takes each new release.

-   :fontawesome-brands-windows:{ .lg .middle } __[Scoop](scoop.md)__

    ---

    Windows, from our bucket. Installs for your user, without administrator rights.

-   :simple-debian:{ .lg .middle } __[apt](apt.md)__

    ---

    Ubuntu and Debian, from our signed repository. `apt upgrade` takes each new release.

-   :lucide-download:{ .lg .middle } __[Download](download.md)__

    ---

    The native binary for Linux, macOS and Windows, or the runnable jar for every other platform
    with Java 21 or later. Every file comes with a checksum.

</div>

## Format and check

There is one style, so no flag chooses it. Version 2.98.0.1 needed `--ojf`: later versions still
accept it, print a warning and format as usual, so drop it from your scripts.

``` sh title="Format files in place"
open-java-format --replace src/main/java/com/example/Hello.java
```

``` sh title="Format every tracked Java file"
open-java-format --replace $(git ls-files '*.java')
```

``` sh title="Check without changing anything"
open-java-format --dry-run --set-exit-if-changed $(git ls-files '*.java')
```

The check prints the files that would change and exits with 1 if there are any, which is what a CI
step needs.

``` sh title="Format standard input"
cat Hello.java | open-java-format -
```

## Options

| Option | What it does |
| --- | --- |
| `--replace`, `-i` | Write the result back to the files instead of printing it |
| `--dry-run`, `-n` | Print the files that would change, change nothing |
| `--set-exit-if-changed` | Exit with 1 if anything would change |
| `-` | Format standard input to standard output |
| `--lines 5:10` | Format only these lines, counted from 1 |
| `--fix-imports-only` | Sort imports and remove unused ones, format nothing else |
| `--skip-sorting-imports` | Leave the import order alone |
| `--skip-removing-unused-imports` | Keep unused imports |
| `--skip-reflowing-long-strings` | Do not rewrap string literals that pass the column limit |
| `@file` | Read options and file names from a file |
| `--version`, `--help` | Print the version, or every option |

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Every file was formatted or checked without a problem |
| 1 | With `--set-exit-if-changed`: a file is not formatted |
| 2 | A file could not be read, parsed or written, or an option is wrong. The reason is on standard error |

A file that does not parse is left as it is. When a run hits both, a file that is not formatted and
one it cannot format, the exit code is 2.
