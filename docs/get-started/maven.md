# Maven plugin

The plugin formats the Java sources of a Maven build, or fails the build when they are not
formatted. From 2.27.0.3 it runs on Java 17 or later; up to 2.27.0.2, Maven has to run on Java 21 or
later. On Java 17 to 20, see [Builds on JDK 17](#builds-on-jdk-17).

## Add the plugin

``` xml title="pom.xml"
<build>
    <plugins>
        <plugin>
            <groupId>dev.openjavaformat</groupId>
            <artifactId>fmt-maven-plugin</artifactId>
            <version>{{ maven_plugin_version }}</version>
            <executions>
                <execution>
                    <goals>
                        <goal>format</goal>
                    </goals>
                </execution>
            </executions>
            <dependencies>
                <dependency>
                    <groupId>dev.openjavaformat</groupId>
                    <artifactId>open-java-format</artifactId>
                    <version>{{ ojf_version }}</version>
                </dependency>
            </dependencies>
        </plugin>
    </plugins>
</build>
```

The `format` goal runs in the `process-sources` phase, so `mvn compile`, `mvn test` and every later
phase format `src/main/java` and `src/test/java` first.

The dependency is not optional. The plugin does not bring a formatter of its own: it runs the
open-java-format version named there, and without it the build stops with a message that says what
to add. Name the same version as in your IDE and your other builds.

## Builds on JDK 17

The formatter named above is built for Java 21. On Java 17 to 20, name 17.x in the dependency, the
formatter built for Java 17:

``` xml title="pom.xml"
<dependency>
    <groupId>dev.openjavaformat</groupId>
    <artifactId>open-java-format</artifactId>
    <version>{{ ojf_17_version }}</version>
</dependency>
```

On every file that javac 17 parses, {{ ojf_17_version }} formats exactly as {{ ojf_17_native_version }},
so a build that checks the format on JDK 17 in one place and on JDK 21 in another sees one output.
Syntax newer than Java 17 needs 21.x.

17.x also runs when Maven runs on Java 21 or later. A build that always does takes 21.x, even if it
compiles for Java 17 or older; see [17.x on Java 21 and later](gradle.md#17x-on-java-21-and-later).

Dependabot offers 21.x to a build on 17.x, as a major version up. To keep the build on 17.x, ignore
the major updates:

``` yaml title=".github/dependabot.yml"
version: 2
updates:
  - package-ecosystem: maven
    directory: /
    schedule:
      interval: weekly
    ignore:
      - dependency-name: "dev.openjavaformat:open-java-format"
        update-types: ["version-update:semver-major"]
```

## Check in CI

Use the `check` goal instead of `format`. It changes no file, and in the `verify` phase it fails the
build when a file is not formatted:

``` text title="mvn verify"
[ERROR] Found 1 non-complying files, failing build
[ERROR] To fix formatting errors, run "mvn dev.openjavaformat:fmt-maven-plugin:format"
```

## Run a goal from the command line

``` sh
mvn dev.openjavaformat:fmt-maven-plugin:format
mvn dev.openjavaformat:fmt-maven-plugin:check
```

The plugin still has to be in the `pom.xml` with its dependency: Maven reads the dependencies of a
plugin from the POM, never from the command line.

## Options

The plugin is a fork of [spotify/fmt-maven-plugin](https://github.com/spotify/fmt-maven-plugin) with
open-java-format in place of google-java-format. Its options, such as extra source directories, file
name patterns and skipping a directory, are listed in
[its README](https://github.com/openjavaformat/fmt-maven-plugin#options). There is nothing to set for
the formatting itself: imports are always sorted and cleaned up, and long strings are always
reflowed, as on every other route except the `palantirJavaFormat` step of
[Spotless](spotless.md#maven).
