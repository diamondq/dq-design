# XX-Rn: what dq-design can learn from Tessl

Findings for this item, gathered on 2026-12-07 from Tessl's documentation, its registry page for its
spec-driven methodology tile, its CLI repository, and one third-party review (sources at the end). Nothing here is
decided: each idea is only a candidate, and none has become a change. The item belongs to `CS-` (checks and source
traceability): the part of Tessl that would change dq-design is a requirement that names the test which verifies it,
validated as a link, rather than its product surface.

## What Tessl is

Tessl is an "Agent Enablement Platform" from Tessl AI Ltd, London, founded by Guy Podjarny. Today's documentation
pitches "building a software factory one workflow at a time. Skills teach coding agents how your team works, and loops
run that work when a trigger fires." It launched in 2025 as a spec-driven development pair: the Spec Registry (open
beta) and the Tessl Framework (closed beta), where a spec could be the source an agent generated code from. The
framework is no longer in the CLI reference; spec-driven development survives as a published methodology tile,
`tessl-labs/spec-driven-development`, which is what C18's one-liner was describing.

- **Units.** Rules (always-loaded guidance), skills (a folder with `SKILL.md`, loaded when its description matches the
  task), plugins (a versioned bundle of rules, skills, MCP servers and hooks), specs (one `.spec.md` per component), a
  Tessl project (the link between one repository and the service), and loops, actions, triggers and runs in the cloud.
  There is no unit of work: no task, no ticket, no plan step, and no item that a spec is broken into.
- **The spec format.** A Markdown file ending `.spec.md`, with YAML frontmatter holding `name`, `description` and
  `targets` (relative paths or globs; "all specs must have at least one target"). A code block states the public API,
  then prose requirements, each followed inline by `[@test] ../tests/...`, a path to the test that verifies it. The
  retired framework also had `[@use]` (import another spec) and `[@generate]` (generate the code from the spec). A
  spec has no id, no status, no owner and no approval field.
- **Ids and versions.** A spec is identified by its file path. A plugin is `workspace/plugin@semver`, and `tessl.json`
  pins each dependency's version; `mode` chooses `managed` (plugin contents gitignored like `node_modules`) or
  `vendored` (committed). A Tessl project has a workspace/name locator that `tessl project repair` can relink.
- **Statuses.** Absent on a spec. A plugin has a version and private/public; a cloud run has a status, a result and a
  transcript; a review has a score.
- **Dependencies and blockers.** Absent. Nothing says that one spec needs another done first; `[@use]` is an import, not
  an ordering.
- **Approval.** Absent as stored state. The methodology tile makes approval a workflow step: the agent writes the spec
  and "waits for your approval", and a rule, `spec-before-code`, says never to implement without an approved spec. The
  approval leaves no mark in the file and no command can check it.
- **Storage.** Files in the repository (`specs/`, `tessl.json`, and `.tessl/plugins/` in vendored mode), plus the SaaS
  registry for published content, and cloud runs for evals and loops. The truth is split, and the spec's tests live in
  the code tree, not beside it.
- **Agents.** `tessl init --agent ...` writes the agent's MCP configuration and rule files (`CLAUDE.md`, a reference
  from `AGENTS.md`, `.tessl/RULES.md`) and installs skills into each agent's own directory. `tessl mcp start` exposes
  twenty-six tools (search, install, publish, review, schedule). The tile itself is only steering: skills for
  requirement gathering, spec writing, spec verification and work review, rules including "one question at a time",
  two docs and two shell scripts. The agent interviews, writes into `specs/`, waits, implements, then reviews the work
  against the spec.
- **Checks.** `scripts/validate-specs.sh` checks required frontmatter and structure; `scripts/check-spec-links.sh`
  checks that `[@test]` links and `targets` point at existing files; `tessl skill lint` and `tessl plugin lint` check
  structure and frontmatter; `tessl change verify` runs verifier JSON files as an LLM-as-judge, grouped in `tessl.json`
  with `warn` or `error`, scoped to a diff or the whole tree, with `--dry-run --show-files` to preview targets. A
  verifier may name `covered_by`, existing lint rules or tests that enforce the rule: when every link is fresh the
  judge is skipped and the verifier reports as `covered`, and when one is stale the judge runs and the staleness is
  surfaced.
- **Maturity and licence.** The CLI is 0.127.0 (pre-1.0); `github.com/tesslio/cli` holds only a README and a LICENSE
  (19 commits, 71 stars, 3 open issues) and the licence is proprietary, "Copyright 2025 Tessl. All rights
  reserved". The spec-driven tile is MIT, version 2.0.1, last updated six months before this reading. The registry and
  the cloud are commercial, priced in credits, with telemetry on by default.
- **What adopting it would cost.** An account, network calls to the registry, cloud runs for evals and loops, and a
  service as the home of published context. As a model to learn from it costs nothing; as a dependency it is out of
  reach for a tool that must run offline (`CX-D7`, `TR-D13`).

## Where it overlaps dq-design

| Concern | Tessl | dq-design |
|---|---|---|
| Unit of design | one `.spec.md` per component, or a skill or rule in a plugin | design document per subsystem, decisions, questions, research (`MI-D2`) |
| Unit of work | absent; a spec is not broken into tasks | implementation item (`XX-In`) with `Reading list`, `Coverage`, Evidence |
| Ids | none for a spec (file path); `workspace/plugin@semver` for a plugin | subsystem prefix and a sequential number (`MI-D2`) |
| Statuses | none on a spec; a version on a plugin; a status on a cloud run | one status tag on every decision, question and research topic (`MI-D3`); `Summary:` status on items (`MI-D4`) |
| Dependencies and blockers | absent | `Depends on items` and a hand-kept `Blocked By` (`MI-D4`) |
| Approval | a workflow step and a rule, with no recorded state | an approved tag, guarded against `HEAD` (`CX-D3`) |
| What verifies a statement | `[@test]` path beside each requirement; `covered_by` naming the lint rule or test | the test name cites the decision id (`CS-D8`); Evidence holds paths (`CS-D5`) |
| Which code a statement governs | `targets` globs in the frontmatter, required | the subsystem folder and the item's `Deliverables` |
| Checks | `validate-specs.sh`, `check-spec-links.sh`, `skill lint`, `change verify` | `check` with kinds and groups (`CX-D1`, `CX-D2`) |
| Enforcement level | `warn` or `error` per verifier group, in CI | `--strict` against the baseline (`CR-D1`) |
| Storage | files in the repo plus a registry and cloud runs | Markdown in the repository, reviewed in diffs (`MI-D1`) |
| Agent instructions | versioned plugins; rules always loaded, skills loaded when relevant | `CLAUDE.md` plus the design files, read by hand (`MI-D1`, `TC-D3`) |
| Overview | quality and impact scores, a registry page, project pages | `STATUS.md`, the HTML overview, JSON (`OV-D1`) |
| Old work | archived and unpublished plugins | history folders and superseded tags |

The difference that matters most: a Tessl spec describes *what a component should do and which test proves it*; a
dq-design decision records *how the design chose to behave, when it was approved, and what depends on it*. Tessl has no
decision, no status and no approval to guard, so half of dq-design has no counterpart. The overlap is the
requirement-to-test link and the checks that keep it honest, and on the first Tessl is further along.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **A test link beside the statement it verifies.** In dq-design a test points at a decision, by convention in its name
   (`CS-D8`), and the paths in an item's Evidence are checked only for existing (`CS-D5`). A decision bullet cannot say
   which test proves it. Tessl puts `[@test]` directly under the requirement it covers and fails the build when the
   path is gone. A per-decision or per-requirement "verified by" field, checked as a path, would let `check` report a
   decision whose test was deleted or renamed instead of waiting for a reader to notice. It would change the bullet
   format (`MI-D3`) and add a finding kind, which the config must know (`CX-D1`) and which `TR-D5` makes a minor
   version, off by default. Candidate: a decision, after a question about the field's shape.
2. **`covered_by`: say which check now enforces a rule, and report when it goes stale.** dq-design's manual checks
   (`CX-D4`) are prose a human works through; nothing notices when a later finding kind makes one of them redundant.
   Tessl's verifier names the lint rule or test that covers it, is skipped when that link is fresh and is run, with
   the staleness surfaced, when it is not. A manual check entry could name the finding kind or test that now covers it,
   and `check` could report the entry as stale once that reference disappears. It changes `CX-D4` and adds a finding
   kind (`CX-D1`). The same shape would let a done item's Evidence say which test keeps it true, tying into 1.
3. **Severity and scope as separate switches, and "no targets" said out loud.** Tessl sets `warn` or `error` per
   verifier group independently of whether it checks a diff or the whole tree, and its docs state that a run which
   matched no files "has not tested the rule". dq-design has an on/off switch per group (`CX-D2`) and `--strict`
   against a baseline (`CR-D1`), so a project that never checks source traceability, or one whose findings are all in
   the baseline, still reads as clean. A `check` summary that names the groups that did not run, and a line saying a
   baseline-absorbed finding is not a pass, would close that. It touches the report and `CR-D1`; the `warn` level
   itself would be a new setting.
4. **Rules eager, skills lazy: say which file a task should load.** Tessl separates guidance every task needs from
   guidance loaded only when its description matches, and reviews the description for whether it triggers at the right
   time. dq-design's working rules sit in `CLAUDE.md` and the rest of the design is a tree an agent is expected to
   navigate from `README.md`, with nothing saying which file a given task needs. One line at the top of each subsystem
   `design.md` saying when to read it, and a per-task reading list in the agent instructions, would make the split
   explicit. It changes the convention (`MI-D1`, `MI-D5`) and the snippet `init` writes (`TC-D3`).
5. **The generated agent snippet is committed, not ignored.** Tessl's `vendored` mode commits installed context so a
   checkout has the same rules offline, and its `RULES.md` is regenerated and kept out of git. dq-design's `init`
   writes a starter tree (`TC-D3`) but each project copies the rules in by hand. A rules block generated by the release
   and committed, so a rules change shows up in a diff, is the part of the beads `init` idea worth keeping; the
   version pin itself is already dq-design's (`TR-D8`).
6. **`targets`: which source files a design statement governs.** A Tessl spec must name the paths or globs it
   describes. dq-design maps design to code by subsystem folder only. An optional `Targets:` on a subsystem or an item,
   checked against `[source] roots` (`CS-D1`), would let `check` report a source file no design mentions. Low fit: it
   invites a spec per file, which is the model-driven trap in "What does not fit", so it is worth taking up only as a
   coverage report a project can switch off.
7. **Prove the instructions work, not just that they are well formed.** Tessl's scenario eval runs a task with and
   without the context and reports the difference against a rubric; its review scores the text alone. dq-design has no
   test of whether its own `CLAUDE.md` gets an agent to follow the workflow, and no test of whether a project's docs
   are readable enough to be followed. A small set of scenario tasks in `tests/`, graded by a person, would fit
   offline; the judged, multiplied-score form needs a model in the loop and cannot go into `check` (`CX-D7`).

## What does not fit

- **A registry or service as the home of the content.** dq-design's design is Markdown that people review in diffs
  (`MI-D1`) and its checker never touches the network (`CX-D7`). Tessl's distribution model is the product.
- **An LLM as judge inside `check`.** Verifiers are non-deterministic, need a model gateway and cost credits. `check`
  must give the same answer twice on the same tree.
- **Spec-as-source, with code generated from the spec.** `[@generate]` and the framework that read it are gone from the
  current CLI reference, and the idea is model-driven development with an LLM: a dq-design decision records why, it
  does not generate the code.
- **A spec per file, with `targets` required.** dq-design tracks the design of a subsystem, not a 1:1 map of files to
  specs; the review cost would fall on every reader.
- **The rest of the product surface.** Factories, loops, cloud runs, code review, vulnerability remediation and skill
  security scanning solve problems dq-design does not have.
- **Telemetry on by default.** dq-design makes no network calls; it should stay that way.

## Not verified

- The CLI's language and build. The GitHub repository holds only a README and a LICENSE, and the install is a shell
  script or `npx @tessl/cli`.
- Whether `tessl build` and `tessl document`, which the October 2025 review describes, still exist. The current CLI
  reference does not list them, and the docs call the framework's successor a methodology tile; the framework is read
  here only as the origin of the spec format.
- The terms behind the "all rights reserved" CLI licence and the registry's content licence; only the repository's
  `LICENSE.md` and the tile's registry text were read.
- The exact release schedule and dates. The changelog's latest version is 0.127.0; no tag or commit dates were read.
- The tile's own sources: its four skills, three rules and two scripts are known from the registry page, not from
  reading the files in `tesslio/spec-driven-development-tile`.
- The sources disagree on what Tessl *is*: C18 names it a spec-driven development tool, today's documentation is a
  skills-and-plugins platform, and the registry's tile is a year old and six months unedited. The current docs are used
  for what exists, the tile and the review for the spec-driven part.
- Registry figures (quality 89%, impact 1.19x over nine scenarios) are the vendor's own and move with each release.

## Sources

- https://docs.tessl.io/ (overview, core concepts, glossary, FAQs)
- https://docs.tessl.io/reference/cli-commands, `.../reference/configuration`, `.../reference/mcp-tools`
- https://docs.tessl.io/codifying-and-enforcing/verifiers-overview
- https://tessl.io/registry/tessl-labs/spec-driven-development (2.0.1: README, skills, rules, scripts, evals)
- https://raw.githubusercontent.com/tesslio/spec-driven-development-tile/main/docs/spec-format.md
- https://github.com/tesslio/cli (README, `LICENSE.md`)
- https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html (Birgitta Böckeler, 15 October 2025)
