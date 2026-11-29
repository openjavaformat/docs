# apt

apt installs the native binary on Ubuntu and Debian, for amd64 and arm64, and `apt upgrade` takes each
new release.

``` sh
sudo install -d -m 0755 /etc/apt/keyrings
curl -fsSL https://apt.openjavaformat.dev/key.asc | sudo tee /etc/apt/keyrings/open-java-format.asc > /dev/null
echo "deb [signed-by=/etc/apt/keyrings/open-java-format.asc] https://apt.openjavaformat.dev stable main" \
  | sudo tee /etc/apt/sources.list.d/open-java-format.list
sudo apt update
sudo apt install open-java-format
open-java-format --version
```

The lines add our apt repository, [openjavaformat/apt](https://github.com/openjavaformat/apt), with
the key that signs it, and install the native binary of the latest release as
`/usr/bin/open-java-format`. The package needs glibc 2.34 or later: Ubuntu 22.04 or Debian 12 and
newer.

## Check the key

The repository is signed by a key of its own, not by the
[release key](../../about.md#verify-a-download) that signs the files of a GitHub release. Its
fingerprint is:

``` text
5098 A90C 44ED 5129 8CB5  C476 D8F1 EFB5 9EE1 EB3C
```

To compare it with the key you downloaded, run
`gpg --show-keys /etc/apt/keyrings/open-java-format.asc`, which prints the fingerprint without the
spaces.

## Update and hold

`sudo apt upgrade` takes each new release, at the latest an hour after it is published. A new minor
version can change the output (see [Versions](../../about.md#versions)):
`sudo apt-mark hold open-java-format` holds the installed one. The repository carries the latest
version only; older versions are binaries to [download](download.md).

## Next

[Format and check](index.md#format-and-check) shows what to run once it is installed.
