## CS-D3

- **CS-D3** *(superseded; by CS-D7)* **What counts as a test.** What counts as a test is the language's own rule: a Rust `fn` under a test
  attribute, a Java method under `@Test`, a Python `def`. A skipped test must give a reason.

## CS-D4

- **CS-D4** *(superseded; by CS-D8)* **Test-name convention.** The test-name convention is one regex for the whole project (`[source] test_name`)
  with the named groups `prefix` and `number`; empty means the snake-case rule built from `[ids]` (`pc_d5_...`). It is
  not set per adapter unless a project turns out to mix conventions.
