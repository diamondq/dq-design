# P-C133 A Java test under an annotation that spans several lines is not found

Summary: P-C133 Status: done Scope: CS Desc: The Java adapter walks back from a method over lines that start with `@`, so a `@ParameterizedTest` above a `@CsvSource({...})` that runs over two lines is not seen, and `test-not-a-test` reports a real test.

- *Created:* 2026-12-30
- *Spawned:* `CS-D11`, `CS-I9`
- *Outcome:* CS-D11 and CS-I9: the Java and Rust adapters read the annotations of a method as one block, so a test under a multi-line annotation is found.

Source: the user, while the `tengri` repository turned on `[source] languages = ["java"]` and got `test-not-a-test` for a
parameterized JUnit test. The user's first reading was that `dq-design` does not support `@ParameterizedTest`.

## What happened

`tengri` has `NamesTest.java` with this method (it tests a decision of the schema subsystem of `tengri`):

```java
  @ParameterizedTest
  @CsvSource({"Java,synchronized", "Python,lambda", "JavaScript,function", "C,typedef", "C++,namespace", "C#,delegate",
    "Go,chan", "Rust,fn", "Kotlin,fun", "Swift,guard"})
  void es_d3_a_reserved_word_of_any_listed_language_is_refused(String language, String word) {
```

`build --strict` reported `test-not-a-test`: the method is named after a decision of `tengri` but is not a test. It is a
test.
`@ParameterizedTest` is already recognised: `TEST_RE` in `src/dq_design/languages/java.py` lists `Test`, `ParameterizedTest`,
`RepeatedTest` and `TestFactory`, and `CS-D7` says that a Java method under a JUnit annotation is a test.

## The cause

`Java.functions` finds the annotations of a method by walking back from the line before it while the line, trimmed,
starts with `@`. The `@CsvSource` above holds a long list, so it runs over two lines, and the second line
(`"Go,chan", ...})`) does not start with `@`. The walk stops there and never reaches `@ParameterizedTest`.

Reproduced with the adapter of the source tree:

| Annotations above the method | `is_test` |
|---|---|
| `@ParameterizedTest` then `@CsvSource({"a", "b"})` on one line | true |
| `@ParameterizedTest` then `@CsvSource({"a",` and `"b"})` on two lines | false |

The same hole hides an `@Disabled` (bare or with a reason) that is above a multi-line annotation, so `test-ignored` may
miss a skipped test, and a `@Test` whose neighbour annotation has a multi-line value (`@Timeout`, `@MethodSource` with
several names, `@EnabledIf` with a long expression) is missed in the same way.

## The design in brief

- Read the annotations of a method as whole annotations, not as lines: from the method upwards, take a line that starts
  with `@` as the start of an annotation, and a line that ends an annotation with an open parenthesis, or that closes one,
  as part of it. The simplest form is to join the lines of the annotation block above the method (up to the blank line,
  the previous statement, the closing brace of the previous member, or a comment) and apply `TEST_RE` and
  `BARE_IGNORE_RE` to the text, with the text of string literals blanked so that a `"@Test"` inside a value is not an
  annotation.
- Keep the comment rule (a line that starts with `//`, `/*` or `*` is skipped) and a method with a body on the line.
- Add tests to `test_the_adapters_read_java_methods_and_annotations`: a `@ParameterizedTest` over a two-line
  `@CsvSource`, a `@Disabled` over a two-line annotation (a bare one is `test-ignored`, one with a reason is not), a
  `@Test` over a `@Timeout` that spans lines, and a string value that holds `@Test` (not a test).
- Add a line to `CS-D7`, or a decision that modifies it, that says the annotations of a method may span lines.

## Not in this change

- The other adapters (Rust attributes may also span lines, which needs its own look: `#[test_case(...)]` with a list).
- A configuration key for extra test annotations.

## Questions to settle when accepted

1. *(done; by CS-D11)* Is joining the annotation block the right reading, or should the adapter keep a small state
   machine that counts parentheses (more exact for a string that holds a parenthesis, more code)? Answer: join the block.
2. *(done; by CS-D11)* Does Rust have the same hole (an attribute that spans lines above a `fn`), and should this change
   fix both? Answer: yes, it has the same hole, and the change fixes both.
3. *(done; by CS-I9)* After the fix, the `tengri` repository can go back to a `@ParameterizedTest` in `NamesTest`; the
   user decides whether to do that. Answer: leave it, the plain loop stays; nothing changes in `tengri`.
