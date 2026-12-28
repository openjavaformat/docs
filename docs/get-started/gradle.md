# Gradle plugin

The plugin adds a task that formats the lines you changed, and it keeps IntelliJ IDEA on the same
formatter version as the build. It needs Gradle 9 and a Gradle daemon running on Java 21 or later; on
Java 17 to 20, see [Builds on JDK 17](#builds-on-jdk-17).

## Apply the plugin

=== "Groovy"

    ``` groovy title="build.gradle"
    plugins {
        id 'java'
        id 'dev.openjavaformat.java-format' version '{{ ojf_version }}'
    }

    repositories {
        mavenCentral()
    }
    ```

=== "Kotlin"

    ``` kotlin title="build.gradle.kts"
    plugins {
        java
        id("dev.openjavaformat.java-format") version "{{ ojf_version }}"
    }

    repositories {
        mavenCentral()
    }
    ```

The formatter comes inside the plugin, in the plugin's own version: the build declares nothing for it
and needs no repository for it. The repository above is for the build's own dependencies, and for the
native binary below.

## Choose how the formatter runs

The formatter reads javac's internal classes, which a plain Gradle JVM does not open up. Pick one of
the two settings below; without either, `formatDiff` stops before the first file and names them.

=== "Native binary"

    ``` properties title="gradle.properties"
    openjavaformat.native.formatter=true
    ```

    Gradle then runs the formatter as a native binary, outside its own JVM. This works on Linux
    with glibc, on macOS and on Windows on x86-64. The binary, some 60 MB, is
    `dev.openjavaformat:open-java-format-native` from Maven Central: each project that formats
    resolves it through its own repositories, `mavenCentral()` or a mirror of it, and runs a copy
    kept in `~/.gradle/open-java-format-caches`.

=== "On the Gradle JVM"

    ``` properties title="gradle.properties"
    org.gradle.jvmargs=--add-exports jdk.compiler/com.sun.tools.javac.api=ALL-UNNAMED \
      --add-exports jdk.compiler/com.sun.tools.javac.file=ALL-UNNAMED \
      --add-exports jdk.compiler/com.sun.tools.javac.parser=ALL-UNNAMED \
      --add-exports jdk.compiler/com.sun.tools.javac.tree=ALL-UNNAMED \
      --add-exports jdk.compiler/com.sun.tools.javac.util=ALL-UNNAMED
    ```

    This works on every platform. If the file already sets `org.gradle.jvmargs`, add the flags to
    that line instead of writing a second one.

A build that also applies Spotless needs the JVM flags: the Spotless step runs on the Gradle JVM
even when the native binary is switched on. See [Spotless](spotless.md).

## Format what you changed

``` sh
./gradlew formatDiff
```

The task looks at `git diff HEAD` and formats only the changed lines of the `.java` files in it.
With a clean working tree it has nothing to do.

## Builds on JDK 17

A Gradle daemon on Java 17 to 20 cannot load the plugin above, which is built for Java 21. Apply
17.x instead, the formatter and the plugin built for Java 17:

=== "Groovy"

    ``` groovy title="build.gradle"
    plugins {
        id 'java'
        id 'dev.openjavaformat.java-format' version '{{ ojf_17_version }}'
    }
    ```

=== "Kotlin"

    ``` kotlin title="build.gradle.kts"
    plugins {
        java
        id("dev.openjavaformat.java-format") version "{{ ojf_17_version }}"
    }
    ```

On every file that javac 17 parses, a 17.x formats exactly as the 21.x of the same minor version:
{{ ojf_17_version }} as {{ ojf_17_native_version }}. Syntax newer than Java 17 needs 21.x. The rest of
this page holds for 17.x as well, and 17.x also runs on [Java 21 and later](#17x-on-java-21-and-later).

17.x has no native binary of its own. With `openjavaformat.native.formatter`, name the 21 release
whose binary the plugin runs; the binary does not depend on the JDK the build runs on:

``` properties title="gradle.properties"
openjavaformat.native.formatter=true
openjavaformat.native.formatter.version={{ ojf_17_native_version }}
```

Without the second line the plugin asks for `open-java-format-native` in its own version, which
does not exist, and the build fails to resolve it.

Dependabot offers 21.x to a build on 17.x, as a major version up. To keep the build on 17.x, ignore
the major updates:

``` yaml title=".github/dependabot.yml"
version: 2
updates:
  - package-ecosystem: gradle
    directory: /
    schedule:
      interval: weekly
    ignore:
      - dependency-name: "dev.openjavaformat*"
        update-types: ["version-update:semver-major"]
```

### 17.x on Java 21 and later

Java 17 is the oldest version that 17.x runs on, not the only one: a Gradle daemon on Java 21 or later
loads it too. That suits a build that runs on Java 17 in one place and on a newer Java in another. The
17 line itself is tested on Java 17 only.

Choose the line by the Java that runs Gradle, not by the Java your code is compiled for. A build that
always runs on Java 21 or later takes 21.x, even if it compiles for Java 17 or older: 21.x formats
that code as well.

A newer Java does not make 17.x a formatter for newer syntax. On Java 21 and later it still stops with
an error at a record pattern, a `when` guard or an unnamed variable `_`.

The output can also depend on the Java that runs the formatter, in `///` comments, which Java 23 and
later read as documentation. There, 17.1.0 and 21.1.4 keep an import that only such a comment
mentions, can move a `///` line under a trailing `///` comment above it, and drop a `///` line right
after a JBang header. 21.2.0 has none of these differences.

## Multi-project builds

Declare the plugin once in the root project and apply it wherever there is Java code. Each project
resolves what it needs through its own repositories, so the root project needs none; a parallel
build (`--parallel`) works too.

=== "Groovy"

    ``` groovy title="build.gradle"
    plugins {
        id 'dev.openjavaformat.java-format' version '{{ ojf_version }}' apply false
    }

    subprojects {
        apply plugin: 'java'
        apply plugin: 'dev.openjavaformat.java-format'

        repositories {
            mavenCentral()
        }
    }
    ```

=== "Kotlin"

    ``` kotlin title="build.gradle.kts"
    plugins {
        id("dev.openjavaformat.java-format") version "{{ ojf_version }}" apply false
    }

    subprojects {
        apply(plugin = "java")
        apply(plugin = "dev.openjavaformat.java-format")

        repositories {
            mavenCentral()
        }
    }
    ```

## Android projects

In an Android module, apply the plugin next to the Android Gradle plugin, 9.1 or later:
`com.android.application`, `com.android.library`, `com.android.dynamic-feature` or
`com.android.test`. These do not apply `java`, and the plugin does not need it there.

=== "Groovy"

    ``` groovy title="app/build.gradle"
    plugins {
        id 'com.android.application'
        id 'dev.openjavaformat.java-format'
    }
    ```

=== "Kotlin"

    ``` kotlin title="app/build.gradle.kts"
    plugins {
        id("com.android.application")
        id("dev.openjavaformat.java-format")
    }
    ```

`formatDiff` and the [Spotless](spotless.md) step then cover the Java files in the `java`
directories of every Android source set: `main`, `test`, `androidTest`, and those of the build
types and flavors. Java files in the `kotlin` directories are left out. The plugin reads the source
sets from the build's own Android Gradle plugin and brings none of its own, and it needs no Android
SDK.

!!! warning "Up to 21.1.1: nothing in Android modules"

    The plugin did nothing in a module without the `java` plugin: there was no `formatDiff`, and
    `spotlessCheck` passed whatever the files held.

## Configuration cache

The plugin works with Gradle's configuration cache: `formatDiff`, the [Spotless](spotless.md) step
and the IntelliJ IDEA tasks below run from a cached configuration, and the next build reuses it.
Turn the cache on as for any build:

``` properties title="gradle.properties"
org.gradle.configuration-cache=true
```

Up to 21.0.1, `formatDiff` and the Spotless step fail with the cache on
([#193](https://github.com/openjavaformat/open-java-format/issues/193)).

Gradle's own `idea` task does not support the cache, and Gradle turns it off for a build that runs
the task.

## Build cache

The [Spotless](spotless.md) task `spotlessJava` is cacheable, and the formatter is part of its cache
key: another formatter version runs the task again, while a copy of the project in another directory,
or on another machine, takes the result from the cache. A build that cannot run the formatter, for
want of the `--add-exports` flags above, fails `spotlessJava` and leaves nothing in the cache.

Up to 21.0.1, the key did not change with the formatter version, and a failure of the formatter went
into the cache as the task's result.

## Another formatter version

The plugin formats with the version that comes inside it. To try another one, declare it in the root
project. Each project that formats resolves it through its own repositories, and so does the root
project, for the IntelliJ IDEA settings below:

=== "Groovy"

    ``` groovy title="build.gradle"
    dependencies {
        palantirJavaFormat 'dev.openjavaformat:open-java-format:<version>'
    }
    ```

=== "Kotlin"

    ``` kotlin title="build.gradle.kts"
    dependencies {
        "palantirJavaFormat"("dev.openjavaformat:open-java-format:<version>")
    }
    ```

The IntelliJ IDEA settings below then name that version too.

## IntelliJ IDEA

When the project is opened in IntelliJ IDEA, the plugin writes the formatter settings into `.idea`,
and the [IDE plugin](intellij-idea.md) then formats with the version the build uses. The IDE plugin
is installed separately. Whether the IDE runs the native binary is a setting of the IDE plugin,
whatever `openjavaformat.native.formatter` says: see [Native binary](intellij-idea.md#native-binary).
