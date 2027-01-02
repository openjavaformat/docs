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
an annotation next to its type does not change what it means to the compiler, with
[one exception in Eclipse](#jetbrains-annotations-and-the-eclipse-compiler).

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
record components, local variables and pattern variables. `void` and `var` count as types:
`@Nullable final var user` becomes `final @Nullable var user`.

These stay as they were:

- An annotation of the same name from another library. JSR 305's `@Nullable` applies to declarations
  and not to types, so the default rules format it. Others that do apply to types, such as Eclipse's,
  are not on the list yet: [propose them](index.md#proposing-a-rule).
- An annotation with a comment right after it, as in `@Nullable // until the first login`, because
  the comment may be about the annotation.
- An annotation on a class, a constructor or an enum constant, where there is no type to move to.
- An annotation on a generic method outside of any class, because the Java compiler does not accept
  it after the type parameters there.

The rule came in 21.3.0 ([#382](https://github.com/openjavaformat/open-java-format/issues/382)); 17.x
does not have it yet.
google-java-format has kept the annotations of JSpecify and the Checker Framework on the line of their
type since 1.16.0, but does not move them past the modifiers.

## JetBrains' annotations and the Eclipse compiler

On a generic method the annotation goes after the type parameters, next to the type:

```java
public <T> @NotNull T first(List<T> values) {
```

`javac` accepts this with every version of JetBrains' annotations. The compiler of Eclipse, which the
Java extension of VS Code uses too, does not accept it in two cases. Eclipse has
[an issue](https://github.com/eclipse-jdt/eclipse.jdt.core/issues/271) for this, open since 2022. Until
it is fixed, change the code as below or compile with `javac`.

**Version 13.0 of the annotations, or `annotations-java5`.** These do not apply to types:

```
The annotation @NotNull is disallowed for this location
```

Version 13.0 is from 2013, but the Kotlin standard library still brings it. Update
`org.jetbrains:annotations` to 15.0 or later.

**A return type written with a dot**, such as `Map.Entry<K, V>` or `java.util.List<T>`, with any version
of the annotations. The message is one of these:

```
Type annotations are not allowed on type names used to access static members
Illegally placed annotation: type annotations must directly precede the simple name of the type they are meant to affect (or the [] for arrays)
```

Import the type and use its simple name:

```java
public <K, V> @NotNull Entry<K, V> first(Map<K, V> values) {
```

In all other cases the code compiles in Eclipse, but the class file has the annotation on the return
type only, and not on the method as well. On a `void` method it has the annotation nowhere. This matters
only to tools that read JetBrains' annotations of methods from class files. The annotations of JSpecify
and the Checker Framework are not affected.
