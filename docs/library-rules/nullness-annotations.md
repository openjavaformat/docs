# Nullness annotations

An annotation such as `@Nullable` of [JSpecify](https://jspecify.dev/) says something about a type,
not about the method or the field declared with it. It is formatted as part of the type: right before
it, after the modifiers, and on its line.

``` java title="Default rules"
import org.jspecify.annotations.Nullable;

interface Users {
    @Nullable
    User find(String name);

    @Deprecated
    @Nullable
    User findFirst();
}

class Session {
    @Nullable
    private User user;

    @Nullable
    public <T> T attribute(@Nullable String name) {
        return null;
    }
}
```

``` java title="With the rule for nullness annotations"
import org.jspecify.annotations.Nullable;

interface Users {
    @Nullable User find(String name);

    @Deprecated
    @Nullable User findFirst();
}

class Session {
    private @Nullable User user;

    public <T> @Nullable T attribute(@Nullable String name) {
        return null;
    }
}
```

Other annotations, such as `@Deprecated` here, keep a line of their own above the declaration. Moving
an annotation next to its type does not change what it means to the compiler.

## When it applies

To six annotations, each of which says something about a type:

- `Nullable` and `NonNull` of JSpecify, from `org.jspecify.annotations`.
- `Nullable` and `NonNull` of the [Checker Framework](https://checkerframework.org/), from
  `org.checkerframework.checker.nullness.qual`.
- `Nullable` and `NotNull` of [JetBrains](https://github.com/JetBrains/java-annotations), from
  `org.jetbrains.annotations`. They apply to methods and fields too, and code has them on either side
  of the modifiers: the rule gives both the same layout.

The formatter knows them by the imports of the file, those of a whole package included, or by their
qualified name. The rule covers the return types of methods and the types of fields, parameters,
record components and local variables.

These stay as they were:

- An annotation of the same name from another library. JSR 305's `@Nullable` applies to declarations
  and not to types, so the default rules format it. Others that do apply to types, such as Eclipse's,
  are not on the list yet: [propose them](index.md#proposing-a-rule).
- An annotation with a comment right after it, as in `@Nullable // until the first login`, because
  the comment may be about the annotation.
- An annotation on a class, a constructor, an enum constant or a `var`, where there is no type to move
  to.
- An annotation on a generic method outside of any class, because the Java compiler does not accept
  it after the type parameters there. JetBrains' stay too, though they would stop before them.

The rule came in 21.3.0 ([#382](https://github.com/openjavaformat/open-java-format/issues/382)); 17.x
does not have it yet.
google-java-format has kept the annotations of JSpecify and the Checker Framework on the line of their
type since 1.16.0, but does not move them past the modifiers.

## JetBrains' annotations on generic methods

On a generic method, JetBrains' annotations go before the type parameters, and those of JSpecify and
the Checker Framework after them, next to the type:

```java
public @NotNull <T> T first(List<T> values) { // JetBrains
public <T> @NonNull T first(List<T> values) { // JSpecify
```

The reason is the compiler of Eclipse, which the Java extension of VS Code uses too. Unlike `javac`,
it does not take an annotation that applies to methods after the type parameters. With old versions of
JetBrains' annotations, such as 13.0, which did not apply to types yet, the code does not compile; with
newer ones the method loses the annotation. Eclipse has
[an open issue](https://github.com/eclipse-jdt/eclipse.jdt.core/issues/271) for this. An annotation
that you wrote after the type parameters stays there.
