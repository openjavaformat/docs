# JSpecify

An annotation such as `@Nullable` of [JSpecify](https://jspecify.dev/) says something about a type,
not about the method or the field declared with it. It is formatted as part of the type: right before
it, after the modifiers, and on its line.

``` java title="Default rules"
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

``` java title="With the JSpecify rule"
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

To four annotations, which apply to types and not to methods or fields:

- `Nullable` and `NonNull` of JSpecify, from `org.jspecify.annotations`.
- `Nullable` and `NonNull` of the [Checker Framework](https://checkerframework.org/), from
  `org.checkerframework.checker.nullness.qual`.

The formatter knows them by the imports of the file, those of a whole package included, or by their
qualified name. The rule covers the return types of methods and the types of fields, parameters,
record components and local variables.

These stay as they were:

- An annotation of the same name from another library. JetBrains' `@Nullable` also applies to methods
  and fields, and JSR 305's applies to declarations only, so both are written with the declaration, on
  a line of their own.
- An annotation with a comment right after it, as in `@Nullable // until the first login`, because
  the comment may be about the annotation.
- An annotation on a class, a constructor or an enum constant, where there is no type to move to.
- An annotation on a generic method outside of any class, because the Java compiler does not accept
  it after the type parameters there.

The rule came in 21.3.0 ([#382](https://github.com/openjavaformat/open-java-format/issues/382)).
google-java-format has kept the same annotations on the line of their type since 1.12.0, but does not
move them past the modifiers.
