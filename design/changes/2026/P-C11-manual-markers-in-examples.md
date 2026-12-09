# P-C11 Manual markers in examples

Summary: P-C11 Status: done Scope: CX Desc: A covers block or stub marker quoted as an example in a manual page is not taken for the page's own, and another project's ids in it are not findings.

- *Created:* 2026-12-06
- *Spawned:* `CX-D14`, `CX-I8`
- *Outcome:* `CX-D14` approved and implemented in `CX-I8`: `manual_checks` strips Markdown fenced code blocks and inline code spans before scanning for covers blocks and stub markers, skips non-project subsystem prefixes in covers blocks, and the temporary `[manual] stub_marker` override in `dq-design.toml` is removed.

Found while doing `P-C5`. `docs/conventions.md` shows `<!-- covers: ... -->` inside a code fence as an example; with
`docs/` as the manual folder, the first such block in the file was read as the page's own, and its example ids were
reported as `manual-covers-unknown`. Two things differ from the rest of the tool: the block is found anywhere in the
file (code fences included), and an id whose prefix is no subsystem of the project is reported, where `dangling-ref` and
the source scan skip it (`CS-D1`). For now the real block sits at the top of the page, so it is found first.

The stub marker has the same trouble, worse: the page quotes the default marker to document it, and any occurrence
anywhere in the file makes the page a stub, so every done item naming the page was a `manual-stub` finding. For now this
repository's `dq-design.toml` sets a different `[manual] stub_marker`.

## Questions to settle when accepted

None.
