# Scoop

Scoop installs the native binary on Windows, for your user and without administrator rights.

``` powershell
scoop bucket add openjavaformat https://github.com/openjavaformat/scoop-bucket
scoop install openjavaformat/open-java-format
open-java-format --version
```

The manifest comes from our bucket, [openjavaformat/scoop-bucket](https://github.com/openjavaformat/scoop-bucket).
It downloads the Windows x64 binary of the latest release from GitHub, checks it against the release's
checksums and puts `open-java-format` on your `PATH`. Scoop needs Git to add a bucket: run
`scoop install git` first if you have none. On Windows 11 on ARM, Scoop installs the same x64 binary,
and Windows runs it under emulation.

## Update and hold

`scoop update` fetches the bucket, and `scoop update open-java-format` then takes the new release, at
the latest an hour after it is published. A new minor version can change the output (see
[Versions](../../about.md#versions)): `scoop hold open-java-format` holds the installed version.

## Next

[Format and check](index.md#format-and-check) shows what to run once it is installed.
