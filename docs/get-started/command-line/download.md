# Download

Every release has a native binary for each platform it covers, and a runnable jar for all the rest.
Take the file by hand when none of the package managers fits: [mise](mise.md),
[Homebrew](homebrew.md), [Scoop](scoop.md) and [apt](apt.md) install the same binary and keep it
current.

Pick the file for your platform from the
[latest release](https://github.com/openjavaformat/open-java-format/releases/latest).

| Platform | File |
| --- | --- |
| Linux x86-64, glibc | `open-java-format-linux-glibc_x86-64` |
| Linux AArch64, glibc | `open-java-format-linux-glibc_aarch64` |
| macOS, Apple silicon | `open-java-format-macos_aarch64` |
| macOS, Intel | `open-java-format-macos_x86-64` |
| Windows, x86-64 | `open-java-format-windows_x86-64.exe` |
| Anything else with Java 21 or later | `open-java-format-{{ ojf_version }}-all.jar` |

The Linux binaries need glibc 2.34 or later. There is no native binary for Windows on ARM, but
Windows 11 runs the x64 one under emulation. For musl-based Linux such as Alpine there is none: use
the jar there.

## Native binary

``` sh title="Native binary, here for Apple silicon"
curl -LO https://github.com/openjavaformat/open-java-format/releases/download/{{ ojf_version }}/open-java-format-macos_aarch64
chmod +x open-java-format-macos_aarch64
./open-java-format-macos_aarch64 --version
```

Rename the file to `open-java-format`, or `open-java-format.exe` on Windows, and move it to a
directory on your `PATH`. The examples on the [Command line](index.md#format-and-check) page assume
you did.

!!! note "macOS and files downloaded with a browser"

    macOS refuses to run a binary that a browser downloaded. Clear the quarantine flag first with
    `xattr -d com.apple.quarantine open-java-format-macos_aarch64`. A file fetched with `curl` does
    not get the flag.

## Runnable jar

``` sh title="Runnable jar"
curl -LO https://github.com/openjavaformat/open-java-format/releases/download/{{ ojf_version }}/open-java-format-{{ ojf_version }}-all.jar
java -jar open-java-format-{{ ojf_version }}-all.jar --version
```

The jar carries its dependencies and the `Add-Exports` entries the formatter needs, so it runs
without JVM flags. It needs Java 21 or later.

## Verify the download

Every release has a `checksums_sha256.txt`. Download it next to your file and check:

=== "macOS"

    ``` sh
    shasum -a 256 --ignore-missing -c checksums_sha256.txt
    ```

=== "Linux"

    ``` sh
    sha256sum --ignore-missing -c checksums_sha256.txt
    ```

The files are signed too: [About](../../about.md#verify-a-download) shows how to check the signature.
