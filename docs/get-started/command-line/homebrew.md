# Homebrew

Homebrew installs the native binary on macOS and Linux, and `brew upgrade` takes each new release.

``` sh
brew install openjavaformat/tap/open-java-format
open-java-format --version
```

The formula comes from our tap, [openjavaformat/homebrew-tap](https://github.com/openjavaformat/homebrew-tap).
It downloads the native binary of the latest release from GitHub, checks it against the release's
checksums and puts `open-java-format` on your `PATH`. It covers macOS on Apple silicon and Intel and
Linux on x86-64 and AArch64; on Windows, use [Scoop](scoop.md) or [mise](mise.md). Homebrew fetches
the file with `curl`, so macOS does not quarantine it.

## Update and hold

`brew upgrade` takes each new release, at the latest an hour after it is published. A new minor
version can change the output (see [Versions](../../about.md#versions)): `brew pin open-java-format`
holds the installed one.

## Next

[Format and check](index.md#format-and-check) shows what to run once it is installed.
