# mise

[mise](https://mise.jdx.dev) installs the native binary and pins its version per project. It works on
macOS, on Linux with glibc and on Windows x86-64.

``` sh
mise use github:openjavaformat/open-java-format@{{ ojf_version }}
open-java-format --version
```

mise installs the tool from the GitHub release with its
[github backend](https://mise.jdx.dev/dev-tools/backends/github.html): it picks the native binary for
your platform, checks it against the digest GitHub publishes and the release's build attestation, and
puts `open-java-format` on your `PATH`. On Windows on ARM and on musl-based Linux it would pick the
wrong file, so use the [runnable jar](download.md#runnable-jar) there.

## Pin the version

`mise use` writes the version into the project's `mise.toml`, so everyone on the project formats with
the same one:

``` toml title="mise.toml"
[tools]
"github:openjavaformat/open-java-format" = "{{ ojf_version }}"
```

Add `-g` to install it for your user instead of one project. Without a version, `mise use` writes
`latest`, and `mise upgrade` then takes each new release. A new minor version can change the output
(see [Versions](../../about.md#versions)), which is why the example pins one.

## Next

[Format and check](index.md#format-and-check) shows what to run once it is installed.
