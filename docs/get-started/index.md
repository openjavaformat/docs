# Get started

open-java-format runs in the build, on the command line, in the editor and in CI. Every route uses
the same formatter, so they all produce the same files; the one exception is the
`palantirJavaFormat` step of [Spotless](spotless.md#maven). Set up the ones your project needs.

!!! info "Requirements"

    The current version is **{{ ojf_version }}**. Everything except the native binaries needs Java 21 or
    later, and the Gradle plugin needs Gradle 9. The Maven plugin has version numbers of its own; the
    current one is **{{ maven_plugin_version }}**. On Java 17 to 20, the [Gradle plugin](gradle.md#builds-on-jdk-17),
    the [Maven plugin](maven.md#builds-on-jdk-17) and [Spotless](spotless.md#maven) take
    **{{ ojf_17_version }}**, built for Java 17.

## In the build

<div class="grid cards" markdown>

-   :simple-gradle:{ .lg .middle } __[Gradle plugin](gradle.md)__

    ---

    Formats the lines you changed with `formatDiff` and keeps IntelliJ IDEA on the same formatter
    version as the build.

-   :lucide-spray-can:{ .lg .middle } __[Spotless](spotless.md)__

    ---

    Works with Gradle through our plugin, and with Maven through a Spotless step that formats a
    little differently.

-   :simple-apachemaven:{ .lg .middle } __[Maven plugin](maven.md)__

    ---

    Formats the sources in every build, or fails the build in CI when they are not formatted.

</div>

## On the command line

The native binary needs no Java. Install it with a package manager, which keeps it current, or
download it. Once it is installed, [Command line](command-line/index.md) shows how to format files
and check them, with every option and exit code.

<div class="grid cards" markdown>

-   :lucide-wrench:{ .lg .middle } __[mise](command-line/mise.md)__

    ---

    macOS, Linux and Windows. Pins the version in the project's `mise.toml`, so everyone on the
    project formats with the same one.

-   :simple-homebrew:{ .lg .middle } __[Homebrew](command-line/homebrew.md)__

    ---

    macOS and Linux, from our tap. `brew upgrade` takes each new release.

-   :fontawesome-brands-windows:{ .lg .middle } __[Scoop](command-line/scoop.md)__

    ---

    Windows, from our bucket. Installs for your user, without administrator rights.

-   :simple-debian:{ .lg .middle } __[apt](command-line/apt.md)__

    ---

    Ubuntu and Debian, from our signed repository. `apt upgrade` takes each new release.

-   :lucide-download:{ .lg .middle } __[Download](command-line/download.md)__

    ---

    The native binary for Linux, macOS and Windows, or the runnable jar for every other platform
    with Java 21 or later. Every file comes with a checksum.

</div>

## In the editor

<div class="grid cards" markdown>

-   :simple-intellijidea:{ .lg .middle } __[IntelliJ IDEA](intellij-idea.md)__

    ---

    Makes Reformat Code run open-java-format instead of the IDE's own Java formatter.

-   :simple-eclipseide:{ .lg .middle } __[Eclipse](eclipse.md)__

    ---

    Adds open-java-format as a formatter implementation for the Java editor.

</div>

## In CI

<div class="grid cards" markdown>

-   :simple-githubactions:{ .lg .middle } __[GitHub Action and pre-commit](github-actions.md)__

    ---

    Fails a pull request, or stops a commit, when a Java file is not formatted.

</div>
